"""The nine configuration and IdP reads serve closed fixed-field allowlist models (CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005).

Each model names the tool's real function: the allowlist is the fixed set of
non-secret fields the endpoint documents, a new upstream field cannot enter,
and a secret-like field minted at run time in an upstream payload is dropped.
The IdP metadata request is a POST, so its tool is declared destructive; its
model has the three values the server answers with.
"""

from __future__ import annotations

import asyncio
import functools
import secrets
from typing import Any

import pytest
from pydantic import BaseModel
from scion_sdk.connector import build_server

from mattermost_mcp import tool_effects
from mattermost_mcp.api.api_client_base import ApiClientBase
from mattermost_mcp.api_client import Api

#: The exact fields each modeled tool serves, asserted by name.
EXPECTED_FIELDS: dict[str, set[str]] = {
    "mattermost_get_config": {
        "site_url",
        "listen_address",
        "connection_security",
        "enable_incoming_webhooks",
        "enable_outgoing_webhooks",
        "enable_commands",
        "maximum_login_attempts",
        "session_length_web_in_days",
        "site_name",
        "max_users_per_team",
        "enable_user_creation",
        "enable_open_server",
        "sql_driver_name",
        "sql_max_open_conns",
        "file_driver_name",
        "file_max_file_size",
        "console_log_level",
        "file_log_level",
    },
    "mattermost_get_environment_config": {
        "site_url",
        "listen_address",
        "connection_security",
        "enable_incoming_webhooks",
        "enable_outgoing_webhooks",
        "enable_commands",
        "maximum_login_attempts",
        "session_length_web_in_days",
        "site_name",
        "max_users_per_team",
        "enable_user_creation",
        "enable_open_server",
        "sql_driver_name",
        "sql_max_open_conns",
        "file_driver_name",
        "file_max_file_size",
        "console_log_level",
        "file_log_level",
    },
    "mattermost_get_client_config": {
        "version",
        "site_url",
        "site_name",
        "websocket_url",
        "websocket_port",
        "enable_user_creation",
        "enable_open_server",
        "enable_custom_emoji",
        "enable_user_statuses",
        "enable_sign_up_with_email",
        "enable_sign_in_with_email",
        "enable_sign_in_with_username",
        "enable_file_attachments",
        "enable_public_link",
        "max_file_size",
        "sql_driver_name",
    },
    "mattermost_get_c_f_config": {
        "enable_content_flagging",
        "notification_settings",
        "additional_settings",
        "reviewer_settings",
    },
    "mattermost_get_c_f_flag_config": {
        "reasons",
        "reporter_comment_required",
        "reviewer_comment_required",
        "notify_reporter_on_dismissal",
        "notify_reporter_on_removal",
    },
    "mattermost_get_groups_associated_to_channels_by_team": {
        "channel_groups",
        "channel_count",
    },
    "mattermost_get_saml_metadata_from_idp": {
        "idp_descriptor_url",
        "idp_url",
        "idp_public_certificate",
    },
    "mattermost_migrate_config": {"status"},
    "mattermost_reload_config": {"status"},
}

SECRET_FIELD_TOKENS = ("secret", "token", "password", "key", "credential")


@functools.cache
def _served_tools() -> dict[str, Any]:
    """The served surface, built once per session."""

    async def listed() -> dict[str, Any]:
        _, mcp = build_server(
            "mattermost_mcp",
            command_args=["--transport", "stdio", "--auth-type", "none"],
        )
        return {tool.name: tool for tool in await mcp.list_tools()}

    return asyncio.run(listed())


def _fake_request(payload: Any) -> Any:
    """A stand-in for the transport that answers every call with ``payload``."""

    def fake(
        self: ApiClientBase,
        method: str,
        endpoint: str,
        params: dict[str, Any] | None = None,
        data: Any | None = None,
    ) -> Any:
        return payload

    return fake


# spec: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
@pytest.mark.spec("CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005")
def test_the_nine_config_reads_serve_closed_allowlist_models() -> None:
    served = _served_tools()
    assert set(tool_effects._CLOSED_MODELS_BY_TOOL) == set(EXPECTED_FIELDS)
    for tool_name, expected in sorted(EXPECTED_FIELDS.items()):
        model = tool_effects._CLOSED_MODELS_BY_TOOL[tool_name]
        assert set(model.model_fields) == expected, (
            f"{tool_name}: the model fields drifted from the asserted allowlist"
        )
        schema = served[tool_name].output_schema or {}
        properties = set((schema.get("properties") or {}).keys())
        assert properties == expected, (
            f"{tool_name}: the served schema fields drifted from the allowlist"
        )


