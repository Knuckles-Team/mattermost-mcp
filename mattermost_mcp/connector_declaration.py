"""What Mattermost provides to the core (SCION-CONNECTOR-CONTROL-R075.9).

Declared in typed code; the served ``connector://resources`` is derived from it.
"""

from __future__ import annotations

from scion_sdk.manifest.connector_declaration import (
    CapabilityClaim,
    ConnectorDeclaration,
    DashboardCard,
)

DECLARATION = ConnectorDeclaration(
    title="Mattermost",
    capabilities=(
        CapabilityClaim(id="messaging.post.mattermost", tool="mattermost_create_post", arguments={'channel': 'channel_id', 'text': 'message'}),
        CapabilityClaim(id="messaging", tool="mattermost_get_post"),
    ),
    dashboard=DashboardCard(widget_type="mattermost", name="Mattermost", category="Communication", icon="message-square", env_prefix="MATTERMOST"),
)
