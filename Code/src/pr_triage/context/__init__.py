"""Trích ngữ cảnh cho cách B và C."""

from pr_triage.context.bundle import make_bundle
from pr_triage.context.catalog import Catalog, load_catalog
from pr_triage.context.dataflow import DataflowProvider
from pr_triage.context.opaque_mask import OpaqueMask
from pr_triage.context.repo_context import RepoContext
from pr_triage.context.secret_facts import SecretFacts
from pr_triage.context.snippet import SnippetProvider
from pr_triage.context.symbols import Method, SymbolIndex

__all__ = [
    "Catalog",
    "DataflowProvider",
    "Method",
    "OpaqueMask",
    "RepoContext",
    "SecretFacts",
    "SnippetProvider",
    "SymbolIndex",
    "load_catalog",
    "make_bundle",
]
