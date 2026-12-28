# HA Power Tools

**Your server. Your rules. Your Home Assistant.**

A small, local community integration for acknowledging selected administrative
warnings on self-managed Home Assistant systems.

## What it does

- Acknowledges the unsupported operating system and unsupported software
  repairs, if explicitly selected.
- Uses the existing Home Assistant repair registry, without editing storage files.
- Leaves critical, fixable and unrelated repairs untouched.
- Requires no additional containers, network connections, credentials or YAML.

Installation alone changes nothing. The default mode is `report` (no writes).

## Installation

<!-- ha-marketplace:exclude-start -->
[![Open in Home Assistant Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=mdiazgoncalves&repository=ha-power-tools&category=integration)

In Home Assistant 2026.11 or later:

1. Open Settings → Marketplace → Browse → Add from link.
2. Enter `https://github.com/mdiazgoncalves/ha-power-tools`.
3. Install HA Power Tools and restart Home Assistant.
4. Open Settings → Devices & services → Add integration → HA Power Tools.
<!-- ha-marketplace:exclude-end -->

## Configuration

Open HA Power Tools in Settings → Devices & services and choose Configure.
Select the desired warnings and a mode:

- **report**: no changes (default). Previously dismissed repairs stay dismissed.
- **dismiss**: acknowledge selected warnings immediately and every five minutes.
- **restore**: remove the acknowledgement from the selected warnings immediately
  and every five minutes, including manually acknowledged warnings.

To restore normal behaviour, select the same warnings, use restore, then
switch back to report or remove the integration. Removing the integration
alone does not undo persisted acknowledgements. Inactive or absent repairs
are not altered; use restore again when they become active.

## Scope and limitations

This integration is NOT a Supervisor health-check bypass. It does not change
the supported/healthy system status or unlock blocked updates. It does not
remove Watchtower, modify Docker, change Home Assistant source code or suppress
security and critical health repairs. Other unsupported banners may remain.

It relies on Home Assistant's internal issue registry API, which can change
between releases. The initial prototype has local unit tests but has not yet
been tested on a running Home Assistant installation. Use a test instance first.

## Development

```sh
python -m unittest discover -s tests -v
```

GitHub validation workflows are provided for Marketplace and hassfest checks.

License: GPL-3.0-only.
