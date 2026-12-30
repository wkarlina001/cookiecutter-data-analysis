"""Minimal, consistent logging for the package."""

from __future__ import annotations

import logging

from {{ cookiecutter.package_name }}.config import LOG_LEVEL

_CONFIGURED = False


def _configure() -> None:
    global _CONFIGURED
    if _CONFIGURED:
        return
    logging.basicConfig(
        level=LOG_LEVEL,
        format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
        datefmt="%H:%M:%S",
    )
    _CONFIGURED = True


def get_logger(name: str) -> logging.Logger:
    """Return a configured logger. Use `get_logger(__name__)` in modules."""
    _configure()
    return logging.getLogger(name)
