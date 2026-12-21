# Independent Read-Only Audit: Programming, Guard, Flash, and Destinations

> Gemini review of an earlier revision. Some recommendations were superseded. See [current dispositions](AUDIT.md) and [PROGRAM.md](PROGRAM.md) before using any values or making changes.
> **Current-schematic status:** `U922` `RTN` (pins 8/17) is now separated from `GND`; `R937` uses 4-pad Kelvin `PCSR2512`; `U2003` references `SHUNT_N`; `U2900` provides a system-GND reference for `U1401`; `U920` monitors `VPROG_RAW`; `R941` is `4.7 kΩ`; `R926` is `470 Ω 2 W`; `D920`/`D930` are `SM6T30A`; `R2505`/`R2506` are `15 kΩ / 820 Ω`; `C2500` is `47 nF` (`τ = 470 µs`); and `HOST_OK` clears the latches. **Still open:** `SM6T30A` clamping (`41.5 V @ 14.5 A`, unidirectional `D930` negative conduction to `OBD5`), `Q930` ~6 W hot linear SOA, `BSP315P` drop at 5 V (`≤0.42 V @ 150 mA`), `U920`/`U921` input leakage, `LT3757A` DCM/compensation, `U1401` (20.68 V) vs `U922` (~21.2 V) OVP ordering, `U1403`/`U2510` POR/async release, `R926` enclosure derating, `C2500` vs 1 ms recovery target, and `150 mA` / `300 mA` setpoint tolerances.

**Date:** 2026-12-20  
**Scope:** Read-only audit of [program.kicad_sch](program.kicad_sch) (125 comps), [guard.kicad_sch](guard.kicad_sch) (22 comps), [flash.kicad_sch](flash.kicad_sch) (45 comps), and [destinations.kicad_sch](destinations.kicad_sch) (26 comps), plus adjacent cross-sheet interfaces (`buses`, `monitor`, `sci`, `enable`, `core`).  
**Netlist source:** `/tmp/vci.xml` (exported 2026-12-20T00:12:30, Eeschema 10.0.4).  
**Requirements baseline:** [Universal_OBDII_USB_VCI_Hardware_Requirements_v3.md](../Universal_OBDII_USB_VCI_Hardware_Requirements_v3.md) §12, §13, §14, §22, and referenced SAE J2534-1 v05.00 targets from [PROGRAM.md](PROGRAM.md).  
**Mode:** Read-only. No schematic, symbol, project-table, or `VCI.*` files were modified.

---

## Executive Summary

**Verdict: HOLD — do NOT fabricate or connect to a vehicle.**

While the overall interlock structure, I²C addressing, and single-pin/unconnected checks are clean (all 32 single-pin nets on these four sheets are intentionally unused relay poles, NC pins, or unused `~Q` outputs), the independent netlist and datasheet audit found **3 critical safety/functional defects**, **7 high-priority design/margin issues**, and **5 medium/unresolved verification items**.

### Severity Summary

