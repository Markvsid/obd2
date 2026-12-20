# Power and measurement review

F801 and F802 precede separate TVS, D2800/D2801 blocking rectifiers, downstream reverse clamps and LTC4364-2 stages. Q801–Q804 use provisional BUK7Y12-100E parts with LFPAK56 sources on pads 1–3, gate on 4 and drain on 5. Check the linear safe operating area at the actual surge duration, starting junction temperature and load. See the [LTC4364 data sheet](https://www.analog.com/media/en/technical-documentation/data-sheets/ltc4364-1-4364-2.pdf).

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

The 54 coils would draw 1.14 A at 5 V if simultaneously energized at 21.1 mA each. This is an upper bound for budgeting. Check coil pickup with driver drops, temperature and rail tolerance. Include both MCUs, USB, FPGA, switch, PHYs and all subordinate converters in thermal and worst-case supply calculations. Measure each rail during cold start and simultaneous traffic.

The fuse holders, inductors, TVS parts and harness have provisional footprints. Confirm the fuse interrupt rating, holder voltage, inductor saturation, linear MOSFET safe operating area and surge energy. Verify the DO-218AB land pattern against the selected manufacturer. D801 and D802 are downstream of the input fuses. The unfused shunt at OBD16 was removed.

The [36 V signal arrays](https://www.ti.com/product/ESD2CANFD36-Q1) increase working-voltage margin. Their clamp voltage can exceed downstream device limits. Qualify the complete protection network, including SMBJ33CA branches, over the required transient profiles. No blanket 24 V approval applies.
