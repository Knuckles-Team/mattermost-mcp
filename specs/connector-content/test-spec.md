# CONN-MATTERMOST-MCP-CONNECTOR-CONTENT — Test specification

Governing spec: [spec.md](spec.md).

| Test ID | Requirement | Proving test | Expected observation |
|---|---|---|---|
| T-001 | `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R001` | `tests/test_default_content_surfaces.py::test_default_content_surfaces` | `resources/list` includes `skill://` and `ontology://`; `prompts/list` includes each packaged prompt. |
| T-002 | `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R002` | `tests/test_ontology_extends_core.py::test_pack_declares_no_core_term` | The packaged Turtle redeclares no core class or property. |
| T-003 | `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R004` | `tests/test_link_emission.py::test_a_channel_references_the_shared_incident_and_change_key_nodes` and `tests/test_link_emission.py::test_a_text_with_no_incident_number_refuses_its_edge_not_the_run` and `tests/test_link_emission.py::test_the_channel_source_declares_one_reference_edge_the_contract_accepts` and `tests/test_link_emission.py::test_only_texts_that_hold_an_incident_number_become_incident_keys` and `tests/test_link_emission.py::test_the_channel_list_call_adds_the_incident_keys` and `tests/test_link_emission.py::test_the_served_resources_declaration_carries_the_edge` | the declared edge is accepted by the contract and served in the resources declaration, incident and change numbers mint their own key nodes, the channel call carries the incident keys, and an unusable text is refused for that edge only. |
| T-004 | `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005` | `tests/test_served_effects.py::test_every_served_tool_is_named_in_the_explicit_effect_table` and `tests/test_served_effects.py::test_the_served_annotations_match_the_explicit_effect_table` and `tests/test_served_effects.py::test_every_write_verb_api_method_is_declared_destructive` and `tests/test_served_effects.py::test_every_explicit_get_declaration_is_declared_destructive` and `tests/test_closed_output_models.py::test_the_nine_config_reads_serve_closed_allowlist_models` and `tests/test_closed_output_models.py::test_no_closed_model_field_is_named_for_a_secret` and `tests/test_closed_output_models.py::test_a_runtime_minted_secret_field_in_an_upstream_payload_is_dropped` | every served tool is named in the explicit effect table and served with the declared annotation, every write-verb and every explicitly listed GET-verb Api method passes the SDK declaration check, the nine config and IdP reads serve closed fixed-field allowlist models whose field names are asserted, no model field is named for a secret, and a secret-like field minted at run time in an upstream payload is dropped. |

## Negative and boundary cases

Each proving test above includes the refusal or error case that its row names. A vendor outage or an unauthorised call must return the SDK typed error.

## Quality and release proof

Run `uv run pytest tests` and `pre-commit run --all-files` from the repository root. A planned test is added by the code change that lands the row.

## Row test entries

- `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R003`: `tests/test_surface_aggregator.py::test_the_served_surface_is_byte_identical` (planned): the served surface reads byte-identical through the declaration module alone and through the aggregator's reachable modules.

## Failure modes

| Row | Invalid input | Missing dependency | Concurrency or race | Partial failure | Retry and idempotency | Timeout or limit | Authz boundary | Upgrade, migration, rollback |
|---|---|---|---|---|---|---|---|---|
| `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R003` | `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R003` (a malformed aggregator re-export refuses at the reader, naming the module and the line). | `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R003` (the reader follows the aggregator's in-package imports; without the reachable modules it reads nothing rather than a partial surface). | n/a: the audit reads the package offline and holds no shared state. | n/a: the audit reads every reachable module in one run and reports all gaps at once. | n/a: the read is deterministic over the package content. | n/a: the read sets no limit and walks the package only. | n/a: the audit reads the package and holds no credentials. | n/a: the re-export is a module shape inside the package; a rollback restores the single-module declaration file. |
| `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005` | `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005` (a served tool the effect table does not name fails the enumeration test, naming the tool). | `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005` (without `scion_sdk.mcp.destructive` the mechanism cannot declare; the import fails loudly rather than serving undeclared writes). | n/a: the declarations are applied once at import time and the alignment pass mutates the served tools in one run. | `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005` (a modeled tool fed a payload with a field outside its allowlist drops that field; the served schema still names only the fixed fields). | `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005` (a declared-destructive method asks the connected caller to confirm before the client is called; a refused confirmation performs no call). | n/a: the mechanism sets no limit. | `CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005` (value-bearing tools are served destructive so the gateway gates them; the runtime confirmation gate refuses without the caller's confirmation). | n/a: the mechanism module is hand-written and re-applied at import time; regenerating the client drops no declaration. |
