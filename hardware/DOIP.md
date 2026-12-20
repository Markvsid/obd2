# Section 9 — DoIP Relay Bank, J102 Service Disconnect & Safe Activation (`doip.kicad_sch`)

**Reference designator range:** `1200–1299` (61 parts, zero overlaps with other sheets)  
**Primary relay:** Omron `G6K-2F-Y-DC5` (DPDT, 2 Form C, 5 V DC coil, 237 Ω nominal / 21.1 mA / 100 mW, ≤ 3 ms operate/release)  
**Verified `G6K-2F-Y-DC5` pin map (`buses:G6K_2F_Y_DC5`):** `1=COIL+`, `8=COIL-`, `3=COM1`, `2=NC1`, `4=NO1`, `6=COM2`, `7=NC2`, `5=NO2`.

---

## 1. Relay Assignment & Architecture

Six Omron `G6K-2F-Y-DC5` relays sit **before** the general OBD-II bus routing bank (`buses.kicad_sch`) and **between** the 100BASE-TX magnetics (`core.kicad_sch`) and service header `J102`.

| Ref | Coil Drive | Pole 1 (COM3 / NC2 / NO4) | Pole 2 (COM6 / NC7 / NO5) | Purpose |
|---|---|---|---|---|
| `K1200` | `COIL_EN_OPT1` = `DOIP_EN & ~DOIP_OPT` | `OBD3` / `ROUTE3` / `DOIP_V_RXP` | `OBD11` / `ROUTE11` / `DOIP_V_RXN` | ISO 13400-4 Option 1 vehicle RX pair |
| `K1201` | `COIL_EN_OPT2` = `DOIP_EN & DOIP_OPT` | `OBD1` / `ROUTE1` / `DOIP_V_RXP` | `OBD9` / `ROUTE9` / `DOIP_V_RXN` | ISO 13400-4 Option 2 vehicle RX pair |
| `K1202` | `DOIP_EN` | `OBD12` / `ROUTE12` / `DOIP_V_TXP` | `OBD13` / `ROUTE13` / `DOIP_V_TXN` | Vehicle TX pair (both options) |
| `K1203` | `DOIP_EN` | `OBD8` / `ROUTE8` / `DOIP_ACT_LINE` | `ETH_ACT_DET` / `SVC_ACT` / `ACT_DET_DOIP` | Activation pin 8 + sense mux |
| `K1204` | `DOIP_EN` | `ETH_TXP` / `SVC_TXP` / `DOIP_V_RXP` | `ETH_TXN` / `SVC_TXN` / `DOIP_V_RXN` | J102 service disconnect (tester TX) |
| `K1205` | `DOIP_EN` | `ETH_RXP` / `SVC_RXP` / `DOIP_V_TXP` | `ETH_RXN` / `SVC_RXN` / `DOIP_V_TXN` | J102 service disconnect (tester RX) |

- **Default unpowered / reset state (`DOIP_EN = 0`):** All relays de-energized (NC). `OBD{1,3,8,9,11,12,13}` bypass straight to `ROUTE{1,3,8,9,11,12,13}`, and `ETH_TXP/N`, `ETH_RXP/N`, `ETH_ACT_DET` connect to `SVC_TXP/N`, `SVC_RXP/N`, `SVC_ACT` (`J102`). Zero connection exists between the Ethernet magnetics and J1962 OBD pins.
- **Total simultaneous coil load (when `DOIP_EN = 1`):** 5 energized coils (`K1202–K1205` + one of `K1200/K1201`) ≈ **105.5 mA** on `+5V`. Local decoupling: `C1204` (10 µF) + `C1205` (100 nF).
- **Discrete MOSFET coil drivers (`Q1200–Q1205` = `2N7002`, `D1200–D1205` = `1N4148W`):** Chosen instead of a Darlington array (`ULN2803A`, `V_CE(sat) ≈ 0.85 V`) to keep coil voltage drop < 0.1 V and preserve hot-coil must-operate margin at +85 °C. Each gate has a 100 Ω series resistor (`R1202, R1204, ...`) and 100 kΩ fail-safe pulldown (`R1203, R1205, ...`) so relays release even if `+3V3` drops while `+5V` remains present.

