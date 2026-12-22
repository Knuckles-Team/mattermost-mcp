"""The reads that can return a credential, and the replies a client receives."""

import asyncio
import secrets
from typing import Any

import pytest
from fastmcp import Client, FastMCP
from scion_sdk.connector import build_server
from scion_sdk.mcp.tool_surface import registered_tools

from mattermost_mcp import tool_effects
from mattermost_mcp.api.api_client_base import ApiClientBase
from mattermost_mcp.api_client import Api

VALUE_BEARING: dict[str, dict[str, Any]] = {
    "download_compliance_report": {"report_id": "r"},
    "download_export": {"export_name": "e"},
    "download_job": {"job_id": "j"},
    "download_system_logs": {},
    "generate_support_packet": {},
    "get_command_by_id": {"command_id": "c"},
    "get_logs": {},
    "list_commands": {},
}

TEAM_READS: dict[str, dict[str, Any]] = {
    "get_all_teams": {},
    "get_team": {"team_id": "t"},
    "get_team_by_name": {"team_name": "t"},
    "get_teams_for_retention_policy": {"policy_id": "p"},
    "get_teams_for_scheme": {"scheme_id": "s"},
    "get_teams_for_user": {"user_id": "u"},
}


@pytest.fixture(scope="module")
def server() -> Any:
    return build_server(
        "mattermost_mcp", command_args=["--transport", "stdio", "--auth-type", "none"]
    )[1]


def _call(
    server: Any,
    monkeypatch: pytest.MonkeyPatch,
    operation: str,
    arguments: dict[str, Any],
    reply: Any,
) -> tuple[Any, int]:
    """The structured reply of one tool and the number of upstream requests."""
    sent: list[int] = []

    def request(*_args: Any, **_kwargs: Any) -> Any:
        sent.append(1)
        return reply

    monkeypatch.setattr(ApiClientBase, "request", request)
    monkeypatch.setenv("MATTERMOST_URL", "https://chat.example")
    monkeypatch.setenv("MATTERMOST_TOKEN", secrets.token_hex(16))
    monkeypatch.delenv("SCION_ALLOW_DESTRUCTIVE", raising=False)

    async def run() -> Any:
        async with Client(server) as client:
            return await client.call_tool(
                f"mattermost_{operation}",
                arguments,
                meta={"arbora/approval_ref": "test-approval"},
            )

    return asyncio.run(run()).structured_content, len(sent)


# spec: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R007
@pytest.mark.spec("CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R007")
@pytest.mark.parametrize("operation", sorted(VALUE_BEARING))
def test_a_value_bearing_read_needs_confirmation(
    server, monkeypatch, operation
) -> None:
    """An unconfirmed call sends nothing; a confirmed one has the real reply."""
    arguments = VALUE_BEARING[operation]
    refused, sent = _call(server, monkeypatch, operation, arguments, None)
    assert refused["cancelled"] is True
    assert sent == 0
    served, sent = _call(
        server,
        monkeypatch,
        operation,
        {**arguments, "confirm": True},
        {"text": "the whole reply"},
    )
    assert served == {"text": "the whole reply"}
    assert sent == 1


# spec: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R007
@pytest.mark.spec("CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R007")
@pytest.mark.parametrize("operation", sorted(TEAM_READS))
def test_a_team_read_withholds_the_invite_id(monkeypatch, operation) -> None:
    """The team keeps its other fields, alone, in a list and in a counted page."""
    minted = secrets.token_hex(16)
    team = {"id": "t", "display_name": "Team", "invite_id": minted}
    kept = {"id": "t", "display_name": "Team"}
    for reply, expected in (
        (team, kept),
        ([team], [kept]),
        ({"teams": [team], "total_count": 1}, {"teams": [kept], "total_count": 1}),
    ):
        monkeypatch.setattr(
            ApiClientBase, "request", lambda *_a, _reply=reply, **_k: _reply
        )
        read = getattr(Api, operation)
        assert read(object.__new__(Api), **TEAM_READS[operation]) == expected


# spec: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R008
@pytest.mark.spec("CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R008")
def test_the_channel_groups_of_a_team_reach_the_caller(server, monkeypatch) -> None:
    """The server wraps the channel map in ``groups`` with flat group records."""
    group = {"id": "g", "name": "ops", "display_name": "Ops", "scheme_admin": False}
    served, _ = _call(
        server,
        monkeypatch,
        "get_groups_associated_to_channels_by_team",
        {"team_id": "t"},
        {"groups": {"c1": [group], "c2": [group], "c3": None}},
    )
    assert served["channel_count"] == 2
    assert [entry["channel_id"] for entry in served["channel_groups"]] == ["c1", "c2"]
    assert served["channel_groups"][0]["group_display_name"] == "Ops"
    assert served["channel_groups"][0]["scheme_admin"] is False


# spec: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R008
@pytest.mark.spec("CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R008")
def test_the_provider_settings_reach_the_caller(server, monkeypatch) -> None:
    """The confirmed request returns the three values of the server's reply."""
    reply = {
        "idp_descriptor_url": "https://idp.example/entity",
        "idp_url": "https://idp.example/sso",
        "idp_public_certificate": "certificate",
    }
    served, _ = _call(
        server, monkeypatch, "get_saml_metadata_from_idp", {"confirm": True}, reply
    )
    assert served == reply


# spec: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R008
@pytest.mark.spec("CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R008")
def test_the_reviewer_flags_reach_the_caller(server, monkeypatch) -> None:
    """A content reviewer receives the reviewer rule and the notification flags."""
    reply = {
        "reasons": ["Spam"],
        "reporter_comment_required": True,
        "reviewer_comment_required": False,
        "notify_reporter_on_dismissal": True,
        "notify_reporter_on_removal": False,
    }
    served, _ = _call(server, monkeypatch, "get_c_f_flag_config", {}, reply)
    assert served == reply


# spec: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R009
@pytest.mark.spec("CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R009")
def test_every_tool_resolves_to_its_own_method(server) -> None:
    """A tool never takes the effect of another method whose name it ends with."""
    for name, tool in registered_tools(server).items():
        if name in tool_effects._INGEST_READ_TOOLS:
            continue
        assert tool_effects._served_method(name) == name.removeprefix("mattermost_")
        gated = "confirm" in tool.parameters["properties"]
        assert gated is tool.annotations.destructive_hint, name


# spec: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R009
@pytest.mark.spec("CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R009")
def test_a_destructive_tool_without_a_gate_stops_the_server() -> None:
    """The alignment pass refuses a destructive tool that takes no confirm."""
    mcp = FastMCP("ungated")

    @mcp.tool
    def mattermost_delete_user(user_id: str) -> str:
        return user_id

    with pytest.raises(ValueError, match="no confirmation gate"):
        tool_effects.align_served_effects(mcp)
