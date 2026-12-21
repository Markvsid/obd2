# SAE J2610 serial interface

U2200 at 0x27 controls the serial paths. See [pulse selection and protection](PROGRAM.md).

## 1. Signal Direction & Pin Mapping (ECU Perspective)

Per SAE J2610 (Section 5) and SAE J2534-1 v05.00 Table 3 conventions, **verify exact pin direction and voltage variants against the licensed SAE J2610 and J2534-1 v05.00 (Jan 2022) documents before fabrication or vehicle test**, as third-party summaries frequently swap "tester perspective" vs "ECU perspective" labels.

In this implementation (matching the integration brief):

| J1962 Pin | Incoming Net | Bypass Return (NC Default) | SCI Function (ECU Perspective) | VCI Direction & Circuit |
|---:|---|---|---|---|
| **6** | `SCI6` | `P6_PASS` (`K2200.NC1`) | Engine/Trans **ECU Rx** | **VCI TX** — open-drain low-side sink (`SCI_TX_BUS`) |
| **9** | `SCI9` | `P9_PASS` (`K2201.NC1`) | Engine/Trans **ECU Rx** | **VCI TX** — open-drain low-side sink (`SCI_TX_BUS`) |
| **12** | `SCI12` | `P12_PASS` (`K2202.NC1`) | Engine/Trans **ECU Rx** | **VCI TX** — open-drain low-side sink (`SCI_TX_BUS`) |
| **14** | `SCI14` | `P14_PASS` (`K2203.NC1`) | Engine/Trans **ECU Rx** | **VCI TX** — open-drain low-side sink (`SCI_TX_BUS`) |
| **7** | `SCI7` *(via `K667` last contact)* | *(K667 NC is open)* | Engine/Trans **ECU Tx** | **VCI RX** — `TLV9022DR` comparator (`SCI_RX_BUS`) |
| **15** | `SCI15` | `P15_PASS` (`K2204.NC1` → `K905`) | Engine/Trans **ECU Tx** / J2534 `SHORT_TO_GROUND` | **VCI RX** — `TLV9022DR` comparator (`SCI_RX_BUS`) |

---

## 2. Full-Duplex Data Path & Electrical Design

### TX Driver (MCU `SCI_TX` → `SCI_TX_BUS` → OBD 6/9/12/14)
- U2202 inverts the serial data. U2203 gates it with SCI_DRIVE_OK. A pulse request suppresses the ground driver until the recovery delay expires.
- `SCI_TX = 1` (idle), MCU Hi-Z, or `SCI_ALLOW = 0` → `Q2200` **OFF (Hi-Z)**.
- `SCI_TX = 0` AND `SCI_DRIVE_OK = 1` → `Q2200` **ON** (pulls selected ECU Rx pin LOW).
- **Protection:** `R2219` (100 Ω, 0805) + `D2200` (`BAT46W`, 100 V reverse-blocking Schottky) + `D2201` (`SMBJ33CA` TVS). TX relies on the ECU's internal pull-up bias (5 V or 12 V per Chrysler SCI practice).

### RX Comparator (`SCI_RX_BUS` ← OBD 7/15 → MCU `SCI_RX`)
- `R2220` (100 kΩ to `+5V`) holds the internal `SCI_RX_BUS` node idle HIGH whenever relays are open.
- **Divider & clamp:** `R2221` (47 kΩ) / `R2222` (22 kΩ) ratio `0.3188`, `C2210` (100 pF filter), `D2202` (`BAT54S` clamp to `GND` / `+3V3`).
- **Threshold:** `U2209` (`TLV9022DR`, unit 2 monitors the Q2200 shunt). `R2223` (24 kΩ) / `R2224` (7.5 kΩ) gives `V_REF = 0.786 V` → **`V_TH ≈ 2.46 V`** at the bus (compatible with both 5 V and 12 V SCI levels). `R2226` (470 kΩ) feedback adds `~0.32 V` bus hysteresis. `R2225` (10 kΩ PU to `+3V3`) + `R2227` (33 Ω series) → `SCI_RX`.
- **Switchable RX pull-up (OFF by default):** `K2209` (`IM03GR`) selects `+5V` (NC default) or `LEG_12V` (NO) onto `SCI_PU_RAIL`. `U2207` (`SN74LVC1G08DBVR`) gates `SCI_PU_EN = EXP_PU_EN & SCI_ALLOW`. `Q2204` (`2N7002`) → `Q2203` (`BSS84`, −50 V P-FET with `D2207` `BZX84C10` 10 V `V_GS` clamp) → `D2203` (`BAT46W` 100 V reverse-block preventing 20 V backfeed into `+5V`) → `R2231` (1 kΩ, 0805) → `SCI_RX_BUS`. **Keep `EXP_PU_EN = 0` when pin 15 grounding is active.**

---

## 3. Hardware Interlocks & Pin 15 Grounding Isolation

U2209B compares R2508 (10 Ω) against 201 mV. An overload clears U2510 via U2901. U2511 requires SCI_OK and SCI_ALLOW for transmission. Read PA10 and cycle SCI_ALLOW only after clearing the fault.

