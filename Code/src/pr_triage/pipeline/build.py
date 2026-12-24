"""Lắp pipeline từ tham số: công cụ quét, ngữ cảnh, LLM, kho (ADR 0004)."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path

from pr_triage.context import (
    DataflowProvider,
    OpaqueMask,
    RepoContext,
    SecretFacts,
    SnippetProvider,
    load_catalog,
)
from pr_triage.core.models import ContextBundle, Finding, RunMode, Variant, Verdict
from pr_triage.core.ports import ContextPort, LlmPort, ScannerPort
from pr_triage.llm.budget import BudgetGuard
from pr_triage.llm.cache import VerdictCache
from pr_triage.llm.claude_cli import ClaudeCliClient
from pr_triage.llm.client import OpenAICompatClient, ReplayClient
from pr_triage.llm.config import CLAUDE_CLI_PREFIX, LlmConfig
from pr_triage.llm.engine import ChatClient, PlainTriageEngine, TriageEngine
from pr_triage.llm.prompt import PROMPT_V2, PROMPT_V3, PROMPT_V4, PROMPT_VERSION
from pr_triage.pipeline.pathglob import make_path_filter
from pr_triage.pipeline.policy import DisplayPolicy
from pr_triage.pipeline.runner import PrPipeline
from pr_triage.scan import (
    DEFAULT_LOCK,
    DEFAULT_RULES,
    SecretScanner,
    SemgrepAdapter,
    verify_rules,
)
from pr_triage.store import SqlStore


class LlmCacheError(ValueError):
    """Cấu hình bộ lọc hoặc cấu hình lưu nhận định không hợp lệ."""


@dataclass(frozen=True)
class BuildOptions:
    # Bộ luật tải về và khóa bằng mã băm (ADR 0019). Test truyền luật tự viết rõ ràng.
    rules: Sequence[str] = field(default_factory=lambda: [DEFAULT_RULES])
    rules_lock: str = DEFAULT_LOCK
    catalog: str = "configs/context/java.yml"
    db: str = "data/dev/store.sqlite"
    repo_alias: str = "repo"
    mode: RunMode = RunMode.SHADOW
    display: Variant = Variant.B
    engine: str = "graph"
    workers: int = 4
    semgrep_timeout_s: int = 300
    snippet_radius: int = 10
    secrets: bool = True
    min_severity: str = "low"
    max_findings: int = 1000
    path_include: tuple[str, ...] = ()
    path_exclude: tuple[str, ...] = ()
    variants: tuple[Variant, ...] = (Variant.B, Variant.C)
    budget_pr_tokens: int = 200_000  # trần token mỗi lượt chạy (ADR 0008)
    llm_cache: str | None = None  # thư mục lưu nhận định để chạy lại
    llm_replay: bool = False  # chỉ dùng nhận định đã lưu, không gọi mô hình
    # v2: dữ kiện secret, prompt v2, B rồi mới tới C.
    # v3: như v2, thêm nơi gọi, nơi dùng và dữ kiện cấu hình vào B, prompt v3 theo họ cảnh báo.
    # v4: như v3, thêm dữ kiện "không ai chạy được", che chuỗi giống khóa, prompt v4 (ADR 0023).
    # v5: như v4, B có thêm thân hàm cùng tệp mà dòng bị báo dùng tới (ADR 0024).
    filter_version: str = "v1"


def manifest_hash(opts: BuildOptions, cfg: LlmConfig) -> str:
    h = hashlib.sha256()
    for path in [*opts.rules, opts.catalog]:
        p = Path(path)
        h.update(p.read_bytes() if p.exists() else path.encode())
    h.update(
        f"{cfg.model}|{cfg.temperature}|{cfg.seed}|{opts.display}|{opts.engine}|{PROMPT_VERSION}|r{opts.snippet_radius}|s{opts.secrets}|m{opts.min_severity}|x{opts.max_findings}|{opts.path_include}|{opts.path_exclude}".encode()
    )
    h.update(("|v" + ",".join(v.value for v in opts.variants)).encode())
    if opts.filter_version != "v1":
        h.update(f"|f{opts.filter_version}".encode())
    return h.hexdigest()[:16]


def _finding_filter(opts: BuildOptions) -> Callable[[Finding], bool] | None:
    if not (opts.path_include or opts.path_exclude):
        return None
    keep = make_path_filter(opts.path_include, opts.path_exclude)
    return lambda f: keep(f.file)


class _ScanOnlyLlm:
    """Chạy chỉ quét: pipeline không có ngữ cảnh B/C nên không bao giờ gọi tới đây."""

    def triage(self, finding: Finding, bundle: ContextBundle) -> Verdict:
        raise AssertionError("chạy chỉ quét không được gọi LLM")


_CACHE_META = "model.json"  # cấu hình mô hình đã sinh ra bộ đệm, không chứa khóa
_META_KEYS = ("model", "temperature", "seed", "max_tokens")


def _llm_config(opts: BuildOptions, cfg: LlmConfig) -> LlmConfig:
    """Replay lấy cấu hình từ bộ đệm; live ghi cấu hình vào bộ đệm và không cho trộn."""
    if not opts.llm_cache:
        if opts.llm_replay:
            raise LlmCacheError("--llm-replay cần --llm-cache")
        return cfg
    meta = Path(opts.llm_cache) / _CACHE_META
    saved = json.loads(meta.read_text("utf-8")) if meta.exists() else None
    if opts.llm_replay:
        if saved is None:
            raise LlmCacheError(f"không thấy {meta}: thư mục này chưa được ghi ở chế độ live")
        return replace(cfg, **saved)
    current = {k: getattr(cfg, k) for k in _META_KEYS}
    if saved is not None and saved != current:
        raise LlmCacheError(f"bộ đệm {opts.llm_cache} được ghi bằng cấu hình khác: {saved}")
    meta.parent.mkdir(parents=True, exist_ok=True)
    meta.write_text(json.dumps(current, indent=2), "utf-8")
    return cfg


def _engine(opts: BuildOptions, cfg: LlmConfig) -> LlmPort:
    client: ChatClient
    if opts.llm_replay:
        client = ReplayClient(cfg)
    elif cfg.model.startswith(CLAUDE_CLI_PREFIX):
        client = ClaudeCliClient(cfg)
    else:
        client = OpenAICompatClient(cfg)
    cache = VerdictCache(Path(opts.llm_cache)) if opts.llm_cache else None
    per_day = max(2_000_000, opts.budget_pr_tokens)
    budget = BudgetGuard(per_pr_tokens=opts.budget_pr_tokens, per_day_tokens=per_day)
    prompt = {"v2": PROMPT_V2, "v3": PROMPT_V3, "v4": PROMPT_V4, "v5": PROMPT_V4}.get(
        opts.filter_version, PROMPT_VERSION
    )
    if opts.engine == "graph":
        return TriageEngine(client, cache, budget, prompt)
    return PlainTriageEngine(client, cache, budget, prompt)


def build_pipeline(
    opts: BuildOptions, llm: LlmPort | None = None, store: SqlStore | None = None
) -> tuple[PrPipeline, SqlStore]:
    cascade = opts.filter_version in ("v2", "v3", "v4", "v5")  # B trước, chỉ gọi C khi B chưa rõ
    if cascade and (opts.variants != (Variant.B, Variant.C) or opts.display is not Variant.B):
        raise LlmCacheError(f"--filter {opts.filter_version} cần --variants B,C và --display B")
    verify_rules(opts.rules, Path(opts.rules_lock))
    cfg = LlmConfig.from_env()
    if opts.variants:
        cfg = _llm_config(opts, cfg)
    store = store or SqlStore(opts.db)
    if llm is None:
        llm = _ScanOnlyLlm() if not opts.variants else _engine(opts, cfg)
    catalog = load_catalog(Path(opts.catalog)) if Variant.C in opts.variants else None
    contexts: dict[Variant, ContextPort] = {}
    if Variant.B in opts.variants:
        contexts[Variant.B] = SnippetProvider(radius=opts.snippet_radius)
    if catalog is not None:
        contexts[Variant.C] = DataflowProvider(catalog)
    if opts.filter_version == "v2":
        contexts = {v: SecretFacts(p) for v, p in contexts.items()}
    elif opts.filter_version in ("v3", "v4", "v5"):  # đã kiểm tra ở trên: có cả B và C
        v4 = opts.filter_version in ("v4", "v5")
        contexts = {v: SecretFacts(p, version="v3") for v, p in contexts.items()}
        entry = catalog.entry_points if catalog is not None else frozenset[str]()
        contexts[Variant.B] = RepoContext(
            contexts[Variant.B],
            entry_points=entry,
            reachability=v4,
            local_helpers=opts.filter_version == "v5",
        )
        if v4:  # che sau cùng, để cả đoạn mã do RepoContext thêm vào cũng được che
            contexts = {v: OpaqueMask(p) for v, p in contexts.items()}
    scanners: list[ScannerPort] = [SemgrepAdapter(opts.rules, timeout_s=opts.semgrep_timeout_s)]
    if opts.secrets:
        scanners.append(SecretScanner())
    pipeline = PrPipeline(
        scanners,
        contexts,
        llm,
        store,
        DisplayPolicy(
            opts.display,
            True,
            opts.min_severity,
            opts.max_findings,
            fallback=Variant.C if cascade else None,
        ),
        repo_alias=opts.repo_alias,
        mode=opts.mode,
        manifest_hash=manifest_hash(opts, cfg),
        workers=opts.workers,
        finding_filter=_finding_filter(opts),
        cascade=cascade,
    )
    return pipeline, store
