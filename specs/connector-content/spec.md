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

### Edge Cases

- The vendor service is unreachable or rejects the credential: the connector returns the SDK typed error and never a partial result.
- An argument outside the documented inputs is refused with the SDK typed refusal and causes no effect on the vendor service.

## Requirements

- **FR-001**: Default content. Rows: `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R001`.
- **FR-002**: The packaged ontology extends only the core ontology and redeclares no core term (`CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R002`).
- **FR-003**: Mattermost Collaboration Specialist agent. Rows: `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005`.
- **FR-004**: Mattermost operator agent. Rows: `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R006`.
- **FR-005**: Mattermost workspace administrator agent. Rows: `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R007`.

## Success Criteria

- **SC-001**: `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. Rows: `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R001`.
- **SC-002**: The prompt `collaboration_specialist` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005`.
- **SC-003**: The prompt `mattermost-operator` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R006`.
- **SC-004**: The prompt `mattermost-workspace-administrator` is named by exactly one row that states its outcome, tools, changes, approvals and refusals. Rows: `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R007`.

## Assumptions

- The `mattermost-mcp` package keeps the entry point and module layout named in the rows.
- The shared SDK supplies the transport, authentication, retry and certification helpers the rows reuse.

## Traceability

| Label | Rows | Design section | Test ID | Evidence |
|---|---|---|---|---|
| FR-001 | `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R001` | plan.md Production caller chain | T-001 | tests/test_default_content_surfaces.py::test_default_content_surfaces |
| FR-002 | `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R002` | plan.md Production caller chain | T-002 | tests/test_ontology_extends_core.py::test_pack_declares_no_core_term |
| FR-003 | `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005` | [plan.md](plan.md) | T-004 | [test-spec.md](test-spec.md) |
| FR-004 | `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R006` | [plan.md](plan.md) | T-005 | [test-spec.md](test-spec.md) |
| FR-005 | `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R007` | [plan.md](plan.md) | T-006 | [test-spec.md](test-spec.md) |
