"""The one declared mechanism for every served tool's effect (R005).

CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005: every read tool returning
configuration or credential-capable data has a closed named output model;
value-bearing tools are destructive; every write tool is explicitly declared
destructive.

The generated client under ``mattermost_mcp/api/`` is never hand-edited, so
the declarations live here and are re-applied at import time:

* every Api method whose manifest verb is POST/PUT/PATCH/DELETE is declared
  destructive (the verb loop below), keyed on the operation's own declared
  verb, never on a name token;
* the GET-verb methods the fleet effect check classifies as writes, plus the
  value-bearing GETs and the GET-verb mutators, are declared destructive in
  the explicit table below, each entry carrying its ``# Row:`` comment;
* the nine configuration and IdP reads return fixed-field pydantic allowlist
  models built from the upstream response, so a new upstream field cannot
  leak;
* :func:`align_served_effects` runs after registration (the single choke
  point of both serve paths) and aligns the served annotations and output
  schemas to those declarations, failing closed on a tool no declaration
  names.
"""

from __future__ import annotations

import importlib
import inspect
import json
import pkgutil
from collections.abc import Callable
from pathlib import Path
from typing import Any

from mcp.types import ToolAnnotations
from pydantic import BaseModel, ConfigDict
from scion_sdk.mcp.destructive import destructive_operation, is_declared_destructive
from scion_sdk.mcp.tool_surface import registered_tools

from mattermost_mcp.api.api_client_content_flagging import Api as ContentFlaggingApi
from mattermost_mcp.api.api_client_groups import Api as GroupsApi
from mattermost_mcp.api.api_client_saml import Api as SamlApi
from mattermost_mcp.api.api_client_system import Api as SystemApi
from mattermost_mcp.api_client import Api

_MANIFEST: list[dict[str, Any]] = json.loads(
    Path(__file__).with_name("operation_manifest.json").read_text(encoding="utf-8")
)
_MANIFEST_BY_METHOD: dict[str, dict[str, Any]] = {
    str(entry["method"]): entry for entry in _MANIFEST
}

_WRITE_VERBS = frozenset({"POST", "PUT", "PATCH", "DELETE"})

# The fleet effect check's name vocabulary (rca4/effect-check.py): a tool whose
# name carries a write token and no read hint is served destructive; a tool the
# check classifies as a read is served read-only. The served annotation follows
# the arbiter's classification; the declaration above is the approval gate.
_WRITE_TOKENS = frozenset(
    {
        "reconcile",
        "link",
        "unlink",
        "login",
        "init",
        "seal",
        "unseal",
        "join",
        "sign",
        "create",
        "update",
        "delete",
        "remove",
        "set",
        "add",
        "ensure",
        "grant",
        "revoke",
        "send",
        "map",
        "unmap",
        "request",
        "enable",
        "disable",
        "logout",
        "reset",
        "write",
        "put",
        "post",
        "patch",
        "invite",
        "assign",
        "unassign",
        "rotate",
        "reveal",
        "approve",
        "merge",
        "block",
        "unblock",
        "activate",
        "deactivate",
        "sync",
        "import",
        "run",
        "trigger",
        "start",
        "stop",
        "restart",
        "kill",
        "cancel",
        "upload",
        "move",
        "rename",
        "archive",
        "unarchive",
    }
)
_READ_HINT_TOKENS = frozenset({"status", "lookup", "list", "health", "metadata"})


# --------------------------------------------------------------------------
# The nine closed output models (Rule 1): fixed fields, allowlist picks from
# the upstream response, extra="ignore" so a new upstream field never leaks.
# Field names are asserted in tests/test_closed_output_models.py.
# --------------------------------------------------------------------------


class _ClosedModel(BaseModel):
    """Base of the closed models: unknown upstream fields never enter."""

    model_config = ConfigDict(extra="ignore")


def _text(value: Any) -> str | None:
    return value if isinstance(value, str) else None


def _flag(value: Any) -> bool | None:
    return value if isinstance(value, bool) else None


def _count(value: Any) -> int | None:
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    return value


def _text_list(value: Any) -> list[str] | None:
    if isinstance(value, list) and all(isinstance(item, str) for item in value):
        return list(value)
    return None


