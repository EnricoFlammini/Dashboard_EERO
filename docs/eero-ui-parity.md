# eero UI parity: feature tracker

Branch: `feat/eero-ui-parity`. Goal: surface eero-app / cloud-API features the dashboard does not show yet.
Sources: community reverse-engineered API references (eero-client routes, swamp-eero, erikh/eero, eero-go) and the live network object.

| # | Feature | API | Backend | UI | Notes |
|---|---|---|---|---|---|
| 1 | Per-node wired connections + LLDP topology | `eeros/{id}/connections` | todo | todo | port/LLDP already parsed in `mesh.py`; add a wiring view |
| 2 | Network + per-device transfer stats | `networks/{id}/transfer`, `devices/{mac}/transfer` | todo | todo | today only `data_usage` is used |
| 3 | Native settings toggles | `PUT networks/{id}/settings`, `PUT networks/{id}/dns` | **done** | **done** | Settings > Controls & Guests card; `GET/PUT /api/network/settings`; old `POST /advanced` was a stub that never wrote |
| 4 | DNS policies (ad/malware block, content filters) | `dns_policies`, `premium_dns` | - | - | eero Plus only |
| 5 | Block / unblock device | `blacklist` | - | - | |
| 6 | Thread / Matter status | `thread` | - | - | |
| 7 | Temporary flags (hide 5 GHz) | `temporary_flags/hide_5ghz` | - | - | |
| 8 | Routing table | `routing` | - | - | |
| 9 | Diagnostics trigger | `diagnostics`, `burst_reporters` | - | - | |
| 10 | Activity / insights, Wi-Fi password share | `activity`, `insights`, `password` | - | - | Plus-gated |
| 11 | Dynamic DNS, outage history | `ddns`, health/outages | - | - | |

## #3 details
Live network object carries: `upnp`, `band_steering`, `sqm`, `thread`, `wpa3`, `ipv6_upstream`, `dns.caching` (writable) and
`mlo_mode`, `power_saving`, `nat_port_randomization`, `is_bridge_mode`, `premium_status` (read-only).

**Unverified:** the PUT payload shapes (`{"upnp": true}` to `/settings`, `{"caching": true}` to `/dns`) come from community docs and
have not been exercised against a real network. Verify one toggle on the NAS before shipping the UI.
