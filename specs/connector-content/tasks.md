# CONN-MATTERMOST-MCP-CONNECTOR-CONTENT — Implementation tasks

Governing spec: [spec.md](spec.md). Design: [plan.md](plan.md). Rows: [requirements.md](requirements.md).

Each task line reads `- [ ] T001 [P] [US1] <ID>-R012.4 description`. Tasks run producer first; a checked task has landed.

- [x] T001 [US1] CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R001 Default content.
- [x] T002 [US1] CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R002 The pack extends only the core ontology.
- [ ] T003 [US1] CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R003 Serve the surface through the package aggregator: keep the declaration module as the re-export, keep the served surface byte-identical and bind the differential test.
- [x] T004 [US1] CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R004 Channels reference the incident timeline link.
- [ ] T005 [US1] CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005 Every served tool declares its effect; config reads are closed.
- [x] T006 [US2] CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R007 The record, log and export reads need confirmation; bound tests `tests/test_guarded_reads.py::test_a_value_bearing_read_needs_confirmation`, `tests/test_guarded_reads.py::test_a_team_read_withholds_the_invite_id`.
- [x] T007 [US2] CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R008 The closed models match the server replies; bound tests `tests/test_guarded_reads.py::test_the_channel_groups_of_a_team_reach_the_caller`, `tests/test_guarded_reads.py::test_the_provider_settings_reach_the_caller`, `tests/test_guarded_reads.py::test_the_reviewer_flags_reach_the_caller`.
- [x] T008 [US2] CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R009 A tool takes the effect of its own method; bound tests `tests/test_guarded_reads.py::test_every_tool_resolves_to_its_own_method`, `tests/test_guarded_reads.py::test_a_destructive_tool_without_a_gate_stops_the_server`.