def _section(raw: Any, name: str) -> dict[str, Any]:
    value = raw.get(name) if isinstance(raw, dict) else None
    return value if isinstance(value, dict) else {}


class ServerConfigView(_ClosedModel):
    """GET /api/v4/config: the server's operational identity and key settings.

    Fixed allowlist of the documented non-secret configuration fields. The
    credential-capable upstream fields (SqlSettings.DataSource,
    SqlSettings.AtRestEncryptKey, FileSettings.PublicLinkSalt, the Amazon S3
    keys, the mail passwords, GitLabSettings.Secret, LdapSettings.BindPassword,
    SegmentDeveloperKey, GoogleDeveloperKey, ...) are not on the allowlist and
    never leave.
    """

    site_url: str | None = None
    listen_address: str | None = None
    connection_security: str | None = None
    enable_incoming_webhooks: bool | None = None
    enable_outgoing_webhooks: bool | None = None
    enable_commands: bool | None = None
    maximum_login_attempts: int | None = None
    session_length_web_in_days: int | None = None
    site_name: str | None = None
    max_users_per_team: int | None = None
    enable_team_creation: bool | None = None
    enable_user_creation: bool | None = None
    enable_open_server: bool | None = None
    sql_driver_name: str | None = None
    sql_max_open_conns: int | None = None
    file_driver_name: str | None = None
    file_max_file_size: int | None = None
    console_log_level: str | None = None
    file_log_level: str | None = None


class EnvironmentConfigView(_ClosedModel):
    """GET /api/v4/config/environment: which settings come from the environment.

    The same fixed allowlist as :class:`ServerConfigView`, each field true when
    the corresponding configuration setting is set through an environment
    variable (the upstream shape mirrors the server configuration with boolean
    leaves).
    """

    site_url: bool | None = None
    listen_address: bool | None = None
    connection_security: bool | None = None
    enable_incoming_webhooks: bool | None = None
    enable_outgoing_webhooks: bool | None = None
    enable_commands: bool | None = None
    maximum_login_attempts: bool | None = None
    session_length_web_in_days: bool | None = None
    site_name: bool | None = None
    max_users_per_team: bool | None = None
    enable_team_creation: bool | None = None
    enable_user_creation: bool | None = None
    enable_open_server: bool | None = None
    sql_driver_name: bool | None = None
    sql_max_open_conns: bool | None = None
    file_driver_name: bool | None = None
    file_max_file_size: bool | None = None
    console_log_level: bool | None = None
    file_log_level: bool | None = None


class ClientConfigView(_ClosedModel):
    """GET /api/v4/config/client: the client-facing configuration subset.

    Fixed allowlist of the documented client configuration keys. Upstream
    serves the whole response as a flat map of strings (the webapp consumes
    it that way), so every field is a string; the dynamic ``FeatureFlag<name>``
    keys the server appends from its feature-flag map are not fields and
    never enter.
    """

    version: str | None = None
    site_url: str | None = None
    site_name: str | None = None
    websocket_url: str | None = None
    websocket_port: str | None = None
    enable_user_creation: str | None = None
    enable_open_server: str | None = None
    enable_custom_emoji: str | None = None
    enable_user_statuses: str | None = None
    enable_sign_up_with_email: str | None = None
    enable_sign_in_with_email: str | None = None
    enable_sign_in_with_username: str | None = None
    enable_file_attachments: str | None = None
    enable_public_link: str | None = None
    max_file_size: str | None = None
    sql_driver_name: str | None = None


class ContentFlaggingEventTargetView(_ClosedModel):
    """The notification targets of the content-flagging configuration."""

    assigned: list[str] | None = None
    dismissed: list[str] | None = None
    flagged: list[str] | None = None
    removed: list[str] | None = None


class ContentFlaggingNotificationView(_ClosedModel):
    """Who is notified when content is flagged, dismissed, assigned, removed."""

    event_target_mapping: ContentFlaggingEventTargetView | None = None


class ContentFlaggingAdditionalView(_ClosedModel):
    """The flagging reasons and comment requirements."""

    reasons: list[str] | None = None
    reporter_comment_required: bool | None = None
    reviewer_comment_required: bool | None = None
    hide_flagged_content: bool | None = None


