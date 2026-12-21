# Power and measurement review

F801 and F802 precede separate TVS, D2800/D2801 blocking rectifiers, downstream reverse clamps and LTC4364-2 stages. Q801–Q804 use provisional PSMN4R8-100YSE parts with LFPAK56 sources on pads 1–3, gate on 4 and drain on 5. Check the linear safe operating area at the actual surge duration, starting junction temperature and load. See the [LTC4364 data sheet](https://www.analog.com/media/en/technical-documentation/data-sheets/ltc4364-1-4364-2.pdf).

Each source passes through a 10 mΩ shunt to VBAT_PROT. Q805 disables the vehicle path based on auxiliary input voltage. An auxiliary source can hold the vehicle input off even if auxiliary protection has tripped. Test this condition and weak or bouncing auxiliary supplies. Automatic fallback under all fault conditions remains open.

R837 feeds VBAT_SW and both the main 5 V buck and the legacy 12 V buck. Direct VBAT_PROT loads bypass R837. Use the sum of the two input currents for total current. C807 and C808 provide 440 µF nominal. At 2 A with 2 V allowable droop, ideal hold-up is 440 µs before capacitance tolerance, ESR and converter dynamics. Check switchover and crank on a programmable supply.

| Device | I²C | Function |
|---|---|---|
| U806 | 0x40 | Vehicle branch current |
| U807 | 0x41 | Auxiliary branch current |
| U808 | 0x42 | Buck input current, A1 grounded and A0 on SDA |
| U809 | 0x18 | Local temperature |
| U810 | 0x25 | Power status, A2 and A0 high |

## Shutdown and ratings

J2600 takes a maintained two-pole switch. Close 1–2 and 3–4 for standby. This pulls down the two LTC4364 shutdown inputs independently. Measure residual current in the protection stages, voltage dividers and unpowered signal pins. Do not assume complete battery disconnection.

The 52 TE IM03GR coils draw 1.46 A together at 5 V and 178 Ω. This is an inventory stress case. Actual simultaneous use depends on relay interlocks. See [power limits](PowerLimits.md) for cold current, hot pickup and thermal constraints.

### Prelayout rail power budget

Table values cite vendor datasheets where published; unverified or non-public currents are marked open for measurement.

| Rail / Regulator | Major loads (vendor source) | Active load estimate | Thermal / margin note |
|---|---|---|---|
| `+5V` (`U803` [LM76005RNPR](https://www.ti.com/lit/ds/symlink/lm76005.pdf), 5 A max, `R_θJA = 18.8 °C/W`) | 52 `IM03GR` coils (above); 4× [TCAN1462V-Q1](https://www.ti.com/lit/ds/symlink/tcan1462v-q1.pdf) (45 mA typ / 70 mA max dominant @ 60 Ω each = 0.18 A typ / 0.28 A max); [ADuM3165](https://www.analog.com/media/en/technical-documentation/data-sheets/adum3165-adum3166.pdf) vehicle side (48 mA typ / 60 mA max @ 480 Mb/s); `TJA1055T/3` VCC; `U1801` [TPS62160DGK](https://www.ti.com/lit/ds/symlink/tps62160.pdf) (1 A max, feeds `GB_1V` 1.0 V core); `U804` input for `+3V3` rail; `OPA2333`, 2× `REF3312`, LEDs | Sub-total excl. `+3V3` input & `U1801`: ~1.69 A for coils, CAN and USB alone (coils dominant); add `U804` input (`≈ 0.72 × I_3V3` assuming ~91% eff.) and `U1801` input | At JEDEC `R_θJA`, 5 A continuous (`≈3.1 W` loss @ 89% est. eff.) exceeds `T_J(max) = 125 °C` at `T_A = 85 °C`. At that efficiency the estimated thermal ceiling is 3.44 A before margin. Validate on the actual board. |
| `+3V3` (`U804` [TPS62132RGTR](https://www.ti.com/lit/ds/symlink/tps62130.pdf), 3 A max, `R_θJA = 45 °C/W`) | 2× [STM32H743ZIT6](https://www.st.com/resource/en/datasheet/stm32h743zi.pdf) (~132 mA typ each @ 480 MHz VOS0, peripherals off; higher active); [USB3300](https://www.microchip.com/en-us/product/USB3300) (54.7 mA typ active); [LAN8742Ai-CZ](https://www.microchip.com/content/dam/mchp/documents/OTH/ProductDocuments/DataSheets/DS_LAN8742_00001989A.pdf) (~20–35 mA typ 100BASE-TX); [DP83TG720S-Q1](https://www.ti.com/lit/ds/symlink/dp83tg720s-q1.pdf) (`VDDIO` 33 mA typ / 40 mA max RGMII; `VDDA3P3` ~85–89 mA typ active RGMII); 4× [MCP2518FD](https://ww1.microchip.com/downloads/en/DeviceDoc/MCP2518FD-Data-Sheet-DS20006027A.pdf) (≤20 mA max each @ 40 MHz); 2× `L9637D` VCC; 8× `TCA9535`; logic/ADCs; [LAN9374](https://www.microchip.com/en-us/product/LAN9374) I/O, analog & `U1601` [TLV62569](https://www.ti.com/lit/ds/symlink/tlv62569.pdf) (2 A max, `1.1 V` core) input | Known items excl. `LAN9374` & active MCU peripherals: **~0.50–0.60 A typ** (higher at max/temp) | **`LAN9374` active current is not published in Product Brief DS00003905** — obtain the full electrical specifications and measure. Use a provisional planning limit of 2.0 A for `+3V3` pending thermal tests at `T_A = 85 °C` (`3 A` exceeds `125 °C` at JEDEC `R_θJA`). |
| `GB_1V` (`U1801` TPS62160DGK from `+5V`) | `DP83TG720S-Q1` `VDD1P0` | 30–33 mA typ, up to 110 mA max | Non-automotive `TPS62160DGK`; qualify or replace with `-Q1`. |
| `LEG_12V` (`U2800` [LM5164QDDARQ1](https://www.ti.com/lit/ds/symlink/lm5164-q1.pdf), 1 A max, `R_θJA = 43.4 °C/W`) | `U500/501` (`L9637D`), `U515` (`TJA1021T`), `U525` (`NCV7356`), `U535` (`TJA1055T/3`), `U555` (`LM393`), `U556` (`MC78M08CDT`), `K2209` NO pull-up option | Depends on active legacy pull-ups/shorts (up to ~24–56 mA fault loads per bus) | Enters dropout below ~12 V + drop; monitor `LEG_PG`. Verify heat dissipation with `R_θJA = 43.4 °C/W`. |
| `VBAT_PROT` direct (bypasses `R837`) | `U910` [LT3757AEMSE](https://www.analog.com/media/en/technical-documentation/data-sheets/lt3757-3757a.pdf) SEPIC (`VPROG_RAW`) | Up to 20 V × 150 mA = 3.0 W out (~3.5–3.8 W in at ~80–85% assumed η) | Measure actual efficiency across 6–24 V input; bypasses `U808` current measurement. |
| `HOST_3V3` (`U2700` [TPS7A2033PDBVR](https://www.ti.com/lit/ds/symlink/tps7a2033.pdf) from `USB_VBUS_ISO`) | [ADuM3165](https://www.analog.com/media/en/technical-documentation/data-sheets/adum3165-adum3166.pdf) host side | 48 mA typ / 60 mA max @ 480 Mb/s | ~0.10 W LDO loss at 5 V `VBUS`; check inrush, suspend, and backfeed. |

Measure each rail during cold start, brownout, and simultaneous traffic (USB + Ethernet + FDCAN + legacy). Verify `U101`/`U2300` silicon revision limits at 480 MHz (Rev V VOS0 limits `T_J` to 105 °C per DS12110).

## Remaining electrical issues

- **Protection & reverse/surge path:** `D2800`/`D2801` (`STPS20170C`, `V_F ≤ 0.90 V` @ 10 A / 25 °C) and `D2802`/`D2803` (`S1M`) sit ahead of `LTC4364-2`; include Schottky forward drop in cold-crank/thermal tests and verify fuse coordination, TVS energy, and negative-transient clamping on the actual board.
- Check Q801–Q804 against the actual surge waveform and hot mounting-base temperature using [the linear SOA review](PowerLimits.md).
- **Thermal derating at +85 °C:** `U803` (`LM76005`) and `U804` (`TPS62132`) exceed `T_J(max) = 125 °C` at full rated current under JEDEC `R_θJA`.
- **Auxiliary priority fallback:** `Q805` holds `OBD_SHDN_N` low whenever `AUX_FUSED` exceeds threshold, even if `U802` has tripped or is bouncing.
- **Capacitor DC bias & hold-up:** Verify effective capacitance of `C816`/`C817` (10 V on +5V), `C822`/`C823` (10 V on +3V3), and `C807`/`C808` (440 µF nominal) across temperature, aging, and DC bias.
- Measure pickup and release at hot and cold corners, including Q2205 and Q2206.
- **Cross-sheet I²C pull-ups:** `R112`/`R113` (1.5 kΩ) remain fitted with `R790`/`R791` DNP; at 3.3 V / 0.4 V `V_OL`, sink current is 1.93 mA and rise time at 400 pF is ~508 ns (start at 100 kHz).
- **Provisional footprints & ratings:** Fuse holders, inductors, TVS parts, and harness have provisional footprints. Confirm fuse interrupt rating, holder voltage, inductor saturation, and DO-218AC land pattern against the selected manufacturer. D801 and D802 are downstream of the input fuses. The unfused shunt at OBD16 was removed.
- **Signal TVS clamp voltage:** The [36 V signal arrays](https://www.ti.com/product/ESD2CANFD36-Q1) increase working-voltage margin, but their clamp voltage can exceed downstream device limits. Qualify the complete protection network, including SMBJ33CA branches, over the required transient profiles. No blanket 24 V approval applies.