---

## 2. Truth Table

Control signals from `U109` (3.3 V active HIGH) have local 10 kΩ pulldowns (`R1200` on `DOIP_EN`, `R1201` on `DOIP_OPT`, `R1220` on `ETH_ACT_EN`).

| `DOIP_EN` | `DOIP_OPT` | `ETH_ACT_EN` | Mode | Energized Relays | `OBD3/11` | `OBD1/9` | `OBD12/13` | `OBD8` | `J102` (`SVC_*`) | `VBAT_PROT` → `OBD8` Drive | `ETH_ACT_DET` Source |
|---:|---:|---:|---|---|---|---|---|---|---|---|---|
| **0** (default) | X | X | **Bypass / Service** | None | `ROUTE3/11` | `ROUTE1/9` | `ROUTE12/13` | `ROUTE8` | **Connected** to `ETH_*` | **OFF** (inhibited by `U1203` & `K1203`) | `SVC_ACT` (J102) |
| **1** | **0** | **0** | **DoIP Opt 1 (Listen/Sense)** | `K1200, K1202–K1205` | `ETH_TXP/N` (veh RX) | `ROUTE1/9` | `ETH_RXP/N` (veh TX) | `DOIP_ACT_LINE` | **Open / Disconnected** | **OFF** (`U1203 = 0`) | `ACT_DET_DOIP` (OBD8 sense) |
| **1** | **0** | **1** | **DoIP Opt 1 (Active Drive)** | `K1200, K1202–K1205` | `ETH_TXP/N` (veh RX) | `ROUTE1/9` | `ETH_RXP/N` (veh TX) | `DOIP_ACT_LINE` | **Open / Disconnected** | **ON** via `1 kΩ 1 W` | `ACT_DET_DOIP` (OBD8 sense) |
| **1** | **1** | **0** | **DoIP Opt 2 (Listen/Sense)** | `K1201, K1202–K1205` | `ROUTE3/11` | `ETH_TXP/N` (veh RX) | `ETH_RXP/N` (veh TX) | `DOIP_ACT_LINE` | **Open / Disconnected** | **OFF** (`U1203 = 0`) | `ACT_DET_DOIP` (OBD8 sense) |
| **1** | **1** | **1** | **DoIP Opt 2 (Active Drive)** | `K1201, K1202–K1205` | `ROUTE3/11` | `ETH_TXP/N` (veh RX) | `ETH_RXP/N` (veh TX) | `DOIP_ACT_LINE` | **Open / Disconnected** | **ON** via `1 kΩ 1 W` | `ACT_DET_DOIP` (OBD8 sense) |

> **Hardware Mutual Exclusion:** `U1200` (`SN74LVC1G04DBVR`) + `U1201`/`U1202` (`SN74LVC1G08DBVR`) ensure `COIL_EN_OPT1` and `COIL_EN_OPT2` can never both be HIGH simultaneously (`OBD3/11` can never bridge to `OBD1/9` in any settled state).  
> **Break-Before-Make Firmware Rule:** When switching `DOIP_OPT`, firmware **must** set `DOIP_EN = 0`, wait **≥ 10 ms** (G6K release time ≤ 3 ms), update `DOIP_OPT`, then re-assert `DOIP_EN = 1`. Changing `DOIP_OPT` live while `DOIP_EN = 1` could cause transient relay contact overlap during the ~3 ms switchover window.

---

## 3. Safe ISO 13400-4 Activation Circuit (`DOIP_ACT_LINE`)