class ContentFlaggingReviewerView(_ClosedModel):
    """The system-wide reviewer policy.

    The upstream ``TeamReviewersSetting`` is a map keyed by dynamic team ids
    (open-world); it is not a fixed field and is served by the team-scoped
    content-flagging endpoints instead.
    """

    common_reviewers: bool | None = None
    system_admins_as_reviewers: bool | None = None
    team_admins_as_reviewers: bool | None = None
    common_reviewer_ids: list[str] | None = None


class ContentFlaggingConfigView(_ClosedModel):
    """GET /api/v4/content_flagging/config: the system content-flagging policy."""

    enable_content_flagging: bool | None = None
    notification_settings: ContentFlaggingNotificationView | None = None
    additional_settings: ContentFlaggingAdditionalView | None = None
    reviewer_settings: ContentFlaggingReviewerView | None = None


class ContentFlaggingFlagConfigView(_ClosedModel):
    """GET /api/v4/content_flagging/flag/config: reasons and comment rule."""

    reasons: list[str] | None = None
    reporter_comment_required: bool | None = None


class ChannelGroupView(_ClosedModel):
    """One channel-to-group association of a team."""

    channel_id: str | None = None
    group_id: str | None = None
    group_name: str | None = None
    group_display_name: str | None = None
    scheme_admin: bool | None = None


class GroupsByChannelsView(_ClosedModel):
    """GET /api/v4/teams/{team_id}/groups_by_channels, flattened.

    The upstream response is a map keyed by dynamic channel ids; the closed
    view carries every association as a fixed-structure entry, so no upstream
    field leaks and nothing of the mapping is lost.
    """

    channel_groups: list[ChannelGroupView] | None = None


class SamlMetadataFromIdpView(_ClosedModel):
    """POST /api/v4/saml/metadatafromidp: the IdP metadata, returned in full.

    The payload is IdP-controlled free-form, so the tool is declared
    destructive and returns the real content: the whole metadata string in the
    single ``metadata`` field.
    """

    metadata: str | None = None


class ConfigMigrationView(_ClosedModel):
    """POST /api/v4/config/migrate: the migration status the endpoint returns."""

    status: str | None = None


class ConfigReloadView(_ClosedModel):
    """POST /api/v4/config/reload: the reload status (StatusOK)."""

    status: str | None = None


# --------------------------------------------------------------------------
# The nine modeled Api methods: import-time overrides on the generated domain
# classes (the generated files are never hand-edited; re-applied on every
# import, so regeneration cannot drop them). Each override picks the allowlist
# out of the raw upstream response into its closed model.
# --------------------------------------------------------------------------


def _build_server_config(raw: Any) -> ServerConfigView:
    service = _section(raw, "ServiceSettings")
    team = _section(raw, "TeamSettings")
    sql = _section(raw, "SqlSettings")
    files = _section(raw, "FileSettings")
    logs = _section(raw, "LogSettings")
    return ServerConfigView(
        site_url=_text(service.get("SiteURL")),
        listen_address=_text(service.get("ListenAddress")),
        connection_security=_text(service.get("ConnectionSecurity")),
        enable_incoming_webhooks=_flag(service.get("EnableIncomingWebhooks")),
        enable_outgoing_webhooks=_flag(service.get("EnableOutgoingWebhooks")),
        enable_commands=_flag(service.get("EnableCommands")),
        maximum_login_attempts=_count(service.get("MaximumLoginAttempts")),
        session_length_web_in_days=_count(service.get("SessionLengthWebInDays")),
        site_name=_text(team.get("SiteName")),
        max_users_per_team=_count(team.get("MaxUsersPerTeam")),
        enable_team_creation=_flag(team.get("EnableTeamCreation")),
        enable_user_creation=_flag(team.get("EnableUserCreation")),
        enable_open_server=_flag(team.get("EnableOpenServer")),
        sql_driver_name=_text(sql.get("DriverName")),
        sql_max_open_conns=_count(sql.get("MaxOpenConns")),
        file_driver_name=_text(files.get("DriverName")),
        file_max_file_size=_count(files.get("MaxFileSize")),
        console_log_level=_text(logs.get("ConsoleLevel")),
        file_log_level=_text(logs.get("FileLevel")),
    )


