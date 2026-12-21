# Power limits for placement

Use these calculations to reserve copper and instrument the prototype. The current limits below are engineering budgets, pending thermal, transient, contact and timing tests at the target ambient temperature.

## Relay operation

The [Omron family sheet, p. 3](https://omronfs.omron.com/en_US/ecb/products/pdf/en-g6k.pdf#page=3) limits ambient operation to 70 °C. The [TE IM03GR](https://www.te.com/en/product-1-1462037-4.html) is specified through 85 °C. The [IM relay drawing, pp. 1–3](https://datasheet.lcsc.com/datasheet/pdf/2663367a45929e0fe85f74f9cfb5d0d1.pdf?productCode=C2153100#page=2) gives positive coil 1, negative 8, commons 3/6, NC 2/7 and NO 4/5. The gull-wing footprint uses 2 × 0.7 mm lands and 6 mm row pitch. Verify first-article orientation, hot pickup, break time, flyback release and contact bounce before enabling simultaneous service.

R828/R829 use 100 kΩ and 24.9 kΩ at 0.1%. Applying the [LM76005](https://www.ti.com/lit/ds/symlink/lm76005.pdf) reference range 0.987–1.017 V (typ. 1.006 V) yields 4.943–5.110 V before ripple, bias, load and temperature errors. All 52 relays in `Components.csv` are IM03GR (33 on `BUS_COILS`, 10 on `SCI_5V_COIL`, 9 direct on `+5V`). At 5 V and 178 Ω they draw 1.461 A and dissipate 7.30 W together. Using 90% minimum resistance and a copper scaling factor of (234.5 + T)/(234.5 + Tref), the −40 °C all-on estimate at 5.11 V is 2.20 A (23 °C ref) or 2.17 A (20 °C ref). Size the paths for inrush. Firmware should energize only the selected routes.

[TE IM relay Rev. 0116, p. 1](https://datasheet.lcsc.com/datasheet/pdf/2663367a45929e0fe85f74f9cfb5d0d1.pdf?productCode=C2153100#page=1) specifies a 23 °C ambient reference with no prior coil energization. The 20 °C column is a sensitivity check. At 85 °C the first-order pickup estimate from 3.75 V (75% of 5 V) is 3.75 × 1.241 = 4.65 V (23 °C ref) or 3.75 × 1.255 = 4.71 V (20 °C sensitivity case). This leaves 0.29 V (23 °C ref) or 0.24 V (20 °C ref) at the minimum calculated rail (4.943 V) before ripple, load, bias and temperature errors. Screening estimates below use 84 mΩ for a hot [AO3401A](https://www.aosmd.com/res/datasheets/AO3401A.pdf) high-side switch (conservative vs. 75 mΩ max at VGS = −4.5 V, TJ = 125 °C), 4.9 Ω assumed hot resistance for a [TBD62083](https://toshiba.semicon-storage.com/info/TBD62083AFG_datasheet_en_20160511.pdf) channel (unverified margin above the datasheet 3.25 Ω max / 0.325 V at 100 mA), 3.0 Ω assumed hot resistance for an [NX3008NBK](https://assets.nexperia.com/documents/data-sheet/NX3008NBK.pdf) under 3.3 V gate drive (datasheet lists 1.4 Ω max at 25 °C / 2.5 Ω max at 150 °C for VGS = 4.5 V, and 2.1 Ω max at 25 °C for VGS = 2.5 V; no 3.3 V / 85 °C row), and a 25 mV copper allowance (70 mV for dedicated `+5V` branches).

| Branch | Stress case (25 mA/coil) | Est. coil V | Margin vs. 4.65 V (23 °C ref) | Margin vs. 4.71 V (20 °C ref) |
|---|---|---:|---:|---:|
| Q2601 `BUS_COILS` (U710–U713) | 33 coils × 84 mΩ HS, 4.9 Ω TBD, 25 mV Cu | 4.73 V | +0.07 V | +0.02 V |
| Q2201 SCI via U2201 (8 coils) | 10 coils × 84 mΩ HS, 4.9 Ω TBD, 25 mV Cu | 4.77 V | +0.12 V | +0.07 V |
| Q2201 SCI via Q2205/Q2206 (K2207/K2208) | 10 coils × 84 mΩ HS, 3.0 Ω assumed, 25 mV Cu | 4.82 V | +0.17 V | +0.11 V |
| Dedicated `+5V` drivers | 3.0 Ω assumed switch, 70 mV Cu | 4.80 V | +0.15 V | +0.09 V |

*(Previously listed 4.77 V for dedicated drivers was an arithmetic error: 4.943 − 0.075 − 0.070 = 4.798 V. Under K2204/K2205 Pole-2 mutex, normal SCI load is at most 9 coils; the 10-coil case is conservative. The +0.02 V margin on `BUS_COILS` under the 20 °C reference leaves virtually no room for rail ripple, bias or load error.)*

K2207 and K2208 have independent Q2205/Q2206 (`NX3008NBK,215`) low-side switches on `SCI_5V_COIL`, 1 kΩ series gate resistors (`R2232`/`R2233` from `EXP_TX9_SEL`/`EXP_TX14_SEL`, pulled down at the expander by 10 kΩ `R2203`/`R2205` with no separate gate-side pull-down) and `D2208`/`D2209` (`1N4148W-7-F`) flyback diodes to `SCI_5V_COIL`. They follow the same requests as K2201 and K2203; because their coils stay on `SCI_5V_COIL`, `Q2201` still removes coil power when `SCI_ALLOW` is low, though `Q2205`/`Q2206` gates are not independently masked. Verify sequencing during contact transfer and peak drain voltage if `Q2201` turns off simultaneously with `K2207`/`K2208` energized. Measure coil voltage at the package with the rail at its minimum. All 18 Q901–905, Q1200–1205, Q2000–2002, Q2205–2206, Q2500 and Q2900 parts use [NX3008NBK](https://assets.nexperia.com/documents/data-sheet/NX3008NBK.pdf). Keep flyback paths local. Verify the 30 V drain limit under turn-off.

## Surge and pulse paths

Q801–804 use [PSMN4R8-100YSE](https://www.nexperia.com/product/PSMN4R8-100YSE), an industrial enhanced-SOA device. Confirm LFPAK56E terminal geometry and reel orientation with the assembler. Keep C803 and C806 at 100 nF. Use the [LTC4364 timer equations](https://www.analog.com/media/en/technical-documentation/data-sheets/ltc4364-1-4364-2.pdf) with the actual current-limit tolerances for qualification.

| Nominal event | Drain stress | Time | Pulse energy |
|---|---:|---:|---:|
| 58.1 V clamped to 36.25 V at 5 A | 109 W | 9.94 ms | 1.09 J |
| 75 V clamped to 36.25 V at 5 A | 194 W | 6.69 ms | 1.30 J |
| 36 V into 5 V at 5 A | 155 W | 1.20 ms | 0.186 J |
| 28 V short, 2.5 A foldback | 70 W | 1.32 ms | 0.092 J |

The [single-pulse SOA graph, Fig. 3](https://xonstorage.z8.web.core.windows.net/pdf/nexperia_psmn4r8100ysex_apr22_xonlink.pdf#page=4) has separate 25 °C and 125 °C mounting-base limits. The nominal table above uses `C_TMR` = 100 nF, `R803`/`R815` = 10 mΩ (5.0 A typ. current limit) and `R808`/`R820` = 280 kΩ / `R809`/`R821` = 10 kΩ (36.25 V typ. clamp), **before** component and IC tolerances. Note that the OV rows include a fixed 2.00 ms early-warning phase (1.25 → 1.35 V at 5 µA), whereas the OC rows use 1.35 V / `I_TMR(UP)OC` without a separate 2.00 ms warning term; verify the exact 1.25 → 1.35 V OC timer behavior on the bench and in the [LTC4364](https://www.analog.com/media/en/technical-documentation/data-sheets/ltc4364-1-4364-2.pdf) datasheet (if a 2.00 ms warning phase also applies in OC, the 36→5 V and 28→0 V times rise to 3.11 ms / 0.48 J and 3.22 ms / 0.23 J, respectively). The 38.75 V (~39 V), 5 A case (194 W) cannot be cleared using the conservative 125 °C, 10 ms curve. Do not interpolate this into a guarantee. Verify the real clamp time, starting temperature, repeated retry cooling and TVS energy before connecting a vehicle. Spread heat on each separate drain net. Keep surge return away from shunt sensing.

Q930 uses [BUK9M20-60EL](https://www.nexperia.com/product/BUK9M20-60EL). At 20 V and 300 mA each millisecond before isolation adds 6 mJ. Measure the complete fault duration including comparator delay and contact opening. For Q2501/2502, [DMP6023LEQ](https://www.diodes.com/part/view/DMP6023LEQ) is specified at 35 mΩ max per switch at VGS = −4.5 V (25 °C; 28 mΩ max at −10 V), giving 10.5 mV at 150 mA before hot RDS(on) derating. Verify loaded drop, turn-off and gate charge over temperature with the real clamp and discharge path.

## Regulator layout limits

At 85 °C ambient and a 125 °C design junction limit, estimated allowable loss is 40 K divided by the reference-board thermal resistance. Set initial continuous test limits below full rated current. Include the input load of each downstream supply in the upstream measurement.

| Device | Reference °C/W | Loss ceiling | Initial current ceiling |
|---|---:|---:|---:|
| U803 LM76005 | 18.8 | 2.13 W | 3.0 A |
| U804 TPS62132 | 45 | 0.89 W | 1.5 A |
| U2800 LM5164-Q1 | 43.4 | 0.92 W | 0.5 A |

Reserve exposed-pad copper and via arrays per [layout](LAYOUT.md). Keep U804 FSW grounded for the existing compensation and inductor selection. Verify dissipation from measured input and output power, hot-case efficiency and junction estimates. The LAN9374 load and simultaneous traffic remain unqualified. See [rail inventory](POWER.md).
