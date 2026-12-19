# eero UI parity: feature tracker

Branch: `feat/eero-ui-parity` (from `1.8.0`, build 4).

## Goal
Show in the dashboard the eero-app / cloud-API features it does not surface yet, starting with the free-tier ones whose
data we already receive. Rules for this branch:
* Prefer data eero already returns (no new cloud calls, no extra polling) over new endpoints.
* Every UI string goes into all 9 locale catalogs; every feature gets unit tests and a demo-mode fixture.
* Writes to the live network are only enabled once the payload has been verified on a real network.
* Changelog (IT), release-notes summaries (EN/IT), README (EN/IT) and this tracker are updated with each feature.

Sources: community reverse-engineered API references (eero-client routes, swamp-eero, erikh/eero, eero-go) and the live network object.

## Status
| # | Feature | API | Backend | UI | Notes |
|---|---|---|---|---|---|
| 1 | Per-node wiring: ports, link, speed, eero/LLDP neighbours | `ethernet_status.statuses` on each eero (no extra call) | **done** | **done** | `app/services/eero/ports.py`; "Wiring & ports" card on the dashboard |
| 2 | Network + per-node data transfer | client counters (poller cache) | **done** | **done** | `app/services/eero/transfer.py`, `GET /api/network/transfer`; cloud `transfer` endpoint dropped (returns nothing useful) |
| 3 | Native settings toggles | `PUT networks/{id}/settings`, `PUT networks/{id}/dns` | **done** | **done** | `GET/PUT /api/network/settings`; card under Settings > Controls & Guests; old `POST /advanced` was a stub |
| 4 | DNS policies (ad/malware block, content filters) | `dns_policies`, `premium_dns` | dropped | dropped | endpoint returns 404 on a Plus network |
| 5 | Block / unblock device | `blacklist` | **already existed** | **already existed** | pause/block action in `devices.py` predates this branch; nothing to add |
| 6 | Thread / Matter status | `thread` | **done** | **done** | read-only card (`GET /api/network/thread`); secrets stripped server-side; toggle is in #3 |
| 7 | Temporary flags (hide 5 GHz) | `temporary_flags` | read-only done | read-only done | shown in the settings card; writing is not enabled until a payload is verified |
| 12 | Port forwards & DHCP reservations hub (issue #152) | existing `GET /api/devices/rules/forwards` | no change needed | **done** | card under Settings > Controls & Guests: search, counts, open device, delete with confirm; adding rules stays in the device modal |
| 8 | Routing table | `routing` | skipped | skipped | endpoint only aggregates reservations, port forwards and pinholes the dashboard already shows |
| 9 | Diagnostics trigger | `diagnostics`, `burst_reporters` | - | - | |
| 10 | Activity / insights, Wi-Fi password share | `activity`, `insights`, `password` | - | - | Plus-gated |
| 11 | Dynamic DNS, outage history | `ddns`, health/outages | DDNS read-only done | DDNS read-only done | outage history not started |

## Open verification (needs a real network)
* **#3 writes:** verified 2026-12-19 on a real network: `PUT networks/{id}/dns` and `GET .../dns` return 404, so DNS caching was dropped as a toggle and is shown read-only.
  `PUT networks/{id}/settings` returns 200 for a no-op body, and a real flip of `band_steering` (off, re-read, back on) round-tripped correctly on 2026-12-19. upnp/wpa3/sqm/thread/ipv6_upstream use the same route but are not individually verified.
* **Locales:** all new strings are in the 9 catalogs. The non-English wording was written by Claude and needs a native-speaker review.

## Details
**#1** eero returns per port: `hasCarrier`, `speed` (`P1000`...), `isWanPort`, `neighbor` (eero node and its port), `lldpInfo`
(system name/description, management IP, chassis/port ids), `poe`, `bandwidth_usage`, `port_flap_info`, `derated_reason`. Wireless nodes report no ports.

**#2** Download/upload follow the client perspective used elsewhere (`rx_bytes` = download). Counters are the ones eero reports for each client, so
they reset when eero resets them; per-node grouping uses `connected_eero_id`.

**#3** Writable: `upnp`, `band_steering`, `wpa3`, `sqm`, `thread`, `ipv6_upstream`. Read-only: `mlo_mode`, `power_saving`,
`nat_port_randomization`, `is_bridge_mode`, `dns_mode`, `dns_caching`, `premium_status`, `ddns`, `temporary_flags`, `backup_internet`.