| ID | Sheet(s) | Severity | Finding |
|---|---|---|---|
| **P-01** | `program` | **CRITICAL** | `U922` (`TPS26600PWP`) ties `RTN` (pins 8, 17) directly to `GND` (pin 9), explicitly forbidden by TI datasheet — defeats integrated reverse-polarity protection. |
| **P-02** | `program`, `destinations`, `guard` | **CRITICAL** | `REF1250` (`U2003`, `REF3312DBZ`) is referenced to `OBD5`, causing `U1401` OVP trip to shift by **+16.55 × ΔV_OBD5** if `OBD5` lifts or `R605` opens (defeating the 20.68 V overvoltage latch). |
| **P-03** | `program`, `monitor` | **CRITICAL** | `U920.8` (`INA226` `Vbus`) adds **830 kΩ** typical impedance to `GND` on `VPROG`, cutting `VPROG` resistance to **454.6 kΩ** alone and **313.0 kΩ** when routed to any OBD pin (below 500 kΩ J2534 off-state/disabled target on welded-relay fault). `GND15_SW` is **97.1 kΩ** to `GND`. |
| **P-04** | `program` | **HIGH** | `OPA2333D` (`U930A`) `I_SC` is **±5 mA typ** while sinking `R941` (`1 kΩ`) from `4.95 V` down to `0.65 V` requires **4.30 mA** (86% of typical `I_SC`), risking poor current-clamp authority over temperature/corners; `D931` (`V_F ≈ 0.6 V`) limits minimum gate drive to ~0.63 V vs `BUK9M12-60E` `V_GS(th) min > 0.5 V` at 175 °C. |
| **P-05** | `program` | **HIGH** | `Q930` (`BUK9M12-60EX`, T6 TrenchMOS) is not an enhanced linear-mode SOA device; a 20 V short on pin 15 puts **6.0 W** (7.2 W at 24 V) into `Q930` during linear clamping. `K905` takes **~3 ms+** to open. |
| **P-06** | `program` | **HIGH** | `D920` and `D930` are unidirectional `SM6T24A` (`V_RM = 20.5 V`, `V_BR = 22.8–25.2 V`, `V_C = 33.2 V`). `D920` has only **0.10 V** margin above `20.0 V + 2% = 20.4 V`; both conduct forward on negative transients (`D930` shorts negative Pin 15 pulses directly to `OBD5`). |
| **P-07** | `flash` | **HIGH** | `Q2501`/`Q2502` (`BSP315P`) receive only **`V_SG = 2.93 V` (pre-turn-on) to `3.41 V` (on)** at `VP_PRE = 5 V`. `BSP315P` `R_DS(on)` is **not specified below `V_GS = -4.5 V`** (`V_GS(th) = -1.0 to -2.0 V`), risking poor/incomplete 5 V SCI pulses especially at −40 °C. |
| **P-08** | `program` | **HIGH** | SEPIC inductors `L901`/`L902` (`10 µH`, uncoupled) at 400 kHz produce **1.89 A_pp** (12 V) to **2.76 A_pp** (24 V) ripple vs `I_avg = 0.29 A / 0.15 A`, driving deep DCM and exceeding `R924` (`0.05 Ω`, ~2.0 A typ) peak current margin. |
| **P-09** | `program` | **HIGH** | `U922` (`TPS26600PWP`) `OVP` rising spans **21.24–23.00 V** WC (1% R + `1.175–1.225 V` `V_OVPR`), exceeding 20 V J2534 max and overlapping `D920` `V_BR(min) = 22.8 V`. |
| **P-10** | `guard`, `flash` | **HIGH** | `SN74LVC1G74DCU` (`U1403`, `U2510`) has **no internal POR**. `U2510` (`~CLR = SCI_OC_N`, pulled up by `R2511`) can power up with `SCI_OK = HIGH` before any fault clear or `SCI_ALLOW` edge. `U1403` depends entirely on `HOST_OK` holding `~CLR` low during `+3V3` ramp. |
| **P-11** | `program` | **MEDIUM** | Open-loop `VPROG` accuracy fails ±2%: `LT3757A` `V_FBX` alone is **1.569–1.631 V (±1.94%)**, plus `R929` (`0.1 Ω`) + `U922` (`0.15 Ω` typ) + relay (`0.1 Ω` max) = **~0.35 Ω** (`52.5 mV` drop at 150 mA = **1.05%** at 5 V). Closed-loop DAC trimming via `U920` is mandatory. |
| **P-12** | `program` | **MEDIUM** | `R926` (`470 Ω 1 W` active discharge) dissipates **0.85 W** at 20 V and **1.03 W** at 22 V (exceeds 1 W rating if faulted high during discharge). `R925` (`4.7 kΩ`) passive bleeder `τ = 207 ms` (5τ ≈ **1.04 s**). |
| **P-13** | `program`, `flash` | **MEDIUM** | Relay-coil flyback diodes (`D901–D905`, `D2000–D2002`, `D2500` = `1N4148W`) extend coil release time, widening break-before-make overlap during rapid switching. Second-pole feedback (`K2500`, `K904`/`K905`) cannot detect single-pole welded contacts. |
| **P-14** | `program` | **MEDIUM** | `MCP4725A0T-E/CH` (`U911`) factory EEPROM default is mid-scale `0x800` (`1.65 V` → **`VPROG_RAW = 12.78 V`**); `0x000` (`0 V`) commands **`21.03 V`** nominal (**20.57–21.49 V** WC), tripping `U1401` immediately. `VPROG_RAW` relies on `VDD = +3V3` as `V_REF` (no precision DAC reference). |
| **P-15** | `program` | **MEDIUM** | `U922` `~SHDN` floats up to **3.4 V max** (typ 2.7 V) vs `+3V3` on `U904` (`74LVC1G08`); minor backfeed check needed when `+3V3` is lower or ramping. Also `KiCad` symbol description on `OPA2333D` erroneously says `1MHz` (actual TI GBW = **350 kHz**). |

---

## Detailed Findings & Exact Numerical Checks

### 1. Programming Supply (`program.kicad_sch`: `U910`, `U911`, `U920`, `U922`)

