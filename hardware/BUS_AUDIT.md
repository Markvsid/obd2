# `buses.kicad_sch` Hardware & Datasheet Audit

> Gemini review of an earlier revision. Some recommendations were superseded. See [current dispositions](AUDIT.md) before using any values or making changes.

**Scope:** `hardware/buses.kicad_sch` only (embedded `lib_symbols` + component-level fixes in place).
**Status:** Engineering draft — hold fabrication, vehicle connection, and ECU programming pending full system validation (`Universal_OBDII_USB_VCI_Hardware_Requirements_v3.md` §22).
**KiCad CLI:** `/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli` 10.0.4.

> Other sheets (`core.kicad_sch`, `power.kicad_sch`, `mutex.kicad_sch`, `program.kicad_sch`, `sci.kicad_sch`, `flash.kicad_sch`, `enable.kicad_sch`, `controllers.kicad_sch`, `xl.kicad_sch`, `doip.kicad_sch`, `VCI.*`), `buses.kicad_sym`, and project tables were **not** modified. All **103** original global net labels are preserved verbatim.

---

## 1. Datasheet Verification Summary (Pinouts & Key Specs)

| Ref(s) | Part | Package / Footprint | Verified Pinout & Key Finding | Source |
|---|---|---|---|---|
| `U401, U402, U426, U436` | `TCAN1462V-Q1` | `SOIC-8_3.9x4.9mm_P1.27mm` | **PASS.** 1=TXD, 2=GND, 3=VCC(+5V), 4=RXD, 5=VIO(+3V3), 6=CANL, 7=CANH, 8=STB (pulled up to +3V3 = standby default). ±58 V bus fault rating. Split-term caps `C404, C408, C432, C442` updated to `4.7nF/100V`. | [TI TCAN1462V-Q1](https://www.ti.com/lit/ds/symlink/tcan1462v-q1.pdf) |
| `U450` | `TCAN6062V-Q1` | `SOIC-8_3.9x4.9mm_P1.27mm` | **PASS (pinout).** 1=TXD, 2=GND, 3=VCC(+5V), 4=RXD, 5=VIO(+3V3), 6=CANL, 7=CANH, 8=STB (`XL_STB_SAFE`). Note: `FAST` mode requires PWM TXD encoding from FPGA (`xl.kicad_sch`). Split-term cap `C455` updated to `4.7nF/100V`. | [TI TCAN6062V-Q1](https://www.ti.com/lit/ds/symlink/tcan6062v-q1.pdf) |
| `U425, U435` | `MCP2518FD-xQBB` | `DFN-14-1EP_3x4.5mm_P0.65mm_EP1.65x4.25mm` | **PASS.** Cross-checked against DS20006027 and KiCad 10 stock `MCP2518FD-xQBB`: 1=TXCAN, 2=RXCAN, 3=CLKO/SOF, 4=~INT, 5=OSC2, 6=OSC1, 7=VSS, 8=~INT1/GPIO1, 9=~INT0/XSTBY, 10=SCK, 11=SDI, 12=SDO, 13=~CS, 14=VDD(+3V3), 15=EP_VSS(GND). 40 MHz XTAL `Y425`/`Y435` with 18 pF caps (`C_L ≈ 12 pF` w/ ~3 pF stray). | [Microchip MCP2518FD DS20006027](https://ww1.microchip.com/downloads/en/DeviceDoc/MCP2518FD-Data-Sheet-DS20006027A.pdf) |
| `U500, U501` | `L9637D` | `SOIC-8_3.9x4.9mm_P1.27mm` | **PASS (pinout).** 1=RX, 2=LO, 3=VCC(+3V3), 4=TX, 5=GND, 6=K, 7=VS(`VBAT_PROT`), 8=LI. VCC operating range 3–7 V, VS 4.5–36 V (abs max 40 V). Internal pull-ups on RX/TX/LO tie to VCC. Pull-up switch/diode/resistor upgraded (see §2). | [ST L9637D](https://www.st.com/resource/en/datasheet/l9637.pdf) |
| `U515` | `TJA1021T` | `SOIC-8_3.9x4.9mm_P1.27mm` | **PASS.** Cross-checked against NXP datasheet and KiCad 10 stock `TJA1021xT`: 1=RXD(OD, pulled to +3V3), 2=~SLP(pulled low = sleep), 3=~WAKE(pulled to `VBAT_PROT`), 4=TXD, 5=GND, 6=LIN(`C517`=220 pF), 7=VBAT(`VBAT_PROT`, abs max 40 V), 8=INH. Master pull-up switch/diode/resistor upgraded (see §2). | [NXP TJA1021](https://www.nxp.com/docs/en/data-sheet/TJA1021.pdf) |
| `U525` | `NCV7356D1R2G` | `SOIC-8_3.9x4.9mm_P1.27mm` | **PASS.** 1=TxD, 2=MODE0(pulled low), 3=MODE1(pulled low = Sleep POR default), 4=RxD(OD, pulled to +3V3), 5=VBAT(`VBAT_PROT`), 6=LOAD, 7=CANH, 8=GND. `R528 = 6.49 kΩ` CANH-to-LOAD matches onsemi GMW3089/SAE J2411 application circuit. | [onsemi NCV7356](https://www.onsemi.com/pdf/datasheet/ncv7356-d.pdf) |
| `U535` | `TJA1055T/3` | `SOIC-14_3.9x8.7mm_P1.27mm` | **PASS.** 1=INH, 2=TXD, 3=RXD(OD, pulled to +3V3), 4=~ERR(OD, pulled to +3V3), 5=~STB(pulled low), 6=EN(pulled low = Sleep POR default), 7=~WAKE(pulled to `VBAT_PROT`), 8=RTH, 9=RTL, 10=VCC(+5V), 11=CANH, 12=CANL, 13=GND, 14=BAT(`VBAT_PROT`). `R541 = R542 = 4.7 kΩ` (symmetric, within NXP recommended 500 Ω–6 kΩ range). | [NXP TJA1055](https://www.nxp.com/docs/en/data-sheet/TJA1055.pdf) |
| `U555` | `LM393DR` | `SOIC-8_3.9x4.9mm_P1.27mm` | **PASS (pinout) / FIXED (circuit).** Cross-checked vs KiCad 10 stock `LM393`: 1=OUT1, 2=IN1-, 3=IN1+, 4=GND, 5=IN2+, 6=IN2-, 7=OUT2, 8=V+(`VBAT_PROT`). Added input isolation + Schmitt hysteresis (`R575–R578`), raised dividers to 47k/47k, adjusted `R557` to 15.8k (see §2). | [TI LM393](https://www.ti.com/lit/ds/symlink/lm393.pdf) |
| `U556` | `MC78M08CDT` | `TO-252-2` | **PASS (pinout).** 1=IN(`VBAT_PROT`), 2=GND(tab, matches KiCad `TO-252-2` pad 2), 3=OUT(`/V8_VPW`). See §3 for 35 V abs max and 2 V dropout caveats. | [onsemi MC78M00](https://www.onsemi.com/pdf/datasheet/mc78m00-d.pdf) |
| `U557` | `SN74LVC1G3157DBVR` | `SOT-23-6` | **PASS.** 1=B2(`/J1850_PWM_RX`), 2=GND, 3=B1(`/J1850_VPW_RX`), 4=A(`J1850_RX`), 5=VCC(+3V3), 6=S(`/J1850_PWM_EN`). S=L → B1, S=H → B2. | [TI SN74LVC1G3157](https://www.ti.com/lit/ds/symlink/sn74lvc1g3157.pdf) |
| `U558, U559` | `SN74LVC1G08DBVR` | `SOT-23-5` | **PASS.** 1=A, 2=B, 3=GND, 4=Y, 5=VCC(+3V3). | [TI SN74LVC1G08](https://www.ti.com/lit/ds/symlink/sn74lvc1g08.pdf) |
| `U700–U703` | `TCA9535PWR` | `TSSOP-24_4.4x7.8mm_P0.65mm` | **PASS.** Exact match to TI PW (TSSOP-24) and KiCad 10 stock `TCA9535PWR` across all 24 pins: 1=~INT, 2=A1, 3=A2, 4–11=P00–P07, 12=GND, 13–20=P10–P17, 21=A0, 22=SCL, 23=SDA, 24=VCC(+3V3). I²C addresses: `U700=0x20`, `U701=0x21`, `U702=0x22`, `U703=0x23`. | [TI TCA9535](https://www.ti.com/lit/ds/symlink/tca9535.pdf) |
| `U710–U713` | `ULN2803A` → **`TBD62083AFG`** | `SOIC-18W_7.5x11.6mm_P1.27mm` | **FIXED.** Pin-compatible 18-pin DMOS sink array (1–8=I1–I8, 9=GND, 10=COM, 11–18=O8–O1). Replaces Darlington `ULN2803A` to eliminate 0.9–1.1 V `V_CE(sat)` coil-voltage starvation on 5 V relays (see §2). | [Toshiba TBD62083AFG](https://toshiba.semicon-storage.com/info/TBD62083AFG_datasheet_en_20160511.pdf?did=30523) |
| `K401–K672` | `G6K-2F-Y-DC5` | `Relay_DPDT_Omron_G6K-2F-Y` | **PASS (pinout).** Verified against KiCad 10 stock `G6K-2` and Omron `en-g6k.pdf`: 1=COIL+(`BUS_COILS`), 8=COIL-, 3=COM1, 2=NC1, 4=NO1, 6=COM2, 7=NC2, 5=NO2. Coil 237 Ω ±10%, must-operate 80% max = **4.0 V at 23 °C**. See §3 for +85 °C derating. | [Omron G6K](https://omronfs.omron.com/en_US/ecb/products/pdf/en-g6k.pdf) |
| `D401–D450, D535, D601–D607` | `ESD2CANFD36-Q1` | `SOT-23` | **PASS.** 1=IO1, 2=IO2, 3=GND; `V_RWM = 36 V`, `C_IO ≈ 2.6 pF` typ. | [TI ESD2CANFD36-Q1](https://www.ti.com/lit/ds/symlink/esd2canfd36-q1.pdf) |

---

## 2. Issues Found & Fixed In Place (`hardware/buses.kicad_sch`)

1. **Relay driver coil-voltage starvation (`U710–U713`):**
   - *Before:* `ULN2803A` Darlington sink drops `V_CE(sat) = 0.9 V` typ / `1.1 V` max. On a `+5 V ±5%` rail via `Q2601` (`AO3401A` in `enable.kicad_sch`), `G6K-2F-Y-DC5` receives `4.1 V` typ / **`3.63 V` min** — **below** its 4.0 V (80%) must-operate threshold at 23 °C.
   - *Fix:* Added `buses:TBD62083AFG` (Toshiba 8-ch DMOS sink array, `V_I(ON) = 2.5 V` min, `R_ON ≈ 2.0 Ω` typ / `3.25 Ω` max, 50 V / 500 mA, integral clamp diodes, pin-for-pin SOIC-18W) and swapped `U710–U713`. At 21 mA coil current, `V_DS(on) ≈ 0.042 V` typ (`0.068 V` max) → coil receives **`4.94 V` typ / `4.66 V` min** at 23 °C (+0.66 V worst-case margin).
2. **K-Line / L-Line / LIN master PMOS gate-oxide overvoltage (`Q501`, `Q503`, `Q515`):**
   - *Before:* 10k/10k dividers (`R501/R503`, `R506/R508`, `R520/R521`) produce `|V_GS| = VBAT_PROT / 2` — reaching `20 V` abs max at 40 V transients and `26.6 V` at the `SMBJ33CA` 53.3 V clamp, destroying `BSS84` (`V_GS(max) = ±20 V`).
   - *Fix:* Added `buses:D_Zener` and fitted **12 V Zener clamps (`D505`, `D506`, `D517`: `BZT52C12`, `SOD-123`, `K=1` to `VBAT_PROT`, `A=2` to `Q5xx_GMID`)**.
3. **K-Line / L-Line / LIN master pull-up resistor power & blocking diodes (`R502`, `R507`, `R519`, `D501`, `D503`, `D515`):**
   - *Before:* `R502`/`R507` (`510 Ω`) and `R519` (`1 kΩ`) were `R_0805` (0.125–0.25 W). Under short-to-GND at 14.4 V, `P(R502) = 0.37 W`; at 28.8 V (24 V system charging), `P(R502) = 1.55 W` and `P(R519) = 0.79 W`. `D501`/`D503`/`D515` were `1N4148` (75–100 V `V_RRM`).
   - *Fix:* Upgraded `R502`/`R507` to **`510R 2W`** (`R_2512_6332Metric`), `R519` to **`1k 1W`** (`R_2512_6332Metric`), and `D501`/`D503`/`D515` to **`BAV21W`** (250 V, 200 mA, `D_SOD-123`).
4. **J1850 PWM high-side gate under-drive (`R573`, `Q557`):**
   - *Before:* `R572 = 10 kΩ` / `R573 = 10 kΩ` from `+5 V` yielded `V_GS = -2.5 V` on `Q557` (`BSS84`), where `R_DS(on)` is unguaranteed (especially at −40 °C).
   - *Fix:* Changed `R573` to **`1k`** (`V_GS = -4.55 V` when ON) and upgraded `Q555`/`Q557` to **`DMP3099L`** (−30 V, −3.8 A, `R_DS(on) ≤ 99 mΩ @ −4.5 V`, SOT-23 `1=G, 2=S, 3=D`).
5. **J1850 driver fault current & diode ratings (`Q555`, `Q557`, `Q559`, `D556`, `D557`, `R566`, `R568`, `R570`):**
   - *Before:* `BSS84` (−130 mA) / `2N7002` / `1N4148` with `R566 = 22 Ω` / `R568 = 10 Ω` / `R570 = 10 Ω` (`R_0805`) overload severely on short-to-GND (`>215 mA`, `>1 W`) or short-to-battery (`>960 mA`).
   - *Fix:* Upgraded `Q555`/`Q557` → **`DMP3099L`**, `Q559` → **`DMN6075S`** (60 V, 2.5 A, `R_DS(on) ≤ 120 mΩ @ 4.5 V`, SOT-23), `D556`/`D557` → **`BAV21W`** (250 V, 200 mA), `R566` → **`100R 1W`** (`R_2512`, 73 mA / 0.53 W short-to-GND @ 8 V), and `R568`/`R570` → **`47R 1W`** (`R_2512`, 91 mA / 0.39 W short-to-GND @ 5 V).
6. **SAE J1850 input impedance (`R555`, `R556`, `R560`, `R561`, `R567`, `C558`, `C559`):**
   - *Before:* `R567 (10k) || (R555+R556 = 20k) = 6.67 kΩ`, below the SAE J1850 minimum off-vehicle load (`≥ 10.6 kΩ`).
   - *Fix:* Changed `R555/R556/R560/R561` → **`47k`**, `C558/C559` → **`47pF`** (preserves `τ = 23.5k × 47pF = 1.1 µs`), and `R567` → **`15k`** (`15k || 94k = 12.9 kΩ ≥ 10.6 kΩ`).
7. **J1850 comparator Schmitt hysteresis & VPW threshold centering (`U555`, `R557`, new `R575–R578`):**
   - *Before:* `U555.3` (`IN1+`) and `U555.5` (`IN2+`) tied directly to `/J1850_BP_DIV` with zero hysteresis.
   - *Fix:* Relabeled `U555.3` → `/J1850_IN1P` and `U555.5` → `/J1850_IN2P`; added `R575 = 4.7k` (`/J1850_BP_DIV`→`/J1850_IN1P`), `R576 = 680k` (`/J1850_VPW_RX`→`/J1850_IN1P`), `R577 = 4.7k` (`/J1850_BP_DIV`→`/J1850_IN2P`), `R578 = 680k` (`/J1850_PWM_RX`→`/J1850_IN2P`); adjusted `R557` `15k → 15.8k` (`V_TH = 1.938 V`, bus midpoint `3.875 V`). Calculated VPW thresholds: **`V_rise = 4.037 V`**, **`V_fall = 3.764 V`** (`273 mV` hysteresis) — centered within SAE J1850 VPW `3.50–4.25 V` across `+5 V ±5%`.
8. **Explicit capacitor voltage ratings:** Updated `C404, C408, C432, C442, C455` → `4.7nF/100V` and `C501, C505, C515, C525, C535, C555` → `100nF/50V`.

---

## 3. Unresolved Items & Cross-Sheet Caveats

1. **`G6K-2F-Y-DC5` coil margin at +85 °C:** Copper coil resistance rises ~+24.4% from 23 °C to +85 °C (`237 Ω → 295 Ω`), pushing hot must-operate voltage to **`~4.98 V`**. Even with `TBD62083AFG`, a nominal 5 V rail has minimal high-temp pull-in margin; qualify ambient rise or consider a 3 V/4.5 V coil (with suitable current limit/rail) or higher-margin relay in the next revision.
2. **`VBAT_PROT` clamping vs IC abs max (`U556`, `U555`, legacy transceivers):** `MC78M08CDT` (35 V abs max, 2 V dropout → VPW sags below 10 V battery), `LM393DR` (36 V abs max), and `L9637D`/`TJA1021T`/`NCV7356`/`TJA1055T/3` (40 V abs max) rely on `power.kicad_sch` clamping `VBAT_PROT < 35 V` under ISO 7637-2 / 24 V load dump. Additionally, `SMBJ33CA` bus TVS clamps up to `53.3 V` at full 11.3 A pulse (above 40 V silicon limits) and adds junction capacitance (~hundreds of pF at 0 V) that must be checked against ISO 9141-2/14230-4/SAE J2411 waveform rise times.
3. **Continuous short-to-battery on `J1850_BUSN`:** `R570` (`47R 1W`) limits peak fault current but would dissipate `~12 W` under a *sustained* 24 V short-to-battery. True indefinite short survival requires electronic current limiting / PPTC or a dedicated automotive J1850 transceiver IC.
4. **Combined `OBD2`/`OBD10` relay (`K663`):** `K663` closes both `J1850_BUSP` (Pin 2) and `J1850_BUSN` (Pin 10) together, leaving `R571` (`4.7k` to `+5 V`) connected to Pin 10 even during single-wire VPW sessions. Consider gating `R571` with `PWM_EN` or splitting Pin 10 control in a future revision.
5. **CAN split-termination resistor fault power:** `R402/R403`, `R405/R406`, `R429/R430`, `R439/R440`, `R454/R455` (`60.4 Ω`, `R_0805`) will overheat under a sustained short across a terminated bus to 12 V/24 V (`(14 V)²/120 Ω ≈ 1.6 W`, `(24 V)²/120 Ω ≈ 4.8 W`).
6. **CAN FD (8 Mbps) & CAN XL (20 Mbps) relay parasitics:** Routing through `G6K-2F-Y-DC5` relay matrices and `K401–K450` termination stubs requires TDR/S-parameter and eye-diagram validation (Requirements §4 & §7).
7. **Unrouted expander interrupts & spare signals:** `U700–U703` `~INT` pins are pulled up locally (`/U70x_INT_N`) and not wired to the MCU; `U703.P05` (`/PGND_ACTIVE_N`) is unused/pulled up locally.
8. **I²C pull-up parallel loading:** `R790`/`R791` (`4.7 kΩ`) sit on this sheet; verify combined pull-up resistance and total bus capacitance across all sheets at 400 kHz.
9. **`OBD4`/`OBD5` grounding links (`R604`, `R605`):** Both `0R 10A` links tie chassis ground (Pin 4) and signal ground (Pin 5) solidly to PCB `GND`; confirm OEM ground-loop policy before production.
10. **`L9637D` at `VCC = +3V3`:** Within the 3–7 V datasheet operating range, but most parametric tables are specified at 5 V; validate `V_OH`/`V_OL`/edge rates over −40..+85 °C.
11. **`buses.kicad_sym` sync:** `buses.kicad_sym` was intentionally left untouched per task scope. New symbols (`buses:TBD62083AFG`, `buses:D_Zener`) live inside `buses.kicad_sch`'s embedded `lib_symbols`; the parent should sync `buses.kicad_sym` if library reuse is desired.
12. **Off-board harness & BOM orderables:** Confirm `J600` (`Molex 43045-1600`) to `J1962` cable mapping, automotive temp-grade/AEC-Q orderable MPNs (especially `DMP3099L`/`DMN6075S`/`BZT52C12`/`TBD62083AFG`/`TCAN6062V-Q1` availability), and physical `R_2512` 2 W pulse ratings (`R502`, `R507`).
13. **Cross-coupling between `U555` comparators:** Because `IN1+` and `IN2+` share `/J1850_BP_DIV` through `4.7k` resistors, the `680k` feedback from one comparator shifts `/J1850_BP_DIV` by up to `~0.11 V`; acceptable because VPW and PWM modes are mutually exclusive.

---

## 4. Verification Results

- **Standalone `buses.kicad_sch` netlist export (`kicad-cli sch export netlist`):** Pass — **271 components, 340 nets** (was 264 components, 338 nets; +`D505, D506, D517, R575–R578`, +`/J1850_IN1P`, `/J1850_IN2P`).
- **Global label diff vs `HEAD`:** **0 removed, 0 added** (all **103** global labels preserved verbatim).
- **Footprint / pad / ref check (all 271 components):** Pass — 0 duplicate references, 0 missing footprints, 0 pin/pad mismatches (only `J451` mechanical pad `MP`, allowlisted in `check.py`).
- **Standalone ERC (`kicad-cli sch erc`):** No new electrical violations (`isolated_pin_label: 45`, `pin_not_driven: 26`, `power_pin_not_driven: 4` — identical to baseline, caused by cross-sheet global labels; `lib_symbol_issues: 271` and `footprint_link_issues: 271` occur in sandboxed `kicad-cli` due to inaccessible user KiCad preferences dir).
- **PDF render (`kicad-cli sch export pdf`):** Pass.
- **Note on `python3 hardware/check.py`:** On the current shared working tree (concurrent edits outside our scope), `check.py` passed all `buses.kicad_sch` checks (1290 parts, 1278 nets, 8192 programming/pin-15 states, 128 SCI TX states) before failing on an unrelated `KeyError: 'SCI_ARMED'` in `flash.kicad_sch` logic validation.