### Active-HIGH Inhibit Chain
- `U2204` (`SN74LVC1G32DBVR`): `SCI_INHIBIT = SCI_BLOCK | ROUTE_OFF` (local backup 100 kΩ PDs `R2211`/`R2212`).
- `U2205` (`SN74LVC1G04DBVR`): `SCI_INHIBIT_N = ~SCI_INHIBIT`.
- `U2206` (`SN74LVC1G08DBVR`): `SCI_ALLOW = EXP_SCI_EN & SCI_INHIBIT_N` (`R2210` 10 kΩ PD).
- When `SCI_BLOCK = 1`, `ROUTE_OFF = 1`, or `EXP_SCI_EN = 0`:
  1. `Q2202` (`2N7002`) / `Q2201` (`AO3401A`) **cuts `SCI_5V_COIL` to 0 V**, de-energizing all 10 relays (`K2200–K2209`).
  2. `U2203` disables `Q2200` (TX open-drain Hi-Z).
  3. `U2207` disables `Q2203` (RX pull-up OFF).

### Exclusive Routing & Pin 15 Isolation (`K2200–K2208`)
- **All 5 bypasses (`K2200–K2204`)** route `SCIx` (`COM1`, pin 3) → `Px_PASS` (`NC1`, pin 2) when unenergized.
- **TX 4:1 exclusive contact tree (`K2206–K2208`):**
  - `K2206`: `SCI_TX_BUS` → `TX_GRP_A` (NC) / `TX_GRP_B` (NO), coil `RLY_GRP_B_N` ← `U2208` (`EXP_TX12_SEL | EXP_TX14_SEL`).
  - `K2207`: `TX_GRP_A` → `SCI6_TAP` (NC) / `SCI9_TAP` (NO), coil `RLY_TX9B_N` driven by Q2205 from the same request as K2201.
  - `K2208`: `TX_GRP_B` → `SCI12_TAP` (NC) / `SCI14_TAP` (NO), coil `RLY_TX14B_N` driven by Q2206 from the same request as K2203.
- **RX 2:1 exclusive mux (`K2204` + `K2205`) with Pole-2 cross-coupled coil mutex:**
  - `K2204`: `COM1(3)=SCI15`, `NC1(2)=P15_PASS` (to `K905`), `NO1(4)=SCI15_TAP`; `COM2(6)=SCI_5V_COIL`, `NC2(7)=K2205_COIL_P`.
  - `K2205`: `COM1(3)=SCI_RX_BUS`, `NC1(2)=SCI15_TAP`, `NO1(4)=SCI7`; `COM2(6)=SCI_5V_COIL`, `NC2(7)=K2204_COIL_P`.
  - Local `1N4148W` flyback diodes `D2204`/`D2205` protect the cross-interlocked coils when Pole-2 NC opens.
- See the integrated contact checks in check.py. Validate contact bounce, flyback and stuck contacts separately.
  - `SCI_TX_BUS` reaches **at most one** of `{SCI6, SCI9, SCI12, SCI14}`.
  - `SCI_RX_BUS` reaches **at most one** of `{SCI7, SCI15}`.
  - `P15_PASS` (pin 15 grounding path) **cannot** reach `SCI7`, `SCI_RX_BUS`, `SCI_TX_BUS`, or any of `SCI6/9/12/14`.
  - `SCI15` and `SCI7` are **never** connected together.
  - All 6 nominal routes (`TX6`, `TX9`, `TX12`, `TX14`, `RX7`, `RX15`) verified.

---

## 4. Expander Bit Allocation (`U2200` — `TCA9535PWR`, `0x27`)

All Port 0 bits (`P00–P07`) and `P10` have **10 kΩ pull-downs (`R2201–R2209`)** to `GND`. TI datasheet pinout verified (`2=A1`, `3=A2`, `21=A0`, all tied to `+3V3`).

| Bit | Pin | Net | Dir | Function |
|---|---:|---|---|---|
| `P00` | 4 | `EXP_SCI_EN` | Out | Master SCI enable (gated by `~SCI_BLOCK & ~ROUTE_OFF`) |
| `P01` | 5 | `EXP_TX6_SEL` | Out | Select `SCI6` on `SCI_TX_BUS` (`K2200`) |
| `P02` | 6 | `EXP_TX9_SEL` | Out | Select `SCI9` on `SCI_TX_BUS` (`K2201` + `K2207`) |
| `P03` | 7 | `EXP_TX12_SEL` | Out | Select `SCI12` on `SCI_TX_BUS` (`K2202` + `K2206`) |
| `P04` | 8 | `EXP_TX14_SEL` | Out | Select `SCI14` on `SCI_TX_BUS` (`K2203` + `K2206` + `K2208`) |
| `P05` | 9 | `EXP_RX7_SEL` | Out | Select `SCI7` on `SCI_RX_BUS` (`K2205`) |
| `P06` | 10 | `EXP_RX15_SEL` | Out | Select `SCI15` on `SCI_RX_BUS` (`K2204`; breaks `P15_PASS`) |
| `P07` | 11 | `EXP_PU_SEL` | Out | RX pull-up rail (`0` = `+5V`, `1` = `LEG_12V` via `K2209`) |
| `P10` | 13 | `EXP_PU_EN` | Out | Enable switchable RX pull-up (gated by `SCI_ALLOW`) |
| `P11` | 14 | `PROG_ARM` | In | Monitor programming permission |
| `P12` | 15 | `ROUTE_OFF` | In | Monitor active-HIGH routing inhibit |
| `P13` | 16 | `SCI_ALLOW` | In | Monitor hardware interlock permit |
| `P14–P17` | 17–20 | `NC` | — | Spare |

---


SCI_BLOCK is asserted during ordinary programming and grounding. The preselected flash branch uses separate hardware permission. K652 pins 2 and 7 feed SCI6 and SCI14 directly when K650 and K652 are released. Verify logic thresholds, ECU pull-ups, line capacitance, resistor pulse ratings, discharge and fault recovery on a protected fixture.
