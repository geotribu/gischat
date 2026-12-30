import json
from typing import Any

import pytest
from fastapi.testclient import TestClient
from httpx import Response

from gischat.models import QChatMessageTypeEnum
from tests import TEST_CHANNELS
from tests.conftest import get_test_channels
from tests.test_utils import is_subdict


def mcp_request(
    client: TestClient, method: str, params: dict[str, Any], **headers: str
) -> Response:
    return client.post(
        "/mcp/",
        json={"jsonrpc": "2.0", "id": 1, "method": method, "params": params},
        headers={
            "Accept": "application/json",
            "Host": "localhost:8000",
            **headers,
        },
    )


def read_resource(client: TestClient, uri: str) -> Any:
    response = mcp_request(client, "resources/read", {"uri": uri})
    assert response.status_code == 200
    return json.loads(response.json()["result"]["contents"][0]["text"])


def post_message(client: TestClient, **arguments: str) -> dict[str, Any]:
    response = mcp_request(
        client, "tools/call", {"name": "post_message", "arguments": arguments}
    )
    assert response.status_code == 200
    return response.json()["result"]


def test_mcp_list_channels(client: TestClient):
    assert read_resource(client, "gischat://channels") == TEST_CHANNELS


@pytest.mark.parametrize("channel", get_test_channels())
def test_mcp_channel_messages(client: TestClient, channel: str):
    message = {"type": "text", "author": "stephanie", "text": "fromage"}
    client.put(f"/channel/{channel}/text", json=message)

    messages = read_resource(client, f"gischat://{channel}/messages")

    assert len(messages) == 1
    assert is_subdict(message, messages[0])


@pytest.mark.parametrize("channel", get_test_channels())
def test_mcp_channel_users(client: TestClient, channel: str):
    with client.websocket_connect(f"/channel/{channel}/ws") as websocket:
        assert websocket.receive_json()["type"] == QChatMessageTypeEnum.NB_USERS.value
        for user in ("Stephanie", "barnabe"):
            websocket.send_json({"type": "newcomer", "newcomer": user})
            assert websocket.receive_json()["newcomer"] == user

        users = read_resource(client, f"gischat://{channel}/users")

    assert users == ["barnabe", "Stephanie"]


@pytest.mark.parametrize("channel", get_test_channels())
def test_mcp_post_message(client: TestClient, channel: str):
    expected = {"type": "text", "author": "stephanie", "text": "fromage"}

    with client.websocket_connect(f"/channel/{channel}/ws") as websocket:
        assert websocket.receive_json()["type"] == QChatMessageTypeEnum.NB_USERS.value

        result = post_message(
            client, channel=channel, author="stephanie", text="fromage"
        )

        assert not result["isError"]
        assert is_subdict(expected, result["structuredContent"])
        assert is_subdict(expected, websocket.receive_json())


def test_mcp_post_message_invalid_author(client: TestClient):
    result = post_message(client, channel="QGIS", author="<chri$tian>", text="fromage")

    assert result["isError"]
    assert "author" in result["content"][0]["text"]


@pytest.mark.parametrize(
    "headers, status_code",
    [({"Host": "evil.example"}, 421), ({"Origin": "http://evil.example"}, 403)],
)
def test_mcp_forbidden_host_or_origin(
    client: TestClient, headers: dict[str, str], status_code: int
):
    response = mcp_request(client, "tools/list", {}, **headers)

    assert response.status_code == status_code
