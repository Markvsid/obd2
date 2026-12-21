# Ethernet Hardware Datasheet Audit (`LAN9374`, `DP83TG720S-Q1`, `LAN8742Ai`)

> Gemini review of an earlier revision. Some recommendations were superseded. See [current dispositions](AUDIT.md) and [SWITCH.md](SWITCH.md) before using any values or making changes.
> For the revised TDK choke, damping resistors and DNP options see [layout](LAYOUT.md) and [straps](Straps.md).

**Audit mode:** Read-only schematic review against `/tmp/vci.xml` and manufacturer documentation. No schematic files or `VCI.*` files were modified.  
**Timeboxed scope:**
1. **U1600** — Microchip `LAN9374T-I/ZMX` strap settings, RGMII/RMII pinout & support (`FL1600`, `D1600`, `J1600`, `U1601`)
2. **U1800** — TI `DP83TG720S-Q1` 1000BASE-T1 PHY, straps, external MDI termination, and **L1800 (`DLW32MH101XT2`) CMC pinout/footprint** (`D1800`, `D1801`, `J1800`, `U1801`)
3. **U105** — Microchip `LAN8742Ai-CZ` 100BASE-TX RMII PHY, straps, core decoupling, LEDs, and **T101 (`749013011A`)** magnetics (`D181`, `D182`, `J102`)

**Cross-referenced requirements:** `Universal_OBDII_USB_VCI_Hardware_Requirements_v3.md` §2, §9, §18–§20, §22 (STM32H743 10/100 MAC, external Gigabit bridge/MAC, 100 Ω differential routing, master/slave configuration, dedicated single-pair magnetics/coupling, automotive temp −40 to +85 °C, prototype `LAN8742A` noted for production auto-grade review).

---

## Executive Summary of Findings

| Severity | Ref(s) | Summary |
|---|---|---|
| **Critical / High** | `L1800` (`DLW32MH101XT2`) | **Wrong PCB footprint.** `DLW32MH101XT2` is a **1210 (3.2 × 2.5 mm)** choke placed on `Inductor_SMD:L_CommonModeChoke_Coilank_ACM3216` (**3.2 × 1.6 mm**, pads 0.75 × 0.55 mm at Y = ±0.525 mm). Winding pin pairing (`1–4`, `2–3`) matches Murata, so electrical connectivity is right, but the land pattern does **not** fit the physical part. |
| **Critical / High** | `U105` (`C181`) | **1000× decoupling cap error on `VDDCR` (pin 6).** Schematic has `C181 = 470 nF` (0402) in parallel with `C180 = 1 µF`. Microchip `LAN8742A` datasheet requires **`470 pF`** (high-frequency bypass) + **≥ 1.0 µF** (`ESR ≤ 1.0 Ω`). |
| **High** | `U1600` (`R1718`, `R1719`) | **Strap options not marked DNP.** `R1710–R1717` and `R1704` carry `dnp`, but `R1718` (`10 kΩ` PD on `SW_RMII_CRS_DV` / `TX_EN_2/TX_CTL_2/VPHY_ADD`, pin 52) and `R1719` (`10 kΩ` PD on `SW_RMII_REF_CLK` / `TX_CLK_2/REFCLKO_2`, pin 53) are **populated**. `R1719` loads the 50 MHz RMII clock output to `GND`; `R1718` forces `VPHY_ADD=0` (confirm intent and mark DNP if optional). |
| **High** | `U1600` ↔ `U1800` (`RGMII1`) | **Unverified RGMII delay / double-skew risk.** `U1800` is strapped `RX_D[2:0] = 110` (`R1805`, `R1806` = 2.49 kΩ PU, `RX_D0` open) = **TX and RX Shift Mode** (both delays enabled inside PHY). If `U1600` RGMII1 straps (`R1660–R1663`) also enable internal delays, skew is applied **twice per direction**. Exact `LAN9374` datasheet strap polarity table could **not** be confirmed from public web sources alone (see Unresolved Items). |
| **High** | `U1800` (`RGM_RX*`) | **Missing source series termination on `U1800 → U1600` RGMII path.** `U1600 → U1800` (`RGM_TX*`) has `R1650–R1655` (22 Ω), but `RGM_RXD[3:0]`, `RGM_RX_CLK`, `RGM_RX_CTL` (`U1800.23–27, 15 → U1600.75–78, 72, 71`) are direct-wired with zero damping resistors. |
| **Medium** | `U1800` (`C1800`, `C1801`, `C1802`) | **Low voltage rating on 1000BASE-T1 MDI caps.** `C1800`/`C1801` are **100 nF 50 V** (TI checklist/EVM recommends **100 nF 100 V 1%**). `C1802` CM cap is **4.7 nF 100 V** (compare `C1642 = 4.7 nF 1 kV` on `U1600`); verify voltage/ESD rating against ISO 10605 / OPEN Alliance TC12. |
| **Medium** | `U1800` (`J1800`) | **No shield return pin on 1000BASE-T1 service connector.** `J1800` is 2-pin `BM02B-GHS-TBT` (unshielded JST GH), unlike `J1600` (3-pin with shield AC/DC return `C1643`/`R1642`). Poor EMC/mode-conversion margin for 1 Gbps single-pair link. |
| **Medium** | `U1800` (`U1801`, `R1804`) | **`R1804 = 80 kΩ 0.1%` is non-E96** (use `80.6 kΩ` or `24.9 kΩ / 100 kΩ` for 0.999 V, or verify stock for E192 `80.0 kΩ`). Also note `TPS62160DGK` is non-automotive (`TPS62160-Q1` recommended for −40/+85 °C automotive qualification). |
| **Medium** | `U105` (`T101` `749013011A`) | **Channel/polarity naming mismatch to verify against Würth PDF.** In KiCad (`Transformer:Wuerth_749013011A`), pins 1–3 are labeled `TD` and 6–8 `RD`, whereas Würth datasheet text references 1–3 as `RD` and 6–8 as `TD` (and check dot polarity between 1↔16 and 6↔11). Symmetrical 1:1 windings + Auto-MDIX mitigate link bring-up, but confirm phase/dots and schematic labels. |
| **Medium** | `U105` (`D181`, `D182`) | **Verify LED active polarity with straps.** `D181` (`ETH_ACT_YEL`) and `D182` (`ETH_LINK_GRN`) have cathodes to `GND` via `R188`/`R190` (1 kΩ) with `R187`/`R189` (10 kΩ) pull-downs (`nINTSEL=0`, `REGOFF=0`). Verify `LAN8742A` LED driver polarity when strapped low (10 kΩ pull-down + LED-to-GND configures active-high behavior vs default active-low pull-up — confirm against DS00001989A Table 3-1). |
| **Medium** | `U1600` (`FL1600`, `ACT1210G`) | **Provisional land pattern on `FL1600`.** `VCI.pretty/ACT1210G.kicad_mod` description explicitly warns *"Provisional ACT1210G four-terminal choke. Confirm land dimensions with TDK."* Winding pairing (`1–4`, `2–3`) matches TDK datasheet. |
| **Low / Note** | `U105` (`U105`), `U1600` | Production qualification: `LAN8742Ai-CZ` is industrial-grade (already flagged as prototype candidate in requirements §9). Confirm automotive qualification requirements for final build. Verify `U1600` ZMX-128 thermal via field on exposed pad 129. |