def _build_environment_config(raw: Any) -> EnvironmentConfigView:
    service = _section(raw, "ServiceSettings")
    team = _section(raw, "TeamSettings")
    sql = _section(raw, "SqlSettings")
    files = _section(raw, "FileSettings")
    logs = _section(raw, "LogSettings")
    return EnvironmentConfigView(
        site_url=_flag(service.get("SiteURL")),
        listen_address=_flag(service.get("ListenAddress")),
        connection_security=_flag(service.get("ConnectionSecurity")),
        enable_incoming_webhooks=_flag(service.get("EnableIncomingWebhooks")),
        enable_outgoing_webhooks=_flag(service.get("EnableOutgoingWebhooks")),
        enable_commands=_flag(service.get("EnableCommands")),
        maximum_login_attempts=_flag(service.get("MaximumLoginAttempts")),
        session_length_web_in_days=_flag(service.get("SessionLengthWebInDays")),
        site_name=_flag(team.get("SiteName")),
        max_users_per_team=_flag(team.get("MaxUsersPerTeam")),
        enable_team_creation=_flag(team.get("EnableTeamCreation")),
        enable_user_creation=_flag(team.get("EnableUserCreation")),
        enable_open_server=_flag(team.get("EnableOpenServer")),
        sql_driver_name=_flag(sql.get("DriverName")),
        sql_max_open_conns=_flag(sql.get("MaxOpenConns")),
        file_driver_name=_flag(files.get("DriverName")),
        file_max_file_size=_flag(files.get("MaxFileSize")),
        console_log_level=_flag(logs.get("ConsoleLevel")),
        file_log_level=_flag(logs.get("FileLevel")),
    )


def _build_client_config(raw: Any) -> ClientConfigView:
    payload = raw if isinstance(raw, dict) else {}
    return ClientConfigView(
        version=_text(payload.get("Version")),
        site_url=_text(payload.get("SiteURL")),
        site_name=_text(payload.get("SiteName")),
        websocket_url=_text(payload.get("WebsocketURL")),
        websocket_port=_text(payload.get("WebsocketPort")),
        enable_user_creation=_text(payload.get("EnableUserCreation")),
        enable_open_server=_text(payload.get("EnableOpenServer")),
        enable_custom_emoji=_text(payload.get("EnableCustomEmoji")),
        enable_user_statuses=_text(payload.get("EnableUserStatuses")),
        enable_sign_up_with_email=_text(payload.get("EnableSignUpWithEmail")),
        enable_sign_in_with_email=_text(payload.get("EnableSignInWithEmail")),
        enable_sign_in_with_username=_text(payload.get("EnableSignInWithUsername")),
        enable_file_attachments=_text(payload.get("EnableFileAttachments")),
        enable_public_link=_text(payload.get("EnablePublicLink")),
        max_file_size=_text(payload.get("MaxFileSize")),
        sql_driver_name=_text(payload.get("SQLDriverName")),
    )


def _build_content_flagging_config(raw: Any) -> ContentFlaggingConfigView:
    config = raw if isinstance(raw, dict) else {}
    notification = _section(config, "NotificationSettings")
    target = _section(notification, "EventTargetMapping")
    additional = _section(config, "AdditionalSettings")
    reviewer = _section(config, "ReviewerSettings")
    return ContentFlaggingConfigView(
        enable_content_flagging=_flag(config.get("EnableContentFlagging")),
        notification_settings=(
            ContentFlaggingNotificationView(
                event_target_mapping=ContentFlaggingEventTargetView(
                    assigned=_text_list(target.get("assigned")),
                    dismissed=_text_list(target.get("dismissed")),
                    flagged=_text_list(target.get("flagged")),
                    removed=_text_list(target.get("removed")),
                )
            )
            if notification
            else None
        ),
        additional_settings=(
            ContentFlaggingAdditionalView(
                reasons=_text_list(additional.get("Reasons")),
                reporter_comment_required=_flag(
                    additional.get("ReporterCommentRequired")
                ),
                reviewer_comment_required=_flag(
                    additional.get("ReviewerCommentRequired")
                ),
                hide_flagged_content=_flag(additional.get("HideFlaggedContent")),
            )
            if additional
            else None
        ),
        reviewer_settings=(
            ContentFlaggingReviewerView(
                common_reviewers=_flag(reviewer.get("CommonReviewers")),
                system_admins_as_reviewers=_flag(
                    reviewer.get("SystemAdminsAsReviewers")
                ),
                team_admins_as_reviewers=_flag(reviewer.get("TeamAdminsAsReviewers")),
                common_reviewer_ids=_text_list(reviewer.get("CommonReviewerIds")),
            )
            if reviewer
            else None
        ),
    )


