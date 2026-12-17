"""Tests for packagename.core."""

import os

import pytest

from packagename.core import hello


def test_hello_default() -> None:
    assert hello() == "Hello, world!"


def test_hello_named() -> None:
    assert hello("RECETOX") == "Hello, RECETOX!"


# Self-skip pattern: a test that cannot run on CI skips itself instead of
# failing the default matrix or being deleted. See DEVELOPMENT.md.
@pytest.mark.skipif(os.getenv("CI") is not None, reason="needs a local display")
def test_skipped_on_ci() -> None:
    assert hello("CI").startswith("Hello")


# Registered in tests/conftest.py and auto-skipped on CI; used for tests that
# need a live external service the runners cannot reach.
@pytest.mark.requires_external_service
def test_needs_external_service() -> None:
    assert hello("service") == "Hello, service!"