---

## 1. `U1600` — Microchip `LAN9374T-I/ZMX` (`switch.kicad_sch`)

### 1.1 Verified Core Power, Bias, Clock & Management Connections

| Pin(s) | Signal | Netlist Connection in `/tmp/vci.xml` | Assessment |
|---|---|---|---|
| `1` | `VBAT` | `+3V3` | Tied to 3.3 V (always-on single rail; confirm acceptable if TC10 sleep/VBAT domain unused). |
| `2, 8, 9, 15, 16, 24, 115, 121` | `VDDATXRX`, `VDDACOM`, `E_VDDHV` | `+3V3_A` via `FB1600` (`BLM18PG121SN1D`), `8× 100 nF + 10 µF` | Good isolated 3.3 V analog filtering. |
| `5, 6, 12, 19, 25, 118` | `VDD11ATXRX`, `VDD11ACOM`, `E_VDDA` | `+1V1_A` via `FB1601` (`BLM18PG121SN1D`), `6× 100 nF + 10 µF` | Good isolated 1.1 V analog filtering. |
| `45, 73, 88, 122` | `VDD11` | `+1V1_SW` from `U1601` (`TLV62569DBVR`), `R1601=100k 1%`, `R1602=120k 1%`, `L1600=2.2 µH` | **Math check:** `TLV62569` `V_FB = 0.6 V` → `0.6 × (1 + 100k/120k) = 1.100 V`. OK. |
| `51, 57, 62, 67, 74, 79, 81, 93, 99, 106, 114` | `VDDRGMII2`, `VDDRGMII1`, `VDDIO` | `+3V3` | Matches `U1800` `GB_IO` (`3.3 V`) and STM32/mux (`3.3 V`). |
| `7` | `T1_EXTRES` | `R1605 = 6.49 kΩ 0.1%` to `GND` | **Matches Microchip LAN937x spec (`6.49 kΩ ±0.1%` or `1%`).** |
| `26` | `EXTRES` | `R1606 = 6.49 kΩ 0.1%` to `GND` | **Matches Microchip LAN937x spec (`6.49 kΩ ±0.1%` or `1%`).** |
| `96`, `129` | `VSS`, `EP` | `GND` | Matches `SWITCH.md` note; add thermal via field to `VCI:ZMX-128` at layout. |
| `123, 124` | `XO`, `XI` | `Y1600 = ABM8-25.000MHZ-12-D2Y-T` (`CL=12 pF`), `R1690=0R`, `C1690=C1691=18 pF C0G` | `C_L,eff = (18×18)/36 + C_stray = 9 pF + C_stray ≈ 12 pF`. OK. |
| `87, 89, 90, 91` | `SCS_N`, `SDI`, `SDO/SWITCH_EN`, `SCL` | `T1_CS` (`PF2`, `R1693=10k` PU + `R1905=10k` PU — redundant dual PU), `SPI_MOSI`, `SPI_MISO` (`R1694=10k` PU), `SPI_SCK` | Dual pull-up on `T1_CS` gives 5 kΩ effective (harmless, clean up if desired). **Verify `SDO/SWITCH_EN` strap polarity** (see §1.2). |
| `94` | `IRQ_N` | `T1_INT` (`PA9`), `R1692=10k` PU | OK. |
| `95` | `RESET_N` | `T1_RST_N` (`PF6`), `R1691=10k` PU, `C1692=100 nF` | **Caution:** `R1691` pulls `RESET_N` **HIGH** during power-up/MCU reset, releasing `U1600` before STM32 boots/stabilizes `PF6` or `SPI4` pins. Prefer holding in reset (PD) or verifying POR sequence and `T1_RST_N` active drive during boot. |
| `104, 105` | `MDIO`, `MDC` | `T1_MDIO` (`PF5`, `R1695=2.2k` PU), `T1_MDC` (`PF4`) | OK. |
| `107–109` | `TDI`, `TMS`, `TCK` | `R1697=10k` PU, `R1698=10k` PD, `R1699=10k` PD | **Check JTAG TMS:** `R1698` pulls `TMS` **LOW** (`10k` to `GND`) despite its field description saying *"JTAG TMS pull-up"*. Standard JTAG/IEEE 1149.1 pulls `TMS` **HIGH** to hold TAP in Test-Logic-Reset! Fix `R1698` to `+3V3`. |
| `127` | `WAKE_IN` | `R1696 = 10 kΩ` PD | Check datasheet polarity (active-high wake → PD keeps wake deasserted). |
| `3, 4` | `TRXP1`, `TRXN1` | `C1640/C1641 = 100 nF 100V` → `FL1600` (`ACT1210G-101-2P-TL00`) → `D1600` (`PESD2ETH1G`) → `J1600` (pins 1/2, shield pin 3 via `C1643=4.7 nF 2 kV` ∥ `R1642=1 MΩ`) | CM termination `R1640/R1641 = 1 kΩ 1%` → `C1642 = 4.7 nF 1 kV` on **PHY side** of `FL1600` (`MID_T1P`/`MID_T1N`). **Verify `ACT1210G` pinout & side:** TDK `ACT1210G-101-2P-TL00` winding pairing is **`1–4`** (`MID_T1P ↔ T1P_CONN`) and **`2–3`** (`MID_T1N ↔ T1N_CONN`) — **matches `/tmp/vci.xml`!** Confirm whether OPEN Alliance 100BASE-T1 places `1 kΩ / 4.7 nF` on PHY side vs connector side of CMC per Microchip LAN9374 reference schematic. |