#### 1.1 SEPIC Controller `U910` (`LT3757AEMSE`)
- **Verified datasheet specs:** `V_FBX(REG)` = **1.600 V typ (1.569–1.631 V over temp)**; `V_SENSE(MAX)` = **100 mV typ** (110 mV max); `R915 = 30.9 kΩ` sets `f_SW ≈ 400 kHz`; `INTVCC` ≈ 7.2 V (low-VIN dropout when `VBAT_PROT < ~7.5 V`).
- **Feedback law (`R919 = 100 kΩ`, `R920 = 14.0 kΩ`, `R921 = 20.0 kΩ`, all 0.1%):**
  $$V_{\text{PROG\_RAW}} = V_{\text{FBX}}\left(1 + \frac{R_{919}}{R_{920}} + \frac{R_{919}}{R_{921}}\right) - V_{\text{DAC}}\frac{R_{919}}{R_{921}} = 21.0286 - 5.0000 \cdot V_{\text{DAC}}$$
  - At `V_DAC = 0.000 V` (code `0x000`): **`21.03 V` nom** (**`20.57–21.49 V`** WC with `V_FBX` 1.569–1.631 V + 0.1% R).
  - At `MCP4725` factory EEPROM default `0x800` (`1.650 V`): **`12.78 V` nom**.
  - Target `20.0 V`: `V_DAC = 0.2057 V` (code `255` at `VDD = 3.300 V`).
  - Target `5.0 V`: `V_DAC = 3.2057 V` (code `3979` at `VDD = 3.300 V`).
  - Minimum reachable (`V_DAC = 3.300 V`, code `0xFFF`): **`4.53 V` nom**.
  - **Resolution:** `3.3 V / 4096 × 5 = 4.03 mV/LSB` (far finer than 0.1 V requirement).
  - **Accuracy caveat (P-11, P-14):** `MCP4725` uses `+3V3` as `V_REF`, so any `+3V3` tolerance maps directly into `5 × ΔV_3V3` at `V_DAC = 3.2 V` (`±1%` on `+3V3` = `±160 mV` = `±3.2%` at 5 V!). Closed-loop trimming using `U920` (`INA226`) is required to meet **±2%**.
- **Inductor ripple & current limit (P-08):**
  With `L901 = L902 = 10 µH` (uncoupled, Bourns SRP7028A, 4 A), `f_SW = 400 kHz`, `V_OUT = 20 V`, `I_OUT = 0.15 A`, `V_F = 0.5 V`, `η = 0.85`:

| `V_IN` (V) | `D` | `I_IN` (A) | `ΔI_L1 = ΔI_L2` (A_pp) | CCM `I_SW,pk` (A) | `V_SW,max` (V) | Margin vs `R924` (`~2.0 A` typ) |
|---:|---:|---:|---:|---:|---:|---|
| 6.0 | 0.774 | 0.59 | 1.16 | 1.90 | 26.5 | Marginal (~0.1 A) |
| 9.0 | 0.695 | 0.39 | 1.56 | 2.11 | 29.5 | **Exceeds** (deep DCM) |
| 12.0 | 0.631 | 0.29 | 1.89 | 2.34 | 32.5 | **Exceeds** (deep DCM) |
| 14.4 | 0.587 | 0.25 | 2.11 | 2.51 | 34.9 | **Exceeds** (deep DCM) |
| 24.0 | 0.461 | 0.15 | 2.76 | 3.06 | 44.5 | **Exceeds** (deep DCM) |

  - `Q910` (`BUK9M43-100EX`, `100 V`, `R_DS(on) ≤ 43 mΩ @ 10 V / 44 mΩ @ 5 V`, `Q_g ≈ 20.2 nC`) and `D910` (`PMEG100V060ELPD`, `100 V`, `6 A`, `V_F ≤ 0.84 V`, pins 1/2=A, 3=K verified) have ample voltage margin against `V_SW,max = 44.5 V` at 24 V input. However, `C920` (`4.7 µF 50 V` X7R/X5R?) and `C921`/`C922` (`22 µF 35 V`) must be checked for DC bias derating and load-dump survival upstream of `VBAT_PROT`.
  - **Discharge (P-12):** On `C921+C922+C923 = 44.1 µF`:
    - Passive bleeder `R925` (`4.7 kΩ 0.5 W`): `85.1 mW` @ 20 V, `τ = 207.3 ms` (5τ ≈ **1.04 s**).
    - Active discharge `R926` (`470 Ω 1 W`) + `Q911` (`2N7002`, `I_D = 115 mA`): `42.6 mA` / **`0.851 W`** @ 20 V, **`46.8 mA` / `1.03 W`** @ 22 V (exceeds 1 W rating if discharged during an OVP fault!), `τ = 20.7 ms` (5τ ≈ **104 ms**).

