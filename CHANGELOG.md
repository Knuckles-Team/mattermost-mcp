# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [2.6.1] - 2026-12-22

### Fixed
- The package installs only its own module. Earlier wheels also installed top-level `tests` and `scripts` folders.
- `mattermost_get_groups_associated_to_channels_by_team` and `mattermost_get_saml_metadata_from_idp` return the server's values. Both replies were always empty.
- `mattermost_get_c_f_flag_config` has the reviewer rule and the notification flags.

### Security
- The slash command reads, the logs, the support packet, the exports, job results and compliance reports need confirmation.
- Team reads withhold the invite id.

## [2.4.11] - 2026-12-03

### Changed
- Require scion-sdk 0.14.2, which no longer redacts team and channel display names.

## [2.4.10] - 2026-12-03

### Changed
- Require scion-sdk 0.14.1. The server starts under the SDK's served-security profile and its owner-approval check.

## [2.4.9] - 2026-11-06

### Changed
- Surface backfill: typed rewrite_message input, 17 business tool-use contracts and one per remaining tool, operator and two business-role prompts, six API area skills, task skills rewritten for the typed tools, scion-sdk 0.9

## [2.4.8] - 2026-10-30

### Changed
- Require `scion-sdk>=0.6.4,<0.7.0`; `uv.lock` relocked.

## [2.4.5] - 2026-10-23

### Changed
- Requires `agent-connector-sdk>=0.4.1`; data sources are declared in code (`connector_sources`).

## [0.15.0] - 2026-05-25
### Added
- Initial dynamic facade API client implementation.
- FastMCP server entry points and modular tools.
- Rich documentation templates, including standardized environment configuration.
- Complete test suite validating startup and facade execution.
- Standardized MIT License.
