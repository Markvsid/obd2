# VCI schematic audit • 20 December 2026

**Hold fabrication and vehicle testing.** The schematic passed the static tests below. Component qualification and [v3 requirements](../Universal_OBDII_USB_VCI_Hardware_Requirements_v3.md) sign-off remain open. The [section-by-section review](REVIEW.md) tracks the hardware scope.

## Evidence and limits

Run `python3 hardware/check.py --inventory` with KiCad 10. The [component ledger](audit/Components.csv) records all 1,347 references, including 12 DNP entries, the exported pins and nets, footprint checks, selected sources and remaining checks. The grouped BOM accounts for 1,343 symbols. R790/R791 and test points TP1600/TP1601 are excluded from it. The ledger provides a review reference for 141 entries. A source link identifies a reference for review. No row certifies all operating limits. Generic values still need manufacturer and ordering codes. Off-board cable parts skip PCB pad checks. T101 has four unused pads and D2207 has one. Mechanical pads are excluded.

KiCad returned zero violations across 23 sheets and 1,307 nets. The checker found zero connectivity failures. It verifies 288 [MCU pins](audit/MCU.csv), 13 interrupt assignments and 16 [cable positions](audit/H600.csv). Settled-state models cover 8,192 programming combinations, 128 SCI contact combinations, 512 pulse inputs and eight J1850 selector inputs. They cannot establish timing during brownouts, contact transfer, analog stability, fault survival or current sharing.

## Disposition of the four Gemini reviews

### [Programming](PROGRAM_AUDIT.md) • §12

* P-01 through P-04. U922 pins 8 and 17 now return only to the RTN network with R932–935 and C925. Keep pad copper off the ground plane per [TPS2660 §9.3.5](https://www.ti.com/lit/ds/symlink/tps2660.pdf). U2900 gives the raw overvoltage comparator a system-ground reference. U2003 retains the OBD5 reference for the sink. U920 measures VPROG_RAW. The output divider remains connected and its leakage budget still needs measurement. R941 is 4.7 kΩ.
* P-05 through P-09. Q930 could dissipate approximately 6 W during a 20 V fault at 300 mA. Require hot linear SOA and cutoff measurements. D920/D930 are SM6T30A. Verify dynamic clamping against the protected devices. R2505/R2506 are 15 kΩ and 820 Ω. At 5 V the ideal fully conducting gate drive is 4.74 V. [Infineon specifies 1.4 Ω maximum per BSP315P at −4.5 V under its test conditions](https://www.infineon.com/assets/row/public/documents/24/49/infineon-bsp315p-ds-en.pdf#page=3). Two devices at 150 mA could drop 0.42 V. This exceeds the 5 V accuracy allowance. Keep the SCI pulse restricted to the indicated 20 V mode pending loaded testing. C2500 gives a nominal 470 µs RC recovery time constant. Check turn-off and the 1 ms target. SEPIC compensation and discontinuous operation remain open. The 0.1% secondary divider trips near 21.2 V nominal versus 20.68 V primary. Verify threshold ordering over tolerance.
* P-10 through P-15. HOST_OK now participates in SCI and PWM latch clear. Test asynchronous release and U1403 startup. R926 is 470 Ω, 2 W. Verify enclosure derating. Require DAC initialization, calibrated feedback under load, contact release testing and off-rail injection checks before enabling. The 150 mA source and 300 mA sink setpoints have no guaranteed tolerance margin. See [test conditions](PROGRAM.md).

### [Power](POWER_AUDIT.md) • §§8, 10, 13–14

D2800/D2801 use [STPS20170C](https://www.st.com/resource/en/datasheet/stps20170c.pdf) ahead of the surge controllers. D2802/D2803 clamp residual reverse excursions. Include forward drop in crank and thermal tests. Check fuse coordination, auxiliary source priority, TVS energy and MOSFET SOA. [LM5164-Q1](https://www.ti.com/lit/ds/symlink/lm5164-q1.pdf) supplies LEG_12V. It cannot maintain 12 V in dropout. Monitor LEG_PG and qualify each protocol at low input voltage. Budget up to 1.14 A for 54 coils alone on +5V.

U2700 supplies HOST_3V3 on the isolated side per [ADuM3165 Table 12](https://www.analog.com/media/en/technical-documentation/data-sheets/adum3165-adum3166.pdf). Check host inrush, suspend and backfeed. R112/R113 are 1.5 kΩ. R790/R791 are DNP. At 3.3 V and 0.4 V low, each sink carries 1.93 mA. Estimated 30–70% rise at 400 pF is 508 ns. Start at 100 kHz. A 300 ns target limits capacitance to about 236 pF before tolerances.

### [Vehicle networks](BUS_AUDIT.md) • §§4–7

The legacy supply, gate clamps, hysteresis and TBD62083AFG coil drivers replace earlier assumptions. U2902–06 reject simultaneous VPW and PWM. K2900 opens the negative PWM path when disabled. U2907/U2909 trip at about 91 mA through 2.2 Ω. U2209B/U2510 trip near 20 mA through 10 Ω. Test short pulses, negative inputs, clamp current, relay release, contact welding and restart.

Five split terminators now specify [TE 2176529-8](https://www.te.com/en/product-2176529-8.html). Each half dissipates V²/(4 × 60.4 Ω), or 2.38 W at 24 V and 5.36 W at 36 V. The catalog 6 W rating depends on heat removal. Verify copper area, terminal temperature, derating, fault duration and CAN XL parasitics before fitting. Keep termination off by default.

### [Ethernet](ETH_AUDIT.md) • §9

C181 is 470 pF alongside C180 per [LAN8742A Table 2-7](https://www.microchip.com/content/dam/mchp/documents/OTH/ProductDocuments/DataSheets/DS_LAN8742_00001989A.pdf#page=13). Retain T101 pin order per [Würth drawing](https://www.we-online.com/components/products/datasheet/749013011A.pdf). L1800 now connects 1–2 and 4–3 per [Murata §§5 and 13.7](https://my.avnet.com/wcm/connect/a9b4aaf2-9976-400c-baf3-2214ac0a0c1a/Murata-DLW32MH101XT2-Series-EN-Datasheet.pdf). Confirm the provisional 3225 land pattern before layout. C1800/01 are 100 nF 100 V, C1802 is 4.7 nF 1 kV. Check effective capacitance and matching. U1801 nominal output is 0.8 × 1.249 = 0.9992 V.

Retain R1698 low per [Microchip DS00003905A p. 21](https://ww1.microchip.com/downloads/aemDocuments/documents/UNG/ProductDocuments/ProductBrief/LAN9372-3-4-Product-Brief-00003905.pdf#page=21). The switch starts in reset and the mux starts disconnected. Confirm R1718/19 and all mode straps against the full production LAN9374 documentation, unavailable during this review. Verify clock directions, RGMII delays and damping on the routed design. See [startup procedure](SWITCH.md).

## Remaining integration work

Reserve paired DMA streams on U101 DMA1 for SPI2, SPI3, SPI4 and USART6. Allocate DMA2 streams for USART2, USART3 and TIM4 CH3/CH4. Verify DMAMUX requests, memory domains, cache handling and throughput in firmware. U2300 has separate resources. Validate simultaneous Ethernet, FDCAN and USB traffic. [CAN XL](XL.md) still requires a controller implementation, FPGA timing closure and conformance tests. Complete the manufacturer review for each populated BOM line, verify footprints against package drawings, and execute §22 on protected fixtures before release.