#### 1.2 eFuse `U922` (`TPS26600PWP`, HTSSOP-16-1EP)
- **CRITICAL Pinout / Grounding Error (P-01):** Per TI `TPS2660` datasheet, **"`RTN` pin must never be connected directly to the `GND` pin on the PCB."** Integrated reverse-polarity protection operates *between* `RTN` and `GND`. The exposed thermal pad (Pad 17) must connect to a dedicated **`RTN` copper island**, not `GND`. In `/tmp/vci.xml`, `U922.8 (RTN)`, `U922.9 (GND)`, and `U922.17 (RTN)` are **all shorted to `GND`**, along with `R932`, `R933`, `R934`, `R935`, and `C925`.
- **Verified pinout:** Pins 1/2=`IN` (`VPROG_SHUNT`), 3=`UVLO`, 4/13=`NC`, 5=`OVP`, 6=`MODE`, 7=`~SHDN`, 8=`RTN`, 9=`GND`, 10=`IMON`, 11=`ILIM`, 12=`dVdT`, 14=`~FLT`, 15/16=`OUT` (`VPROG`), 17=`RTN` (PowerPAD). Pin numbers match datasheet.
- **Calculated thresholds (`R930 = 133 kΩ`, `R931 = 41.2 kΩ`, `R932 = 10.0 kΩ`, 1%; `R_tot = 184.2 kΩ`):**
  - Divider current: `27.1 µA` @ 5 V, `108.6 µA` @ 20 V.
  - `UVLO` rising (`1.19 V` typ, `1.175–1.225 V`): **`4.28 V` typ** (`4.23–4.41 V` Vth; **`4.17–4.47 V`** incl. 1% R).
  - `UVLO` falling (`1.10 V` typ, `1.095–1.125 V`): **`3.96 V` typ** (`3.94–4.05 V` Vth).
  - `OVP` rising (`1.19 V` typ, `1.175–1.225 V`): **`21.92 V` typ** (`21.64–22.57 V` Vth; **`21.24–23.00 V`** incl. 1% R) — **above 20 V J2534 max and overlapping `D920` `V_BR(min) = 22.8 V` (P-09).**
  - `OVP` falling: **`20.26 V` typ** (`20.17–20.72 V`).
- **Current limit (`R933 = 80 kΩ 0.1%`):**
  - Formula: `I_LIM = 12 / R_ILIM(kΩ)` = `12 / 80` = **`150.0 mA` typ**.
  - Accuracy: TI specifies `±5%` typical at 1 A (`R_ILIM = 12 kΩ`), widening toward **`±10–15%`** (or ~`±20%` at 100 mA: `0.08–0.12 A` min/max at `120 kΩ`). Expect roughly **`125–175 mA`** at 150 mA; must be bench-characterized.
- **Mode (`R934 = 402 kΩ 1%`):** Active current limiting with **latch-off** (verified per TI datasheet). Clear requires cycling `IN` or toggling `~SHDN`.
- **Slew rate (`C925 = 10 nF`):**
  - `dV/dt = 4.7 µA / (10 nF × 24.6) = 19.1 V/s` (`0.019 V/ms`).
  - `t_dVdT = 8×10³ × V_IN × C_dVdT` = **`0.40 ms` @ 5 V**, **`1.60 ms` @ 20 V** (fits comfortably inside 20 ms J2534 settling target).
- **On-resistance & drop (P-11):**
  - `TPS26600` integrated back-to-back FETs: `R_ON ≈ 150 mΩ` typ.
  - Combined with `R929 = 100 mΩ` + relay (`≤100 mΩ`): **~350 mΩ** = **`52.5 mV` drop @ 150 mA** (`1.05%` of 5 V).
- **`~SHDN` interface (P-15):** Falling threshold `0.55–0.94 V` (`0.76 V` typ). Internally floats to `2.7 V` typ (**`3.4 V` max**), slightly above `+3V3` rail of `U904` (`74LVC1G08`). Verify no unwanted leakage into `+3V3` when off.
- **Note on `D920` (`SM6T24A`) (P-06):** Connected `VPROG` → `GND` (unidirectional: `A1=VPROG`, `A2=GND`? Verify diode orientation in footprint/symbol!). `V_RM = 20.5 V` gives only **`0.10 V`** headroom over `20.4 V` (`20 V + 2%`).

#### 1.3 Telemetry `U920` (`INA226_0x44`) & `U921` (`INA226_0x45`)
- **Verified datasheet specs:** `V_BUS max = 36 V`, `V_S = 2.7–5.5 V`, `V_OS max = 10 µV`, gain error `0.1% max`, **`V_BUS` input impedance = `830 kΩ` typ**.
- **CRITICAL Leakage / Impedance Issue (P-03):**

