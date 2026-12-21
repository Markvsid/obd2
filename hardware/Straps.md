# LAN9374 (`U1600`) & DP83TG720S-Q1 (`U1800`) Straps and RGMII Delay Audit

**Current status (reconciled against `hardware/audit/Components.csv`):** All immediate electrical/BOM changes from the initial review are **implemented**: `R1820–R1825` (`22 Ω`, 0402, `DNP=0`) provide source damping on `U1800 → U1600` RGMII RX (`PHY_RGM_RX* ↔ RGM_RX*`), `R1805`/`R1806` (`2.49 kΩ`, 0603, `DNP=0`) stay on the `U1800` pin side, `R1719` is marked **`DNP=1`**, and `R1718`, `R1698`, and `R1905` (`DNP=1`) are in their recommended states. **Hold PCB release** only for the remaining manufacturer checks gated behind Microchip's Secure Documents Extranet (`LAN9372_3_4` Data Sheet, `AN4005`, `EVB-LAN9372/3/4` schematics) and schematic text cleanups not visible in `Components.csv`.

**Scope note:** Re-checked public Microchip/driver sources for the open strap and reset-default items; no open vendor source discloses exact `LAN9372_3_4` binary strap tables, `U1600` reset-state RX pin pulls, or an authoritative `REG_PORT_XMII_CTRL_1` reset-default table. Only `Straps.md` was updated; no schematic or git changes were made.

**Related docs:** [SWITCH.md](SWITCH.md) · [ETH_AUDIT.md](ETH_AUDIT.md) · [AUDIT.md](AUDIT.md)

---

## 1. Executive Summary

