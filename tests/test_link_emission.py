"""Channels reference the incident timeline link (CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R004)."""

from __future__ import annotations

import asyncio

import pytest
from link_sync_support import served_edges, sync_records
from scion_sdk.ingest import load_declaration
from scion_sdk.links.contracts import declaration_problem

from mattermost_mcp.api_client import Api
from mattermost_mcp.link_keys import incident_keys, with_link_keys

SOURCE = "mattermost-channels"
CHANNEL = {
    "id": "c1",
    "name": "inc0012345-db-outage",
    "display_name": "Database outage",
    "header": "Change CHG0030001 rolled back",
    "purpose": "Timeline of INC0012345",
}


@pytest.mark.spec("CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R004")
def test_the_channel_source_declares_one_reference_edge_the_contract_accepts() -> None:
    source = load_declaration("mattermost_mcp").source(SOURCE)
    (edge,) = source.edges
    assert (edge.contract, edge.role, edge.relationship, edge.target_field) == (
        "incident-timeline-link",
        "reference",
        "timelineOf",
        "incidentKeys",
    )
    assert (
        declaration_problem(
            edge.contract, edge.role, source.record_type, edge.relationship
        )
        is None
    )


@pytest.mark.spec("CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R004")
def test_only_texts_that_hold_an_incident_number_become_incident_keys() -> None:
    assert incident_keys(CHANNEL) == [
        "inc0012345-db-outage",
        "Change CHG0030001 rolled back",
        "Timeline of INC0012345",
    ]
    plain = {"id": "c2", "name": "town-square", "display_name": "Town Square"}
    assert with_link_keys([plain]) == [plain]
    assert with_link_keys({"channels": [CHANNEL]})["channels"][0]["incidentKeys"]
    assert with_link_keys({"status": "ok"}) == {"status": "ok"}


@pytest.mark.spec("CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R004")
def test_the_channel_list_call_adds_the_incident_keys(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        "mattermost_mcp.api.api_client_channels.Api.get_all_channels",
        lambda self, **kwargs: [CHANNEL],
    )
    (channel,) = Api.get_all_channels(object.__new__(Api))
    assert channel["incidentKeys"] == incident_keys(CHANNEL)


@pytest.mark.spec("CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R004")
def test_a_channel_references_the_shared_incident_and_change_key_nodes() -> None:
    report, entities, relationships = asyncio.run(
        sync_records("mattermost_mcp", SOURCE, [with_link_keys([CHANNEL])[0]])
    )
    assert report.state == "completed" and report.link_refusals == 0
    incident = "linkkey:incident-timeline-link:incident:INC0012345"
    change = "linkkey:incident-timeline-link:change:CHG0030001"
    assert {(r.source.id, r.relationship, r.target) for r in relationships} == {
        ("c1", "timelineOf", incident),
        ("c1", "timelineOf", change),
    }
    assert {e.id for e in entities if e.node_type == "LinkKey"} == {incident, change}


@pytest.mark.spec("CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R004")
def test_a_text_with_no_incident_number_refuses_its_edge_not_the_run() -> None:
    record = {"id": "c3", "name": "town-square", "incidentKeys": ["no number here"]}
    report, _entities, relationships = asyncio.run(
        sync_records("mattermost_mcp", SOURCE, [record, with_link_keys([CHANNEL])[0]])
    )
    assert report.state == "completed" and report.submitted == 2
    assert report.link_refusals == 1
    (sample,) = report.link_refusal_samples
    assert (sample.record_id, sample.code, sample.contract) == (
        "c3",
        "LINK_KEY_INVALID",
        "incident-timeline-link",
    )
    assert {r.source.id for r in relationships} == {"c1"}


@pytest.mark.spec("CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R004")
def test_the_served_resources_declaration_carries_the_edge() -> None:
    (edge,) = asyncio.run(served_edges("mattermost_mcp", SOURCE))
    assert (edge.contract, edge.role, edge.relationship) == (
        "incident-timeline-link",
        "reference",
        "timelineOf",
    )
