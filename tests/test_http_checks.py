"""Tests for the pure helpers in the HTTP/TLS posture checker.

The module filename contains a hyphen, so it cannot be imported by name.
"""
import importlib.util
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parent.parent


def _load(filename, modname):
    spec = importlib.util.spec_from_file_location(modname, ROOT / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


http_checks = _load("slo_http-https-security_main.py", "http_checks")


@pytest.mark.parametrize(
    "url,scheme,host,port",
    [
        ("https://example.com/path", "https", "example.com", None),
        ("https://example.com:8443/", "https", "example.com", 8443),
        ("http://sub.example.co.uk", "http", "sub.example.co.uk", None),
    ],
)
def test_get_parts(url, scheme, host, port):
    assert http_checks.getParts(url) == [scheme, host, port]


def test_forward_secrecy_picks_most_common_score():
    data = {
        "endpoints": [
            {"details": {"forwardSecrecy": 4}},
            {"details": {"forwardSecrecy": 4}},
            {"details": {"forwardSecrecy": 2}},
        ]
    }
    assert http_checks.check_forward_secrecy(data) == (4, 2)


def test_forward_secrecy_handles_no_endpoints():
    """SSL Labs returns an empty endpoint list while an assessment is still running."""
    assert http_checks.check_forward_secrecy({}) == (None, 0)
    assert http_checks.check_forward_secrecy({"endpoints": []}) == (None, 0)


def test_forward_secrecy_handles_missing_details():
    data = {"endpoints": [{}, {"details": {}}]}
    score, count = http_checks.check_forward_secrecy(data)
    assert score is None and count == 2
