import socket

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from gateway.api.routes import build_router
from gateway.domain.service import GatewayService, Item


class UnusedStorage:
    def create(self, name: str) -> Item:
        raise AssertionError("storage should not be called")

    def get(self, item_id: int) -> Item | None:
        raise AssertionError("storage should not be called")


def test_resolve_uses_dns_api_and_requires_token(monkeypatch: pytest.MonkeyPatch) -> None:
    app = FastAPI()
    app.include_router(build_router(GatewayService(UnusedStorage()), "test-token-with-16-chars"))
    client = TestClient(app)

    assert client.get("/resolve", params={"hostname": "localhost"}).status_code == 403
    assert (
        client.get(
            "/resolve",
            params={"hostname": "localhost;id"},
            headers={"x-diagnostic-token": "test-token-with-16-chars"},
        ).status_code
        == 422
    )

    def fake_getaddrinfo(host: str, port: None, type: int) -> list[tuple[object, ...]]:
        assert host == "example.com"
        assert port is None
        assert type == socket.SOCK_STREAM
        return [(None, None, None, None, ("192.0.2.1", 0))]

    monkeypatch.setattr(socket, "getaddrinfo", fake_getaddrinfo)
    response = client.get(
        "/resolve",
        params={"hostname": "example.com"},
        headers={"x-diagnostic-token": "test-token-with-16-chars"},
    )
    assert response.status_code == 200
    assert response.json() == {"addresses": ["192.0.2.1"]}