### 1.2 Complete `U1600` Strap Table (As-Wired in `/tmp/vci.xml`)

| Pin | Pin Name | Net | Populated Strap Resistor(s) | DNP Option(s) | Strapped Level | Designer Intent (from field description) | Verification Status |
|---:|---|---|---|---|---:|---|---|
| `47` | `TXD_2_3/RGMII2_SPEED` | `SW_RMII_SPEED` | `R1680 = 10k` → **GND** | `R1714` (PU) | `0` | `RGMII2_SPEED = 100M` | **UNVERIFIED** — exact LAN9374 DS table required |
| `48` | `TXD_2_2/MII2_PHY_MODE` | `SW_RMII_PHY_MODE` | `R1681 = 10k` → **+3V3** | `R1715` (PD) | `1` | `MII2_PHY_MODE = PHY` | **UNVERIFIED** — exact LAN9374 DS table required |
| `49` | `TXD_2_1/RGMII2_MODE_1` | `SW_RMII_RXD1` | `R1682 = 10k` → **+3V3** | `R1716` (PD) | `1` | `RGMII2_MODE[1:0] = 10` (RMII?) | **UNVERIFIED** — exact LAN9374 DS table required |
| `50` | `TXD_2_0/RGMII2_MODE_0` | `SW_RMII_RXD0` | `R1683 = 10k` → **GND** | `R1717` (PU) | `0` | `RGMII2_MODE[1:0] = 10` (RMII?) | **UNVERIFIED** — exact LAN9374 DS table required |
| `52` | `TX_EN_2/TX_CTL_2/VPHY_ADD` | `SW_RMII_CRS_DV` | **`R1718 = 10k` → GND (NOT DNP!)** | — | `0` | `VPHY_ADD = 0` (confirm vs `CAS=0`) | **HIGH: check if `R1718` should be DNP or kept** |
| `53` | `TX_CLK_2/REFCLKO_2` | `SW_RMII_REF_CLK` | **`R1719 = 10k` → GND (NOT DNP!)** | — | `0` | Generic *"Strap option RMII_REF_CLK"* | **HIGH: 10k PD on 50 MHz `REFCLKO_2` output — mark DNP unless required strap** |
| `63` | `TXD_1_3/RGMII1_SPEED` | `SW_RGM_TXD3` | `R1662 = 10k` → **+3V3** | `R1712` (PD) | `1` | `RGMII1_SPEED = 1000M` | **UNVERIFIED** — note internal PU vs PD & exact polarity vs pin 47 (`0=100M, 1=1000M`) |
| `64` | `TXD_1_2/MII1_PHY_MODE` | `SW_RGM_TXD2` | `R1663 = 10k` → **GND** | `R1713` (PU) | `0` | `MII1_PHY_MODE = MAC` | **UNVERIFIED** — exact LAN9374 DS table required |
| `65` | `TXD_1_1/RGMII1_MODE_1` | `SW_RGM_TXD1` | `R1661 = 10k` → **GND** | `R1711` (PU) | `0` | `RGMII1_MODE[1:0] = 00` (RGMII?) | **UNVERIFIED** — exact delay/mode bits for `00` vs `U1800` Shift mode! |
| `66` | `TXD_1_0/RGMII1_MODE_0` | `SW_RGM_TXD0` | `R1660 = 10k` → **GND** | `R1710` (PU) | `0` | `RGMII1_MODE[1:0] = 00` (RGMII?) | **UNVERIFIED** — exact delay/mode bits for `00` vs `U1800` Shift mode! |
| `90` | `SDO/SWITCH_EN` | `SPI_MISO` | `R1694 = 10k` → **+3V3** | — | `1` | `SWITCH_EN = 1` (enable switch on boot) | **UNVERIFIED** — confirm active-high vs active-low AND contention with MCP2518FD `MISO` on shared `SPI4` bus during reset! |
| `97` | `LED_1` | `SW_LED1` | `R1703 = 330R` → `D1601` (Port 1 LED) | `R1704` (PU) | LED load | Check whether LED load shifts `LED_1` strap voltage at reset! | **CHECK** `D1601` anode/cathode orientation against `LAN9374` datasheet |
| `98` | `LED_2/IBA_DIS` | `SW_IBA_DIS` | `R1702 = 10k` → **+3V3** | — | `1` | `IBA_DIS = 1` (disable in-band access) | **UNVERIFIED** — confirm polarity in LAN9372/3/4 DS |
| `112` | `CLKO_25M/CASCADE_ID` | `SW_CASCADE_ID` | `R1700 = 10k` → **GND** | — | `0` | `CASCADE_ID = 0` | Consistent with Microchip `CAS=0, VPHY=0` → VPHY base addr 1 |
| `113` | `CLK125/CASCADE_EN` | `SW_CASCADE_EN` | `R1701 = 10k` → **GND** | — | `0` | `CASCADE_EN = 0` (standalone) | Confirm polarity in LAN9372/3/4 DS |

