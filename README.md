# Arctic Spa for Home Assistant

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-41BDF5.svg)](https://github.com/hacs/integration)

Local control of an Arctic Spas hot tub running the current YOC 3.x firmware. It
talks straight to the spa over its WebSocket API on your LAN, so there is no
cloud account, no CloudKit, and no dependency on the internet being up.

## Firmware note

Around firmware 3.1.x, Arctic Spas dropped the old BlueFalls/Yoctub protocol
(UDP discovery on 12122, protobuf over TCP on 12121) and switched to a JSON
WebSocket API on port 8765. That is the same API the spa's built-in web page
(the "Customer Portal" at `http://<spa-ip>/`) uses. This integration speaks that
newer API. If your spa is still on 1.x or 2.x firmware, use the older `1.x`
release of this integration instead.

## Requirements

- An Arctic Spas hot tub on firmware YOC 3.x or newer. Quick way to check: open
  `http://<spa-ip>/` in a browser. If you get a web control page showing a live
  temperature, you are on the new firmware.
- The spa reachable on your network on TCP port 8765.
- Home Assistant 2024.5 or newer.

There is nothing extra to install. The integration talks over aiohttp, which
already ships with Home Assistant.

## What you get

Entities are only created for hardware the spa actually reports, so you will not
see a blower control if you do not have a blower.

- Climate: water temperature, using the spa's own minimum and maximum limits,
  with a live heating or idle indicator.
- Switches: lights, pumps 2 through 5, blowers, filter boost, SpaBoy boost,
  Onzen, bubbles (SDS), YESS, fogger, and "stop filtering above setpoint + 3".
- Selects: pump 1 speed, blower speed, light pattern, chlorine level, and filter
  replacement frequency.
- Numbers: filter frequency and duration, chlorine (ORP) target, pH target, and
  SpaBoy hours per day.
- Light: RGB cabinet lights with brightness. Off by default; turn it on if you
  want color control alongside the plain lights switch.
- Buttons: pH boost, ozone peak 1 and 2, and system reset.
- Dates: an installed date per filter cartridge that resets itself when you swap
  a cartridge, which it notices from the cartridge's RFID tag.
- Sensors: water, target, and heater temperature, heat cycle, heater and filter
  status, power and cumulative energy, current draw, pH, ORP, pH and ORP status
  bands, SpaBoy cell temperature, voltages, currents and life, firmware
  versions, serial number, and error and alarm text.
- Binary sensors: heater active, connection state, filter boost, economy, ozone,
  fan, per-pump and per-blower running, filter installed, error, and alarm.

## Installing

### HACS

1. In HACS, open the three-dot menu and choose Custom repositories.
2. Add `https://github.com/riversen/arctic_spa` as an Integration.
3. Install Arctic Spa, then restart Home Assistant.

### Manually

Copy `custom_components/arctic_spa/` into your Home Assistant
`config/custom_components/` folder and restart.

## Setting it up

1. Go to Settings, then Devices & Services, and add the Arctic Spa integration.
2. Enter the spa's local IP address.
3. Pick a temperature display unit, and an entity name prefix if you want one.

While you are in the router, give the spa a fixed address. The integration
connects by IP, so a DHCP reservation keeps it from wandering off after a lease
renewal.

## How it talks to the spa

The client opens `ws://<spa-ip>:8765/` and sends `{"query": 0}` to ask for a
full state dump. After that the spa streams JSON frames shaped like
`{"topic": "live", "data": {...}}` about twice a second. The topics are `live`,
`sett`, `const`, `error`, `status`, and `update-status`. Commands go back on the
same socket as plain JSON, for example `{"setTSP": 102}` to set the temperature
or `{"P1next": 1}` to move pump 1 to its next speed.

If the connection drops, the client backs off (5, 10, 30, 60, then 120 seconds)
and reconnects, and it forces a reconnect if it has not heard anything for 90
seconds. Entities go unavailable while the link is down, apart from the Connected
sensor, which is the one thing you want to still be able to read at that point.

## If something is not working

- It will not connect. Open `http://<spa-ip>/` in a browser. If the portal loads
  and shows a temperature, the WebSocket API is up, so check that nothing between
  Home Assistant and the spa is blocking TCP 8765.
- The official app says the spa is disconnected. That is a cloud-side status and
  is separate from this integration. After a firmware update the spa sometimes
  needs re-registering through the official app's Bluetooth setup flow. Local
  control on 8765 works either way.
- An accessory you own is missing. Entities are gated on the spa's config flags,
  which arrive with the first settings frame shortly after connecting. Reload the
  integration if something did not show up.

## Where this came from

The protocol was worked out from the spa's own Customer Portal. The 3.x WebSocket
support builds on two community integrations,
[rgerrans/arctic_spa](https://github.com/rgerrans/arctic_spa) and
[jkol/ha-arctic-spas](https://github.com/jkol/ha-arctic-spas).

## License

MIT