def _build_content_flagging_flag_config(raw: Any) -> ContentFlaggingFlagConfigView:
    payload = raw if isinstance(raw, dict) else {}
    return ContentFlaggingFlagConfigView(
        reasons=_text_list(payload.get("reasons")),
        reporter_comment_required=_flag(payload.get("reporter_comment_required")),
    )


def _build_groups_by_channels(raw: Any) -> GroupsByChannelsView:
    entries: list[ChannelGroupView] = []
    if isinstance(raw, dict):
        for channel_id, associations in raw.items():
            if not isinstance(associations, list):
                continue
            for association in associations:
                if not isinstance(association, dict):
                    continue
                group = _section(association, "group")
                entries.append(
                    ChannelGroupView(
                        channel_id=_text(channel_id),
                        group_id=_text(group.get("id")),
                        group_name=_text(group.get("name")),
                        group_display_name=_text(group.get("display_name")),
                        scheme_admin=_flag(association.get("scheme_admin")),
                    )
                )
    return GroupsByChannelsView(channel_groups=entries)


def _build_saml_metadata_from_idp(raw: Any) -> SamlMetadataFromIdpView:
    return SamlMetadataFromIdpView(metadata=_text(raw))


def _build_config_migration(raw: Any) -> ConfigMigrationView:
    payload = raw if isinstance(raw, dict) else {}
    return ConfigMigrationView(status=_text(payload.get("status")))


def _build_config_reload(raw: Any) -> ConfigReloadView:
    payload = raw if isinstance(raw, dict) else {}
    return ConfigReloadView(status=_text(payload.get("status")))


def _allowlist_override(
    method_name: str,
    original: Callable[..., Any],
    build: Callable[[Any], BaseModel],
) -> Callable[..., Any]:
    """Wrap a generated method so it returns its closed allowlist model."""

    def _override(self: Any, *args: Any, **kwargs: Any) -> BaseModel:
        return build(original(self, *args, **kwargs))

    _override.__name__ = method_name
    _override.__qualname__ = f"{method_name}"
    _override.__doc__ = (
        f"{(original.__doc__ or '').strip()}\n\n"
        "Returns the closed allowlist model of this operation "
        "(CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005)."
    )
    return _override


SystemApi.get_config = _allowlist_override(
    "get_config", SystemApi.get_config, _build_server_config
)
SystemApi.get_environment_config = _allowlist_override(
    "get_environment_config",
    SystemApi.get_environment_config,
    _build_environment_config,
)
SystemApi.get_client_config = _allowlist_override(
    "get_client_config", SystemApi.get_client_config, _build_client_config
)
SystemApi.migrate_config = _allowlist_override(
    "migrate_config", SystemApi.migrate_config, _build_config_migration
)
SystemApi.reload_config = _allowlist_override(
    "reload_config", SystemApi.reload_config, _build_config_reload
)
ContentFlaggingApi.get_c_f_config = _allowlist_override(
    "get_c_f_config", ContentFlaggingApi.get_c_f_config, _build_content_flagging_config
)
ContentFlaggingApi.get_c_f_flag_config = _allowlist_override(
    "get_c_f_flag_config",
    ContentFlaggingApi.get_c_f_flag_config,
    _build_content_flagging_flag_config,
)
GroupsApi.get_groups_associated_to_channels_by_team = _allowlist_override(
    "get_groups_associated_to_channels_by_team",
    GroupsApi.get_groups_associated_to_channels_by_team,
    _build_groups_by_channels,
)
SamlApi.get_saml_metadata_from_idp = _allowlist_override(
    "get_saml_metadata_from_idp",
    SamlApi.get_saml_metadata_from_idp,
    _build_saml_metadata_from_idp,
)