| Node | Parallel components to GND | Effective R to GND | vs. 500 kΩ min |
|---|---|---:|---|
| Monitor divider alone (`R1045–47`, `R1036–38`) | `470k + 470k + 64.9k` | **1,004.9 kΩ** | Pass (2.0×) |
| `VPROG` alone | `1,004.9 kΩ ‖ 830 kΩ (U920.8)` | **454.6 kΩ** | **FAIL** (−9.1%) |
| `VPROG` routed to 1 OBD pin | `1,004.9 kΩ ‖ 830 kΩ ‖ 1,004.9 kΩ` | **313.0 kΩ** | **FAIL** (−37.4%) |
| `GND15_SW` alone | `110 kΩ (R1400+R1401) ‖ 830 kΩ (U921.8)` | **97.1 kΩ** | **FAIL** (−80.6%) |
| `GND15_SW` if `K905` welds to `OBD15` | `97.1 kΩ ‖ 1,004.9 kΩ` | **88.6 kΩ** | **FAIL** (−82.3%) |

  *(During normal disabled state, relays `K901–K905`/`K2000–K2002` isolate `VPROG` and `GND15_SW` from the OBD connector, so the OBD pins see only `1.005 MΩ` plus `ESD2CANFD36-Q1` `±50 nA max`. However, `VPROG` itself and any single-fault welded relay fail 500 kΩ.)*

---

### 2. Programmable Ground Sink (`program.kicad_sch`: `Q930`, `R937`, `U930`, `U2003`)

- **`REF3312DBZ` (`U2003`, `destinations.kicad_sch`):** Pin 1=`IN` (`+5V`), 2=`OUT` (`REF1250`), 3=`GND` (**`OBD5`**). Output `1.250 V ± 0.15%`, drift `30 ppm/°C max`, `I_Q = 3.9 µA typ`. Pinout matches TI SOT-23 DBZ.
- **Current clamp calculation (`R938 = 40.7 kΩ`, `R939 = 1 kΩ`, `R937 = 0.100 Ω`, all 0.1%):**
  - `CC_REF` = `1.250 × 1 / 41.7` = **`29.98 mV`** nom (referenced to `OBD5`).
  - `I_clamp` = **`299.76 mA`** nom.
  - WC at 25 °C (REF `±0.15%`, R `±0.1%`, `OPA2333` `V_OS ±10 µV`): **`298.33–301.20 mA`** (with `+80 °C` REF drift `0.24%`: up to **`301.92 mA`**, slightly above 300 mA!).
  - `R937` power @ 300 mA: **`9.0 mW`**.
- **Sink-path resistance budget for `≤ 0.5 V` @ `300 mA` (`R_max = 1.667 Ω`):**
  - `R937` (`0.100 Ω`) + `Q930` `BUK9M12-60EX` (`0.012 Ω` max @ `V_GS = 5 V`) + **4 relays in series** (`K662`, `K666`, `K2204`, `K905` — each `G6K-2F-Y-DC5` = `0.100 Ω` max initial) = **`0.512 Ω` max** before PCB traces, `R605` (0 Ω 10 A link), and J1962 contact resistance.
  - Leaves **`~1.15 Ω`** budget for connectors, traces, and contact aging. Verify at temperature and end-of-life.
- **Gate drive / Clamp strength defect (P-04):**
  - `U930B` (`DRV_TH` = `R943 10k` / `R944 20k` from `GND15_HW_EN = 3.3 V`) drives `GND15_DRV_5V` to **`4.95 V`**.
  - When `CC` engages, `U930A` pulls `GND15_GATE` down via `D931` (`1N4148W`) against `R941` (`1 kΩ`):
    $$I_{\text{sink}} = \frac{4.95 - 0.65}{1\text{ k}\Omega} = \mathbf{4.30\text{ mA}}$$
  - Per TI datasheet, **`OPA2333` `I_SC = ±5 mA` typical!** Sinking 86% of typical `I_SC` causes output saturation voltage to rise far above the `30–85 mV` `R_L = 10 kΩ` spec. Added to `D931` `V_F (~0.6 V)`, minimum `V_GATE` could fail to stay below `BUK9M12-60E`'s **`V_GS(th) min > 0.5 V` at 175 °C**!
  - Fix recommendation (for parent): increase `R941` (e.g., 4.7–10 kΩ) or use an op-amp/driver with stronger sink current, and review `D931` drop.
- **Linear SOA risk (P-05):**
  - At `20 V` short, `Q930` dissipates **`6.0 W`** (**`7.2 W`** at `24 V`).
  - `BUK9M12-60EX` is a **T6 high-cell-density trench MOSFET** (optimized for low `R_DS(on)` switching), **not** an enhanced linear-mode SOA part. Thermal-instability / Spirito-effect failure is a real risk during sustained linear clamping until `U1400` trips and `U930A`/`K905` turn off. Verify exact Nexperia SOA curve or replace with an ASOA/linear-mode FET (e.g., `BUK9M20-60EL`).
- **TVS `D930` (`SM6T24A`) (P-06):** Connected `GND15_SW` to `OBD5` (unidirectional). Negative Pin 15 transients forward-bias `D930` straight into `OBD5`.
- **Minor symbol erratum (P-15):** KiCad symbol description for `OPA2333D` states `1MHz`; actual TI `OPA2333` GBW is **`350 kHz`**.

