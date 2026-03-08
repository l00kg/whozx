"""Unit tests for domain extraction and validation."""

from __future__ import annotations

import pytest

from whozx.errors import InputError, UnsupportedDomainError
from whozx.extract import resolve_registrable_domain
from whozx.input_parser import validate_ascii_domain


def test_validate_ascii_domain_rejects_unicode():
    with pytest.raises(UnsupportedDomainError):
        validate_ascii_domain("例子.测试")


def test_validate_ascii_domain_rejects_punycode():
    with pytest.raises(UnsupportedDomainError):
        validate_ascii_domain("xn--e1afmkfd.xn--80akhbyknj4f")


def test_validate_ascii_domain_rejects_invalid_shape():
    with pytest.raises(InputError):
        validate_ascii_domain("invalid_domain")


def test_resolve_registrable_domain_transforms_subdomain():
    domain, transformed = resolve_registrable_domain("a.example.com")

    assert domain == "example.com"
    assert transformed is True
