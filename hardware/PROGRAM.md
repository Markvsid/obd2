# Programming voltage and grounding

**Hold vehicle use.** Use an isolated, current-limited fixture and dummy loads. Keep ARM_REQ low through startup and routing changes. Verify the applicable edition of [SAE J2534-1 v05.00, §6.7 and Table 3](https://www.normsplash.com/FreeDownload/175889317/SAE-J-2534-1-0500-2022-en.pdf#page=16) and OEM procedure before enabling any output.

## Permission and protection

U101 PG7 clocks U1403. U1404 requires both the latched permission and the live request. U1402 clears the latch on comparator fault, loss of USB power-good or 3.3 V reset. Recovery needs another rising edge. Verify asynchronous timing, startup and stuck requests. U901 uses 0x26. P00 requests source, P05 requests ground, P06 enables raw-rail discharge. Ground request inhibits voltage. P04 inhibits the sink. K904 and K905 cross-interlock their coils.

U1400 monitors GND15_SW with a nominal 0.968 V trip and 0.91 ms input time constant. U1401 uses OV_REF from U2900, R1406/R1407 and R1404/R1405 for a nominal 20.68 V raw trip. Include comparator offset, ground bounce, feedback tolerances and reference failure. Verify fault energy and cutoff. See [TLV1701](https://www.ti.com/lit/ds/symlink/tlv1701.pdf) and [SN74LVC1G74](https://www.ti.com/lit/ds/symlink/sn74lvc1g74.pdf).

## Conventional output selection

K2500 released sends VPROG to VP_MATRIX. Each normally closed contact passes the source downstream. Select one branch at a time. Multiple requests take the first selected branch in this table.

| Relay | U901 bit | Destination |
|---|---|---|
| K2000 | P07 | 11 |
| K2001 | P17 | 14 |
| K2002 | P16 | J2000 auxiliary |
| K901 | P01 | 6 |
| K902 | P02 | 12 |
| K903 | P03 | 13 |
| K904 | P04 | 9 |

K905 only grounds pin 15 through K662, K666 and K2204 to the monitored sink returning to pin 5. Verify break-before-make, coil decay, bounce and stuck contacts. Check the combined leakage to both grounds against the 500 kΩ minimum. Each monitor divider alone is 1.005 MΩ.

## Analog margins

The [LT3757A](https://www.analog.com/media/en/technical-documentation/data-sheets/lt3757-3757a.pdf) network requests approximately 21.03 V minus five times the DAC voltage. A zero code is excessive. Program and verify the DAC before arming. R933 sets [TPS26600](https://www.ti.com/lit/ds/symlink/tps2660.pdf) to 150 mA nominal. R934 selects latchoff. Keep RTN and its thermal pad isolated from GND. U920 measures the upstream voltage. Use the VPROG divider for downstream feedback. The current-limit tolerance can cause early limiting. Validate regulation from 5 to 20 V at 0.1 V increments to ±2% under load at the connector, including shunt and contact losses. Check 20 ms settling and discharge.

The [REF3312](https://www.ti.com/lit/gpn/REF3312) divider gives 29.98 mV. R937 uses the four-pad PCSR2512 pattern. Route SHUNT_P and SHUNT_N independently to the sense pads. R937 gives a nominal 299.8 mA clamp. Tolerances can move this above or below 300 mA. The trip margin and full-load dropout require characterization and adjustment. At 300 mA the entire sink path must stay below 1.667 Ω for the 0.5 V limit. A 20 V fault can put about 6 W into the path until shutdown. Check [OPA2333](https://www.ti.com/lit/ds/symlink/opa2333.pdf) loop stability, shunt Kelvin routing, Q930 linear safe operating area, ground offset and transient protection.

## SCI programming pulse

Select PA0 with voltage off and the output discharged. K2500 then separates the ordinary destinations and connects VPROG to VP_PRE. Its second pole returns switched permission on PA4. Keep ordinary destination requests clear. Establish the SCI route and verify precharge before transmitting. PA8 requests a pulse only after transmit idle. Check SCI_OK before arming. U2500–U2505 require mode, switched permission, SCI_ALLOW, request and idle. U2506–U2509 inhibit the transmit sink and delay recovery. The [DMP6023LEQ pair](https://www.diodes.com/part/view/DMP6023LEQ) switches the precharged supply to SCI_TX_BUS.

Verify the 1 ms target (`C2500 = 47 nF` gives `τ = 470 µs` nominal RC recovery), gate turn-off, DMP6023LEQ loaded voltage drop, backfeed, load capacitance, pulse duration, drain current, voltage accuracy and recovery with the actual fixture. Also qualify `D920`/`D930` ([SM6T30A](https://www.st.com/resource/en/datasheet/sm6t.pdf): unidirectional, `V_CL = 41.5 V @ 14.5 A` vs `INA226` 36 V `V_BUS` abs max; negative excursions forward-conduct `D930` to `OBD5`), `Q930` linear SOA (~6 W at 20 V / 300 mA), and `R926` (`470 Ω 2 W`) enclosure derating. PA4 is indirect feedback. It cannot detect all welded-contact faults. Disable and discharge before changing mode or route.