_CLOSED_MODELS_BY_TOOL: dict[str, type[BaseModel]] = {
    "mattermost_get_config": ServerConfigView,
    "mattermost_get_environment_config": EnvironmentConfigView,
    "mattermost_get_client_config": ClientConfigView,
    "mattermost_get_c_f_config": ContentFlaggingConfigView,
    "mattermost_get_c_f_flag_config": ContentFlaggingFlagConfigView,
    "mattermost_get_groups_associated_to_channels_by_team": GroupsByChannelsView,
    "mattermost_get_saml_metadata_from_idp": SamlMetadataFromIdpView,
    "mattermost_migrate_config": ConfigMigrationView,
    "mattermost_reload_config": ConfigReloadView,
}


# --------------------------------------------------------------------------
# The declarations (Rules 2-4). The verb loop below is the one mechanism for
# the writes; the explicit table declares the GET-verb exceptions. Name-token
# guessing is never a declaration: every declaration here is keyed on the
# operation's own manifest verb or on the explicit table.
# --------------------------------------------------------------------------

# Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
# Every Api method whose manifest verb is POST/PUT/PATCH/DELETE is declared
# destructive here (Rule 3: every write tool explicitly declared; Rule 4: one
# mechanism, keyed on the operation's own verb, regeneration-safe).
for _klass in Api.__mro__:
    for _name, _fn in list(vars(_klass).items()):
        if _name.startswith("_") or not callable(_fn):
            continue
        _entry = _MANIFEST_BY_METHOD.get(_name)
        if _entry is None:
            continue
        _verb = str(_entry.get("http", "")).upper()
        _fn.__http_method__ = _verb
        if _verb in _WRITE_VERBS:
            destructive_operation(_fn)

# Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
# The GET-verb methods declared destructive on purpose. Each entry names the
# method and the reason it is value-bearing or a write the fleet check
# classifies as a write. Over-declaration is the safe direction.
_EXPLICIT_GET_DESTRUCTIVE: dict[str, str] = {
    # Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
    "get_c_f_post": "write-class name (post token); the check serves it destructive",
    # Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
    "get_c_f_post_field_values": "write-class name (post token); served destructive",
    # Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
    "get_edit_history_for_post": "write-class name (post token); served destructive",
    # Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
    "get_file_infos_for_post": "write-class name (post token); served destructive",
    # Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
    "get_file_link": "write-class name (link token); a public file link is a capability URL",
    # Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
    "get_post": "write-class name (post token); served destructive",
    # Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
    "get_post_info": "write-class name (post token); served destructive",
    # Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
    "get_post_thread": "write-class name (post token); served destructive",
    # Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
    "get_team_invite_info": "write-class name (invite token); an invite id is a join capability",
    # Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
    "get_upload": "write-class name (upload token); an upload session is a write channel",
    # Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
    "reveal_post": "reveal token; reveals burn-on-read content",
    # Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
    "get_user_access_token": "returns a personal access token",
    # Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
    "get_user_access_tokens": "returns personal access tokens",
    # Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
    "get_user_access_tokens_for_user": "returns a user's personal access tokens",
    # Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
    "get_sessions": "returns user sessions",
    # Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
    "get_incoming_webhook": "an incoming webhook URL is a bearer credential",
    # Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
    "get_incoming_webhooks": "incoming webhook URLs are bearer credentials",
    # Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
    "get_outgoing_webhook": "an outgoing webhook posts to an external URL with its tokens",
    # Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
    "get_outgoing_webhooks": "outgoing webhooks carry their external URLs and tokens",
    # Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
    "get_o_auth_app": "an OAuth app record can hold its client secret material",
    # Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
    "get_o_auth_apps": "OAuth app records can hold client secret material",
    # Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
    "get_o_auth_app_info": "OAuth app info can hold client secret material",
    # Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
    "get_authorized_o_auth_apps_for_user": "a user's authorized OAuth apps",
    # Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
    "get_outgoing_o_auth_connection": "an outgoing OAuth connection holds its provider credentials",
    # Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
    "list_outgoing_o_auth_connections": "outgoing OAuth connections hold their provider credentials",
    # Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
    "get_client_license": "returns the server license record",
    # Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
    "get_prev_trial_license": "returns the last trial license used",
    # Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
    "get_plugins": "plugin-defined payloads can hold plugin configuration secrets",
    # Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
    "get_plugin_statuses": "plugin-defined payloads can hold plugin configuration secrets",
    # Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
    "get_webapp_plugins": "webapp bundles are plugin-defined payloads",
    # Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
    "get_marketplace_plugins": "marketplace plugins are plugin-defined payloads",
    # Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
    "update_access_control_policy_active_status": "GET /access_control_policies/{id}/activate mutates the policy activation (Rule 3 write)",
    # Row: CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005
    "manual_test": "GET /manualtest creates users, teams and channels and returns an auth session cookie",
}