> **Important `U1600` Strap Caution:** Publicly accessible Microchip web pages confirm that `LAN937x` strap pins have weak internal pull-ups (~70 kΩ typ.) and that external 4.7 kΩ–10 kΩ pull-up/pull-down resistors are recommended, plus `CAS=0 / VPHY=0` maps Virtual PHY base address to `1`. **However, the full `LAN9372/LAN9373/LAN9374` Data Sheet PDF (not the Product Brief DS00003905) is NOT publicly indexed with verbatim bit-encoding tables for `RGMII1_MODE`, `RGMII2_MODE`, `MII1_PHY_MODE`, `SWITCH_EN`, `IBA_DIS`, and `CASCADE_EN`.** Every strap marked **UNVERIFIED** above must be checked directly against the full Microchip **LAN9372/LAN9373/LAN9374 Data Sheet** (available under myMicrochip/NDA or full DS download) before PCB fab. Also check `U1600.129` (`EP`) thermal via field and `VCI.pretty/ACT1210G.kicad_mod` provisional pad dimensions.

### 1.3 Corrective Actions for `U1600`
1. **Fix `R1698` (pin 108 `TMS`):** Move from `GND` to `+3V3` so JTAG TAP stays in Test-Logic-Reset when unused (matches its own description *"JTAG TMS pull-up"*).
2. **Audit `R1718` and `R1719`:** Mark `R1719` (`10 kΩ` PD on `REFCLKO_2`) as **DNP** (or remove) unless the full DS specifically requires a pull-down strap on pin 53. Confirm `R1718` (`VPHY_ADD=0`) matches intended Virtual PHY address map and mark intentional population vs DNP.
3. **Verify `R1660–R1663`, `R1680–R1683`, `R1694`, `R1700–R1702`** directly against the full Microchip `LAN9372/LAN9373/LAN9374` Data Sheet strap table — especially **RGMII1 internal TX/RX clock delay** relative to `U1800`'s `TX+RX Shift` strap (§2.1).
4. **Verify `SPI4` bus contention on `SDO/SWITCH_EN` (pin 90):** `U1600.90` shares `SPI_MISO` with four `MCP2518FD` controllers (`U425`, `U435`, `U1101`, `U1102`). Confirm all `MCP2518FD` CS pins are pulled high during `U1600` reset so `R1694` reliably sets `SWITCH_EN`.
5. **Remove duplicate pull-up** on `T1_CS` (`R1693` + `R1905`, both 10 kΩ to `+3V3`) or document as intentional.
6. **Confirm `FL1600` land pattern** (`VCI.pretty/ACT1210G.kicad_mod`) against the TDK `ACT1210G-101-2P-TL00` catalog drawing (`cmf_automotive_signal_act1210g_en.pdf`).

---

## 2. `U1800` — TI `DP83TG720S-Q1` & `L1800` (`DLW32MH101XT2`) (`gigabit.kicad_sch`)

### 2.1 `DP83TG720S-Q1` Pinout, Straps & Power Check