- **Isolation:** `DOIP_ACT_LINE` reaches `OBD8` **only** when `K1203` is energized (`DOIP_EN = 1`).
- **Protection:** `D1206` (`SMBJ33CA`, bidirectional 600 W automotive TVS) clamps ESD and transients on `DOIP_ACT_LINE` to `GND`.
- **High-Side Drive (`DOIP_EN & ETH_ACT_EN`):** `U1203` (`SN74LVC1G08DBVR`) gates `ETH_ACT_EN` with `DOIP_EN` before driving `Q1206` (`2N7002`) → `R1223/R1224` (10 kΩ / 10 kΩ divider keeping `Q1207` `V_GS` at −6 V @ 12 V / −12 V @ 24 V) → `Q1207` (`BSS84`, −50 V PMOS) → `D1207` (`1N4148W` reverse-blocking diode) → `R1225` (`1 kΩ`, 1 W, 2512 current-limit resistor). A continuous short to GND draws ~12 mA @ 12 V (0.14 W) or ~24 mA @ 24 V (0.58 W), safely within the 1 W rating.
- **Activation Sense (`ACT_DET_DOIP` → `ETH_ACT_DET`):** `R1226/R1227` (15 kΩ / 2.7 kΩ divider, ~4.3 V turn-on threshold) + `D1208` (`1N4148W` negative-transient clamp) drives `Q1208` (`MMBT3904`) → `Q1209` (`BSS84`) with `R1229` (10 kΩ pulldown) to output **0 V / +5.0 V** logic on `ACT_DET_DOIP`.
  - **Cross-sheet match with `core.kicad_sch`:** `ETH_ACT_DET` feeds `R198` (10 kΩ series) + `R199` (10 kΩ pulldown) + `D183` (`PESD3V3`) → `ETH_ACT_DET_MCU`, yielding **0 V / +2.50 V** at the STM32H7 pin (above `V_IH = 2.31 V` at `VDD = 3.3 V`, below `PESD3V3` 3.3 V standoff). *Note: 3.3 V logic on `ETH_ACT_DET` would only produce 1.65 V at the MCU.*

---

## Integration

U109 P11 drives DOIP_REQ. U2605 qualifies it with RUN_OK to produce DOIP_EN. U109 P12 selects DOIP_OPT. P00 controls ETH_ACT_EN. In service mode J102 remains referenced to vehicle GND. Limit its detection input to 0–5 V. Keep activation off when idle. The coil decoder enforces stable logic states only. Changes in option require a disabled interval with measured contact release margin.

## Unresolved Items & Production Notes

1. **Signal integrity / 100 Ω differential routing:** Relay insertion loss, stub length (`K1200/K1201` shared `DOIP_V_RXP/N` branch), and return loss must be validated on PCB for IEEE 802.3u 100BASE-TX compliance.
2. D1209, D1210, D2400 and D2401 use ground-referenced ESD2CANFD36-Q1 arrays. Verify cumulative capacitance, clamping and cable fault isolation.
3. **Automotive qualification (−40 to +85 °C):** Substitute AEC-Q100/Q101 equivalents for `2N7002`, `BSS84`, `MMBT3904`, `1N4148W`, `SN74LVC1G04DBVR`, `SN74LVC1G08DBVR`, and prototype `LAN8742A` before production.
4. **Activation resistor & threshold tuning:** `R1225 = 1 kΩ 1 W` (12 mA @ 12 V) and `R1226/R1227` (~4.3 V threshold) are provisional defaults; verify against target OEM ISO 13400-4 activation line pull-down impedance and wake-up current specs (some OEMs expect 510 Ω or 2.7 kΩ–4.7 kΩ).
5. Single-pair links use the [onboard switch and PHY](SWITCH.md).
6. **Optional TX/RX polarity note:** `ETH_TXP/N` routes to `OBD3/11` (Opt 1) or `OBD1/9` (Opt 2) and `ETH_RXP/N` routes to `OBD12/13`. Verify OEM cable polarity / MDI-X behavior during bench bring-up.
7. **Relay coil transient/temperature margin:** Verify `G6K-2F-Y-DC5` hot-coil pick-up voltage at +85 °C with actual `+5V` rail tolerance and `Q1200–Q1205` `V_DS(on)` (at 3.3 V gate drive, a lower-`V_GS(th)` logic-level MOSFET such as `DMN2075U` or AEC-Q101 equivalent gives extra margin over `2N7002`).