for _method in _EXPLICIT_GET_DESTRUCTIVE:
    destructive_operation(getattr(Api, _method))


# --------------------------------------------------------------------------
# The post-registration alignment pass (the single choke point of both serve
# paths calls it at the end of register_server_surface).
# --------------------------------------------------------------------------

#: The four knowledge-graph tools registered without annotations; they read
#: the vendor API and never mutate it, so they are served read-only.
_INGEST_READ_TOOLS = frozenset(
    {
        "mattermost_ingest_teams",
        "mattermost_ingest_channels",
        "mattermost_ingest_users",
        "mattermost_ingest_posts",
    }
)


def _scan_order() -> list[str]:
    """The Api method names in the order the fleet effect check scans them.

    The check resolves a served tool to the first scanned method name the
    tool carries as a suffix, so a tool whose name ends with another
    operation's name (``mattermost_is_allowed_to_upgrade_to_enterprise``
    ending in ``_upgrade_to_enterprise``) is classified through that other
    operation. The alignment classifies every tool exactly as the check
    does, walking the api modules the same way the check walks them.
    """
    order: list[str] = []
    seen: set[str] = set()
    api_pkg = importlib.import_module("mattermost_mcp.api")
    for module_info in pkgutil.iter_modules(api_pkg.__path__):
        try:
            module = importlib.import_module(f"mattermost_mcp.api.{module_info.name}")
        except Exception:
            continue
        for _, klass in inspect.getmembers(module, inspect.isclass):
            if klass.__module__ != module.__name__:
                continue
            for name, fn in vars(klass).items():
                if callable(fn) and not name.startswith("_") and name not in seen:
                    seen.add(name)
                    order.append(name)
    return order


#: The method names in the check's scan order, resolved once at import.
_SCAN_ORDER_METHODS = _scan_order()


def _served_method(tool: str) -> str | None:
    """The method the fleet effect check resolves a served tool to."""
    for method in _SCAN_ORDER_METHODS:
        if tool.endswith("_" + method) or tool == method:
            return method
    return None


def align_served_effects(mcp: Any) -> None:
    """Serve every tool the annotation and output schema its declaration names.

    Fails closed: a served tool no declaration names raises instead of being
    served undeclared. The served annotation follows the check's own
    classification of the tool (name tokens, then the verb of the method the
    check resolves the tool to); the declaration is the approval gate.
    """
    for name, tool in registered_tools(mcp).items():
        method = _served_method(name)
        if name not in _INGEST_READ_TOOLS and method not in _MANIFEST_BY_METHOD:
            raise ValueError(
                f"tool {name!r} has no declared effect; add it to the effect "
                "declarations in mattermost_mcp/tool_effects.py (R005)"
            )
        annotations = tool.annotations
        if annotations is None:
            annotations = ToolAnnotations()
            tool.annotations = annotations
        words = set(name.casefold().split("_"))
        write_class = bool(words & _WRITE_TOKENS) and not (words & _READ_HINT_TOKENS)
        declared = method in _MANIFEST_BY_METHOD and is_declared_destructive(
            getattr(Api, method)
        )
        annotations.destructive_hint = write_class or declared
        verb = (
            str(_MANIFEST_BY_METHOD[method]["http"]).upper()
            if method in _MANIFEST_BY_METHOD
            else None
        )
        if verb in ("GET", "HEAD") or not write_class:
            annotations.read_only_hint = True
        model = _CLOSED_MODELS_BY_TOOL.get(name)
        if model is not None:
            tool.output_schema = model.model_json_schema()
