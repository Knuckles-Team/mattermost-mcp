"""The incident keys a channel record carries for the incident timeline link.

A channel is the timeline of an incident (or change) when its name, display
name, header or purpose carries the record number. The contract reads the
number out of the text and normalizes it; this module only collects the
candidate texts that hold one, so an ordinary channel adds no refusals to the
sync report.
"""

from __future__ import annotations

from typing import Any

from scion_sdk.links import LinkContractError, get_contract, normalize_key

CONTRACT = "incident-timeline-link"
INCIDENT_KEYS_FIELD = "incidentKeys"
_TEXT_FIELDS = ("name", "display_name", "header", "purpose")


def incident_keys(channel: dict[str, Any]) -> list[str]:
    """The texts of ``channel`` that hold an incident or change number, once each."""
    contract = get_contract(CONTRACT)
    found: list[str] = []
    for field in _TEXT_FIELDS:
        text = channel.get(field)
        if not isinstance(text, str) or not text.strip() or text in found:
            continue
        try:
            normalize_key(contract, text)
        except LinkContractError:
            continue
        found.append(text)
    return found


def with_link_keys(result: Any) -> Any:
    """``result`` with the incident keys added to each channel it lists.

    A channel list is either a bare list or an object holding it under
    ``channels``; anything else is returned unchanged.
    """
    if isinstance(result, list):
        return [_with_keys(item) for item in result]
    if isinstance(result, dict) and isinstance(result.get("channels"), list):
        return {**result, "channels": [_with_keys(c) for c in result["channels"]]}
    return result


def _with_keys(channel: Any) -> Any:
    if not isinstance(channel, dict):
        return channel
    keys = incident_keys(channel)
    return {**channel, INCIDENT_KEYS_FIELD: keys} if keys else channel
