"""CONCEPT:AU-ECO.messaging.native-backend-abstraction Unified ecosystem initialization dynamic check."""

import importlib
import inspect
from typing import Any

from scion_sdk.connector_identity import connector_version

__version__ = connector_version("mattermost_mcp")
__all__: list[str] = []

CORE_MODULES = ["mattermost_mcp.api_client"]
OPTIONAL_MODULES = {
    "mattermost_mcp.mcp_server": "mcp",
}


def _expose_members(module):
    for name, obj in inspect.getmembers(module):
        if (inspect.isclass(obj) or inspect.isfunction(obj)) and not name.startswith(
            "_"
        ):
            globals()[name] = obj
            if name not in __all__:
                __all__.append(name)


for module_name in CORE_MODULES:
    module = importlib.import_module(module_name)
    _expose_members(module)

_loaded_optional_modules: dict[str, Any] = {}


def _import_module_safely(module_name: str):
    try:
        return importlib.import_module(module_name)
    except ImportError:
        return None


_AVAILABILITY_MARKERS = {
    "_MCP_AVAILABLE": "mcp_server",
}


def _optional_module_available(marker_substring: str) -> bool:
    module_name = next((k for k in OPTIONAL_MODULES if marker_substring in k), None)
    if module_name is None:
        return False
    return _import_module_safely(module_name) is not None


def _ensure_optional_module_loaded(module_name: str):
    if module_name not in _loaded_optional_modules:
        module = _import_module_safely(module_name)
        if module is not None:
            _loaded_optional_modules[module_name] = module
            _expose_members(module)
    return _loaded_optional_modules.get(module_name)


def _find_optional_attr(name: str) -> Any:
    for module_name in OPTIONAL_MODULES:
        module = _ensure_optional_module_loaded(module_name)
        if module is not None and hasattr(module, name):
            return getattr(module, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def __getattr__(name: str) -> Any:
    marker_substring = _AVAILABILITY_MARKERS.get(name)
    if marker_substring is not None:
        return _optional_module_available(marker_substring)
    return _find_optional_attr(name)


def __dir__() -> list[str]:
    return sorted(list(globals().keys()) + __all__)


from scion_sdk.connector import Connector
from scion_sdk.connector_hooks import RegistrationContext


def _register_legacy_surface(context: RegistrationContext) -> None:
    from mattermost_mcp.mcp_server import register_server_surface

    register_server_surface(context.server)


connector = Connector(
    instructions="Mattermost MCP MCP Server - Managed dynamic operations.",
    extra_registrations=(_register_legacy_surface,),
)

# The served-effect mechanism (CONN-MATTERMOST-MCP-CONNECTOR-CONTENT-R005)
# is part of the package's import surface: importing this package declares
# every tool effect and wires the closed output models before any scanner,
# registration or test can observe the generated client classes.
from mattermost_mcp import tool_effects as tool_effects
