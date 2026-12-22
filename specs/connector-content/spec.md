# CONN-MATTERMOST-MCP-CONNECTOR-CONTENT — The connector serves its packaged content

Owner: mattermost-mcp. Cross-repo IDs: `SCION-CONNECTOR-CONTROL-R071`, `SCION-CONNECTOR-CONTROL-R073`.

## Purpose and user stories

The `mattermost-mcp` server serves its packaged skills, prompts and ontology to any client, with no wiring of its own.

## Delivery mapping

Component: mattermost-mcp connector
Part: conn.business.mattermost-mcp — mattermost-mcp

Code: ../../mattermost_mcp/__init__.py

## Why a new spec

Searched `specs/` of `mattermost-mcp` with `git grep` for the terms of this spec. No other spec of this repository owns the capability, so this spec owns it.

## Cross-connector use cases

### CQ-1 — Which channels carry the timeline of a given incident?

Classes: `Channel` here, `Incident` from `servicenow-api`, `Campaign` from `listmonk-api`.

- Join keys: the incident key `incident:<number>` of the `incident-timeline-link` contract, read from the channel name, header and purpose.
- OWL: the reference edge `timelineOf` points at the key node the incident anchor also points at; the engine derives `timelineChannel` over it, and every range is a declared core class.
- SHACL: a key node carries one `contract` and one `key`; a channel names each incident once.
- UQL: match the incident record's key node and return the channels and campaigns that reference it, ordered by creation time.

### CQ-2 — Which channels discuss a change request?

Classes: `Channel` here, `ChangeRequest` from `servicenow-api`, `SecurityIncident` from `microsoft-agent`.

- Join keys: the change key `change:<number>` and the incident key `incident:<number>` of the same contract.
- OWL: `timelineOf` on the channel and `hasLinkKey` on the change meet at one key node.
- SHACL: a change number carries the `CHG` prefix and a channel header names at most one change.
- UQL: match the change key node and return the channels and the change record.

### CQ-3 — Which incidents have no channel?

Classes: `Channel` here, `Incident` from `servicenow-api`, `PrivacyIncident` from `onetrust-api`.

- Join keys: the incident key `incident:<number>`.
- OWL: the absence of a `timelineOf` edge on a key node that an incident anchors is the answer.
- SHACL: every incident with a usable number has one key node.
- UQL: match incident key nodes with no channel reference and return the incident and its opening time.

## User Scenarios & Testing

### User Story 1 - Default content (Priority: P1)

The fleet operator and the engine rely on this behaviour of `mattermost-mcp`: `pyproject.toml` declares `mattermost-mcp` as the single `scion_sdk.connector` entry point. It is proven independently of the other stories.

**Acceptance Scenarios**:

1. **Given** the `mattermost-mcp` connector built from the default branch, **When** `tests/test_default_content_surfaces.py::test_default_content_surfaces` runs, **Then** `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt.

### User Story 2 - Declared effects and closed config reads (Priority: P1)

The fleet operator and the gateway rely on this behaviour of `mattermost-mcp`: every tool the server serves declares its effect explicitly, so a gateway can gate writes and a scanner can prove no config read leaks a secret-capable field. It is proven independently of the other stories.

**Acceptance Scenarios**:

1. **Given** the `mattermost-mcp` connector built from the default branch, **When** `tests/test_served_effects.py::test_every_served_tool_is_named_in_the_explicit_effect_table` runs, **Then** every served tool is named in the explicit effect table and an undeclared tool fails the test.
2. **Given** the served surface, **When** `tests/test_served_effects.py::test_the_served_annotations_match_the_explicit_effect_table` runs, **Then** every tool carries the annotation its table entry declares (destructive tools serve `destructive_hint` true; read tools serve `read_only_hint` true).
3. **Given** a config read tool, **When** `tests/test_closed_output_models.py::test_a_runtime_minted_secret_field_in_an_upstream_payload_is_dropped` runs, **Then** a secret-like field minted at run time in the upstream payload never reaches the caller: the served model keeps only its fixed allowlist fields.

### Edge Cases

- The vendor service is unreachable or rejects the credential: the connector returns the SDK typed error and never a partial result.
- An argument outside the documented inputs is refused with the SDK typed refusal and causes no effect on the vendor service.

## Requirements

- **FR-001**: Default content. Rows: `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R001`.
- **FR-002**: The packaged ontology extends only the core ontology and redeclares no core term (`CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R002`).
- **FR-003**: Every served tool declares its effect: every read tool returning configuration or credential-capable data has a closed named output model; value-bearing tools are destructive; every write tool is explicitly declared destructive (`CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005`).
- **FR-004**: The record, log and export reads need confirmation (`CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R007`).
- **FR-005**: The closed models match the server replies (`CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R008`).
- **FR-006**: A tool takes the effect of its own method (`CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R009`).

## Success Criteria

- **SC-001**: `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. Rows: `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R001`.
- **SC-002**: The whole-repo effect check prints `0 violation(s)` for every served tool, and the enumeration test over the explicit tool-to-effect table passes with no undeclared tool. Rows: `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005`.
- **SC-003**: An unconfirmed call sends no request, a confirmed one returns the real reply, and no team read has an invite id. Rows: `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R007`.
- **SC-004**: A reply in the server shape arrives with every value. Rows: `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R008`.
- **SC-005**: The gate and the annotation agree for every served tool, and an ungated destructive tool raises. Rows: `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R009`.

## Assumptions

- The `mattermost-mcp` package keeps the entry point and module layout named in the rows.
- The shared SDK supplies the transport, authentication, retry and certification helpers the rows reuse.

## Traceability

| Label | Rows | Design section | Test ID | Evidence |
|---|---|---|---|---|
| FR-001 | `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R001` | plan.md Production caller chain | T-001 | tests/test_default_content_surfaces.py::test_default_content_surfaces |
| FR-002 | `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R002` | plan.md Production caller chain | T-002 | tests/test_ontology_extends_core.py::test_pack_declares_no_core_term |
| FR-003 | `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005` | plan.md Production caller chain | T-004 | tests/test_served_effects.py::test_every_served_tool_is_named_in_the_explicit_effect_table and tests/test_closed_output_models.py::test_a_runtime_minted_secret_field_in_an_upstream_payload_is_dropped |
| FR-004 | `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R007` | plan.md Production caller chain | T-005 | tests/test_guarded_reads.py::test_a_value_bearing_read_needs_confirmation and tests/test_guarded_reads.py::test_a_team_read_withholds_the_invite_id |
| FR-005 | `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R008` | plan.md Production caller chain | T-006 | tests/test_guarded_reads.py::test_the_channel_groups_of_a_team_reach_the_caller and tests/test_guarded_reads.py::test_the_provider_settings_reach_the_caller and tests/test_guarded_reads.py::test_the_reviewer_flags_reach_the_caller |
| FR-006 | `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R009` | plan.md Production caller chain | T-007 | tests/test_guarded_reads.py::test_every_tool_resolves_to_its_own_method and tests/test_guarded_reads.py::test_a_destructive_tool_without_a_gate_stops_the_server |

## Overlap check

The fleet's connectors were compared before this connector was extended. No other fleet connector serves a team chat server: none has teams, channels, posts or this system's administration endpoints. Issue connectors such as `plane-agent` hold comments on work items, which are not chat messages and use other ids and permissions. No existing connector fits.
