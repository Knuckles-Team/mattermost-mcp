# Mattermost

[Pages](https://knuckles-team.github.io/mattermost-mcp/) | [Canopy](https://knuckles-team.github.io/architecture/#repo=mattermost-mcp) | [Organization](https://knuckles-team.github.io/)

[![PyPI](https://img.shields.io/pypi/v/mattermost-mcp)](https://pypi.org/project/mattermost-mcp/) [![License](https://img.shields.io/pypi/l/mattermost-mcp)](LICENSE) [![CI](https://github.com/Knuckles-Team/mattermost-mcp/actions/workflows/connector.yml/badge.svg)](https://github.com/Knuckles-Team/mattermost-mcp/actions/workflows/connector.yml)

Read and post messages, manage channels, teams and users, and administer a Mattermost server.

## What you can ask

- What did people say in the incident channel since this morning?
- Post the release notes to the Announcements channel and pin the message.
- Which users joined the engineering team this month, and which channels are they in?

## Use it through Arbora

```bash
arbora plugin install --harness <harness>
```

`<harness>` is one of `claude-code`, `opencode`, `codex`, `grok`. Then ask your harness to find the tools: `find(intent="Mattermost tools")`. Arbora serves this connector as the fleet server `mattermost-mcp`.

If `find` does not list the tools, the connector is not enabled in your Arbora yet. Ask the operator of your Arbora to enable `mattermost-mcp`, or start it yourself as below.

Without Arbora, install the package and start the server yourself:

```bash
pip install mattermost-mcp
MATTERMOST_URL=https://mattermost.example.com MATTERMOST_TOKEN=your-access-token mattermost-mcp --transport stdio
```

## Example

Returns the health status of the Mattermost server; nothing is changed.

```python
act(
    op="fleet.call",
    params={
        "server": "mattermost-mcp",
        "tool": "mattermost_get_ping",
        "arguments": {},
    },
)
```

## Tools by purpose

600 tools; 240 only read and change nothing. The last column names every tool that changes or removes data.

| Purpose | What you can do | Tools that change or remove data |
|---|---|---|
| Knowledge graph | Load Mattermost teams, channels, users and posts into the knowledge graph. | `mattermost_ingest_channels`, `mattermost_ingest_posts`, `mattermost_ingest_teams`, `mattermost_ingest_users` |
| Content flagging | Flag posts for review, assign reviewers, keep or remove flagged posts and report on them. | `mattermost_generate_c_f_post_exposure_report`, `mattermost_generate_c_f_post_report`, `mattermost_keep_c_f_post`, `mattermost_post_c_f_post_flag`, `mattermost_post_c_f_post_reviewer`, `mattermost_remove_c_f_post`, `mattermost_update_c_f_config` |
| Custom fields and properties | Define and fill custom profile attributes and other custom property fields and values. | `mattermost_create_c_p_a_field`, `mattermost_create_property_field`, `mattermost_delete_c_p_a_field`, `mattermost_delete_property_field`, `mattermost_patch_c_p_a_field`, `mattermost_patch_c_p_a_values`, `mattermost_patch_c_p_a_values_for_user`, `mattermost_search_property_fields`, `mattermost_update_property_field`, `mattermost_update_property_values`, `mattermost_update_system_property_values` |
| AI recaps and assistants | Create, schedule and read AI recaps of channel activity, rewrite messages and see the available AI agents. | `mattermost_create_recap`, `mattermost_create_scheduled_recap`, `mattermost_delete_a_i_bridge_test_helper`, `mattermost_delete_recap`, `mattermost_delete_scheduled_recap`, `mattermost_mark_recap_as_read`, `mattermost_mark_recaps_as_viewed`, `mattermost_pause_scheduled_recap`, `mattermost_regenerate_recap`, `mattermost_resume_scheduled_recap`, `mattermost_rewrite_message`, `mattermost_set_a_i_bridge_test_helper`, `mattermost_update_scheduled_recap` |
| Cloud and licensing | Read cloud subscription, invoices and limits, and manage the server licence, trial and upgrade. | `mattermost_login_by_cws_token`, `mattermost_post_endpoint_for_cws_webhooks`, `mattermost_preview_license_file`, `mattermost_remove_license_file`, `mattermost_request_trial_license`, `mattermost_update_cloud_customer`, `mattermost_update_cloud_customer_address`, `mattermost_upgrade_to_enterprise`, `mattermost_upload_license_file`, `mattermost_validate_business_email`, `mattermost_validate_workspace_business_email` |
| Plugins and marketplace | List, install, enable, disable and remove plugins and browse the marketplace. | `mattermost_detach_plugin`, `mattermost_disable_plugin`, `mattermost_enable_plugin`, `mattermost_install_marketplace_plugin`, `mattermost_install_plugin_from_url`, `mattermost_reattach_plugin`, `mattermost_remove_plugin`, `mattermost_update_marketplace_visited_by_admin`, `mattermost_upload_plugin` |
| Jobs, exports and imports | Run and follow background jobs, export and import data, and generate a support packet. | `mattermost_cancel_job`, `mattermost_create_job`, `mattermost_delete_export`, `mattermost_delete_import`, `mattermost_import_team`, `mattermost_presign_export`, `mattermost_start_batch_users_export`, `mattermost_update_job_status` |
| Directory and single sign-on | Configure and test LDAP and SAML sign-in, upload their certificates, link directory groups and migrate accounts to them. | `mattermost_delete_ldap_private_certificate`, `mattermost_delete_ldap_public_certificate`, `mattermost_delete_saml_idp_certificate`, `mattermost_delete_saml_private_certificate`, `mattermost_delete_saml_public_certificate`, `mattermost_get_saml_metadata_from_idp`, `mattermost_link_ldap_group`, `mattermost_migrate_auth_to_ldap`, `mattermost_migrate_auth_to_saml`, `mattermost_migrate_id_ldap`, `mattermost_reset_saml_auth_data_to_email`, `mattermost_sync_ldap`, `mattermost_test_ldap`, `mattermost_test_ldap_connection`, `mattermost_test_ldap_diagnostics`, `mattermost_unlink_ldap_group`, `mattermost_upload_ldap_private_certificate`, `mattermost_upload_ldap_public_certificate`, `mattermost_upload_saml_idp_certificate`, `mattermost_upload_saml_private_certificate`, `mattermost_upload_saml_public_certificate` |
| Access control policies | Create, test and assign attribute-based access policies for channels. | `mattermost_assign_access_control_policy_to_channels`, `mattermost_check_access_control_policy_expression`, `mattermost_create_access_control_policy`, `mattermost_delete_access_control_policy`, `mattermost_get_c_e_l_visual_a_s_t`, `mattermost_search_access_control_policies`, `mattermost_search_channels_for_access_control_policy`, `mattermost_simulate_access_control_policy_for_users`, `mattermost_test_access_control_policy_expression`, `mattermost_unassign_access_control_policy_from_channels`, `mattermost_update_access_control_policies_active`, `mattermost_validate_expression_against_requester` |
| Data retention, compliance and audit | Manage data retention policies, compliance reports and audit logs. | `mattermost_add_audit_log_certificate`, `mattermost_add_channels_to_retention_policy`, `mattermost_add_teams_to_retention_policy`, `mattermost_create_compliance_report`, `mattermost_create_data_retention_policy`, `mattermost_delete_data_retention_policy`, `mattermost_patch_data_retention_policy`, `mattermost_remove_audit_log_certificate`, `mattermost_remove_channels_from_retention_policy`, `mattermost_remove_teams_from_retention_policy`, `mattermost_search_channels_for_retention_policy`, `mattermost_search_teams_for_retention_policy` |
| Shared channels and remote clusters | Connect to other Mattermost servers and share channels with them. | `mattermost_accept_remote_cluster_invite`, `mattermost_create_remote_cluster`, `mattermost_delete_remote_cluster`, `mattermost_generate_remote_cluster_invite`, `mattermost_invite_remote_cluster_to_channel`, `mattermost_patch_remote_cluster`, `mattermost_remote_cluster_accept_message`, `mattermost_remote_cluster_confirm_invite`, `mattermost_remote_cluster_ping`, `mattermost_remote_set_profile_image`, `mattermost_uninvite_remote_cluster_to_channel`, `mattermost_upload_remote_cluster_data` |
| Permission schemes and roles | Read and change permission schemes and roles. | `mattermost_create_scheme`, `mattermost_delete_scheme`, `mattermost_get_roles_by_names`, `mattermost_patch_role`, `mattermost_patch_scheme` |
| Groups | Manage user groups, their members and what they sync to teams and channels. | `mattermost_add_group_members`, `mattermost_add_user_to_group_syncables`, `mattermost_create_group`, `mattermost_delete_group`, `mattermost_delete_group_members`, `mattermost_get_groups_by_names`, `mattermost_link_group_syncable_for_channel`, `mattermost_link_group_syncable_for_team`, `mattermost_patch_group`, `mattermost_patch_group_syncable_for_channel`, `mattermost_patch_group_syncable_for_team`, `mattermost_restore_group`, `mattermost_unlink_group_syncable_for_channel`, `mattermost_unlink_group_syncable_for_team` |
| Bots | Create, change, enable, disable and assign bot accounts and convert between bots and users. | `mattermost_assign_bot`, `mattermost_convert_bot_to_user`, `mattermost_convert_user_to_bot`, `mattermost_create_bot`, `mattermost_disable_bot`, `mattermost_enable_bot`, `mattermost_patch_bot` |
| Webhooks, commands and apps | Manage incoming and outgoing webhooks, slash commands, OAuth apps and interactive dialogs. | `mattermost_create_command`, `mattermost_create_incoming_webhook`, `mattermost_create_o_auth_app`, `mattermost_create_outgoing_o_auth_connection`, `mattermost_create_outgoing_webhook`, `mattermost_delete_command`, `mattermost_delete_incoming_webhook`, `mattermost_delete_o_auth_app`, `mattermost_delete_outgoing_o_auth_connection`, `mattermost_delete_outgoing_webhook`, `mattermost_do_post_action`, `mattermost_execute_command`, `mattermost_execute_dialog_action`, `mattermost_lookup_interactive_dialog`, `mattermost_move_command`, `mattermost_open_interactive_dialog`, `mattermost_regen_command_token`, `mattermost_regen_outgoing_hook_token`, `mattermost_regenerate_o_auth_app_secret`, `mattermost_register_o_auth_client`, `mattermost_submit_interactive_dialog`, `mattermost_update_command`, `mattermost_update_incoming_webhook`, `mattermost_update_o_auth_app`, `mattermost_update_outgoing_o_auth_connection`, `mattermost_update_outgoing_webhook`, `mattermost_validate_outgoing_o_auth_connection` |
| Sign-in, sessions and tokens | Sign in and out, manage sessions, passwords, two-factor authentication, personal access tokens and terms of service. | `mattermost_attach_device_extra_props`, `mattermost_create_terms_of_service`, `mattermost_create_user_access_token`, `mattermost_disable_user_access_token`, `mattermost_enable_user_access_token`, `mattermost_generate_mfa_secret`, `mattermost_get_login_type`, `mattermost_login`, `mattermost_login_intune`, `mattermost_login_s_s_o_code_exchange`, `mattermost_login_with_desktop_token`, `mattermost_logout`, `mattermost_register_terms_of_service_action`, `mattermost_reset_password`, `mattermost_reset_password_failed_attempts`, `mattermost_revoke_all_sessions`, `mattermost_revoke_non_compliant_user_access_tokens`, `mattermost_revoke_session`, `mattermost_revoke_sessions_from_all_users`, `mattermost_revoke_user_access_token`, `mattermost_rotate_user_access_token`, `mattermost_search_user_access_tokens`, `mattermost_send_password_reset_email`, `mattermost_send_verification_email`, `mattermost_switch_account_type`, `mattermost_update_user_auth`, `mattermost_update_user_mfa`, `mattermost_update_user_password`, `mattermost_verify_user_email`, `mattermost_verify_user_email_without_token` |
| Preferences and sidebar | Read and change user preferences and sidebar categories. | `mattermost_create_sidebar_category_for_team_for_user`, `mattermost_delete_preferences`, `mattermost_remove_sidebar_category_for_team_for_user`, `mattermost_update_preferences`, `mattermost_update_sidebar_categories_for_team_for_user`, `mattermost_update_sidebar_category_for_team_for_user`, `mattermost_update_sidebar_category_order_for_team_for_user` |
| Server administration | Read and change server configuration, check health and logs, test connections, manage caches, branding and notices. | `mattermost_acknowledge_notification`, `mattermost_apply_i_p_filters`, `mattermost_check_integrity`, `mattermost_clear_server_busy`, `mattermost_complete_onboarding`, `mattermost_database_recycle`, `mattermost_delete_brand_image`, `mattermost_invalidate_caches`, `mattermost_mark_notices_viewed`, `mattermost_migrate_config`, `mattermost_notify_admin`, `mattermost_patch_config`, `mattermost_post_log`, `mattermost_purge_elasticsearch_indexes`, `mattermost_query_logs`, `mattermost_reload_config`, `mattermost_restart_server`, `mattermost_set_server_busy`, `mattermost_submit_performance_report`, `mattermost_test_elasticsearch`, `mattermost_test_email`, `mattermost_test_file_store_connection`, `mattermost_test_notification`, `mattermost_test_s3_connection`, `mattermost_test_site_u_r_l`, `mattermost_trigger_notify_admin_posts`, `mattermost_update_config`, `mattermost_upload_brand_image` |
| Posts and threads | Read, search, create, edit, pin, react to and delete posts, follow threads, and manage drafts, scheduled posts and reminders. | `mattermost_burn_post`, `mattermost_create_post`, `mattermost_create_post_ephemeral`, `mattermost_create_scheduled_post`, `mattermost_delete_acknowledgement_for_post`, `mattermost_delete_draft`, `mattermost_delete_draft_for_thread`, `mattermost_delete_post`, `mattermost_delete_reaction`, `mattermost_delete_scheduled_post`, `mattermost_get_ancillary_permissions_post`, `mattermost_get_posts_by_ids`, `mattermost_get_posts_for_reporting`, `mattermost_move_thread`, `mattermost_patch_post`, `mattermost_pin_post`, `mattermost_publish_user_typing`, `mattermost_restore_post_version`, `mattermost_save_acknowledgement_for_post`, `mattermost_save_reaction`, `mattermost_search_posts`, `mattermost_search_posts_in_all_teams`, `mattermost_set_post_reminder`, `mattermost_set_post_unread`, `mattermost_set_thread_unread_by_post_id`, `mattermost_start_following_thread`, `mattermost_stop_following_thread`, `mattermost_unpin_post`, `mattermost_update_post`, `mattermost_update_scheduled_post`, `mattermost_update_thread_read_for_user`, `mattermost_update_threads_read_for_user`, `mattermost_upsert_draft` |
| Channels | Create, search, change, move and delete channels, manage their members, bookmarks, views and moderation, and mark them read. | `mattermost_add_channel_member`, `mattermost_convert_group_message_to_channel`, `mattermost_create_board`, `mattermost_create_channel`, `mattermost_create_channel_bookmark`, `mattermost_create_channel_view`, `mattermost_create_direct_channel`, `mattermost_create_group_channel`, `mattermost_delete_channel`, `mattermost_delete_channel_bookmark`, `mattermost_delete_channel_view`, `mattermost_get_channel_members_by_ids`, `mattermost_get_channels_member_count`, `mattermost_get_public_channels_by_ids_for_team`, `mattermost_get_users_by_group_channel_ids`, `mattermost_mark_all_direct_messages_read`, `mattermost_mark_all_team_channels_read`, `mattermost_mark_channels_read_for_user`, `mattermost_move_channel`, `mattermost_patch_channel`, `mattermost_patch_channel_moderations`, `mattermost_remove_user_from_channel`, `mattermost_restore_channel`, `mattermost_search_all_channels`, `mattermost_search_channels`, `mattermost_search_group_channels`, `mattermost_set_channel_members`, `mattermost_update_channel`, `mattermost_update_channel_bookmark`, `mattermost_update_channel_bookmark_sort_order`, `mattermost_update_channel_member_autotranslation`, `mattermost_update_channel_member_scheme_roles`, `mattermost_update_channel_notify_props`, `mattermost_update_channel_privacy`, `mattermost_update_channel_roles`, `mattermost_update_channel_scheme`, `mattermost_update_channel_view`, `mattermost_update_channel_view_sort_order`, `mattermost_view_channel` |
| Teams | Create, search, change and restore teams, manage members, invites and statistics. | `mattermost_add_team_member`, `mattermost_add_team_member_from_invite`, `mattermost_add_team_members`, `mattermost_create_team`, `mattermost_get_team_members_by_ids`, `mattermost_invalidate_email_invites`, `mattermost_invite_guests_to_team`, `mattermost_invite_users_to_team`, `mattermost_patch_team`, `mattermost_regenerate_team_invite_id`, `mattermost_remove_team_icon`, `mattermost_remove_team_member`, `mattermost_restore_team`, `mattermost_search_team_files`, `mattermost_search_teams`, `mattermost_set_team_icon`, `mattermost_soft_delete_team`, `mattermost_update_team`, `mattermost_update_team_member_roles`, `mattermost_update_team_member_scheme_roles`, `mattermost_update_team_privacy`, `mattermost_update_team_scheme` |
| Files and emoji | Upload, download and search files and manage custom emoji. | `mattermost_create_emoji`, `mattermost_create_upload`, `mattermost_delete_emoji`, `mattermost_get_emojis_by_names`, `mattermost_search_emoji`, `mattermost_search_files`, `mattermost_set_default_profile_image`, `mattermost_set_profile_image`, `mattermost_upload_data`, `mattermost_upload_file` |
| Users and profiles | List, search, create, update and deactivate users, and manage profile images, status and custom status. | `mattermost_create_user`, `mattermost_delete_user`, `mattermost_demote_user_to_guest`, `mattermost_get_users_by_ids`, `mattermost_get_users_by_usernames`, `mattermost_get_users_statuses_by_ids`, `mattermost_patch_user`, `mattermost_permanent_delete_all_users`, `mattermost_post_user_recent_custom_status_delete`, `mattermost_promote_guest_to_user`, `mattermost_remove_recent_custom_status`, `mattermost_search_users`, `mattermost_unset_user_custom_status`, `mattermost_update_user`, `mattermost_update_user_active`, `mattermost_update_user_custom_status`, `mattermost_update_user_roles`, `mattermost_update_user_status` |

## Settings

| Setting | Required | What it does |
|---|---|---|
| `MATTERMOST_URL` | yes | Address of your Mattermost server. |
| `MATTERMOST_TOKEN` | yes | A personal access token or bot token for the account the tools act as. |
| `MATTERMOST_MCP_USERNAME` | no | User name to sign in with when no token is set. |
| `MATTERMOST_MCP_PASSWORD` | no | Password for that user name. |

Transport, port, TLS profile and telemetry settings that every connector shares come from the SDK (`SCION_*` and `MCP_*`; see the scion-sdk documentation). Secrets are never written to logs.

## Development

```bash
scripts/bootstrap.sh
uv run pytest
```

Architecture and the full environment-variable reference are in [`docs/`](docs/).

## License

MIT. See [LICENSE](LICENSE).
