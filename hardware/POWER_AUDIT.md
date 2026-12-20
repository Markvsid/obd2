# Power Subsystem Electrical & Datasheet Audit (`power.kicad_sch`)

> Gemini review of an earlier revision. Some recommendations were superseded. See [current dispositions](AUDIT.md) before using any values or making changes.

**Status:** Engineering draft — schematic audited and targeted faults fixed on `hardware/power.kicad_sch` only. **Hold fabrication, vehicle connection, and ECU programming** pending resolution of open compliance and thermal items listed in §7.

**Scope:** Requirements §§10, 13, 14 of `Universal_OBDII_USB_VCI_Hardware_Requirements_v3.md`. Reference designators `800–899` (vehicle ground domain `GND`). No other schematic sheets, symbol/footprint library tables, or `VCI.*` files were modified.

---

## 1. Primary Manufacturer Sources

| Ref(s) | Part Number | Manufacturer | Primary Datasheet / Reference |
|---|---|---|---|
| `F801`, `F802` | `099707.5` (099707.5WXN) | Littelfuse | 997 Series MINI® 58 V Fast-Acting Blade Fuse Datasheet (1000 A @ 58 VDC, 10.85 mΩ typ, I²t = 68 A²s) |
| `F801`, `F802` holder | `3568` | Keystone Electronics | Keystone 3568 Vertical THM MINI Blade Fuse Holder Datasheet (compatible with Littelfuse 297/997) |
| `J801` | `PT 1,5/ 2-5,0-H` (`1935161`) | Phoenix Contact | Phoenix Contact 1935161 Datasheet (17.5 A IEC, 250 V III/3, 400 V III/2, 1.5 mm² / 26–16 AWG) |
| `D801`, `D802` | `SM8S36CA` | Vishay / Littelfuse | DO-218AB 6.6 kW (10/1000 µs) Bidirectional Automotive TVS (`V_RWM = 36 V`, `V_BR = 40.0–44.2 V`, `V_C = 58.1 V @ 114 A`); Vishay 88387 land pattern |
| `U801`, `U802` | `LTC4364HMS-2` | Analog Devices / LTC | [LTC4364-1/LTC4364-2 Datasheet](https://www.analog.com/media/en/technical-documentation/data-sheets/ltc4364-1-4364-2.pdf) (MSOP-16, auto-retry `-2`) |
| `Q801–Q804` | `BUK7Y12-100E` | Nexperia | BUK7Y12-100E Datasheet (LFPAK56 / SOT669, 100 V, 12 mΩ max @ 25 °C / ~27 mΩ @ 175 °C, `V_GS = ±20 V`, `R_th(j-mb) = 0.63 K/W`) |
| `Q805` | `BSS123` (was `2N7002`) | onsemi / Nexperia | BSS123 Datasheet (SOT-23, 100 V `V_DS`, `I_D = 170 mA`, `V_GS(th) = 0.8–2.0 V`, `R_DS(on) ≤ 10 Ω @ 4.5 V`) |
| `D803` | `BZT52C10` | Diodes Inc. / Vishay | BZT52C10 SOD-123 10 V Zener Datasheet (`V_Z = 9.4–10.6 V @ 5 mA`, `V_F ≤ 0.9 V @ 10 mA`, `P_D = 500 mW`) |
| `U803` | `LM76005RNPR` | Texas Instruments | [LM76005 Datasheet (SNVSBK5A)](https://www.ti.com/lit/ds/symlink/lm76005.pdf) (3.5–60 V, 5 A sync buck, WQFN-30 RNP0030B, `R_θJA = 18.8 °C/W`) |
| `L801` | `XAL7070-682` | Coilcraft | XAL7070 Series Datasheet (6.8 µH ±20%, `DCR = 17.84/19.62 mΩ`, `I_sat = 12.8 A`, `I_rms = 6.8 A @ +20 °C / 9.2 A @ +40 °C`) |
| `U804` | `TPS62132RGTR` | Texas Instruments | [TPS6213x Datasheet (SLVSAG7)](https://www.ti.com/lit/ds/symlink/tps62130.pdf) (3–17 V, 3 A fixed 3.3 V buck, VQFN-16 RGT, `R_θJA = 45 °C/W`) |
| `L802` | `XAL4020-222` | Coilcraft | XAL4020 Series Datasheet (2.2 µH ±20%, `DCR = 35.2/38.7 mΩ`, `I_sat = 5.6 A`, `I_rms = 4.0 A @ +20 °C / 5.5 A @ +40 °C`) |
| `U805` | `LM809M3-2.93/NOPB` | Texas Instruments | [LM809/LM810 Datasheet](https://www.ti.com/lit/ds/symlink/lm809.pdf) (SOT-23, 2.93 V threshold, active-low **push-pull** output) |
| `U806–U808` | `INA238IDGSR` | Texas Instruments | [INA238 Datasheet](https://www.ti.com/lit/ds/symlink/ina238.pdf) (TSSOP-10 / VSSOP-10 DGS0010A, 0–85 V CM, 16-bit I²C) |
| `U809` | `MCP9808-E/MS` | Microchip | [MCP9808 Datasheet](https://ww1.microchip.com/downloads/en/DeviceDoc/22203b.pdf) (MSOP-8, ±0.25 °C typ, −40 to +125 °C) |
| `U810` | `TCA9535PWR` | Texas Instruments | [TCA9535 Datasheet](https://www.ti.com/lit/ds/symlink/tca9535.pdf) (TSSOP-24 PW, 16-bit I²C GPIO, **no internal pull-ups**) |

---

## 2. Faults Found & Fixes Applied to `hardware/power.kicad_sch`

| # | Severity | Ref(s) | Fault | Fix Applied |
|---|---|---|---|---|
| 1 | **HIGH** | `Q805` | `2N7002` (`V_DS(max) = 60 V`) sits on `OBD_SHDN_N` pulled up via `R811 = 100 kΩ` to `OBD_FUSED`. `SM8S36CA` clamps at `V_C(max) = 58.1 V @ 114 A`, leaving only **1.9 V margin** (exceeded by dynamic overshoot). `V_GS(th)(max) = 2.5 V` also left minimal overdrive at 6.3 V. | Replaced `Q805` value/MPN with **`BSS123`** (100 V `V_DS(max)`, SOT-23 pin-identical `1=G, 2=S, 3=D`, `V_GS(th) = 0.8–2.0 V`). Added datasheet URL. |
| 2 | **MEDIUM** | `R826` | `47 kΩ / 33 kΩ` divider produced only `2.60 V` at `AUX_FUSED = 6.3 V` (UV threshold). | Changed `R826` `33k` → **`47k`** (`V_G = 3.15 V` @ 6.3 V, `6.00 V` @ 12 V, clamped at ~10 V by `D803` for `V_AUX ≥ 20 V`). |
| 3 | **HIGH** | `U810` (`P11–P17`) | Per TI TCA9535 datasheet, there are **no internal pull-up resistors** and all 16 I/Os boot as **inputs**. Floating CMOS inputs (pins 14–20) cause excessive supply current / shoot-through before firmware init. | Removed `no_connect` flags on `U810.14–20` and added **`R841–R847 = 10 kΩ`** (`R_0603_1608Metric`) pull-downs to `GND` with nested non-crossing orthogonal routing. |
| 4 | **MEDIUM** | `U805` / `U810.11` | `U805` (`LM809M3-2.93`) has a **push-pull** active-low `~RESET` output tied directly to `U810.11` (`P07`). Accidental firmware configuration of `P07` as output would cause direct push-pull contention. | Added **`R848 = 1 kΩ`** (`R_0603_1608Metric`) inline between `PWR_3V3_RST_N` and `U810.11` (`Net-(U810-P07)`). Direct drive from `U805.2` to `enable.kicad_sch` and `mutex.kicad_sch` on `PWR_3V3_RST_N` is preserved. |
| 5 | **MEDIUM** | `U805` | TI LM809 datasheet notes a `100 kΩ` pull-down keeps `~RESET` deterministically LOW when `V_CC < 1.1 V` during brownout/power-down. | Added **`R849 = 100 kΩ`** (`R_0603_1608Metric`) from `PWR_3V3_RST_N` to `GND` (33 µA @ 3.3 V). |
| 6 | **MEDIUM** | `U803` note | Sheet comment stated `500kHz (RT=78.7k)`. Per TI LM76005 (`SNVSBK5A`), `R_T(kΩ) = 38400/f_SW(kHz) - 14.33`, so `78.7 kΩ` actually programs **`412.8 kHz`** (~413 kHz; exact 500 kHz would be `62.47 kΩ`). | Kept `R827 = 78.7 kΩ` (better efficiency & `t_ON` margin) and corrected annotation to `413kHz (RT=78.7k per SNVSBK5A)`. |
| 7 | **MEDIUM** | Sec. C note | Sheet comment claimed `28x G6K-2F-Y-DC5 relays (~0.59A max)`, whereas the integrated VCI contains **53** `G6K-2F-Y-DC5` relays (`53 × 21.1 mA = 1.12 A` worst-case simultaneous). | Corrected annotation to `53x G6K-2F-Y-DC5 relays (1.12A max simultaneous)`. |
| 8 | **LOW** | Sec. A/B/F notes | Stale note referencing `PowerPAK SO-8L vs SO-8 generic pins D/G/S`; missing honest documentation of Pulse 1 negative clamp, linear SOA, and cross-sheet I²C pull-up parallel resistance. | Updated annotations accurately on `power.kicad_sch`. |

---

## 3. Pinout & Address Verification Matrix

### IC Pinouts Checked Against Manufacturer Datasheets

| Ref | Device (Package) | Verified Pin Assignments | Status |
|---|---|---|---|
| `U801`, `U802` | `LTC4364HMS-2` (MSOP-16) | `1=OUT, 2=SENSE, 3=NC, 4=DGATE, 5=SOURCE, 6=HGATE, 7=NC, 8=VCC, 9=~SHDN, 10=UV, 11=OV, 12=GND, 13=~FLT, 14=ENOUT, 15=TMR, 16=FB` | **PASS** |
| `Q801–Q804` | `BUK7Y12-100E` (LFPAK56) | `1,2,3=S, 4=G, 5/tab=D`. Common-source back-to-back: `Q801/Q803` (`HGATE`, `D=FUSED`), `Q802/Q804` (`DGATE`, `D=SNS`). | **PASS** |
| `Q805` | `BSS123` (SOT-23) | `1=G (AUX_PRIO_G), 2=S (GND), 3=D (OBD_SHDN_N)` | **PASS** |
| `U803` | `LM76005RNPR` (WQFN-30 RNP0030B) | `1–5=SW, 6=BOOT, 7=NC, 8=VCC, 9=BIAS (+5V), 10=RT, 11=SS/TRK, 12=FB, 13–15=AGND, 16=PGOOD, 17=SYNC/MODE (GND→PFM/DCM), 18=EN, 19/27–30=NC_GND, 20–22=PVIN, 23=NC, 24–26=PGND, 31/EP=AGND` | **PASS** |
| `U804` | `TPS62132RGTR` (VQFN-16 RGT) | `1–3=SW, 4=PG, 5=FB (GND→fixed 3.3V per DS), 6=AGND, 7=FSW (GND→2.5 MHz), 8=DEF (GND→3.30 V), 9=SS/TR, 10=AVIN, 11–12=PVIN, 13=EN, 14=VOS (+3V3), 15–16=PGND, 17/EP=GND` | **PASS** |
| `U805` | `LM809M3-2.93` (SOT-23) | `1=GND, 2=~RESET (push-pull), 3=VCC (+3V3)` | **PASS** |
| `U806–U808` | `INA238IDGSR` (TSSOP-10) | `1=A1, 2=A0, 3=~Alert, 4=SDA, 5=SCL, 6=VS (+3V3), 7=GND, 8=Vbus, 9=Vin-, 10=Vin+` | **PASS** |
| `U809` | `MCP9808-E/MS` (MSOP-8) | `1=SDA, 2=SCL, 3=Alert (OD), 4=GND, 5=A2, 6=A1, 7=A0, 8=VDD (+3V3)` | **PASS** |
| `U810` | `TCA9535PWR` (TSSOP-24) | `1=~INT, 2=A1, 3=A2, 4–11=P00–P07, 12=GND, 13–20=P10–P17, 21=A0, 22=SCL, 23=SDA, 24=VCC` | **PASS** |

### I²C Addresses (Verified — No Collisions with `0x20–0x24`, `0x26–0x27`, `0x44–0x45`, `0x48–0x4B`)

| Ref | Device | Straps | 7-Bit Address | Function / Notes |
|---|---|---|---|---|
| `U806` | `INA238IDGSR` | `A1=GND, A0=GND` | `0x40` | OBD branch (`R803 = 10 mΩ`, `Vbus = OBD_SNS`) |
| `U807` | `INA238IDGSR` | `A1=GND, A0=+3V3` | `0x41` | AUX branch (`R815 = 10 mΩ`, `Vbus = AUX_SNS`) |
| `U808` | `INA238IDGSR` | `A1=GND, A0=SDA` | `0x42` | Buck input (`R837 = 10 mΩ`, `Vbus = VBAT_SW`). **Note:** `A0=SDA` requires ≥100 ns hold time on MSB per TI datasheet. |
| `U809` | `MCP9808-E/MS` | `A2=A1=A0=GND` | `0x18` | PCB local temperature (−40 to +125 °C) |
| `U810` | `TCA9535PWR` | `A2=1, A1=0, A0=1` | `0x25` | Power fault/OK/PGOOD/alert/reset/temp-alert expander |

**`INA238` Range Note:** With `R_shunt = 10 mΩ`, `ADCRANGE = 0` (±163.84 mV) gives **±16.384 A FS / 0.5 mA LSB**. `ADCRANGE = 1` (±40.96 mV = ±4.096 A FS) **clips below the 5.0 A LTC4364 current limit** — firmware must configure `ADCRANGE = 0`. All three INA238 devices tolerate 0–85 V on `Vin+`, `Vin-`, and `Vbus` with `VS = 0 V`.

---

## 4. Electrical Calculations

### 4.1 LTC4364HMS-2 Surge Stopper / Ideal Diode (`U801` OBD, `U802` AUX)

| Parameter | Formula / Components | Calculated Value | Limit / Margin |
|---|---|---|---|
| UV rising / falling | `1.25 V × (1 + 100k/24.9k)` (50 mV hyst) | **6.270 V** / **6.019 V** | Allows 12 V cold crank |
| OV rising / falling | `1.25 V × (1 + 309k/10k)` (12 mV hyst) | **39.875 V** / **39.492 V** | Disables retry above 39.9 V |
| FB clamp (`VBAT_PROT`) | `1.25 V × (1 + 280k/10k)` (±2.4% `V_FB`, ±1% R) | **36.25 V** (34.70–37.84 V) | Below `LM76005` 60 V op / 65 V abs max |
| OC limit / short foldback | `50 mV / 10 mΩ` (`25 mV` when `V_OUT < 1.5 V`) | **5.00 A** / **2.50 A** | Below `F801/F802` 7.5 A rating |
| `C_TMR` = 100 nF, OV @ 58.1→36.25 V | `ΔV = 21.85 V`, `I_TMR(UP)OV = 15.75 µA` | `t_OV =` **9.94 ms** | `P_FET = 109.2 W @ 5 A` (**see §7!**) |
| `C_TMR` = 100 nF, OV @ 75→36.25 V | `ΔV = 38.75 V`, `I_TMR(UP)OV = 26.63 µA` | `t_OV =` **6.69 ms** | `P_FET = 193.8 W @ 5 A` (**see §7!**) |
| `C_TMR` = 100 nF, OC @ 12→5 V | `ΔV = 7.0 V`, `I_TMR(UP)OC = 31.84 µA` | `t_OC =` **4.24 ms** | `P_FET = 35.0 W`, `E = 148.4 mJ` |
| `C_TMR` = 100 nF, OC @ 24→5 V | `ΔV = 19.0 V`, `I_TMR(UP)OC = 72.16 µA` | `t_OC =` **1.87 ms** | `P_FET = 95.0 W`, `E = 177.7 mJ` |
| `C_TMR` = 100 nF, OC @ 36→5 V | `ΔV = 31.0 V`, `I_TMR(UP)OC = 112.48 µA` | `t_OC =` **1.20 ms** | `P_FET = 155.0 W`, `E = 186.0 mJ` |
| `C_TMR` = 100 nF, SC @ 28→0 V | `ΔV = 28.0 V`, `I_TMR(UP)OC = 102.40 µA`, `2.5 A` | `t_OC =` **1.32 ms** | `P_FET = 70.0 W`, `E = 92.3 mJ` |

*Note on `R801`/`R813` (`10 Ω` 0805 on `VCC`):* Drops only ~10 mV at `I_CC ≈ 1 mA` (good for cold crank), but provides negligible clamping current limiting during high-energy pulses exceeding `LTC4364` limits.

### 4.2 AUX Priority Arbitration (`Q805` `BSS123`, `R825 = 47 kΩ`, `R826 = 47 kΩ`, `D803` `BZT52C10`)

| `AUX_FUSED` | `V_G` (`AUX_PRIO_G`) | `I_R825` | `P_R825` (0603, 100 mW) | `P_D803` (SOD-123, 500 mW) | Notes |
|---:|---:|---:|---:|---:|---|
| 6.3 V | 3.15 V | 0.07 mA | 0.2 mW | 0.00 mW | +1.15 V above `BSS123` `V_GS(th)(max) = 2.0 V` (was 2.60 V) |
| 12.0 V | 6.00 V | 0.13 mA | 0.8 mW | 0.00 mW | Firmly enhanced (`I_D` req ≈ 0.12 mA) |
| 24.0 V | 10.00 V | 0.30 mA | 4.2 mW | 0.85 mW | Clamped by `D803` |
| 36.0 V | 10.00 V | 0.55 mA | 14.4 mW | 3.40 mW | Safe margin |
| 58.1 V | 10.00 V | 1.02 mA | 49.2 mW | 8.11 mW | 49% of 0603 rating at TVS peak |
| −40.0 V | −0.90 V | 0.83 mA | 32.5 mW | 0.73 mW | `D803` forward-clamps gate safe vs ±20 V |

### 4.3 `+5V` / 5 A Buck (`U803` `LM76005RNPR`, `L801` `XAL7070-682`)

- `f_SW = 38400 / (78.7 + 14.33) =` **412.8 kHz** (`T = 2423 ns`)
- `V_OUT`: `5.016 V` (using `V_FB = 1.000 V`) / **`5.046 V`** (using `V_FB = 1.006 V` typ) — +0.9% nominal, compensates distribution drops
- `EN` UVLO (`392k / 100k`): **5.92 V** rising (`V_ENH = 1.204 V`), **4.87 V** falling (`V_ENL = 0.99 V`)
- Soft-start (`C812 = 22 nF`, `I_SS = 2 µA`): **`t_SS = 11.0 ms`**

| `V_IN` | Duty `D` | `t_ON` (vs 70 ns min) | `ΔI_L` p-p | `I_PK` (@ 5 A) | `I_RMS` (@ 5 A) | `P_L` (max DCR) |
|---:|---:|---:|---:|---:|---:|---:|
| 12.00 V | 0.418 | 1013 ns (14.5×) | 1.04 A | 5.52 A | 5.01 A | 0.49 W |
| 24.00 V | 0.209 | 506 ns (7.2×) | 1.41 A | 5.71 A | 5.02 A | 0.49 W |
| 36.25 V | 0.138 | 335 ns (4.8×) | 1.54 A | 5.77 A | 5.02 A | 0.49 W |
| 58.10 V | 0.086 | 209 ns (3.0×) | 1.63 A | 5.82 A | 5.02 A | 0.49 W |

`L801` margin at 5 A full load: `I_sat = 12.8 A` (**2.2×** `I_PK`), `I_rms = 6.8 A` @ +20 °C rise (**1.35×**).

### 4.4 `+3V3` / 3 A Buck (`U804` `TPS62132RGTR`, `L802` `XAL4020-222`)

- Fixed `3.30 V` output (`FB = GND`, `DEF = GND`, `VOS = +3V3`), `f_SW = 2.5 MHz` (`FSW = GND`)
- `D = 3.30 / 5.016 = 0.658`
- `ΔI_L = 3.30 × (1 − 0.658) / (2.5 MHz × 2.2 µH) =` **0.205 A p-p** (6.8% of 3 A)
- `I_PK = 3.10 A` (`I_sat = 5.6 A`, **1.8×**), `I_RMS = 3.00 A` (`I_rms = 4.0 A` @ +20 °C rise, **1.33×**), `P_L(max DCR) = 0.35 W`
- Soft-start (`C821 = 3.3 nF`, `I_SS = 2.5 µA`, `V_ref = 1.25 V`): **`t_SS = 1.65 ms`**

### 4.5 Hold-Up, Shunts, LEDs, and Pull-Ups

- **Bulk hold-up (`C807` + `C808` = 440 µF nominal, 63 V):** Ideal `t = C·ΔV / I`:
  - `ΔV = 2 V`: `880 µs @ 1 A`, **`440 µs @ 2 A`**, `293 µs @ 3 A` (before aging/ESR/tolerance).
  - `12 V → 6 V (ΔV = 6 V) @ 2 A`: **`1.32 ms`**; `24 V → 6 V (ΔV = 18 V) @ 2 A`: **`3.96 ms`**.
- **Shunts (`R803`, `R815`, `R837` = 10 mΩ, 1 W, 1%, 2512):** `0.01 W @ 1 A`, `0.09 W @ 3 A`, **`0.25 W @ 5 A`** (25% of rating), `0.562 W @ 7.5 A`.
- **Fuse (`F801`, `F802`, `10.85 mΩ` typ):** `54.2 mV` / **`0.271 W @ 5 A`**.
- **Status LEDs (`V_F ≈ 2.0 V` green):** `D804` (`R833 = 1.5 kΩ`, +5 V) = **2.01 mA** (`P_R = 6.1 mW`); `D805` (`R836 = 1.0 kΩ`, +3.3 V) = **1.30 mA** (`P_R = 1.7 mW`).
- **Relay Coil Budget:** 53× `G6K-2F-Y-DC5` = **1.12 A @ 5 V (5.6 W)** if all energized simultaneously (upper bound; actual active count is lower due to mutual exclusion).
- **Cross-sheet I²C Pull-Ups (observation only — other sheets untouched):** `R112/R113` (`1.5 kΩ`, `core.kicad_sch`) `||` `R790/R791` (`4.7 kΩ`, `buses.kicad_sch`) = **`1.137 kΩ`**, giving `I_sink =` **`2.90 mA @ 3.3 V`** (97% of 3.0 mA Fast-Mode spec).

---

## 5. Thermal Budget & Continuous Current Limits (`T_A = +85 °C` Target)

| Component | `R_θJA` / `R_θ(j-mb)` | Condition (Estimated η) | `P_loss` | `ΔT` | `T_J` @ 85 °C | Limit (`T_J(max)`) | Status |
|---|---|---|---:|---:|---:|---:|---|
| `U803` `LM76005RNPR` | `18.8 °C/W` (JEDEC) | `5 V @ 1.5 A` (92%) | 0.65 W | +12.3 °C | 97.3 °C | 125 °C op | **PASS** (+27.7 °C) |
| `U803` `LM76005RNPR` | `18.8 °C/W` (JEDEC) | `5 V @ 3.0 A` (91%) | 1.49 W | +28.0 °C | 113.0 °C | 125 °C op | **PASS** (+12.0 °C) |
| `U803` `LM76005RNPR` | `18.8 °C/W` (JEDEC) | `5 V @ 5.0 A` (89%) | 3.10 W | +58.3 °C | **143.3 °C** | 125 °C op | **DERATE** (exceeds +18.3 °C!) |
| `U804` `TPS62132RGTR` | `45.0 °C/W` (JEDEC) | `3.3 V @ 1.0 A` (93%) | 0.25 W | +11.2 °C | 96.2 °C | 125 °C op | **PASS** (+28.8 °C) |
| `U804` `TPS62132RGTR` | `45.0 °C/W` (JEDEC) | `3.3 V @ 2.0 A` (91%) | 0.65 W | +29.4 °C | 114.4 °C | 125 °C op | **PASS** (+10.6 °C) |
| `U804` `TPS62132RGTR` | `45.0 °C/W` (JEDEC) | `3.3 V @ 3.0 A` (88%) | 1.35 W | +60.8 °C | **145.8 °C** | 125 °C op | **DERATE** (exceeds +20.8 °C!) |
| `Q801–Q804` `BUK7Y12-100E` | `0.63 K/W` (j-mb) | DC `3 A` (`R_DS ≈ 15 mΩ`) | 0.135 W/ea | <1 °C (j-mb) | ~86 °C + PCB | 175 °C | **PASS** (conduction) |
| `Q801–Q804` `BUK7Y12-100E` | `0.63 K/W` (j-mb) | DC `5 A` (`R_DS = 27 mΩ` hot) | 0.675 W/ea | <1 °C (j-mb) | PCB-limited | 175 °C | **CHECK** PCB copper area |

**Practical continuous thermal envelope at `T_A = +85 °C` without extra heatsinking:**
- `+5V` rail total (including `+3V3` buck input power): **≤ 3.5 A continuous** (peaks up to 5.0 A brief).
- `+3V3` rail: **≤ 2.0 A continuous** (peaks up to 3.0 A brief).
- Note that `R_θJA` assumes JEDEC 4-layer test board copper and thermal vias; the target 6-layer 1 oz PCB with solid ground planes and thermal vias under `U803`/`U804` EP should be measured thermally at full simultaneous bus traffic.

---

## 6. Verification Results

- **Standalone `power.kicad_sch` netlist & ERC:** 104 components, 0 duplicate references, `R841–R849` verified pin-by-pin (`R841–R847.2` and `R849.2` on `GND`; `R848` inline `Net-(U810-P07)` ↔ `PWR_3V3_RST_N`). Zero new electrical ERC violations compared to baseline.
- **Integrated `VCI.kicad_sch` ERC (`kicad-cli sch erc --severity-all`):** 0 electrical errors and 0 electrical warnings across all 1,290 components (only sandbox-expected `lib_symbol_issues` / `footprint_link_issues` due to read-only `/Users/.../Library/Preferences/kicad/10.0`).
- **Visual PDF check:** `power.kicad_sch` plotted via `kicad-cli sch export pdf` — all new components (`R841–R849`) cleanly routed with zero crossings and zero label collisions.
- **Repository check script note:** Running `python3 hardware/check.py` passed all component/net/contact checks through 8,192 programming/pin-15 states and 128 SCI states, then exited with `KeyError: 'SCI_ARMED'` inside `sci.kicad_sch` logic validation (unrelated sheet outside scope; not touched).

---

## 7. Open / Unresolved Items (Honest Release Blockers)

1. **CRITICAL — ISO 7637-2 Pulse 1 Negative Clamp vs. `LTC4364` Abs Max:** Bidirectional `SM8S36CA` clamps negative high-energy transients (e.g., Pulse 1, −100 V to −600 V) at **`−58.1 V`**, which forward-biases `Q801`/`Q803` body diodes and pulls `OBD_MID`/`AUX_MID` (`U801.SOURCE`/`U802.SOURCE`) to **`~−57.4 V`**, exceeding the `LTC4364` **`−40 V` absolute maximum rating** by ~17–18 V. *Options for rev B:* (a) switch to unidirectional `SM8S36A` (trades non-destructive reverse-battery blocking — blows fuse on sustained reverse polarity), (b) add a low-drop 100 V series Schottky/ideal-diode stage before the TVS, or (c) add a dedicated negative-surge clamp rated below −40 V with series impedance. Bench qualification required.
2. **HIGH — `BUK7Y12-100E` Linear-Mode SOA:** `BUK7Y12-100E` is a high-density TrenchMOS switching FET (subject to hot-spotting / current filamentation in linear mode at elevated `V_DS` and `T_mb = 85 °C`). Under `OV @ 58.1 V → 36.25 V`, `t_OV = 9.94 ms` at `P = 109.2 W`; under `OC @ 24 V → 5 V`, `t_OC = 1.87 ms` at `P = 95 W`. Qualify with actual load-dump waveforms and starting `T_mb = 85 °C`, or substitute a linear-mode-rated MOSFET (e.g., Nexperia NextPower Live / SOA-characterized device) and/or reduce `C803`/`C806`.
3. **HIGH — Full-Load Thermal Derating at `+85 °C`:** Both `LM76005` (`5 A` → `143 °C`) and `TPS62132` (`3 A` → `146 °C`) exceed `T_J(max) = 125 °C` at JEDEC `R_θJA`. Measure actual system power across both STM32H743s, Cmod A7 FPGA, T1 switch, PHYs, USB, and active relays; confirm thermal vias/copper area or add derating/enclosure airflow.
4. **MEDIUM — Auxiliary Fault Fallback:** `Q805` inhibits `OBD_SHDN_N` whenever `AUX_FUSED ≥ ~6.3 V`, even if `U802` has tripped into OC/OV retry or fault shutdown. Test weak, bouncing, and faulted auxiliary supplies on the bench.
5. **MEDIUM — Capacitor DC Bias Derating:** `C816`/`C817` (`47 µF 10 V` 1210 on `+5V`) and `C822`/`C823` (`22 µF 10 V` 0805 on `+3V3`) lose significant capacitance at 50–66% DC bias. Verify effective capacitance with chosen MPN DC-bias curves (or upgrade to 16 V dielectric).
6. **MEDIUM — Cross-Sheet I²C Pull-Up Strength:** Effective parallel pull-up across `core.kicad_sch` (`1.5 kΩ`) and `buses.kicad_sch` (`4.7 kΩ`) is **`1.137 kΩ`** (`2.90 mA @ 3.3 V`). Confirm `V_OL` across all I²C targets (`TCA9535`, `INA238`, `MCP9808`, `ADS1115`) and depopulate one pair if needed during parent integration.
7. **MEDIUM — Unqualified Provisional Footprints & Standards:** `VCI:DO-218AB` land pattern must be verified against the exact chosen `SM8S36CA` vendor (Vishay vs. Littelfuse). Fuse holder retention/temperature rise, `LM76005` / `TPS62132` inductor saturation over −40 to +85 °C, standby leakage current (`J2600` open/closed, dividers, unpowered pins), and full ISO 7637-2 / ISO 16750-2 / ISO 10605 / CISPR 25 compliance remain open. No blanket 24 V approval applies.
8. **LOW — Kelvin Sensing & PCB Layout:** Route `U806–U808` (`Vin+`/`Vin-`) and `U801–U802` (`SENSE`/`OUT`) as Kelvin differential pairs directly to the `R803`/`R815`/`R837` 2512 pads. Keep `U803`/`U804` input-cap → PVIN → PGND switching loops minimal with stitched thermal vias under exposed pads.