| Pin(s) | Signal | Netlist Connection | Datasheet Assessment |
|---:|---|---|---|
| `1, 36` | `MDC`, `MDIO` | `GB_MDC` (`PF7`), `GB_MDIO` (`PF8`, `R1808=2.2k` to `GB_IO`) | OK (bit-bang MDIO on STM32). |
| `2` | `INT_N` | `GB_INT_N` (`PF10`, `R1809=10k` to `GB_IO`) | OK (open-collector/open-drain active-low). |
| `3` | `RESET_N` | `GB_RST_N` (`PF9`, `R1810=10k` to `GND`) | Safe default: held in reset until firmware drives `PF9` high. |
| `4, 5` | `XO`, `XI` | `Y1800 = 25 MHz CL=10p` (`Crystal_SMD_5032-2Pin_5.0x3.2mm`), `C1830=C1831=15 pF C0G` | `C_L,eff = (15×15)/30 + C_stray = 7.5 pF + C_stray ≈ 10–11 pF`. Matches `CL=10 pF`. |
| `6` | `LED1` (strap) | `R1807 = 2.49 kΩ` → `GB_IO` (`3.3 V`) | **Mode 2 (`2.49 kΩ` PU) = Managed Operation.** PHY stays in standby after reset until firmware exits standby over MDIO (`PF7/PF8`). Intentional if `GB_MANAGED` net name reflects design. |
| `7, 8, 11` | `VSLEEP`, `WAKE`, `VDDA3P3` | `GB_AVDD` (`+3V3` via `FB1801` `BLM18KG601SH1`, `10n+100n+2.2u`) | Per TI `DP83TG720S-Q1` datasheet, tying `WAKE` to `VSLEEP` (3.3 V) disables local sleep/wake when unused. Valid. |
| `9, 21` | `VDD1P0` | `GB_CORE` (`GB_1V` via `FB1802` `BLM18KG601SH1`, `2×(10n+100n+2.2u)`) | From `U1801` (`TPS62160DGK`): `V_FB = 0.8 V`, `R1803=20k 0.1%`, `R1804=80k 0.1%` → `0.8 × (1 + 20/80) = 1.000 V`. Good decoupling. |
| `10` | `INH` | NC | OK when TC10 sleep/inh unused. |
| `12, 13` | `TRD_P`, `TRD_M` | `C1800/C1801 = 100 nF 50V` → `AC_P/AC_N` → `L1800` | **See §2.2 below — voltage rating & termination audit.** |
| `14` | `STRP_1` | NC | Open (default bootstrap mode — verify `PHYADD` vs TI `DP83TG720S-Q1` datasheet strap table). |
| `15` | `RX_CTRL` | `RGM_RX_CTL` → `U1600.71` | Direct, no series R (also acts as strap pin if pulled — confirm internal default matches intended PHY address). |
| `16–20` | `CLKOUT`, `DNC[17:20]` | NC | Per TI `DP83TG720S-Q1` datasheet, `DNC` pins must be left unconnected. OK. |
| `22, 34` | `VDDIO` | `GB_IO` (`+3V3` via `FB1800` `BLM18HE102SN1`, `2×10n+2×100n+2.2u`) | Matches `U1600` `VDDRGMII1 = +3V3`. **Note:** `BLM18HE102SN1` is 1000 Ω @ 100 MHz (high impedance/low DC current rating — check DCR drop at `VDDIO` 3.3 V switching current!). |
| `23` | `RX_D3` | `RGM_RXD3` → `U1600.75` | **No series termination resistor.** |
| `24` | `RX_D2` (`MAC[2]` strap) | `R1805 = 2.49 kΩ` → `GB_IO`, `U1600.76` | Strap = **`1`** |
| `25` | `RX_D1` (`MAC[1]` strap) | `R1806 = 2.49 kΩ` → `GB_IO`, `U1600.77` | Strap = **`1`** |
| `26` | `RX_D0` (`MAC[0]` strap) | Open (internal PD), `U1600.78` | Strap = **`0`** → **`MAC[2:0] = 110` = RGMII TX and RX Shift Mode** (both internal delays enabled!). |
| `27` | `RX_CLK` | `RGM_RX_CLK` → `U1600.72` | **No series termination resistor.** |
| `28–33` | `TX_CLK`, `TX_CTRL`, `TX_D[3:0]` | `R1655–R1650` (22 Ω) from `U1600.69, 68, 63–66` | Series termination present at `U1600` source. |
| `35` | `LED0` (`MS` strap) | NC | **Mode 1 (Open) = Slave (`MS=0`).** Confirm service partner on `J1800` is configured as **Master**! |
| `37` | `DAP` | `GND` | Exposed pad grounded. Ensure thermal vias. |

> **Variant Check (`DP83TG720S-Q1` vs `DP83TG720R-Q1`):** Both are 36-pin VQFN (`6×6 mm`). `DP83TG720S-Q1` supports **both RGMII and SGMII** (hence `RX_D[2:0]` default `000` is SGMII and `110` selects RGMII TX+RX Shift). `DP83TG720R-Q1` is RGMII-only with slightly different multiplexing/strapping. Because `U1800` explicitly uses `DP83TG720S-Q1` and straps `MAC[2:0] = 110`, RGMII mode selection is valid — **just verify `U1600` does NOT also add TX/RX clock delay** (only one side per direction should apply the 2 ns skew!).

### 2.2 `U1800` External MDI Termination & `L1800` (`DLW32MH101XT2`) CMC Pinout Audit

**As-wired MDI chain in `/tmp/vci.xml`:**
```text
U1800.12 (TRD_P) ── C1800 (100n 50V) ── AC_P ── L1800.1 [===] L1800.4 ── MDI_P ──┬── R1800 (1k 1%) ──┐
                                                                                  ├── D1800 (PESD1)   ├── GB_CM ──┬── R1802 (100k) ── GND
                                                                                  └── J1800.1         │           └── C1802 (4n7 100V) ── GND
U1800.13 (TRD_M) ── C1801 (100n 50V) ── AC_N ── L1800.2 [===] L1800.3 ── MDI_N ──┼── R1801 (1k 1%) ──┘
                                                                                  ├── D1801 (PESD1)
                                                                                  └── J1800.2
```

**Comparison vs Murata `DLW32MH101XT2` Official Pinout & KiCad Footprint:**

| Check Item | Murata `DLW32MH101XT2` Official Spec | `/tmp/vci.xml` Actual | Verdict |
|---|---|---|---|
| **Winding 1 pins** | **Pin 1 ↔ Pin 4** | Pin 1 (`AC_P`) ↔ Pin 4 (`MDI_P`) | **PASS** (correct winding pair) |
| **Winding 2 pins** | **Pin 2 ↔ Pin 3** | Pin 2 (`AC_N`) ↔ Pin 3 (`MDI_N`) | **PASS** (correct winding pair) |
| **Body dimensions** | **3.2 × 2.5 mm (EIA 1210 / metric 3225)**, max H = 2.5 mm | Footprint: `Inductor_SMD:L_CommonModeChoke_Coilank_ACM3216` (**3.2 × 1.6 mm**) | **FAIL — WRONG FOOTPRINT!** |
| **Pad geometry** | 3225/1210 land pattern (compare `ACT1210G`: pads `1.4 × 0.8 mm` at `X=±1.5, Y=±0.85 mm`) | `ACM3216` pads: **`0.75 × 0.55 mm` at `X=±1.475, Y=±0.525 mm`** (too small & narrow Y-span) | **FAIL — MUST REPLACE** |
| **Inductance / ratings** | 80 µH (−25%/+50%) @ 0.1 MHz (100 µH typ.), 100 mA, 50 Vdc, 125 Vdc withstand, DCR 2.6 Ω ±20%, −40/+125 °C, AEC-Q200 | Part matches TI `DP83TG720` reference BOM | **PASS** (electrical part) |