# spec: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
@pytest.mark.spec("CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005")
def test_no_closed_model_field_is_named_for_a_secret() -> None:
    models = [
        obj
        for obj in vars(tool_effects).values()
        if isinstance(obj, type)
        and issubclass(obj, BaseModel)
        and obj.__module__ == tool_effects.__name__
    ]
    assert len(models) >= len(EXPECTED_FIELDS), "the mechanism defines no models"
    offenders = [
        f"{model.__name__}.{field}"
        for model in models
        for field in model.model_fields
        for token in SECRET_FIELD_TOKENS
        if token in field.casefold()
    ]
    assert not offenders, f"model fields named for a secret: {offenders}"


# spec: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
@pytest.mark.spec("CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005")
def test_a_runtime_minted_secret_field_in_an_upstream_payload_is_dropped(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    minted = secrets.token_hex(16)

    # get_config: the nested upstream config carries credential-capable
    # fields (the at-rest encrypt key, the data source, the public link
    # salt) next to the allowlisted ones.
    monkeypatch.setattr(
        ApiClientBase,
        "request",
        _fake_request(
            {
                "ServiceSettings": {
                    "SiteURL": "https://mm.example",
                    "EnableCommands": True,
                },
                "TeamSettings": {"SiteName": "Mattermost", "EnableUserCreation": True},
                "SqlSettings": {
                    "DriverName": "postgres",
                    "MaxOpenConns": 30,
                    "AtRestEncryptKey": minted,
                    "DataSource": "host=db.example port=5432 dbname=mattermost",
                },
                "FileSettings": {
                    "DriverName": "local",
                    "MaxFileSize": 104857600,
                    "PublicLinkSalt": minted,
                },
                "LogSettings": {"ConsoleLevel": "INFO", "FileLevel": "ERROR"},
            }
        ),
    )
    config = Api.get_config(object.__new__(Api))
    assert isinstance(config, tool_effects.ServerConfigView)
    assert config.sql_driver_name == "postgres"
    assert config.file_max_file_size == 104857600
    assert config.site_name == "Mattermost"
    assert minted not in config.model_dump_json()
    assert "AtRestEncryptKey" not in config.model_dump()
    assert "DataSource" not in config.model_dump()

    # get_environment_config: the same sections with boolean leaves.
    monkeypatch.setattr(
        ApiClientBase,
        "request",
        _fake_request(
            {
                "ServiceSettings": {"SiteURL": True},
                "TeamSettings": {"SiteName": False},
                "SqlSettings": {
                    "DriverName": True,
                    "MaxOpenConns": False,
                    "AtRestEncryptKey": minted,
                },
                "FileSettings": {"DriverName": True, "MaxFileSize": True},
                "LogSettings": {"ConsoleLevel": True, "FileLevel": True},
            }
        ),
    )
    environment = Api.get_environment_config(object.__new__(Api))
    assert isinstance(environment, tool_effects.EnvironmentConfigView)
    assert environment.sql_driver_name is True
    assert minted not in environment.model_dump_json()

    # get_client_config: the flat string map carries a plugin credential
    # key beside the allowlisted keys.
    monkeypatch.setattr(
        ApiClientBase,
        "request",
        _fake_request(
            {
                "Version": "11.1.1",
                "SiteURL": "https://mm.example",
                "EnableUserCreation": "true",
                "GiphySdkKey": minted,
                "TelemetryId": minted,
            }
        ),
    )
    client = Api.get_client_config(object.__new__(Api))
    assert isinstance(client, tool_effects.ClientConfigView)
    assert client.version == "11.1.1"
    assert client.enable_user_creation == "true"
    assert minted not in client.model_dump_json()

    # get_c_f_config: the nested flagging policy carries a webhook value
    # inside a section and a dynamic team map in the reviewer settings.
    monkeypatch.setattr(
        ApiClientBase,
        "request",
        _fake_request(
            {
                "EnableContentFlagging": True,
                "NotificationSettings": {
                    "EventTargetMapping": {
                        "assigned": ["admin"],
                        "dismissed": [],
                        "flagged": ["reviewer"],
                        "removed": [],
                    }
                },
                "AdditionalSettings": {
                    "Reasons": ["unsolicited"],
                    "ReporterCommentRequired": True,
                    "ReviewerCommentRequired": False,
                    "HideFlaggedContent": False,
                    "SlackWebhook": minted,
                },
                "ReviewerSettings": {
                    "CommonReviewers": True,
                    "SystemAdminsAsReviewers": False,
                    "TeamAdminsAsReviewers": True,
                    "CommonReviewerIds": ["u1"],
                    "TeamReviewersSetting": {"t1": {"webhook": minted}},
                },
            }
        ),
    )
    flagging = Api.get_c_f_config(object.__new__(Api))
    assert isinstance(flagging, tool_effects.ContentFlaggingConfigView)
    assert flagging.enable_content_flagging is True
    assert flagging.additional_settings is not None
    assert flagging.additional_settings.reasons == ["unsolicited"]
    assert flagging.reviewer_settings is not None
    assert flagging.reviewer_settings.common_reviewer_ids == ["u1"]
    assert minted not in flagging.model_dump_json()

    # get_c_f_flag_config: the flat reasons payload carries an extra field.
    monkeypatch.setattr(
        ApiClientBase,
        "request",
        _fake_request(
            {
                "reasons": ["offensive"],
                "reporter_comment_required": True,
                "webhook_url": minted,
            }
        ),
    )
    flag_config = Api.get_c_f_flag_config(object.__new__(Api))
    assert isinstance(flag_config, tool_effects.ContentFlaggingFlagConfigView)
    assert flag_config.reasons == ["offensive"]
    assert flag_config.reporter_comment_required is True
    assert minted not in flag_config.model_dump_json()

    # get_groups_associated_to_channels_by_team: the dynamic channel-keyed
    # map carries a secret-like key inside a group.
    monkeypatch.setattr(
        ApiClientBase,
        "request",
        _fake_request(
            {
                "groups": {
                    "c1": [
                        {
                            "id": "g1",
                            "name": "group",
                            "display_name": "Group",
                            "api_key": minted,
                            "scheme_admin": True,
                        }
                    ]
                },
                "webhook": minted,
            }
        ),
    )
    groups = Api.get_groups_associated_to_channels_by_team(
        object.__new__(Api), team_id="t1"
    )
    assert isinstance(groups, tool_effects.GroupsByChannelsView)
    assert groups.channel_count == 1
    (channel_group,) = groups.channel_groups or []
    assert channel_group.channel_id == "c1"
    assert channel_group.group_id == "g1"
    assert channel_group.scheme_admin is True
    assert minted not in groups.model_dump_json()

    # get_saml_metadata_from_idp: the server reads the provider's metadata and
    # answers with three values; any other field is dropped.
    monkeypatch.setattr(
        ApiClientBase,
        "request",
        _fake_request(
            {
                "idp_descriptor_url": "https://idp.example/entity",
                "idp_url": "https://idp.example/sso",
                "idp_public_certificate": "certificate",
                "client_secret": minted,
            }
        ),
    )
    metadata = Api.get_saml_metadata_from_idp(object.__new__(Api))
    assert isinstance(metadata, tool_effects.SamlMetadataFromIdpView)
    assert metadata.idp_descriptor_url == "https://idp.example/entity"
    assert metadata.idp_url == "https://idp.example/sso"
    assert metadata.idp_public_certificate == "certificate"
    assert minted not in metadata.model_dump_json()

    # migrate_config and reload_config: the status payloads carry an extra
    # field beside the status.
    monkeypatch.setattr(
        ApiClientBase,
        "request",
        _fake_request({"status": "success", "detail": minted}),
    )
    migrated = Api.migrate_config(object.__new__(Api))
    assert isinstance(migrated, tool_effects.ConfigMigrationView)
    assert migrated.status == "success"
    assert minted not in migrated.model_dump_json()

    monkeypatch.setattr(
        ApiClientBase,
        "request",
        _fake_request({"status": "OK", "detail": minted}),
    )
    reloaded = Api.reload_config(object.__new__(Api))
    assert isinstance(reloaded, tool_effects.ConfigReloadView)
    assert reloaded.status == "OK"
    assert minted not in reloaded.model_dump_json()
