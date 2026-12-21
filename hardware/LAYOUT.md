# PCB Layout, Fabrication & Mechanical Handoff

**Status:** Engineering draft. **Hold fabrication, vehicle connection, and ECU programming.** This note consolidates project-specific layout constraints from [PROCUREMENT.md](PROCUREMENT.md), [AUDIT.md](AUDIT.md), [REVIEW.md](REVIEW.md), [POWER.md](POWER.md), [PROGRAM.md](PROGRAM.md), [DOIP.md](DOIP.md), [SWITCH.md](SWITCH.md), [SCI.md](SCI.md), [HARNESS.md](HARNESS.md), and [v3 requirements](../Universal_OBDII_USB_VCI_Hardware_Requirements_v3.md).

Open [VCI.kicad_pcb](VCI.kicad_pcb) for component placement. The parts are staged by function. Move the unlocked components before routing, especially bypass capacitors, switching loops and PHY components. Only connector anchors, U103 and mounting holes are locked. The fuse holders have provisional access positions. Silkscreen reference fields are hidden during staging. Restore legible assembly and service markings during placement.

[Mechanical drawing](Mechanical.svg) · [JLCPCB handoff](JLCPCB.md) · [Power limits](PowerLimits.md) · [Ethernet straps](Straps.md)

## KiCad routing setup

[VCI.kicad_pro](VCI.kicad_pro) assigns 136 named nets to routing classes. Run `python3 check.py` from this folder after changing any names. KiCad exports 6 USB90, 28 Ethernet100, 8 CAN_FD, 83 Clocked and 11 Power nets. These numbers count individual conductor segments. Shared OBD pins, relay contacts and branches still require manual review. Check pair recognition at each transition, particularly on T1N_CONN and T1P_CONN.