**External MDI Termination Comparison vs TI `DP83TG720` Guidelines (SNLS604 / SNLA371 / EVM checklist):**

| Component | `/tmp/vci.xml` Value | TI Recommendation | Issue / Action |
|---|---|---|---|
| `C1800`, `C1801` (DC blocking) | `100 nF`, **50 V** | `100 nF (0.1 µF)`, **100 V, 1%** (or automotive-rated low-loss; note some SNLA371 variants cite 4.7 nF coupling for specific TC12 margin — check exact EVM variant!) | **Upgrade voltage rating to 100 V** (verify exact tolerance/dielectric & package per TI SNLA371). |
| `R1800`, `R1801` (CM term) | `1 kΩ 1%` on **connector side** (`MDI_P/N`) | `1 kΩ 1%`, **0805 or 2010 (0.75 W)** for ESD/surge energy handling | Verify footprint/power rating in schematic (not dumped here — check ≥ 0805/2010 per TI). Also verify connector-side vs PHY-side placement matches `SNLA371` / `DP83TG720EVM-MC`. |
| `R1802` (ESD bleed) | `100 kΩ` (`GB_CM → GND`) | `100 kΩ 5%`, **0805 or larger** | Verify package ≥ 0805. |
| `C1802` (CM cap) | `4.7 nF`, **100 V** | `4.7 nF`, **100 V–1 kV+** (check ISO 10605 / IEC 61000-4-2 ±8 kV contact margin; `U1600` uses `4.7 nF 1 kV` `C1642`) | **Upgrade to ≥ 1 kV** (or confirm 100 V meets target surge/ESD spec). |
| `D1800`, `D1801` | `PESD1ETH1GXLS-Q` (`SOD-882`) on `MDI_P/N` | OPEN Alliance 1000BASE-T1 ESD array (low cap, matched) | OK electrical type; verify Nexperia `PESD1ETH1GXLS-Q` datasheet capacitance/standoff. |
| `J1800` | `BM02B-GHS-TBT` (2-pin unshielded JST GH) | Shielded automotive Ethernet connector (e.g., MATEnet/H-MTD) or 3-pin with shield RC return | Add shield pin + `4.7 nF 2 kV ∥ 1 MΩ` return to `GND` (matching `J1600`) for production EMC. |

### 2.3 Corrective Actions for `U1800` / `L1800`
1. **Replace `L1800` footprint immediately:** Remove `Inductor_SMD:L_CommonModeChoke_Coilank_ACM3216` and create/assign a verified **Murata `DLW32MH101XT2` (3225 / 1210)** land pattern with pin pairing `1–4` / `2–3` verified directly against the Murata PDF.
2. **Coordinate RGMII clock delays:** Verify `U1600` (`LAN9374`) RGMII1 mode straps vs `U1800` `MAC[2:0]=110` (TX & RX Shift). Ensure **only one device per direction** inserts the 2 ns delay (if `U1600` also enables TX/RX skew, change `U1800` to `MAC[2:0]=001` Align mode or adjust `U1600` straps/registers).
3. **Add 22–33 Ω source series resistors** on `RGM_RXD[3:0]`, `RGM_RX_CLK`, and `RGM_RX_CTL` close to `U1800` outputs (matching `R1650–R1655` on `U1600` TX).
4. **Upgrade MDI caps:** `C1800`/`C1801` from **50 V → 100 V (1%)**, `C1802` from **100 V → ≥ 1 kV** (aligning with `C1642`). Verify `R1800`/`R1801`/`R1802` package sizes are ≥ 0805/2010 per TI `SNLA371`.
5. **Confirm `Y1800`/`U1801`/`FB1800`:** Replace `R1804` (`80 kΩ 0.1%`, non-E96) with standard E96 pair (`24.9 kΩ / 100 kΩ` = `0.999 V` or `20 kΩ / 80.6 kΩ` = `0.998 V`). Consider `TPS62160-Q1` for automotive temp qualification. Verify `FB1800` (`BLM18HE102SN1`) DCR drop on `GB_IO`.
6. **Document `U1800` Managed + Slave defaults:** Firmware must exit standby via `PF7/PF8` MDIO (`LED1` strapped `2.49 kΩ` PU) and bench link partner must be set to **Master** (`LED0` open = Slave).
7. **Review `J1800` shielding** before EMC compliance testing.

---

## 3. `U105` — Microchip `LAN8742Ai-CZ` & `T101` (`749013011A`) (`core.kicad_sch`)

### 3.1 Full Pinout, Straps & Support Circuitry Check (vs `DS00001989A`)

