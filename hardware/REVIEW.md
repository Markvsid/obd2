# Universal OBD-II USB VCI • v3 schematic review

**Engineering draft. Hold fabrication, vehicle connection and ECU programming.** Open [VCI.kicad_pro](VCI.kicad_pro) and [VCI.kicad_sch](VCI.kicad_sch). The [22-page plot](VCI.pdf) includes the optional off-board cable. The [grouped BOM](BOM.csv) is for design review. See [part selections and package review](PROCUREMENT.md) for the sourcing record and qualification limits.

See the [electrical audit and component ledger](AUDIT.md) and [J600 cable specification](HARNESS.md).

## Layout handoff

See [routing, fabrication and mechanical constraints](LAYOUT.md) and the [rail budget](POWER.md). K650 selects CAN1 on OBD 6/14. When released it passes both lines to K652, which selects CAN2 or passes them to SCI6/SCI14. U710 and U711 input 5 is grounded on each driver. The unused GPIO expander pins have external bias. Leave them as inputs.

## Verification record

Run `python3 hardware/check.py` from the repository root with KiCad 10 installed. Outside macOS, put kicad-cli on PATH and set KICAD10_FOOTPRINT_DIR to the footprint library root. The script uses the standard Python library. KiCad exported 1,285 components including cable hardware and 1,248 nets. Integrated ERC returned zero errors and warnings with no added exclusions.

The script checks physical pin numbers on selected devices, power and isolation nets, I²C addresses, the USB link, RMII selection, switch power and data paths, CAN, relay interlocks, voltage monitors, programming and DoIP. It checks numbered pads against assigned board footprints. Matching numbers cannot prove the land geometry or silicon pin functions.

The contact model enumerates 8,192 settled combinations for the conventional output chain, flash transfer and pin 15 paths plus 128 SCI transmit combinations. The pulse logic model checks 512 input combinations and the J1850 selector model checks eight combinations. These models omit analog switching dynamics, stuck contacts, EMI, firmware timing, partial power and single-component failures. See [the requirements](../Universal_OBDII_USB_VCI_Hardware_Requirements_v3.md) §22 for the outstanding physical validation.

## Requirements and remaining work

| Sections | Implemented | Release conditions |
|---|---|---|
| 1–4 | U101 native FDCAN1 on PD0/PD1 and FDCAN2 on PB5/PB6 via fitted R114. U425 and U435 serve CAN3/4 on SPI4. U1101/U1102 separately serve SWCAN and FT-CAN. | Verify the complete [STM32 alternate-function map](https://www.st.com/resource/en/datasheet/stm32h743zi.pdf), 8 Mb/s timing, listen-only behavior, standby, termination, timestamps and simultaneous traffic. |
| 5–7 | J600 through a pin-for-pin harness to male J1962. K/L, [SCI](SCI.md), J1850 VPW/PWM, LIN, SWCAN and FT-CAN. Exclusive binary selectors and switched termination. | Validate cable orientation, return current, protection levels, pulse timing, every route, leakage and contact transitions. Test wrong commands, stuck contacts and fault recovery. |
| 8, 11 | USB-C, [ADuM3165](https://www.analog.com/media/en/technical-documentation/data-sheets/adum3165-adum3166.pdf), USB3300 and U2300. USB_GND_ISO stays on the host side. | Verify enumeration, cable loss, hot plug, suspend, EXTVBUS polarity, PHY reset, bulk transfer, firmware update, eye quality and barrier integrity. U102 VBUS uses local +5V. PGOOD reports supply health, not host software health. |
| 9 | [100BASE-TX DoIP](DOIP.md), [onboard 100BASE-T1 switch and 1000BASE-T1 PHY](SWITCH.md) | Verify production straps, clocking, PHY initialization, master/slave modes, service connectors, signal integrity and burst loss. |
| 10, 13–14 | [Dual inputs and standby](POWER.md), current and temperature monitors, four ADS1115s, 1.005 MΩ nominal dividers, shutdown latches and host interlock. | Check heat, source selection, undervoltage, backfeed, load dump, ESD, idle current, ADC leakage and unpowered pins. Qualify 12 V and 24 V networks separately. |
| 12 | [Selectable voltage, grounding and SCI pulse](PROGRAM.md) | Validate source accuracy, current limits, sink voltage, switching time, idle impedance, independent shutdown and fault energy on protected fixtures. |
| 15–17 | QSPI, EEPROM, clocking, reset, debug, boot and status indicators. Separate companion SWD on J2300. | Verify recovery, watchdogs, brownout, reset order, firmware behavior and indicators. |
| 18–19 | Project libraries, provisional land patterns and BOM. | Confirm stackup, six-layer placement, return paths, 90 Ω USB and 100 Ω Ethernet, creepage, cable retention, mounting and enclosure. Prototype PHY (`LAN8742Ai-CZ`) and non-Q1 `TPS62160DGK` need environmental qualification or replacement. |
| 20–24 | Architecture and static checks only. | All physical tests and standards qualification remain open. No development stage is signed off. |

## Host and vehicle control

U101 needs PB5 for FDCAN2 RX. Its alternate PB12 is also an ULPI data line. A second STM32H743ZIT6, U2300, owns the USB PHY on the vehicle side. Its SPI3 slave PA15 and PC10–12 connect to U101 SPI2 master PB12–15. U101 PE3 controls open-drain companion reset, PG1 selects boot, PG0 reads IRQ and PE4 reads ready. Both processors require firmware. Budget for SPI overhead and queues. A 480 Mb/s USB link cannot guarantee that payload rate through SPI.

U2600 qualifies 3.3 V supervision and isolated USB power-good. Loss clears both the programming and route latches. Keep U101 PE0 high during initialization. With outputs idle, set expander values and wait for contacts to release. A falling PE0 edge enables vehicle relay power after valid supplies. Assert PE0 and deassert ARM_REQ before changing routes. Wait for contact release and bounce before re-enabling. Programming permission is independent of the communication relay latch. Test disconnect, reset, brownout and hung firmware.

| Decoder | Address bits, least significant first | Destinations for codes 1, 2, 3, 4 in order |
|---|---|---|
| CAN2 | U701 P06, P07 | 3/11, 6/14 |
| CAN3 | U701 P10, P11 | 12/13, 1/9 |
| CAN4 | U701 P12, P13 | 3/11, 12/13 |
| FT | U701 P15, P16, P17 | 3/11, 12/13, 1/9 |
| K | U702 P00, P07, P10 | 7, 8, 12, 13. P12 high inhibits the group. |
| LIN | U702 P04, P05, P13 | 7, 15, 8 |
| SW | U702 P03, P14 | 1, 3 |

Zero disables a group. Direct single-destination selectors retain their individual controls. The decoders prevent a single selected interface from joining two destinations in settled operation. They do not establish channel availability when other relay banks take precedence.

U700–U703 occupy 0x20–23. U109, U810, U901 and U2200 occupy 0x24–27. U806–808 use 0x40–42, U920–921 use 0x44–45 and U1000–1003 use 0x48–4B. Validate total I²C capacitance and pull-ups.