Use [JLC06161H-3313](https://jlcpcb.com/impedance), 1.6 mm finished, ENIG, 35 µm outer and 15.2 µm nominal internal copper per the published stack table. The dielectric sequence in mm is 0.0994 / 0.55 / 0.1088 / 0.55 / 0.0994. Route high-speed pairs on L1 over L2 or L6 over L5. Reserve L3 and L4 for power distribution. Maintain separate ground and supply islands on the host side. No copper pours are filled in the staging board.

| Outer pair | Width | Edge gap | Estimated differential impedance |
|---|---:|---:|---:|
| USB90 | 0.15 mm | 0.15 mm | 89.6 Ω |
| Ethernet100 | 0.13 mm | 0.20 mm | 99.9 Ω |

The [cross-section calculation](audit/impedance.py) uses odd-mode electrostatics with 5 µm grid spacing, rectangular 35 µm traces, 100 µm rounded dielectric height, assumed Dk 4.1 and solder mask Dk 3.5. No neighboring copper, etch taper, glass weave or connector discontinuities are modeled. Submit the targets for fabricator adjustment and coupon verification. Keep other copper at least 0.3 mm away from the pairs as a starting rule.

## 1. Stackup and copper constraints

The design minima are 0.10 mm track, 0.10 mm clearance floor, 0.15 mm ordinary net-class clearance, 0.30 mm routed-edge clearance, 0.20 mm hole-to-copper, 0.25 mm hole-to-hole, 0.20 mm drilled hole, 0.50 mm via diameter and 0.10 mm annulus. Use 0.60/0.30 mm vias normally. The USB host nets have an additional 5 mm clearance rule and an all-layer copper keepout at U103. Its lands have 5.1 mm nominal separation. Verify the insulation category, pollution conditions and tolerances before claiming a safety rating.

Use pours for input, regulated power and high-current returns. The 0.6 mm Power class is a routing preset. The [TE termination reference](https://www.mouser.com/pdfDocs/ENG_DS_1773270-5_A.pdf#page=3) uses thicker copper. Reserve both outer faces for heat spreading with via arrays on each separate terminal net. Never assume the 6 W headline rating on this stack. Keep termination disabled on unverified lines and test transient loads before release.

## 2. Routing & Signal-Integrity Constraints

| Interface / Net Group | Target / Constraint | Source / Project Note |
|---|---|---|
| **USB 2.0 HS** (`J101` ↔ `U103` ↔ `U102`) | **90 Ω nominal diff**, tightly coupled, short, length-matched, avoid vias; route straight through `U104` (`USBLC6-2SC6`) pads (no stubs) | v3 §8/§18; [ADI ADuM3165](https://www.analog.com/media/en/technical-documentation/data-sheets/adum3165-adum3166.pdf); [Microchip USB3300](https://ww1.microchip.com/downloads/en/DeviceDoc/00001783C.pdf) |
| **ULPI & Inter-MCU SPI** | Keep `U102` ULPI short over solid `GND` to companion **`U2300`** (not `U101`). Route `U101` `SPI2` (`PB12–15`) ↔ `U2300` `SPI3` (`PA15, PC10–12`) cleanly. | [REVIEW.md](REVIEW.md) |
| **100BASE-TX DoIP** (`U105` ↔ `T101` ↔ `K1200–K1205` ↔ `J600`/`J102`) | **100 Ω diff**. Retain `T101` (`749013011A`) pin order (4 unused pads). Place `C180` (1 µF) + `C181` (470 pF) at `U105` pin 6 with **no vias**. Validate `K1200/K1201` shared `DOIP_V_RXP/N` stub and relay loss. | [AUDIT.md](AUDIT.md); [DOIP.md](DOIP.md); [LAN8742A DS00001989A](https://www.microchip.com/content/dam/mchp/documents/OTH/ProductDocuments/DataSheets/DS_LAN8742_00001989A.pdf#page=13); [Würth 749013011A](https://www.we-online.com/components/products/datasheet/749013011A.pdf) |
| **100BASE-T1** (`U1600` ↔ `FL1600` ↔ `J1600`) | **100 Ω diff**. `FL1600` (`ACT1210G-800-2P-TL10`) uses windings **`1–4` and `2–3`**. Confirm common-mode termination placement (`R1640/1641`, `C1642`) vs full `LAN9374` datasheet before locking layout. | [SWITCH.md](SWITCH.md); [TDK ACT1210G](https://media.digikey.com/pdf/Data%20Sheets/TDK%20PDFs/ACT1210G_Type_DS.pdf#page=3) |
| **1000BASE-T1** | Route U1800 through C1800/C1801 and L1800 to J1800 as 100 Ω differential. | L1800 uses the same ACT1210G and 1–4, 2–3 windings as FL1600. |
| **RGMII1 & RMII** | Match TX group and RX group lengths on `U1600` ↔ `U1800` RGMII1; verify **only one side per direction** adds 2 ns clock delay (`U1800` currently strapped `MAC[2:0]=110` Shift mode). Keep `U1900/U1901` 50 MHz RMII mux short; verify `U1600` pin 53 clock direction. | [SWITCH.md](SWITCH.md); [ETH_AUDIT.md](ETH_AUDIT.md); [TI DP83TG720S-Q1](https://www.ti.com/lit/ds/symlink/dp83tg720s-q1.pdf) |
| **CAN / CAN FD (×4)** (`U401/402/426/436`, `U425/435`) | Short symmetric `CANH`/`CANL` pairs targeting **120 Ω** bus impedance; minimize stubs across `IM03GR` relays; place TVS/ESD close to `J600` inline with signal path. Split terminators (`R402/403/405/406/429/430/439/440`, 2.38 W/half @ 24 V, 5.36 W/half @ 36 V) need thermal copper. | [AUDIT.md](AUDIT.md); [TI TCAN1462V-Q1](https://www.ti.com/lit/ds/symlink/tcan1462v-q1.pdf) |
| **I²C Bus** (`U700–703`, `U109`, `U806–810`, `U901`, `U920–921`, `U1000–1003`, `U2200`) | With 1.5 kΩ pull-ups (`R112/R113`; `R790/R791` DNP), estimated 30–70% rise is 508 ns at 400 pF; keep total bus + trace capacitance **≤ ~236 pF** for 300 ns rise (start at 100 kHz). | [AUDIT.md](AUDIT.md) |
| **Crystals** | Keep `Y101/Y103/Y104/Y105/Y1600/Y2300` (`ABM8`), `Y102` (`ABS07`), `Y425/Y435/Y1101/Y1102` (`ABM3`, 40 MHz), and `Y1800` (`ABM3`, 25 MHz) tight to IC pins over solid `GND`. Tie `ABM8` case pins 2 and 4 to `GND`. The 4× 40 MHz `ABM3` oscillators use 30 pF caps assuming ~3 pF stray (18 pF effective). | [PROCUREMENT.md](PROCUREMENT.md); [Corrections.csv](audit/Corrections.csv) |

---

## 3. Isolation, Clearance, Power & Kelvin Sensing

- **USB galvanic isolation barrier (`U103` `ADuM3165`, RS-20 SSOP-20):** Rated 5.3 mm nominal package creepage/clearance, 3,750 Vrms (UL 1577), 849 Vpeak $V_{IORM}$ per [ADI ADuM3165](https://www.analog.com/media/en/technical-documentation/data-sheets/adum3165-adum3166.pdf). Keep a full-stackup copper/via keepout moat underneath `U103` separating `USB_GND_ISO` / `HOST_3V3` / `USB_VBUS_ISO` (`U2700`, `D102`, `J101`) from vehicle `GND` and rails. Ensure trace fanout never narrows the gap below the package spacing.
- **Isolated programming eFuse return (`U922` `TPS26600PWPR`):** Connect pin 8 and EP17 **only** to the isolated `RTN` island (`R932–R935`, `C925`) with thermal vias inside `RTN`. **Keep `RTN` copper strictly off vehicle `GND`** per [TI TPS2660 §9.3.5](https://www.ti.com/lit/ds/symlink/tps2660.pdf).
- **High-voltage / transient clearance:** Verify board spacing around `C161` and `C1643` (2 kV shield caps), `C1802` (1 kV CM cap), `D801`/`D802` (`SM8S36CA`, DO-218AC), `J2000` (`FCR7350R`, 1 kV CAT III), and `U2800` (`LM5164QDDARQ1` HV creepage note on EP metal pad).
- **Kelvin current-sense routing:**
  - `R937` (`PCSR2512BR100M6`, 4-pad): force current on pads **1/2**, independent Kelvin sense traces (`SHUNT_P`, `SHUNT_N`) on pads **3/4** per [C&B PCSR2512 p. 2](https://s.resistor.today/shop/products/epdf/PCSR2512.pdf#page=3). Never pour `GND` or `OBD5` over sense pads; keep total pin-15 sink path **< 1.667 Ω** for 0.5 V @ 300 mA.
  - R924 and R929 use Vishay WSL2512 lands. Sense from the inner edges, away from load-current spreading.
  - `R803`/`R815`/`R837` (`RL2512FK-070R01L`): route Kelvin differential pairs to `U806–U808` (`Vin+`/`Vin−`) and `U801`/`U802` (`SENSE`/`OUT`).
- **Switching loops & thermal copper:** Minimize input-cap → PVIN → PGND loops for `U803` (`LM76005`), `U804` (`TPS62132`), `U910` (`LT3757A`), `U1801` (`TPS62160`), and `U2800` (`LM5164-Q1`). Provide copper spreading for `Q801–Q804` (`LFPAK56`), `D2800`/`D2801` (`TO-263-2`), `Q930` (`LFPAK33`, ~6 W fault transient), `R926` (470 Ω 2 W), `R604`/`R605` (`WSL2512` 10 A links), and `FB101`/`FB180` (trace width **≥ 0.7 mm** for 1.3 A per [Murata BLM18K](https://www.murata.com/en-us/products/productdetail?partno=BLM18KG601SN1%23)). Budget up to ~1.12 A on `+5V` for 53 `IM03GR` relay coils. Keep `OBD4` (chassis) and `OBD5` (signal) returns separate to the connector.

---

## 4. Fabrication, Finish, Stencil & Thermal Vias

- Use ENIG and request a 125 µm stencil review. Check paste area ratios, QFN windows and plugged thermal vias with assembly engineering.
- **Required thermal / exposed-pad via arrays** (add or verify in PCB layout; fill/plug/tent per vendor note to prevent solder wicking):

| Ref(s) | Part / Footprint | Vendor Thermal Via Specification | Source |
|---|---|---|---|
| `U1600` | `LAN9374T-I/ZMX` (`VCI:ZMX-128`) | **7×7 array**, Ø 0.33 mm nom @ 1.20 mm pitch across 9.1×9.1 mm EP129; **fill or tent** | [Microchip DS00003905A p. 25–27](https://ww1.microchip.com/downloads/aemDocuments/documents/UNG/ProductDocuments/ProductBrief/LAN9372-3-4-Product-Brief-00003905.pdf#page=25) |
| `U1800` | `DP83TG720SWRHARQ1` (`QFN-36-1EP`) | **12×** Ø 0.2 mm typ at (±0.625, ±0.625), (±0.625, ±1.6), (±1.6, ±0.625) mm; **fill, plug, or tent** | [TI DP83TG720S-Q1 p. 176](https://www.ti.com/lit/ds/symlink/dp83tg720s-q1.pdf) |
| `U2800` | `LM5164QDDARQ1` (`VCI:DDA0008B`) | **4×2 = 8×** Ø 0.2 mm typ @ 1.3 mm pitch (4 inner, 4 outer under mask); **fill, plug, or tent**. Verify procured reels match FMX `DDA0008B`. | [TI SNVSB51C p. 28–30](https://www.ti.com/lit/ds/symlink/lm5164-q1.pdf) |
| `U102` | `USB3300-EZK-TR` (`VCI:USB3300_QFN32`) | **4×4 array**, Ø 0.30 mm @ 0.90 mm pitch, 1 oz Cu barrel; **plug vias** (9× 0.82 mm paste apertures) | [Microchip DS00001783C p. 46](https://ww1.microchip.com/downloads/en/DeviceDoc/00001783C.pdf) |
| `U105` | `LAN8742AI-CZ-TR` (`QFN-24-1EP`) | Add thermal vias on 2.5×2.5 mm EP (confirm count/plugging in DS00001989A p. 118) | [Microchip DS00001989A p. 118](https://ww1.microchip.com/downloads/aemDocuments/documents/OTH/ProductDocuments/DataSheets/DS_LAN8742_00001989A.pdf#page=118) |
| `U425/435`, `U1101/1102` | `MCP2518FDT-E/QBB` (`VCI:MCP2518FD_QBB`) | Add thermal vias on 1.65×4.25 mm EP (0.275 mm pin-to-EP clearance) | [Microchip DS20006027A](https://www.mouser.com/datasheet/2/268/MCP2518FD-Data-Sheet-20006027A-1596921.pdf#page=89) |
| `U803` | `LM76005RNPR` (`WQFN-30-1EP`) | 15× vias in footprint (1.8×4.5 mm EP) | [TI LM76005](https://www.ti.com/lit/ds/symlink/lm76005.pdf) |
| `U804` | `TPS62132RGTR` (`VQFN-16-1EP`) | 4× vias in footprint (1.68×1.68 mm EP) | [TI TPS62132](https://www.ti.com/lit/ds/symlink/tps62132.pdf) |
| `U910` | `LT3757AEMSE#TRPBF` (`VCI:LT3757A_MSE`) | Add thermal vias on 1.68×1.88 mm EP | [ADI LT3757A p. 36](https://www.analog.com/media/en/technical-documentation/data-sheets/LT3757-3757A.pdf#page=36) |
| `U922` | `TPS26600PWPR` (`HTSSOP-16-1EP`) | 12× vias in footprint (2.9×4.1 mm EP, mask 2.66×2.46 mm) — **to `RTN`, not `GND`** | [TI TPS2660 p. 48](https://www.ti.com/lit/ds/symlink/tps2660.pdf) |

- **Assembly tolerances:** Across 172 tolerance-checked passive groups, minimum calculated longitudinal overlap is **0.10 mm** and minimum total side margin is **0.00 mm** ([PROCUREMENT.md](PROCUREMENT.md)). Confirm placement tolerances with the CM. Review `D1800/D1801` (`PESD1ETH1GXLS-QYL` side-wettable DFN1006BD-2) on standard `D_SOD-882`.
- **Non-automotive prototype parts:** `U105` (`LAN8742AI-CZ`), `U1801` (`TPS62160DGKR`), `U555` (`LM393DR`), and commercial logic/FETs noted in [DOIP.md](DOIP.md)/[Purchasing.csv](Purchasing.csv) require qualification or AEC-Q substitutes for −40 to +85 °C production.
- **THT drill & holder checks:** `F801`/`F802` use two `Keystone 3568` mini-blade fuse holders (4× Ø 1.78 mm holes, 9.92×3.40 mm pitch). `J102`/`J703`/`J2300` (`6130xx11121`) use Ø 1.00 mm drill (within Würth 1.10 ± 0.15 mm recommendation).

---

## 5. Mechanical & Connector Handoff

| Ref | Function / MPN | Orientation & PCB Footprint Notes |
|---|---|---|
| `J101` | USB-C (`USB4105-GF-A`) | Horizontal top-mount, 8.94×7.35 mm, 2× NPTH locating pegs + shell stakes. Lock `-GF-A` variant & edge overhang. |
| `J600` | OBD-II harness (`Molex 43045-1600`) | Right-angle 2×08 Micro-Fit 3.0, 28.15×9.91 mm, 2× Ø 3.0 mm NPTH pegs; mates H600 (Type A 12 V `KDS 33114-PVC` or Type B 24 V `KDS 32010`, 0.30 m fixture; separate `OBD4`/`OBD5` 18 AWG returns). Verify pin-1 keying. |
| `J801` | Aux DC 12/24 V (`Phoenix 1935161`) | Horizontal 1×02 5.0 mm screw terminal, 10.0×9.0 mm, Ø 1.30 mm drills, 26–16 AWG. |
| `J1600` | 100BASE-T1 svc (`BM03B-GHS-TBT`) | Vertical 1×03 JST GH 1.25 mm, 7.00×4.25 mm, SMT mounting bosses; pin 3 = shield. |
| `J1800` | 1000BASE-T1 svc (`BM02B-GHS-TBT`) | Vertical 1×02 JST GH 1.25 mm, 5.75×4.25 mm, SMT mounting bosses. |
| `J2600` | Standby DPST (`BM04B-GHS-TBT`) | Vertical 1×04 JST GH 1.25 mm, 8.25×4.25 mm, SMT mounting bosses (maintained switch: close 1–2 & 3–4 for standby). |
| `J2000` | Prog. aux (`Cliff FCR7350R`) | Horizontal shrouded 4 mm banana socket, 33.0×12.0 mm, Ø 2.20 mm pin + 4× Ø 1.20 mm NPTH locating pins. |
| `J102` | DoIP svc (`61300611121`) | Vertical unshrouded 1×06 2.54 mm header (service/bench harness). |
| `J105` | `U101` SWD (`FTSH-105-01-F-DV-K`) | Vertical SMD 2×05 1.27 mm unshrouded header, 6.86 mm overall. |
| `J2300` | `U2300` SWD (`61300611121`) | Vertical unshrouded 1×06 2.54 mm header (companion MCU debug). |
| `J703` | Spare expansion (`61300811121`) | Vertical unshrouded 1×08 2.54 mm header. |
| `SW101/102` | Tactile (`RS-282G05A3-SM RT`) | Top-actuated SMD, 6.0×3.6×2.5 mm. |

- **Height & enclosure envelope:** Plan internal lid clearance around **`C807`/`C808` (`A783MW227M1JLAS013`, 16.80 mm max can height)** plus reflow/assembly margin, plus `J2000` (14.35 mm above PCB per [Cliff S16N-PC](https://www.cliffuk.co.uk/products/terminals/S16N-PC.pdf)), `F801`/`F802` mini-blade fuse removal height, `J600`, `T101` (6.35 mm), `IM03GR` (5.65 mm), and `L901`/`L902` (`XAL7070`).
- **Enclosure requirements (v3 §18, [HARNESS.md](HARNESS.md)):** Nonconductive enclosure, no exposed conductive circuitry, secure PCB mounting, cable strain relief on USB-C, J600 harness, and aux DC leads, keyed/labeled 12 V vs 24 V H600 cables, target operating ambient **−40 to +85 °C**.
- The provisional 280 × 220 mm outline leaves room for the relay bank, thermal spreading and isolation. Use a nonconductive enclosure with at least 24 mm of free height above the PCB for initial CAD and 6 mm below it. Reserve additional service space for fuse extraction and mating plugs. Place no bosses or inserts in the isolation gap. Verify actual parts and connector engagement before machining any enclosure.

## 6. Release checks

Run `python3 preflight.py` in this directory. Review [sourcing and release limits](JLCPCB.md) before freezing placement. Recheck mechanical access, thermal vias, copper pours, impedance, length matching and all high-current return paths after placement. Complete full routed DRC and electrical qualification before vehicle use.
