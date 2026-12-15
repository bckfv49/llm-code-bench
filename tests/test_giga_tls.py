from hashlib import sha256
import ssl

import httpx
import pytest

from src.giga_tls import SHA256, giga_context
from src.harness import GigaChatClient
from scripts import start


def roots(context):
    return {sha256(c).hexdigest() for c in context.get_ca_certs(binary_form=True)}


def test_giga_ca_is_scoped(monkeypatch):
    monkeypatch.setenv("GIGACHAT_CREDENTIALS", "test-only")
    monkeypatch.delenv("GIGACHAT_CA_BUNDLE", raising=False)
    initial = roots(ssl.create_default_context())
    sdk = GigaChatClient()._giga
    from gigachat.client import _get_kwargs, _get_auth_kwargs

    for get in (_get_kwargs, _get_auth_kwargs):
        ctx = get(sdk._settings)["verify"]
        assert ctx.verify_mode == ssl.CERT_REQUIRED and ctx.check_hostname
        assert SHA256 in roots(ctx)
    assert roots(ssl.create_default_context()) == initial


def test_reject_modified_ca(monkeypatch):
    monkeypatch.setattr("src.giga_tls.SHA256", "0" * 64)
    with pytest.raises(ValueError):
        giga_context()


def test_connection_check_needs_no_tokens(monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda _: "6")
    monkeypatch.setattr(start, "key", lambda *a: pytest.fail("unexpected key prompt"))
    calls = []

    def mock(request):
        assert request.method == "HEAD"
        assert "authorization" not in request.headers
        calls.append(request.url.host)
        return httpx.Response(401)

    monkeypatch.setattr(
        httpx.Client, "_send_single_request", lambda self, request: mock(request)
    )
    start.main()
    assert len(calls) == 3
    assert capsys.readouterr().out.count("сертификат проверен") == 3
