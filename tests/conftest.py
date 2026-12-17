"""Shared pytest configuration.

Registers custom markers and makes tests that need a live external service
self-skip on CI, so the default matrix (all Python versions x ubuntu /
windows / macos) stays green. See DEVELOPMENT.md for the rationale.
"""

import os

import pytest


def pytest_configure(config: pytest.Config) -> None:
    config.addinivalue_line(
        "markers",
        "requires_external_service: needs a live external service that CI "
        "runners cannot reach; auto-skipped when the CI env var is set.",
    )


def pytest_collection_modifyitems(
    config: pytest.Config, items: list[pytest.Item]
) -> None:
    if not os.getenv("CI"):
        return
    skip_marker = pytest.mark.skip(reason="external service not reachable on CI")
    for item in items:
        if "requires_external_service" in item.keywords:
            item.add_marker(skip_marker)