---

### 3. Fault Latch & Comparators (`guard.kicad_sch`: `U1400–U1404`)

- **Verified pinouts:** `TLV1701DBV` (1=IN+, 2=V-, 3=IN-, 4=OUT open-collector, 5=V+), `SN74LVC1G74DCU` (1=CLK, 2=D, 3=`~Q`, 4=GND, 5=Q, 6=`~CLR`, 7=`~PRE`, 8=VCC). Exact match to TI datasheets.
- **Wired-AND `LIMIT_OK`:** `U1400.4` and `U1401.4` open-collector outputs tied together with `R1408 = 4.7 kΩ` pull-up to `+3V3` — valid.
- **Comparator `U1400` (`GND15_SW` OVP):**
  - `TRIP_REF0` = `+3V3 × 10 / 375` = **`0.0880 V` nom** (`R1402 = 365 kΩ`, `R1403 = 10 kΩ`, 0.1%).
  - `V_trip0` = `0.0880 × (110 / 10)` = **`0.968 V` nom**.
  - Worst case (`+3V3 ±5%`, 0.1% R, `TLV1701` `V_OS ±2.5 mV`): **`0.889–1.048 V`**. *(Input bias `±15 nA max` × `9.09 kΩ` = `±0.14 mV`, negligible.)*
  - Input filter `τ = (100k ‖ 10k) × 100 nF = 0.909 ms`. On a **20 V step fault**, `TRIP_IN0` reaches `0.088 V` (out of `1.818 V` final) in **`45.1 µs`**. Energy in `Q930` at 6 W during `45.1 µs` = **`0.27 mJ`** (before comparator/latch/gate turn-off delay; `K905` takes milliseconds).
- **Comparator `U1401` (`VPROG_RAW` OVP) — CRITICAL `OBD5` Reference Coupling (P-02):**
  - `TRIP_REF1` = `REF1250 × 10 / 11` = **`1.1364 V` nom** (`R1406 = 1 kΩ`, `R1407 = 10 kΩ`, 0.1%).
  - `V_trip1` = `1.1364 × (182 / 10)` = **`20.682 V` nom** (`R1404 = 172 kΩ`, `R1405 = 10 kΩ`, 0.1%).
  - Worst case (assuming `OBD5 == GND`, `REF3312 ±0.15%`, 0.1% R, `V_OS ±2.5 mV`): **`20.560–20.804 V`** (only **0.16 V** above `20.4 V` max regulated output!).
  - **`OBD5` shift hazard:** Because `U2003` (`REF3312DBZ`) ground pin is tied to **`OBD5`** while `R1405`/`R1407` tie to **`GND`**, any voltage lift `ΔV_OBD5` shifts `TRIP_REF1` by `+(10/11)·ΔV_OBD5` and **`V_trip1` by `+(182/11)·ΔV_OBD5 = +16.55 × ΔV_OBD5`!**
    - `ΔV_OBD5 = +0.20 V` → `V_trip1 = 23.99 V` (exceeds `D920` `V_BR(min)`).
    - `ΔV_OBD5 = +0.50 V` → `V_trip1 = 28.96 V` (far above 20 V!).
    - **Open `R605` (lost `OBD5` ground link):** `REF1250` floats toward `+5 V`, completely defeating `U1401`!
  - Input filter `τ = (172k ‖ 10k) × 1 nF = 9.45 µs`. On a 25 V step fault, crossing occurs in **`16.6 µs`**.
- **Latch `U1403` (`SN74LVC1G74DCU`) (P-10):**
  - No internal POR. Relies on `HOST_OK` (`enable.kicad_sch`: `U2600` = `PWR_3V3_RST_N AND USB_ISO_PGOOD`) holding `CLR_N` low at power-up. `R1409` (`10 kΩ`) pulls `ARM_REQ` (`U101 PG7`) low. Verify no glitch on `PG7` or `HOST_OK` during `+3V3` ramp.

---

### 4. SCI Programming Pulse (`flash.kicad_sch`: `K2500`, `Q2500–Q2503`, `U2500–U2511`)

- **High-side `BSP315P` back-to-back switch (`Q2501`/`Q2502`) (P-07):**
  - Verified pinout (`SOT-223`): 1=`G`, 2=`D` (tab), 3=`S`. `V_DS = -60 V`, `I_D = -1.17 A`, `V_GS = ±20 V`, `V_GS(th) = -1.0 to -2.0 V`, `R_DS(on) ≤ 0.8 Ω @ -10 V / 1.4 Ω @ -4.5 V` (`C_iss = 130 pF typ / 160 pF max`, `Q_g = 5.2 nC typ / 7.8 nC max`).
  - Gate drive table (`R2505 = 4.7 kΩ`, `R2506 = 2.2 kΩ`, `D2502 = BZT52C10`):

