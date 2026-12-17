# CONN-MATTERMOST-MCP-CONNECTOR-CONTENT — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R001` | `tests/test_default_content_surfaces.py::test_default_content_surfaces` | `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. |
| T-002 | `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R002` | `tests/test_ontology_extends_core.py::test_pack_declares_no_core_term` | The packaged Turtle redeclares no core class or property. |
| T-003 | `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R004` | `tests/test_link_emission.py::test_a_channel_references_the_shared_incident_and_change_key_nodes` and `tests/test_link_emission.py::test_a_text_with_no_incident_number_refuses_its_edge_not_the_run` and `tests/test_link_emission.py::test_the_channel_source_declares_one_reference_edge_the_contract_accepts` and `tests/test_link_emission.py::test_only_texts_that_hold_an_incident_number_become_incident_keys` and `tests/test_link_emission.py::test_the_channel_list_call_adds_the_incident_keys` and `tests/test_link_emission.py::test_the_served_resources_declaration_carries_the_edge` | the declared edge is accepted by the contract and served in the resources declaration, incident and change numbers mint their own key nodes, the channel call carries the incident keys, and an unusable text is refused for that edge only. |
| T-004 | `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005` | `tests/test_agent_rows.py` | The prompt `collaboration_specialist` has exactly one row and the row names only tools the prompt holds. |
| T-005 | `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R006` | `tests/test_agent_rows.py` | The prompt `mattermost-operator` has exactly one row and the row names only tools the prompt holds. |
| T-006 | `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R007` | `tests/test_agent_rows.py` | The prompt `mattermost-workspace-administrator` has exactly one row and the row names only tools the prompt holds. |
| T-007 | `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R008` | `tests/test_connector_declaration.py::test_the_declaration_names_only_what_the_connector_serves` | Test: every named tool and parameter is served. |

## Negative and boundary cases

Each proving test above includes the refusal or error case that its row names. A vendor outage or an unauthorised call must return the SDK typed error.

## Quality and release proof

Run `uv run pytest tests` and `pre-commit run --all-files` from the repository root. A planned test is added by the code change that lands the row.

## Row test entries

- `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R003`: `tests/test_surface_aggregator.py::test_the_served_surface_is_byte_identical` (planned): the served surface reads byte-identical through the declaration module alone and through the aggregator's reachable modules.
- `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R008`: `tests/test_tool_effects.py::test_every_served_tool_states_read_only_destructive_or_an_effect` — builds the real server and asserts every tool states its effect.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R003` | `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R003` (a malformed aggregator re-export refuses at the reader, naming the module and the line). | `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R003` (the reader follows the aggregator's in-package imports; without the reachable modules it reads nothing rather than a partial surface). | n/a: the audit reads the package offline and holds no shared state. | n/a: the audit reads every reachable module in one run and reports all gaps at once. | n/a: the read is deterministic over the package content. | n/a: the read sets no limit and walks the package only. | n/a: the audit reads the package and holds no credentials. | n/a: the re-export is a module shape inside the package; a rollback restores the single-module declaration file. |
| `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005` | n/a: the declaration is authored code | n/a: it needs only the SDK | n/a: read once at start | n/a: built whole | n/a: deterministic | n/a: bounded | n/a: it gates certification only | n/a: older SDKs never import the module |
| `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R012` | `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R012` (a served tool that states no effect fails the proving test) | n/a: the row declares a static table; it holds no runtime state | n/a: the row declares a static table; it holds no runtime state | n/a: the declaration and the served tools are read together by the proving test | n/a: reading a declaration is repeatable | n/a: the row sets no limit | `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R012` (the effect declaration is what the caller's approval rules read) | n/a: removing the row restores the prior declaration |