| Pin(s) | Signal | Netlist Connection | Datasheet Requirement (`DS00001989A`) | Verdict |
|---:|---|---|---|---|
| `1, 19` | `VDD2A`, `VDD1A` | `ETH_VDDA_3V3` (`+3V3` via `FB180=600R@100MHz`, `C182=10uF`, `C183=C184=100nF`) | +3.3 V analog rails, isolated via ferrite + bulk/local bypass | **PASS** |
| `2` | `LED2/~{INTSEL}` | `R187=10k` → **GND**, `R188=1k` → `D181` (A→K→GND) | `nINTSEL=0` selects **`REF_CLK Out`** mode (pin 14 outputs 50 MHz to MAC). | **PASS** (strap), **CHECK LED polarity** (§3.2) |
| `3` | `LED1/REGOFF` | `R189=10k` → **GND**, `R190=1k` → `D182` (A→K→GND) | `REGOFF=0` **enables internal +1.2 V regulator**. | **PASS** (strap), **CHECK LED polarity** (§3.2) |
| `4, 5` | `XTAL2`, `XTAL1/CLKIN` | `Y105 = 25 MHz`, `C186=C187=18 pF` | 25 MHz crystal required for `nINTSEL=0` (`REF_CLK Out` PLL). Verify `Y105` `CL` spec and GND pins 2/4. | **PASS** (verify `Y105` `CL`) |
| `6` | `VDDCR` | `C180 = 1 µF` (0603), **`C181 = 470 nF` (0402)** | **Requires `470 pF` high-frequency cap + `≥ 1.0 µF` (`ESR ≤ 1.0 Ω`)** placed close without vias! | **FAIL — `C181` IS 470 nF (1000× TOO LARGE!)** |
| `7, 8, 11` | `RXD1/MODE1`, `RXD0/MODE0`, `CRS_DV/MODE2` | `R184, R183, R182 = 10k` → **+3V3** → `U1900` (`SN74CBTLV3257PWR`) | `MODE[2:0] = 111` = **All capable, Auto-Negotiation enabled**. | **PASS** (confirm `U1900` Hi-Z/isolation doesn't disturb strap during `U105` reset) |
| `9` | `VDDIO` | `+3V3` | Matches STM32H743 & `U1900`/`U1901` 3.3 V | **PASS** |
| `10` | `RXER/PHYAD0` | `R186 = 10k` → **GND** | `PHYAD0 = 0` → PHY address **`0`** | **PASS** |
| `12, 13` | `MDIO`, `MDC` | `U101.36` (`PA2`), `U101.27` (`PC1`), `R181 = 1.5 kΩ` PU to `+3V3` | Hardware STM32 RMII SMI; 1.5 kΩ pull-up meets IEEE 802.3u / Microchip checklist | **PASS** |
| `14` | `~{INT}/REFCLKO` | `R180 = 33 Ω` → `TXPHY_REF_CLK` → `U1900.2` → `MAC_REF_CLK` (`PA1`) | Outputs 50 MHz clock (`nINTSEL=0`). 33 Ω damping OK. | **PASS** |
| `15` | `~{RST}` | `U101.4` (`PE5`), `R185 = 10k` → **+3V3** | Note: pulled HIGH before MCU initializes `PE5`; verify POR reset pulse timing & `U1900` default `T1_SEL=0` (`R1900=10k` PD). | **CHECK** (consider supervisor/RC or MCU hold-low) |
| `16–18` | `TXEN`, `TXD0`, `TXD1` | `U1901.2, 5, 11`, `R1902 = 47k` PD on `TXEN` | Fail-safe `TXEN` pull-down keeps transmitter idle when `U1901` is disabled. | **PASS** |
| `20–23` | `TXN`, `TXP`, `RXN`, `RXP` | `R192–R195 = 49.9 Ω 1%` → `ETH_VDDA_3V3` + `T101` | Standard 100BASE-TX voltage-mode/current-mode termination to `VDD2A/1A` (`3.3 V`). | **PASS** |
| `24` | `RBIAS` | `R191 = 12.1 kΩ 1%` → `GND` | **Exact Microchip `LAN8742A` spec (`12.1 kΩ ±1%`).** | **PASS** |
| `25` | `VSS` (EP) | `GND` | Grounded exposed pad | **PASS** |

### 3.2 `LAN8742A` Specific Risks & `T101` (`749013011A`) Magnetics Check
1. **`C181` (CRITICAL):** Change `C181` from **`470 nF`** to **`470 pF`** (C0G/NP0 preferred, placed directly adjacent to pin 6 `VDDCR` without vias alongside `C180 = 1 µF` low-ESR ceramic).
2. **`D181` / `D182` LED biasing & strap interaction:** On `LAN8742A`, `LED1/REGOFF` and `LED2/nINTSEL` select active-high vs active-low LED output polarity based on the external resistor strap (pull-down to GND → LED anode driven high? Confirm exact DS00001989A Table 3-1 & Figure 3-10 LED polarity!). Also verify LED forward voltage + 1 kΩ resistor + 10 kΩ pull-down does **not** raise pin voltage above `V_IL` during reset sampling (LED draws virtually zero current below `V_F`, so pull-down keeps node near 0 V — safe for strapping).
3. **`T101` (`749013011A`) Pinout & Polarity:**
   - `/tmp/vci.xml` connects: `1 (TD+) → ETH_PHY_TXP`, `2 (C_TD) → ETH_VDDA_3V3`, `3 (TD-) → ETH_PHY_TXN`, `6 (RD+) → ETH_PHY_RXP`, `7 (C_RD) → ETH_VDDA_3V3`, `8 (RD-) → ETH_PHY_RXN`; line side `16/14 → ETH_TXP/N`, `11/9 → ETH_RXP/N`, `15/10 → 75 Ω (R196/R197) → ETH_BS_COM → C190 (1 nF 2 kV) → GND`.
   - **Discrepancy to double-check:** Würth Elektronik `749013011A` datasheet text describes pins `1–3 ↔ 16–14` as **`RD+/CRD/RD- ↔ RX+/CRX/RX-`** and `6–8 ↔ 9–11` as **`TD+/CTD/TD- ↔ TX+/CTX/TX-`** (opposite labels from KiCad library `Transformer:Wuerth_749013011A`, and check dot polarity between `1↔16` and `6↔11`!). Because both transformers are identical 1:1 with integrated CMCs and `LAN8742A` supports HP Auto-MDIX, the link should still work, **but confirm exact dot/phase markings on the Würth PDF drawing** and verify Bob Smith `C190` (`1 nF 2 kV`) return to vehicle `GND` vs chassis ground (note `doip.kicad_sch` relays `K1204/K1205` sit between `T101` and `OBD` / `J102`).
4. **Reset/mux sequencing:** `U1900`/`U1901` (`SN74CBTLV3257PWR`) pass `MODE[2:0]` nets directly to `U101` (`PC4`, `PC5`, `PA7`) when `MUX_OFF=0` (`R1901=10k` PD). Keeping `PF1` HIGH during `U105` reset ensures STM32 pins cannot override `R182–R184` straps during POR.

---

## 4. Exact Manufacturer Sources & Unresolved Items

### Manufacturer Sources Referenced
1. **Microchip `LAN9374` Product Page & Product Brief:**
   - https://www.microchip.com/en-us/product/LAN9374
   - https://ww1.microchip.com/downloads/aemDocuments/documents/UNG/ProductDocuments/ProductBrief/LAN9372-3-4-Product-Brief-00003905.pdf (cited in `hardware/SWITCH.md`, Table 3-3 & Table 3-4)
   - Full datasheet: *LAN9372, LAN9373, LAN9374 Data Sheet* (Microchip, 128-TQFP-EP `ZMX-128`; strap weak pull-ups ~70 kΩ, `T1_EXTRES`/`EXTRES` = 6.49 kΩ, `CAS`/`VPHY` mapping).
2. **Texas Instruments `DP83TG720S-Q1`:**
   - https://www.ti.com/lit/ds/symlink/dp83tg720s-q1.pdf (Datasheet **SNLS604**; 36-pin VQFN, `RX_D[2:0]` `MAC[2:0]` bootstrap table, `LED0/MS`, `LED1/AUTO`, `VSLEEP/WAKE/INH`, `DNC[17:20]`, RGMII/SGMII difference vs `DP83TG720R-Q1`)
   - TI Application Report **SNLA371** (*DP83TG720: Configuring for Open Alliance Specification Compliance*) & `DP83TG720` schematic checklist (MDI 100 nF 100 V / 4.7 nF / 1 kΩ 1% / 100 kΩ termination & package guidance).
3. **Murata `DLW32MH101XT2`:**
   - https://www.murata.com/en-global/pim/details/?partNum=DLW32MH101XT2# (3.2 × 2.5 mm / 1210, 80 µH min-tol / 100 µH typ., 100 mA, 50 Vdc, 125 Vdc withstand, DCR 2.6 Ω ±20%, AEC-Q200, coupled windings `1–4` and `2–3`).
4. **TDK `ACT1210G-101-2P-TL00`:**
   - https://product.tdk.com/en/search/emc/emc/cmf_cmc/info?part_no=ACT1210G-101-2P-TL00
   - https://product.tdk.com/en/system/files/dam/doc/product/emc/emc/cmf_cmc/catalog/cmf_automotive_signal_act1210g_en.pdf (windings `1–4` and `2–3`, EIA 1210 / 3.2 × 2.5 mm).
5. **Microchip `LAN8742A` / `LAN8742Ai-CZ`:**
   - Datasheet **DS00001989A** (`VDDCR`: 470 pF + ≥ 1.0 µF ESR ≤ 1.0 Ω; `RBIAS`: 12.1 kΩ 1%; `MODE[2:0]`, `PHYAD0`, `nINTSEL`, `REGOFF` straps).
6. **Würth Elektronik `749013011A`:**
   - WE-LAN 10/100BASE-TX SMT Transformer datasheet (`we-online.com`, 1:1 turns ratio, 350 µH min, 1.5 kVrms isolation, integrated CMC, 16-pin SMD).

### Honestly Unresolved Items (Require Full PDF Manual Check Before Tape-Out)
1. **Exact `LAN9374` full Data Sheet strap bit tables** for `RGMII1_MODE[1:0]`, `RGMII2_MODE[1:0]`, `RGMII1_SPEED`, `RGMII2_SPEED`, `MII1_PHY_MODE`, `MII2_PHY_MODE`, `SDO/SWITCH_EN`, `LED_2/IBA_DIS`, `LED_1`, `CASCADE_EN`, `CASCADE_ID`, and `TX_EN_2/VPHY_ADD` — the full DS PDF is not exposed verbatim in public search results; verify **every** row in §1.2 directly inside the official Microchip PDF (especially RGMII1 internal clock delay vs `U1800` Shift mode).
2. **`DP83TG720S-Q1` `STRP_1` (pin 14) & `RX_CTRL` (pin 15) default `PHYADD` mapping** and exact `1 kΩ / 4.7 nF` vs `100 nF` coupling topology for OPEN Alliance TC12 margin (SNLA371 Table/Figure check on exact PDF).
3. **`LAN9374` `R1640/R1641/C1642` CM termination placement** (PHY side vs connector side of `FL1600`) against Microchip's LAN9374 reference schematic.
4. **`749013011A` exact dot/winding phase orientation** on Würth PDF schematic drawing vs KiCad `Transformer:Wuerth_749013011A` symbol, plus `LAN8742A` DS00001989A LED active-high/low table verification for `D181`/`D182`.
5. **`Y105` 25 MHz crystal `CL` & GND pads** (not populated with MPN in `/tmp/vci.xml`).
6. **`R1800`/`R1801`/`R1802` physical footprint sizes** (verify ≥ 0805 / 2010 for ESD/surge rating).
7. **Automotive qualification** of `U105` (`LAN8742Ai-CZ`, industrial) and `U1801` (`TPS62160DGK`, non-Q1), plus `ZMX-128` thermal vias and `ACT1210G` land pattern.