| `VP_PRE` (V) | `V_S` pre-turn-on (diode) | `V_SG` pre-turn-on (V) | `V_SG` steady-on (V) | `I_R2506` (mA) | `P_R2506` (mW) | `P_D2502` (mW) |
|---:|---:|---:|---:|---:|---:|---:|
| 5.0 | 4.3 | **2.93** *(unspec!)* | **3.41** *(unspec!)* | 0.62 | 0.9 | 0.0 |
| 12.0 | 11.3 | 7.70 | 8.17 | 1.64 | 5.9 | 0.0 |
| 20.0 | 19.3 | 10.00 (clamped) | 10.00 (clamped) | 4.23 | 39.3 | 21.0 |

  - **Issue:** At `VP_PRE = 5 V`, `BSP315P` is driven at **`V_GS = -2.93 to -3.41 V`**, below its guaranteed `-4.5 V` `R_DS(on)` specification. At cold temperature (−40 °C), `|V_GS(th)|` increases and turn-on may be weak or high-resistance.
  - **Turn-off:** Passive via `R2505 = 4.7 kΩ` discharging `2 × C_iss`: `τ ≈ 1.22 µs` typ / `1.50 µs` max (longer in practice due to `C_gd`/Miller charge). Confirm against 1 ms pulse edge target.
- **SCI transmit recovery delay (`R2504`, `R2507`, `D2501`, `C2500`, `U2507`):**
  - Charge: `R2504 (10 kΩ) × C2500 (10 nF)` = **`τ = 100.0 µs`** (crosses `SN74LVC1G17` `V_T+ ≈ 1.7–2.2 V` @ 3.3 V in roughly **72–110 µs**).
  - Discharge: `R2507 (330 Ω) × C2500 (10 nF)` via `D2501` (`BAT54W`) = **`τ = 3.3 µs`**.
  - `TX_DELAY` recovery (~72–110 µs) easily clears the `~1.5 µs` gate `R_G·C_iss` turn-off, provided `SCI_TX_BUS` load capacitance is modest.
- **SCI overcurrent latch (`R2508–R2511`, `U2209` `TLV9022DR`, `U2510`):**
  - `SCI_LIMIT` = `3.3 × 1 / (15.4 + 1)` = **`0.2012 V`**.
  - `R2508 = 10 Ω 1%` → **`I_trip = 20.12 mA`** nom.
  - With `TLV9022` `V_OS max = ±2.0 mV` (−40..+125 °C) and 1% resistors: **`19.3–20.9 mA`**.
  - **Power-up hazard (P-10):** `U2510` (`SN74LVC1G74DCU`) has no POR and `~CLR` (`SCI_OC_N`) is pulled HIGH by `R2511 (4.7 kΩ)`, so `Q` (`SCI_OK`, sent to `U101.102 PA10`) can boot HIGH arbitrarily. Gating via `U2511` (`SCI_ARMED = SCI_OK AND SCI_ALLOW`) prevents unintended pulses at boot, because `EXP_SCI_EN` has `R2201 (10 kΩ)` pull-down.
- **Logic exclusivity check:**
  - `FLASH_GATE_EN = FLASH_PATH AND SCI_ARMED AND FLASH_REQ AND SCI_TX`.
  - `SCI_DRIVE_OK = TX_RECOVERED AND SCI_ARMED AND ~FLASH_REQ`.
  - `SCI_BLOCK = PROG_ARM AND ~FLASH_PATH` (sent to `U2204.1` in `sci.kicad_sch`).
  - Hardware blocks simultaneous `FLASH_GATE_EN` and `SCI_DRIVE_OK` when `FLASH_REQ = 1`. **Gap:** no hardware check verifies `VP_PRE` is discharged before `K2500` switches (`PA0` / `FLASH_MODE`) or before switching back; `PA4` (`FLASH_FB`) is indirect pole-2 feedback only and cannot detect pole-1 contact weld.

---

### 5. Destinations & Cross-Sheet Checks (`destinations.kicad_sch` + bus interfaces)

- **Relay chain (`K2500` NC1 → `VP_MATRIX` → `K2000` → `K2001` → `K2002` → `K901` → `K902` → `K903` → `K904`):**
  - Priority order matches [PROGRAM.md](PROGRAM.md) (`K2000` P11, `K2001` P14, `K2002` AUX `J2000`, `K901` P6, `K902` P12, `K903` P13, `K904` P9).
  - Coil cross-interlock between `K904` and `K905` is correctly wired with local flyback diodes (`D904`/`D905`) across each coil rather than to `+5V` (avoids backfeeding the open NC2 contact).
  - **Missing hardware check:** `K2000–K2002` and `K901–K903` use `G6K-2F-Y-DC5` (`1 A / 30 VDC`, `max 60 VDC`, coil `237 Ω ±10%`, `21.1 mA`, must-operate `≤ 4.0 V`, operate/release `≤ 3 ms` excl. bounce), driven directly by `2N7002` / `MMBT3904` from `+5V`. Total coil current if multiple relays actuate is `21.1 mA` each (verify `+5V` budget if all coils are enabled simultaneously).