| Priority | Area | Status in Current `Components.csv` | Action / Gate |
|---|---|---|---|
| **Done** | `U1800 → U1600` `RGM_RX*` damping | **Implemented (`DNP=0`):** `R1820–R1825` (`RC0402FR-0722RL`, `22 Ω`, 0402) sit between `PHY_RGM_RX*` (`U1800` pins `23–27`, `15`) and `RGM_RX*` (`U1600` pins `71–72`, `75–78`). `R1805`/`R1806` (`2.49 kΩ` PU) remain on the `U1800` side (`PHY_RGM_RXD2`/`PHY_RGM_RXD1`). | Verify physical placement near `U1800` during PCB layout. |
| **Done** | `R1719` (`10 kΩ` PD on `U1600.53` `REFCLKO_2`) | **Implemented (`DNP=1`):** Pads retained; resistor unpopulated so 50 MHz `REFCLKO_2` is unloaded. | Retain pads until `LAN9372_3_4` DS confirms whether pin 53 is a strap input. |
| **Done** | `R1718` (`10 kΩ` PD on `U1600.52` `VPHY_ADD`) | **Fitted (`DNP=0`):** Sets `VPHY_ADD = 0`. Together with `R1700` (`CASCADE_ID = 0`), Microchip **KB #000015828 confirms** `VPHY = 1`, `Port 1 (T1 AFE0) = 2`. | Keep fitted. Confirm `R1718` field description in schematic (not in `Components.csv`). |
| **Done** | `R1698` (`10 kΩ` PD on `U1600.108` `TMS`) | **Fitted (`DNP=0`):** `GND ↔ SW_TMS`. Matches Microchip guidance to tie `TMS` low when JTAG is unused (`DS00003905A` p. 21). | Keep fitted — do **not** apply superseded pull-up recommendation from earlier `ETH_AUDIT.md`. |
| **Done** | `R1905` (dual `T1_CS` pull-up) | **Implemented (`DNP=1`):** Only `R1693` (`10 kΩ → +3V3`) is fitted on `T1_CS`. | None. |
| **High (SDE)** | `U1600` RGMII1 straps (`R1660–R1663`), RMII2 straps (`R1680–R1683`), `SDO/SWITCH_EN` (`R1694`), `LED_2/IBA_DIS` (`R1702`), `CASCADE_EN` (`R1701`) | Wiring unchanged in `Components.csv`. **Exact binary encodings and reset-default polarities remain unverified in open docs** — full `LAN9372_3_4` DS and `AN4005` require myMicrochip SDE access. | Verify every **UNVERIFIED (SDE)** row in §3 against official `LAN9372_3_4` DS before fab. Do not release bare-board Gerbers on assumed bit tables. |
| **High (SDE)** | `U1600` ↔ `U1800` RGMII1 delays | `U1800` is **verified** strapped `MAC[2:0] = 110` (**TX + RX Shift**). `U1600` hardware reset default of `REG_PORT_XMII_CTRL_1` (`0x0301` base) `PORT_RGMII_ID_IG_ENABLE` / `EG_ENABLE` is **not** confirmed by an open primary register table (only informal summaries; treat as **UNVERIFIED (SDE)**). | Keep traces length-matched (zero serpentine skew). Confirm reset default in SDE datasheet; explicitly set `IG_ENABLE = 0`, `EG_ENABLE = 0` in firmware after reset (§5). |
| **Low (Schematic text)** | `R1691` description & stale schematic notes | `R1691` wiring (`GND ↔ T1_RST_N`, `DNP=0`) is confirmed in `Components.csv`; field descriptions and schematic text notes (`switch.kicad_sch`, `gigabit.kicad_sch`) are **not** exported in `Components.csv`. | Verify/update stale text labels directly in `.kicad_sch` during next cleanup. |
| **Info** | `U1600` firmware bring-up gotchas | Microchip KB articles reveal **mandatory** startup sequence items beyond straps: `APB_PHY_REG_BLK` via MDIO (KB #000016955), `VPHY_DISABLE` / `RGMII_RX_STS_EN` for 1 Gbps RGMII, and Port 5/6 vs RGMII 2/1 numbering. | Incorporate §6 startup sequence into firmware requirements. |

---

## 2. Vendor Sources & Documentation Availability

> **Transparency note:** No verification is invented here. Where Microchip restricts a document behind the **myMicrochip Secure Documents Extranet (SDE)**, it is explicitly marked unavailable in open search results.

### 2.1 Microchip `LAN9374` (`U1600`)
- **Product page:** <https://www.microchip.com/en-us/product/LAN9374> (links to `LAN9372_3_4` Data Sheet; full PDF is SDE-gated, not openly indexed with strap tables).
- **Product Brief `DS00003905A` (public):** <https://ww1.microchip.com/downloads/aemDocuments/documents/UNG/ProductDocuments/ProductBrief/LAN9372-3-4-Product-Brief-00003905.pdf> (referenced in `SWITCH.md` and `switch.kicad_sch` for Table 3-3/3-4 pinout and p. 21 unused-JTAG `TMS` low).
- **EVB & Hardware Design Checklist status:**
  - **Standalone public `LAN9374 Hardware Design Checklist`:** **Not published** openly on Microchip's website (unlike older KSZ/LAN78xx parts). Microchip instead offers the complimentary **LANCheck® / MicroCHECK®** confidential review service via myMicrochip.
  - **`EVB-LAN9370` User's Guide (`DS50003123`):** Exists for the 5-port LAN9370 plug-in card (interface to SAM E70/V71 Xplained Ultra). No openly indexed `EVB-LAN9374` schematic PDF was found; LAN9372/3/4 EVB schematics and board files require myMicrochip/SDE.
- **Application notes (referenced by Microchip, full PDFs SDE-gated):**
  - **`AN4005`** — *LAN937x Register Definitions* (Microchip notes initial gaps supplemented by `AN4770` for LAN938x).
  - **`AN3744`** — *LAN937x AUTOSAR Driver Application Note*.
- **Official Microchip Knowledge Base articles (publicly indexed):**
  - **KB #000015828** — *LAN9374 Virtual PHY - PHY Address Mapping* (`CASCADE_ID`, `VPHY_ADD` → VPHY base address and Port 1–8 mapping; Port 5 = `RGMII 2`, Port 6 = `RGMII 1`).
  - **KB #000016031** — *Accessing LAN937x Registers over MDIO* (using VPHY indirect SMI access via register 31 bit 15).
  - **KB #000016955** — *LAN937x – Enabling SPI Access to PHY Registers* (`APB_PHY_REG_BLK` bit in `GLB_CONTROL0`, offset `0x07`, must be cleared/configured via MDIO at startup before PHY registers are accessible over SPI).
  - **KB #000015674** — *How to access RTOS User Guides for LAN9370–LAN9374* (via myMicrochip SDE).
  - **RGMII delay / mode / pin-direction KB articles:** Confirm MAC-only role (`TXD`/`TX_EN` outputs, `RXD`/`CRS_DV` inputs), coarse ~1.5–2.0 ns delays (`PORT XMII CONTROL 1` + `CONTROL 1`), fine DLL tuning (`PORT XMII CONTROL 4`/`5`, 7-bit ~56 ps/tap), and `RGMII_RX_STS_EN` (`PORT_XMII_CTL2`) / `VPHY_DISABLE` (`0x0214`) + VPHY Basic Status bit 8 vs bit 15 erratum for 1 Gbps RGMII.
- **Mainline Linux DSA driver (`drivers/net/dsa/microchip/lan937x_reg.h`, `lan937x_main.c` & `github.com/microchip-ung/lan937x_linux`):**
  - Confirms exact register offsets and bitfields:
    - `REG_PORT_XMII_CTRL_0` (`0x0300`)
    - `REG_PORT_XMII_CTRL_1` (`0x0301`): `BIT(6)` `PORT_MII_NOT_1GBIT`, `BIT(5)` `PORT_MII_SEL_EDGE`, `BIT(4)` `PORT_RGMII_ID_IG_ENABLE`, `BIT(3)` `PORT_RGMII_ID_EG_ENABLE`, `BIT(2)` `PORT_MII_MAC_MODE`, bits `[1:0]` `PORT_MII_SEL_M` (`0x0` = RGMII, `0x1` = RMII, `0x2` = MII)
    - `REG_PORT_XMII_CTRL_2` (`0x0302`): `BIT(0)` `PORT_RGMII_RX_STS_ENABLE`
    - `REG_PORT_XMII_CTRL_4` (`0x0304`): RX DLL tune (`PORT_TUNE_ADJ`, mask `0x3F80`)
    - `REG_PORT_XMII_CTRL_5` (`0x0306`): TX DLL tune + `BIT(15)` `PORT_DLL_RESET`
    - Note: per-port offset stride must be verified against `AN4005` (`0x1000` per port in `ksz_common` / `lan937x`, e.g., Port 6 = `0x6301`, Port 5 = `0x5301`).

### 2.2 Texas Instruments `DP83TG720S-Q1` (`U1800`)
- **Datasheet `SNLS604`:** <https://www.ti.com/lit/ds/symlink/dp83tg720s-q1.pdf>
  - Confirms `MAC[2:0]` (`RX_D[2:0]`, 2-level bootstrap: open/PD = `0`, `2.49 kΩ` PU = `1`): `000` SGMII, `100` RGMII Align, `101` TX Shift, `110` TX+RX Shift, `111` RX Shift.
  - Confirms `LED0` (`MS`: open = Slave, PU = Master), `LED1` (`AUTO`: open = Autonomous, `2.49 kΩ` PU = Managed).
  - Confirms `RX_CTRL`/`STRP_1` (3-level `PHYAD`, open/internal PD = `0x0`).
  - Confirms `RGMII_DELAY_CTRL` (`0x602`, reset `0x0000`): bit 1 `rx_clk_sel`, bit 0 `tx_clk_sel`; fine tuning in `0x430[7:4]` (RX) and `0x430[11:8]` (TX).
  - Notes `2.49 kΩ` recommended external pull-up (1% recommended for tight `1.8 V` VDDIO margins).
- **Application Report `SNLA371` (*DP83TG720: Configuring for Open Alliance Specification Compliance*) & `DP83TG720EVM-MC`:**
  - Table 2-1 baseline MDI components: `1 kΩ 1% 0.75 W` **2010** CM term, `100 nF 1% 100 V` DC blocking, `4.7 nF` CM cap, `100 kΩ 5% 0.125 W` **0805** ESD shunt. *(Netlist note: `R1800`/`R1801` are currently `1206` and `R1802` is `0603` — review package surge rating separately in `ETH_AUDIT.md`.)*

---

## 3. Actual Netlist Audit — `U1600` (`LAN9374T-I/ZMX`, `VCI:ZMX-128`)

Exported directly from `hardware/VCI.kicad_sch` on 2026-12-20. All strap resistors are `YAGEO RC0402FR-0710KL` (0402, 10 kΩ) unless noted.

| Pin | Symbol Name | Net | Fitted Resistor(s) | DNP Option(s) | Level | Intended Function | Vendor Verification Status |
|---:|---|---|---|---|---:|---|---|
| `47` | `TXD_2_3/RGMII2_SPEED` | `/T1 switch/SW_RMII_SPEED` | `R1680` (`10k → GND`) | `R1714` (`10k → +3V3`) | `0` | Port 5 / `RGMII 2` speed = 100 Mb/s | **UNVERIFIED (SDE)** — confirm in `LAN9372_3_4` DS |
| `48` | `TXD_2_2/MII2_PHY_MODE` | `/T1 switch/SW_RMII_PHY_MODE` | `R1681` (`10k → +3V3`) | `R1715` (`10k → GND`) | `1` | Port 5 / `RGMII 2` = PHY mode | **UNVERIFIED (SDE)** — note Microchip KB states xMII ports act as MAC; verify `MII2_PHY_MODE` bit polarity & clock direction in `LAN9372_3_4` DS |
| `49` | `TXD_2_1/RGMII2_MODE_1` | `/T1 switch/SW_RMII_RXD1` | `R1682` (`10k → +3V3`) | `R1716` (`10k → GND`) | `1` | Port 5 / `RGMII 2` mode bit 1 (RMII) | **UNVERIFIED (SDE)** — confirm `RGMII2_MODE[1:0] = 10` vs `REG_PORT_XMII_CTRL_1` encoding (`01` = RMII in register map!) |
| `50` | `TXD_2_0/RGMII2_MODE_0` | `/T1 switch/SW_RMII_RXD0` | `R1683` (`10k → GND`) | `R1717` (`10k → +3V3`) | `0` | Port 5 / `RGMII 2` mode bit 0 (RMII) | **UNVERIFIED (SDE)** — same caveat as pin 49 |
| `52` | `TX_EN_2/TX_CTL_2/VPHY_ADD` | `/T1 switch/SW_RMII_CRS_DV` | **`R1718` (`10k → GND`, FIT)** | — | `0` | `VPHY_ADD = 0` | **VERIFIED** (KB #000015828: with `CASCADE_ID = 0`, gives `VPHY = 1`, `Port 1 = 2`) |
| `53` | `TX_CLK_2/REFCLKO_2` | `/T1 switch/SW_RMII_REF_CLK` | — | **`R1719` (`10k → GND`, `DNP=1`)** | Hi-Z / unloaded | Optional strap pad (`RMII_REF_CLK`) | **DONE (DNP) / Confirm in SDE** — unpopulated so 50 MHz `REFCLKO_2` is unloaded; confirm in `LAN9372_3_4` DS whether pin 53 has a strap function |
| `63` | `TXD_1_3/RGMII1_SPEED` | `/T1 switch/SW_RGM_TXD3` | `R1662` (`10k → +3V3`) | `R1712` (`10k → GND`) | `1` | Port 6 / `RGMII 1` speed = 1000 Mb/s | **UNVERIFIED (SDE)** — confirm polarity vs pin 47 |
| `64` | `TXD_1_2/MII1_PHY_MODE` | `/T1 switch/SW_RGM_TXD2` | `R1663` (`10k → GND`) | `R1713` (`10k → +3V3`) | `0` | Port 6 / `RGMII 1` = MAC mode | **UNVERIFIED (SDE)** — confirm polarity vs pin 48 |
| `65` | `TXD_1_1/RGMII1_MODE_1` | `/T1 switch/SW_RGM_TXD1` | `R1661` (`10k → GND`) | `R1711` (`10k → +3V3`) | `0` | Port 6 / `RGMII 1` mode bit 1 (RGMII) | **UNVERIFIED (SDE)** — confirm whether `00` disables IBS / selects RGMII |
| `66` | `TXD_1_0/RGMII1_MODE_0` | `/T1 switch/SW_RGM_TXD0` | `R1660` (`10k → GND`) | `R1710` (`10k → +3V3`) | `0` | Port 6 / `RGMII 1` mode bit 0 (RGMII) | **UNVERIFIED (SDE)** — confirm whether `00` disables IBS / selects RGMII |
| `90` | `SDO/SWITCH_EN` | `SPI_MISO` | `R1694` (`10k → +3V3`) | — | `1` | `SWITCH_EN = 1` | **UNVERIFIED (SDE)** — confirm polarity. **Bus-contention check passed:** shared `MCP2518FD` CS pins all have external `10 kΩ` pull-ups (`U425`: `R106`/`R427`, `U435`: `R107`/`R437`, `U1101`: `R1110`, `U1102`: `R1116`), so all four CAN slaves tri-state `SDO` during reset. |
| `95` | `RESET_N` | `T1_RST_N` (`PF6`) | `R1691` (`10k → GND`), `C1692` (`100 nF`) | — | `0` | Hold in reset until firmware drives `PF6` high | **PASS** (note: `R1691` description still erroneously says `"RESET_N pull-up"`) |
| `97` | `LED_1` | `/T1 switch/SW_LED1` | `R1703` (`330 Ω`) → `D1601` (`150060VS75000`, `A→K→GND`) | `R1704` (`10k → +3V3`) | LED load | Port 1 Link/Act LED | **UNVERIFIED (SDE)** — confirm whether `LED_1` has a strap function and whether `D1601` anode-to-pin / cathode-to-GND matches active polarity |
| `98` | `LED_2/IBA_DIS` | `/T1 switch/SW_IBA_DIS` | `R1702` (`10k → +3V3`) | — | `1` | `IBA_DIS = 1` (disable in-band access) | **UNVERIFIED (SDE)** — confirm polarity |
| `107` | `TDI` | `/T1 switch/SW_TDI` | `R1697` (`10k → +3V3`) | — | `1` | Unused JTAG park | **UNVERIFIED (SDE)** — confirm in `LAN9372_3_4` DS |
| `108` | `TMS` | `/T1 switch/SW_TMS` | `R1698` (`10k → GND`) | — | `0` | Unused JTAG park | **VERIFIED** (Microchip LAN937x guidance & `DS00003905A` p. 21: tie `TMS` low when JTAG unused) |
| `109` | `TCK` | `/T1 switch/SW_TCK` | `R1699` (`10k → GND`) | — | `0` | Unused JTAG park | **UNVERIFIED (SDE)** — confirm in `LAN9372_3_4` DS |
| `112` | `CLKO_25M/CASCADE_ID` | `/T1 switch/SW_CASCADE_ID` | `R1700` (`10k → GND`) | — | `0` | `CASCADE_ID = 0` | **VERIFIED** (KB #000015828) |
| `113` | `CLK125/CASCADE_EN` | `/T1 switch/SW_CASCADE_EN` | `R1701` (`10k → GND`) | — | `0` | `CASCADE_EN = 0` (standalone) | **UNVERIFIED (SDE)** — confirm polarity |
| `127` | `WAKE_IN` | `/T1 switch/SW_WAKE_IN` | `R1696` (`10k → GND`) | — | `0` | Always awake (TC10 unused) | **UNVERIFIED (SDE)** — confirm active-high wake polarity |

### Other Relevant `U1600` Netlist Findings
- **Series resistors vs straps placement:** `R1650–R1655` (`22 Ω`, `SW_RGM_* ↔ RGM_*`) and `R1670–R1673` (`22 Ω`, `SW_RMII_* ↔ T1_RMII_*`) sit **outside** the strap resistors (`R1660–R1663`, `R1682–R1683`, `R1718–R1719` are all on the `U1600` pin side). This is the correct topology.
- **Unused RMII2 inputs:** `R1674` (`REFCLKI_2`), `R1675` (`RX_ER_2`), `R1676` (`RXD_2_2`), `R1677` (`RXD_2_3`) all have `10 kΩ → GND`. `R1903` (`47 kΩ → GND`) keeps `T1_RMII_TX_EN` (`RX_DV_2`) low when `U1901` is disabled.
- **Mux isolation during reset:** `R1901` (`10 kΩ → +3V3`) holds `MUX_OFF` (`U1900.15`/`U1901.15`) high by default, disconnecting `U1600` Port 2 from the STM32 during reset so the MCU cannot disturb `R1682`/`R1683`/`R1718`/`R1719`.
- **Dual CS pull-up resolved:** `R1905` (`10 kΩ → +3V3` on `T1_CS`) is already marked **`DNP`** in the current netlist; only `R1693` (`10 kΩ → +3V3`) is fitted.
- **Port 2 / `RGMII 2` strap-vs-register check:** Notice the schematic note claims `RGMII2_MODE[1:0] = 10` for RMII, whereas the register field in `REG_PORT_XMII_CTRL_1[1:0]` uses `0x0 = RGMII`, `0x1 = RMII`, `0x2 = MII`. Do **not** assume strap encoding matches register encoding — verify `R1682`/`R1683` directly in the gated `LAN9372_3_4` datasheet!
- **Unused pins left open:** `RX_ER_1` (pin 70 — Microchip confirms not required for RGMII), `LED_3..LED_10` (pins 83–86, 100–103), `TDO` (110), `WAKE_OUT` (126), `INH` (128). Leaving unused LED pins open is good practice to avoid idle pull-resistor leakage.

### Verified `LAN9374` Virtual PHY & Port Address Map (`CAS = 0`, `VPHY = 0`, KB #000015828)

| Switch Port | Interface | Internal Instance | MDIO PHY Address |
|---:|---|---|---:|
| — | Virtual PHY (VPHY) | — | **`1`** |
| **Port 1** | **100BASE-T1 (Active, `J1600`)** | T1 AFE0 | **`2`** |
| Port 2 | 100BASE-T1 (Unused) | T1 AFE1 | `3` |
| Port 3 | 100BASE-T1 (Unused) | T1 AFE3 | `5` |
| Port 4 | 100BASE-T1 (Unused) | T1 AFE5 | `7` |
| **Port 5** | **RMII (Active, STM32 mux)** | **RGMII 2** | N/A |
| **Port 6** | **RGMII (Active, `U1800`)** | **RGMII 1** | N/A |
| Port 7 | 100BASE-T1 (Unused) | T1 AFE4 | `6` |
| Port 8 | 100BASE-T1 (Unused) | T1 AFE2 | `4` |

*(No collision with `U1800` at address `0`: `U1600` uses `PF4/PF5` and `U1800` uses a separate bit-bang bus `PF7/PF8`.)*

---

## 4. Actual Netlist Audit — `U1800` (`DP83TG720S-Q1`, `QFN-36`)

| Pin | Symbol Name | Net | Strap Resistor | Level / Mode | Function (`SNLS604`) | Status |
|---:|---|---|---|---|---|---|
| `3` | `RESET_N` | `GB_RST_N` (`PF9`) | `R1810` (`10k → GND`, 0603) | `0` | Hold in reset until firmware drives `PF9` high | **PASS** |
| `6` | `LED1` | `GB_MANAGED` | `R1807` (`2k49 → GB_IO`, 0603) | Mode 2 (`AUTO = 1`) | **Managed mode** — stays in standby until MDIO release | **VERIFIED** |
| `14` | `STRP_1` | NC (open) | — | Mode 0 (int. PD) | `PHYAD` strap → **`0x0`** (with `RX_CTRL` open/PD) | **VERIFIED** |
| `15` | `RX_CTRL` | `PHY_RGM_RX_CTL` (via `R1825` `22 Ω` → `RGM_RX_CTL` / `U1600.71`) | None (int. PD) | Mode 0 (int. PD) | `PHYAD` strap → **`0x0`**. Verify `U1600.71` is Hi-Z with no pull-up during `U1800` reset! | **CHECK (SDE)** (reset order & `U1600.71` pull) |
| `24` | `RX_D2` | `PHY_RGM_RXD2` (via `R1822` `22 Ω` → `RGM_RXD2` / `U1600.76`) | `R1805` (`2k49 → GB_IO`, 0603, `DNP=0`) | Mode 2 (`MAC[2] = 1`) | RGMII interface select | **VERIFIED** (`R1805` on `U1800` side) |
| `25` | `RX_D1` | `PHY_RGM_RXD1` (via `R1821` `22 Ω` → `RGM_RXD1` / `U1600.77`) | `R1806` (`2k49 → GB_IO`, 0603, `DNP=0`) | Mode 2 (`MAC[1] = 1`) | TX + RX Shift select | **VERIFIED** (`R1806` on `U1800` side) |
| `26` | `RX_D0` | `PHY_RGM_RXD0` (via `R1820` `22 Ω` → `RGM_RXD0` / `U1600.78`) | None (int. PD) | Mode 1 (`MAC[0] = 0`) | **`MAC[2:0] = 110` = RGMII TX and RX Shift Mode** | **VERIFIED** |
| `35` | `LED0` | NC (open) | — | Mode 1 (`MS = 0`) | **Slave mode** (service partner must be Master) | **VERIFIED** |

- **Note on `2.49 kΩ` resistor tolerance:** `R1805–R1807` are `RC0603FR-072K49L` (`1%` tolerance). Meets TI `SNLS604` guidance.
- **Note on `PHY_RGM_RXD1`/`PHY_RGM_RXD2` vs `U1600`:** `R1820–R1825` (`22 Ω`) sit between `U1800` (`PHY_RGM_RX*`) and `U1600` (`RGM_RX*`), with `R1805`/`R1806` on the `U1800` side. Still confirm in the gated `LAN9372_3_4` datasheet that `U1600` does **not** assert strong internal pull-downs on `RXD_1_1`/`RXD_1_2` while `U1800` samples its straps.

---

## 5. RGMII Delay Architecture (`U1600` Port 6 ↔ `U1800`)

```text
  U1600 (LAN9374, Port 6 / RGMII 1, MAC)                   U1800 (DP83TG720S-Q1, PHY)
  ──────────────────────────────────────                   ──────────────────────────
  TXD[3:0] (66..63), TX_CTL (68), TX_CLK (69)              TX_D[3:0] (33..30), TX_CTRL (29), TX_CLK (28)
      ──[ R1650..R1655: 22 Ω, 0402 ]──────────────────►    (TX Shift INSIDE U1800 via MAC[2:0]=110)
      (U1600 egress delay MUST BE OFF)

  RXD[3:0] (78..75), RX_CTL (71), RX_CLK (72)              RX_D[3:0] (26..23), RX_CTRL (15), RX_CLK (27)
      ◄──────────────[ R1820..R1825: 22 Ω, 0402 ]──    (RX Shift INSIDE U1800 via MAC[2:0]=110)
      (U1600 ingress delay MUST BE OFF)                 (R1805/R1806 2.49 kΩ PU on PHY_RGM_RXD2/1)
```

### Skew Coordination Matrix (Apply Delay **Once** Per Direction)

| Path | Active Delay Mechanism | Counterpart Setting (Must Be Off) | PCB Routing Rule |
|---|---|---|---|
| **TX (`U1600 → U1800`)** | **`U1800` TX Shift** (via strap `MAC[2:0] = 110`; fine-tune via `0x430[11:8]` if needed) | `U1600` Port 6 `REG_PORT_XMII_CTRL_1` bit 3 (`PORT_RGMII_ID_EG_ENABLE = 0`), no extra `TX_TUNE_ADJUST` (`0x0306` stride) | Length-match `TXD[3:0]`, `TX_CTL`, `TX_CLK` — **zero** serpentine delay |
| **RX (`U1800 → U1600`)** | **`U1800` RX Shift** (via strap `MAC[2:0] = 110`; fine-tune via `0x430[7:4]` if needed) | `U1600` Port 6 `REG_PORT_XMII_CTRL_1` bit 4 (`PORT_RGMII_ID_IG_ENABLE = 0`), no extra `RX_TUNE_ADJUST` (`0x0304` stride) | Length-match `RXD[3:0]`, `RX_CTL`, `RX_CLK` — **zero** serpentine delay |

*(Alternative fallback if `LAN9374` reset defaults force `IG`/`EG` on before SPI runs: keep `U1800` `R1805` fitted and move `R1806` to DNP → `MAC[2:0] = 100` RGMII Align, and enable `U1600` internal delays + DLL tuning in firmware.)*

---

## 6. Reset Sequencing & Mandatory Firmware Initialization Notes

1. **Power-up safe defaults (verified in netlist):**
   - `R1691` (`10 kΩ → GND`) keeps `U1600` in reset (`PF6`).
   - `R1810` (`10 kΩ → GND`) keeps `U1800` in reset (`PF9`).
   - `R1901` (`10 kΩ → +3V3`) holds `MUX_OFF` (`PF1`) high — RMII muxes disconnected.
   - `R1900` (`10 kΩ → GND`) selects `U105` (`PF0 = 0`) by default.
   - All four `MCP2518FD` CS lines pulled high (`U425`, `U435`, `U1101`, `U1102`) — `SPI_MISO` clear for `U1600.90` (`SDO/SWITCH_EN`).
2. **Release order:**
   - Stabilize `+3V3`, `+1V1_SW`, `GB_1V`, and 25 MHz clocks (`Y1600`, `Y1800`).
   - Release **`U1600`** (`PF6 = 1`) first while `U1800` stays in reset (`PF9 = 0`) and `MUX_OFF` (`PF1`) stays high. Wait reset-latch time per `LAN9372_3_4` DS.
   - Release **`U1800`** (`PF9 = 1`) after confirming `U1600` RGMII receive pins (`71, 72, 75–78`) are Hi-Z with no conflicting pull.
   - Verify clocks and switch config before driving `PF1 = 0` to attach RMII.
3. **Mandatory register initialization after release (from vendor KB):**
   - **`U1600` MDIO → SPI unlock (KB #000016955):** Clear/configure `APB_PHY_REG_BLK` in `GLB_CONTROL0` (`0x07`) via MDIO (`PF4/PF5`, VPHY addr `1` per KB #000016031) **if** SPI4 needs access to internal PHY registers.
   - **`U1600` Port 6 (`RGMII 1`):** Explicitly read & set `PORT_XMII_CTRL_1` (`IG_ENABLE = 0`, `EG_ENABLE = 0` when `U1800` is `110`), verify `RGMII_RX_STS_EN` (IBS disable in `PORT_XMII_CTRL_2`), and check `VPHY_DISABLE` (`0x0214`) + VPHY Basic Status bit 15 erratum workaround for 1 Gbps operation. *(Confirm exact register addresses & port-stride multiplier against `AN4005`.)*
   - **`U1800` (`DP83TG720S-Q1`, MDIO `PF7/PF8`, addr `0`):** Confirm `0x602` (`RGMII_DELAY_CTRL`) & strap status match `TX + RX Shift` (`110`), configure Master/Slave role if link partner is not Master (`LED0` open = Slave), and exit standby (`LED1` PU = Managed mode).
   - **Disable unused `U1600` 100BASE-T1 PHYs** (Ports 2, 3, 4, 7, 8 — AFE1–AFE5) to cut power and heat.

---

## 7. Changes Status Checklist

### Completed in Current `hardware/audit/Components.csv`
1. **[x] Added 6× `22 Ω` (0402) series damping resistors (`R1820–R1825`, `RC0402FR-0722RL`, `DNP=0`)** between `U1800` (`PHY_RGM_RXD[3:0]`, `PHY_RGM_RX_CLK`, `PHY_RGM_RX_CTL`) and `U1600` (`RGM_RXD[3:0]`, `RGM_RX_CLK`, `RGM_RX_CTL`). Place close to `U1800` pins `27, 15, 23–26` during layout.
2. **[x] Kept `R1805`/`R1806` (`2.49 kΩ`, `RC0603FR-072K49L`, `DNP=0`) on the `U1800` side** (`PHY_RGM_RXD2`, `PHY_RGM_RXD1`) of `R1822`/`R1821`.
3. **[x] Marked `R1719` as `DNP=1`** (`10 kΩ` PD on `U1600.53` `REFCLKO_2`). Pads retained until SDE datasheet confirms whether pin 53 is a strap input.
4. **[x] Kept `R1718` fitted (`DNP=0`, `VPHY_ADD = 0`)**, **kept `R1698` fitted (`DNP=0`, `TMS = 0`)**, and **kept `R1905` marked `DNP=1`** (only `R1693` fitted on `T1_CS`).

### Remaining Schematic Text / Note Cleanups (Not Visible in `Components.csv`)
1. **[ ] Verify/update `R1691` description:** `"RESET_N pull-up"` → `"RESET_N pull-down (hold in reset)"` (wiring `GND ↔ T1_RST_N` is already correct in `Components.csv`).
2. **[ ] Verify/update `R1718` description:** `"Strap option RMII_CRS_DV"` → `"VPHY_ADD=0 strap (KB #000015828)"`.
3. **[ ] Verify/update `R1719` description:** `"Strap option RMII_REF_CLK"` → `"Optional REFCLKO_2 PD (DNP; confirm in DS)"`.
4. **[ ] Verify/update `switch.kicad_sch` decoupling note:** update old pin numbers (`116,122,119,94,100,115`) to match symbol (`115,121,118,93,99,114`, `VDD11: 122`).
5. **[ ] Verify/update `gigabit.kicad_sch` buck note:** `20k / 80k` → `24.9k / 100k = 0.9992 V` (`R1803 = 24k9`, `R1804 = 100k` confirmed in `Components.csv`).

### Remaining External Gate Before Fabrication (Requires myMicrochip SDE Access)
> Public re-check (2026-12-20) found **no** open vendor document resolving these items; do not treat secondary summaries as verification.

1. **[ ] Obtain `LAN9372_3_4` Data Sheet, `AN4005`, and `EVB-LAN9372/3/4` schematic** (or submit schematic via **Microchip LANCheck® / MicroCHECK®**).
2. **[ ] Verify all 15 UNVERIFIED (SDE) rows in §3** (`R1660–R1663`, `R1680–R1683`, `R1694`, `R1696`, `R1697`, `R1699`, `R1701`, `R1702`, `R1703`/`D1601`) — especially **`RGMII2_MODE[1:0]`** (`R1682`/`R1683`) and **`MII2_PHY_MODE`** (`R1681`).
3. **[ ] Confirm `REG_PORT_XMII_CTRL_1` reset default** (do not assume `0x00` without SDE datasheet confirmation) and **no conflicting internal pulls** on `U1600.71, 76, 77, 78` during `U1800` reset.
4. **[ ] Confirm `U1600.53` (`REFCLKO_2`)** has no mandatory strap function requiring `R1719` populated.
5. **[ ] Confirm `LAN9374` `§5.4` active power**, `ZMX-128` thermal vias, and `FL1600` (`ACT1210G`) land pattern (tracked in [SWITCH.md](SWITCH.md) and [ETH_AUDIT.md](ETH_AUDIT.md)).