- **I²C address map verification (entire design — ZERO collisions):**
  - `TCA9535` (`0x20–0x27`): `U700=0x20`, `U701=0x21`, `U702=0x22`, `U703=0x23`, `U109=0x24`, `U810=0x25`, **`U901=0x26`**, `U2200=0x27` — all 8 slots cleanly assigned!
  - `INA238`/`INA226`: `U806=0x40`, `U807=0x41`, `U808=0x42`, **`U920=0x44`**, **`U921=0x45`** — no conflict!
  - `MCP4725`: **`U911=0x60`** — no conflict!
- **Power-up safe states on `U901` (`TCA9535PWR_0x26`):**
  - Verified per TI datasheet: all 16 I/Os power up **High-Z inputs with NO internal pull-ups**.
  - All output lines (`P00–P07`, `P16–P17`) have external `10 kΩ` pull-downs (`R903–R910`, `R914`, `R2006`). `~INT` (`U901.1`) and open-drain alerts (`U920.3`, `U921.3`, `U922.14`) have `10 kΩ` pull-ups to `+3V3` (`R902`, `R911–R913`).
- **Single-pin / unconnected audit (target sheets):** 32 single-pin nets found in `/tmp/vci.xml`; **all 32** are intentional unused relay pole 2 contacts, NC pins on `74LVC1G04`/`1G17`/`TPS26600`, or unused `~Q` outputs on `U1403`/`U2510`. No accidental floating nets.

---

## Unresolved Items Requiring Bench Validation or Schematic Revision

1. **Parent fix — `U922` (`TPS26600PWP`) `RTN` vs `GND`:** Separate `RTN` (pins 8, 17, plus `R932–R935`, `C925`) onto an isolated `RTN` island per TI datasheet, or verify whether an alternative eFuse topology is intended.
2. **Parent fix — `REF1250` (`U2003`) ground reference:** Move `REF1250` (or add a dedicated `GND`-referenced reference) for `U1401` so `OBD5` lift/open cannot shift the `20.68 V` OVP trip.
3. **Parent fix — `U920`/`U921` `Vbus` impedance:** Evaluate high-impedance buffered sensing or switched enable to eliminate `830 kΩ` permanent load on `VPROG` and `110 kΩ ‖ 830 kΩ` on `GND15_SW`.
4. **Parent fix — `U930A` clamp drive & `Q930` SOA:** Confirm `BUK9M12-60EX` linear SOA at `20 V / 300 mA` (6 W) or substitute an enhanced-SOA FET; resize `R941` so `OPA2333` is not current-limited at `4.3 mA`.
5. **Parent fix — `D920`/`D930` TVS selection:** Increase `V_RM` headroom above `20.4 V` (e.g., 22–24 V standoff or bidirectional as appropriate for Pin 15 negative transients), and align `U922` OVP rising (`21.24–23.00 V`).
6. **Parent fix — `BSP315P` (`Q2501`/`Q2502`) at 5 V:** Confirm minimum `V_GS = -2.93 V` turn-on at −40 °C, or select a lower-threshold `-2.5 V`-rated P-MOSFET.
7. **Parent fix — `L901`/`L902` inductance & `R924`:** Increase inductance (or use coupled SEPIC inductor) so ripple stays well below `I_SW,pk ≈ 2.0 A` across `6–24 V` input.
8. **Bench/unverified:** `C920`/`C921`/`C922` dielectric & DC-bias derating; `R926` pulse/overload power at 22 V; `D920`/`D930` footprint pin-1 polarity; `U1403`/`U2510` POR behavior during slow `+3V3` ramp; `K901–K905` / `K2000–K2002` / `K2500` contact-bounce and break-before-make timing; `VBAT_PROT` load-dump clamping upstream in `power.kicad_sch`.
9. **Not independently verified in this 4-minute audit:** Full `monitor.kicad_sch` ADS1115 gain/offset budget, `power.kicad_sch` `VBAT_PROT` surge clamp voltage, `sci.kicad_sch` `Q2200` thermal/SOA on fault, and PCB thermal pad / Kelvin shunt layout (schematic-only stage).

---

*Audit performed strictly read-only against `/tmp/vci.xml`. Only `hardware/PROGRAM_AUDIT.md` was created.*
