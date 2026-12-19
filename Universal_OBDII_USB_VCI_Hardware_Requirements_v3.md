# Universal OBD-II to USB Vehicle Communication Interface

## Hardware Requirements Specification

**Design status:** Preliminary engineering architecture, subject to detailed design, compatibility testing, and applicable standards compliance.

**Revision 2:** Adds CAN XL, 100BASE-T1/1000BASE-T1 automotive Ethernet as required capabilities, and an independent auxiliary power input. All previously specified capabilities are retained.

**Revision 3:** Adds a protected, software-controlled programmable grounding circuit for applicable SAE J2534-1 programming procedures, with corresponding BOM and validation requirements.

## 1. Project Objective

- Develop a universal vehicle communication interface (VCI).
- Connect a computer to a vehicle through USB and the OBD-II port.
- Maximize compatibility across vehicle manufacturers and model years.
- Support bidirectional diagnostics, ECU coding, calibration, and firmware programming.
- Support simultaneous communication across multiple vehicle networks.
- Support SAE J2534 pass-through functionality and relevant extensions.
- Prioritize communication capabilities over oscilloscope or waveform generation functionality.

## 2. Microcontroller

**Recommended MCU:** STM32H743ZIT6.

| Requirement | Specification |
|---|---|
| Processor | ARM Cortex-M7, 480 MHz |
| Internal flash | 2 MB |
| SRAM | Up to 1 MB |
| Native CAN controllers | Two FDCAN controllers |
| USB | USB 2.0 High-Speed controller |
| Ethernet | 10/100 Mbps Ethernet MAC; external Gigabit-compatible MAC/controller or bridge required for 1000BASE-T1 |
| CAN XL | External CAN XL-compatible controller; STM32H743 FDCAN does not implement CAN XL |
| Serial interfaces | Multiple UART/USART and SPI peripherals |
| Analog peripherals | ADC for voltage monitoring |
| Timers | Hardware timers for pulse-width protocols |
| Data movement | DMA controllers |
| Reliability | Hardware watchdog and brownout detection |
| Timing | Hardware timestamping where available |

### Supporting circuitry

- High-accuracy external oscillator.
- MCU decoupling and bulk supply capacitors.
- Reset and boot configuration circuitry.
- SWD programming/debugging connector.
- Optional external QSPI flash memory.

## 3. Vehicle Communication Protocols

Required protocol and physical-layer support:

- Classical CAN 2.0A and 2.0B.
- CAN FD.
- CAN XL.
- 100BASE-T1 and 1000BASE-T1 automotive Ethernet (single-pair Ethernet).
- ISO 15765-2 (ISO-TP).
- ISO 15765-4.
- ISO 14229 (UDS).
- ISO 13400 (DoIP).
- ISO 9141-2.
- ISO 14230-4 (KWP2000).
- SAE J1850 VPW and PWM.
- SAE J2610 SCI.
- Single-wire CAN (SWCAN).
- Low-speed fault-tolerant CAN.
- LIN.
- Manufacturer-specific communication protocols.
- SAE J2534-1 and relevant SAE J2534-2 extensions.

Higher-level protocols will be implemented in firmware and host software.

## 4. CAN and CAN FD Interfaces

**Recommended transceiver:** Texas Instruments TCAN1462V-Q1.

- Four independent CAN/CAN FD channels.
- Two native STM32 FDCAN controllers.
- Two external CAN FD controllers.
- Classical CAN backward compatibility.
- 11-bit and 29-bit identifiers.
- CAN FD payloads up to 64 bytes.
- CAN FD physical-layer capability up to 8 Mbps, subject to system-level validation.
- Signal Improvement Capability (SIC).
- 3.3 V MCU logic compatibility.
- Automotive-qualified transceivers.
- Transceiver standby control.
- Listen-only operation through the CAN controller.
- Short-to-battery, short-to-ground, and CAN bus fault protection.
- Low-capacitance CAN-rated TVS protection.
- Independently switchable 120-ohm termination resistors, disabled by default.
- Hardware message timestamps where available.

**Recommended external CAN FD controller:** Microchip MCP2518FD.

- SPI communication with STM32.
- Dedicated reference clock.
- Individual interrupt and chip-select signals.

### CAN XL extension

- At least one independent CAN XL channel in addition to the four previously specified CAN/CAN FD channels (provisional channel-count target).
- External CAN XL-compatible protocol controller (dedicated IC, FPGA IP, or a separate MCU with native CAN XL support).
- CAN SIC XL transceiver supporting the CAN XL high-speed data-phase mode.
- Support for CAN XL payloads up to 2,048 bytes and a target data-phase rate up to 20 Mbps, subject to controller, PHY and system validation.
- Support Classical CAN/CAN FD interoperability modes where provided by the selected CAN XL controller and PHY.
- Support the relevant transceiver mode-switching interface, clocking, bit timing, interrupts, error reporting and buffering.
- Dedicated low-capacitance protection, suitable termination, and high-bandwidth routing; validate added switching parasitics at the intended data rate.
- Default non-driving and listen-only operation where available.
- Validate the controller-host interface bandwidth and simultaneous operation with all existing CAN/CAN FD channels.
- Include CAN XL-capable connector routing or an expansion/service connector for networks not exposed at the OBD-II port.
- Final controller and transceiver part numbers remain TBD pending availability, clocking, interface, qualification and signal-integrity review.

## 5. Legacy Vehicle Interfaces

### K-Line and L-Line

- ISO 9141-2 and ISO 14230-4 support.
- Recommended K-Line transceiver: STMicroelectronics L9637.
- Battery-level signaling and UART interface to STM32.
- Support for required initialization sequences.
- Additional L-Line driver circuitry where required.
- Automotive electrical protection.

### SAE J1850

- J1850 VPW and PWM physical-layer circuitry.
- Appropriate voltage drivers and receiver comparators.
- Automotive voltage-level translation.
- Hardware timer interface.
- Signal protection circuitry.

### SAE J2610 SCI

- Automotive serial physical-layer circuitry.
- UART or timer-based MCU interface.
- Appropriate voltage translation.
- Programmable routing to supported OBD pins.

### Single-wire CAN

- Recommended transceiver: onsemi NCV7356.
- Manufacturer-specific SWCAN support.
- Wake-up functionality.
- Automotive signal protection.

### Fault-tolerant CAN

- Recommended transceiver: NXP TJA1055T/3.
- Low-speed differential CAN support.
- Communication rates up to 125 kBd.
- Fault-tolerant single-wire operation.

### LIN

- Automotive LIN transceiver.
- UART interface.
- Automotive battery-level signaling.
- Optional support for direct module diagnostics.

## 6. OBD-II Connector

- SAE J1962 male 16-pin connector.
- Appropriate connector form and pin compatibility for targeted vehicle classes.

| Pin | Potential function |
|---:|---|
| 1 | Manufacturer-specific |
| 2 | J1850 Bus+ |
| 3 | Manufacturer-specific / DoIP |
| 4 | Chassis ground |
| 5 | Signal ground |
| 6 | CAN High |
| 7 | K-Line |
| 8 | Manufacturer-specific / DoIP activation |
| 9 | Manufacturer-specific / DoIP |
| 10 | J1850 Bus- |
| 11 | Manufacturer-specific / DoIP |
| 12 | Manufacturer-specific / DoIP |
| 13 | Manufacturer-specific / DoIP |
| 14 | CAN Low |
| 15 | L-Line |
| 16 | Vehicle battery voltage |

**Note:** Manufacturer-specific and DoIP pin assignments must be verified before configuring corresponding electrical connections.

## 7. Programmable OBD-II Pin Routing

- Software-controlled routing between transceivers and OBD-II pins.
- Support for manufacturer-specific pin assignments.
- Support for multiple simultaneous independent vehicle networks.
- Automotive-rated signal relays and/or analog switches.
- GPIO expanders or shift registers.
- Relay driver circuitry.
- Break-before-make switching.
- High-impedance disconnected states.
- Hardware interlocks to prevent conflicting connections.
- Default non-driving states during startup and reset.
- Dedicated low-capacitance routing for CAN FD and CAN XL, with validated insertion loss and parasitics.
- Dedicated controlled-impedance routing for Ethernet.
- Protection against incorrect pin configuration.
- Support for routing programmable ECU programming voltages.
- Dedicated, hardware-interlocked programmable ground path for the supported J2534-1 grounding function; do not allow arbitrary OBD signal pins to be grounded.
- Voltage and current ratings appropriate for automotive signals.

## 8. USB Communication Interface

| Parameter | Requirement |
|---|---|
| Connector | USB-C female receptacle |
| Standard | USB 2.0 High-Speed |
| Physical signaling rate | 480 Mbps |
| Operation | USB device, bidirectional communication |
| Data transfer | Bulk transfer support |
| Firmware | USB firmware update capability |
| PCB impedance | 90-ohm nominal differential |

### Supporting circuitry

- USB-C configuration-channel pull-down resistors.
- USB VBUS detection and protection.
- USB power backfeed prevention.
- Low-capacitance ESD protection.

**Recommended USB PHY:** Microchip USB3300.

- ULPI interface.
- 3.3 V logic compatibility.
- Dedicated reference clock.
- Required power supply and decoupling circuitry.

## 9. DoIP Ethernet Interface

- ISO 13400 Diagnostics over Internet Protocol support.
- 100BASE-TX Ethernet physical layer.
- STM32 RMII Ethernet MAC interface.
- Ethernet PHY and reference clock.
- Ethernet magnetics and termination.
- Low-capacitance ESD protection.
- Ethernet activation-line detection and control circuitry.
- Support for both ISO 13400-4 diagnostic connector pin configurations.
- Support for documented manufacturer-specific diagnostic Ethernet configurations.
- Controlled 100-ohm differential impedance.
- Dedicated high-bandwidth routing between Ethernet PHY and OBD connector.

**Prototype Ethernet PHY candidate:** Microchip LAN8742A.

For production, evaluate an appropriately automotive-qualified Ethernet PHY.

### Required automotive single-pair Ethernet capabilities

| Interface | Link rate | Hardware requirement |
|---|---:|---|
| 100BASE-T1 (IEEE 802.3bw) | 100 Mbps | Automotive single-pair Ethernet PHY and compatible MAC interface |
| 1000BASE-T1 (IEEE 802.3bp) | 1 Gbps | Automotive single-pair Ethernet PHY and external Gigabit-capable MAC/controller or bridge |

- Retain the 100BASE-TX DoIP interface for standard diagnostic Ethernet connectors.
- Add separate 100BASE-T1 and 1000BASE-T1 PHYs, or a qualified multi-rate PHY that supports both standards.
- Select a 100BASE-T1 PHY with an MCU-compatible interface (e.g., RMII where available), or provide a compatible bridge.
- The STM32H743 Ethernet MAC supports only 10/100 Mbps; a Gigabit PHY alone cannot enable a native 1 Gbps link through it. Provide a compatible external Gigabit Ethernet controller, network processor or media-conversion/bridging subsystem as required. Use the MAC-to-PHY interface specified by the selected components (e.g., RGMII or SGMII).
- Provide dedicated reference clocks, PHY power rails, configuration/management interfaces, and low-capacitance transient protection.
- Implement single-pair Ethernet coupling, common-mode filtering and termination according to each chosen PHY's reference design; do not reuse 100BASE-TX magnetics indiscriminately.
- Provide controlled 100-ohm differential routing, appropriate signal-integrity validation, link diagnostics, and master/slave configuration where applicable.
- Provide a compatible automotive single-pair Ethernet connector or service/expansion connector for direct ECU/network diagnostics; do not assume these buses are exposed on standard J1962 pins.
- Support automotive Ethernet media conversion/bridging and DoIP on reachable, documented Ethernet diagnostic networks.
- USB 2.0 HS remains the baseline host interface. Its 480 Mbps raw signaling rate limits end-to-end throughput below a 1 Gbps Ethernet link; if full Gigabit packet capture or forwarding is later required, add a suitable USB 3.x or Gigabit Ethernet host interface and validate the entire data path.
- Support 100BASE-T1, 1000BASE-T1 and 100BASE-TX on their respective electrical interfaces, with independent routing or mutual exclusion based on the finalized architecture.

## 10. Automotive Power Supply

**Primary power source:** Vehicle battery through OBD-II pin 16.

**Independent auxiliary power input:** A separate protected DC power connector supporting nominal 12 V and 24 V supplies, for bench operation and powering the VCI when vehicle connector power is unavailable.

- Support nominal 12 V automotive electrical systems.
- Support nominal 24 V systems where connector compatibility permits.
- Automotive-rated power conversion circuitry.
- Stable operation during normal vehicle voltage fluctuations.
- Defined startup and shutdown behavior.
- Low-quiescent-current standby.
- USB-to-vehicle power backfeed prevention.
- Independent auxiliary power operation without an energized OBD-II battery input.
- Power-source arbitration/selection between vehicle and auxiliary inputs, with reverse-current blocking to prevent backfeeding either input.
- Input voltage and current monitoring, independent fusing/current limiting and reverse-polarity protection for the auxiliary source.
- Defined source priority, safe switchover, brownout detection, and local hold-up energy as needed for orderly operation.
- Do not route auxiliary input power onto the vehicle battery or diagnostic signal pins unintentionally.
- The auxiliary input powers the VCI only; it does not replace a vehicle battery-support supply during ECU programming.

### Required voltage rails

| Rail | Purpose |
|---|---|
| Protected vehicle battery | Automotive-side circuitry |
| 5 V regulated | CAN transceivers and other peripherals |
| 3.3 V regulated | MCU and digital circuitry |
| Additional PHY-specific rails | As required by component selection |
| Programmable 5–20 V | ECU programming supply |

### Required components and protections

- Input fuse or electronic current limiter.
- Reverse-polarity protection.
- Automotive TVS diode.
- Load-dump protection.
- Overvoltage protection and undervoltage detection.
- Short-circuit and jump-start protection.
- Automotive-rated buck converters.
- LDO regulators where required.
- Input and output filtering.
- Bulk energy-storage and local decoupling capacitors.

Applicable electrical standards: ISO 7637-2 and ISO 16750-2.

## 11. Galvanic Isolation

**Recommended USB isolator:** Analog Devices ADuM3165.

- Galvanic isolation between computer and vehicle grounds.
- USB 2.0 High-Speed compatibility and 480 Mbps signaling support.
- Separate host-side and vehicle-side power domains.
- Separate ground planes.
- No unintended conductive paths across the isolation barrier.
- Appropriate PCB creepage and clearance.
- Isolated power conversion if power must cross the isolation barrier.

Preferred architecture: isolate the USB interface rather than individually isolating each vehicle communication transceiver.

## 12. Programmable ECU Programming Voltage and Grounding

| Parameter | Requirement |
|---|---|
| Output range | 5–20 V |
| Resolution | 0.1 V |
| Accuracy | ±2% |
| Source and sink current | According to applicable SAE J2534 requirements |
| Pin selection | Software-selectable |
| Disabled state | High impedance |
| Settling time | Controlled, according to applicable standard |
| Startup state | Disabled |

### Required functionality and circuitry

- Adjustable DC-DC converter.
- DAC or programmable voltage-reference circuitry.
- ADC voltage feedback.
- Current-sense amplifier.
- Protected output driver.
- Programmable pin-routing circuitry.
- Independent hardware-enforced output shutdown.
- Output short-circuit protection and current limiting.
- Voltage and current measurement.
- Prevention of conflicting connections to communication transceivers.

Programming voltage must only be applied during verified, authorized ECU programming procedures.

### Programmable grounding circuit

Provide a protected, software-controlled low-side switching circuit that can pull the designated diagnostic signal to vehicle signal ground when explicitly requested by an authorized programming application. The baseline J2534-1 v05.00 design target is the documented `SHORT_TO_GROUND` function on SAE J1962 pin 15, referenced to pin 5 (vehicle signal ground).

| Parameter | Requirement |
|---|---|
| Supported operation | J2534-1 `SHORT_TO_GROUND` and `PIN_OFF` |
| Grounding path | Designated pin 15 to vehicle-side signal ground (pin 5) |
| Maximum specified sink current | 300 mA |
| Maximum enabled output voltage | 0.5 V at the applicable test condition |
| Maximum input voltage for the grounding function | 20 V DC, subject to separate required automotive transient protection |
| Disabled state | High impedance, according to applicable J2534 requirements |
| Default at power-up, reset or fault | Disabled / non-driving |

**Required hardware and protection:**

- Automotive-rated protected low-side switch IC or suitably rated MOSFET with gate driver, if required.
- Current limiting, current sensing and voltage feedback for the programmable ground path.
- Protection against shorts to battery, electrical transients and sustained overloads.
- Hardware-enforced default-off behavior and independent shutdown capability.
- Break-before-make interlocks with L-Line circuitry, programmable voltage outputs and any other shared routing resources.
- Keep the grounding circuit on the vehicle side of the USB galvanic-isolation barrier; do not connect the laptop ground to vehicle signal ground through this circuit.
- Verify on-state voltage drop, sink-current capability, disabled-state impedance, settling time, and electrical fault response against the applicable J2534 edition and OEM requirements.
- Enable grounding only for a documented, verified and authorized OEM procedure; do not indiscriminately short diagnostic connector pins to ground.

The programmable ground is a controlled current-sinking function, separate from the 5–20 V voltage-sourcing function and from the fixed chassis and signal ground connections. Final component selection and circuit implementation remain subject to design validation.

## 13. Electrical Measurement Capabilities

| Measurement | Supporting circuitry |
|---|---|
| Vehicle battery voltage | Protected high-impedance voltage divider and ADC |
| Individual OBD signal-pin voltages | Protected voltage dividers, conditioned-signal multiplexing, ADC |
| Programmable ECU supply voltage | ADC voltage feedback |
| Programmable ECU supply current | Current-sense resistor and amplifier |
| Programmable grounding path voltage and sink current | Protected ADC feedback and current-sensing circuit |
| PCB supply current | Current-sense resistor and amplifier |
| PCB temperature | Thermistor or digital temperature sensor |

Include ADC input protection and reference circuitry where necessary. Oscilloscope and waveform generation functionality are not required.

## 14. Electrical Protection

- ESD protection on externally accessible pins.
- Automotive transient suppression.
- Short-to-battery and short-to-ground protection.
- Reverse-voltage protection.
- Overcurrent and overtemperature protection.
- Transceiver dominant-state timeout where available.
- Prevention of unintended bus termination.
- Prevention of conflicting pin-routing configurations.
- Hardware-defined safe states during MCU reset.
- Fault detection and reporting.
- Non-driving output states when unpowered or disconnected.
- Independent disabling of vehicle-facing output drivers.

## 15. Memory and Data Storage

- Internal MCU flash for firmware.
- Internal MCU SRAM for communication buffering.
- Optional external QSPI flash.
- Nonvolatile storage for device configuration and calibration data.
- Unique device identification.
- Firmware update and recovery capability.

## 16. Programming and Debugging Interface

- SWD connector.
- SWDIO, SWCLK, NRST, ground, and target voltage reference.
- Accessible boot configuration.
- Firmware recovery mode.
- USB bootloader support where applicable.
- Debugging and test points for communication interfaces.

## 17. Status Indicators

- Power status LED.
- USB connection status LED.
- Vehicle communication status LED.
- Error/fault status LED.
- Optional individual CAN channel activity LEDs.
- Optional Ethernet activity LED.

## 18. PCB Design Requirements

### Recommended construction

- Six-layer PCB.
- 1 oz copper as a starting point.
- Continuous digital ground reference plane.
- Separate isolated USB ground plane.
- Controlled-impedance high-speed routing.
- Automotive-compatible components where practical.
- Mechanically secured connectors.

### Signal integrity

- 90-ohm nominal USB differential impedance.
- 100-ohm nominal Ethernet differential impedance.
- Short CANH/CANL differential routes.
- Minimized CAN bus stub lengths.
- Appropriate ULPI and RMII signal routing.
- Clock signal integrity.
- Continuous ground references for high-speed signals.
- Minimal high-current switching loop area.
- Appropriate power supply decoupling.
- Transient protection near external connectors.
- Appropriate isolation barrier layout.

### Mechanical requirements

- SAE J1962 male connector.
- USB-C female connector.
- Independent auxiliary DC power connector.
- Automotive single-pair Ethernet and CAN XL accessory/service connectors where these interfaces are not exposed by J1962.
- Nonconductive protective enclosure.
- Mechanical strain relief.
- Secure PCB mounting.
- No exposed conductive circuitry.
- Target operating temperature range: −40 to +85 °C.

## 19. Preliminary Major-Component BOM

| Component | Quantity |
|---|---:|
| STM32H743ZIT6 microcontroller | 1 |
| TCAN1462V-Q1 CAN FD transceiver | 4 |
| MCP2518FD external CAN FD controller | 2 |
| CAN XL-compatible controller or FPGA-based implementation | 1 (TBD) |
| CAN SIC XL transceiver | 1 (TBD) |
| L9637 K-Line transceiver | 1–2 |
| NCV7356 single-wire CAN transceiver | 1 |
| TJA1055T/3 fault-tolerant CAN transceiver | 1 |
| LIN transceiver | 1 |
| J1850 VPW interface circuit | 1 |
| J1850 PWM interface circuit | 1 |
| SAE J2610 SCI interface circuit | 1 |
| 100BASE-TX Ethernet PHY | 1 |
| Ethernet magnetics (100BASE-TX) | 1 |
| 100BASE-T1 PHY | 1 or shared multi-rate PHY |
| 1000BASE-T1 PHY | 1 or shared multi-rate PHY |
| External Gigabit MAC/controller or bridge | 1 (TBD) |
| Single-pair Ethernet coupling/filter components and connector(s) | TBD |
| USB3300 High-Speed USB PHY | 1 |
| ADuM3165 USB isolator | 1 |
| Automotive input protection circuit | 1 |
| Auxiliary DC input connector and protection circuit | 1 |
| Input source-selection / reverse-current blocking circuit | 1 |
| DC-DC converters and LDOs | 2–4 |
| Programmable ECU voltage supply | 1 |
| Protected programmable low-side grounding switch circuit | 1 |
| Grounding path current sensing, voltage feedback and interlock circuitry | 1 set |
| Automotive signal-routing switches/relays | TBD |
| GPIO expanders | 1–2 |
| External QSPI flash memory | 1 |
| SAE J1962 connector | 1 |
| USB-C connector | 1 |
| SWD connector | 1 |
| Oscillators/crystals | TBD |
| TVS protection devices | TBD |
| Current-sense amplifiers | TBD |
| Voltage measurement circuits | TBD |
| Termination resistors | TBD |
| Passive components | TBD |

## 20. Relevant Engineering Standards

| Standard | Scope |
|---|---|
| SAE J1962 | Diagnostic connector |
| SAE J2534-1 | Pass-through vehicle programming |
| SAE J2534-2 | Extended pass-through functionality |
| SAE J2534-2/11 | CAN FD pass-through functionality |
| SAE J1850 | VPW/PWM vehicle communication |
| SAE J2610 | SCI vehicle communication |
| SAE J2411 | Single-wire CAN |
| ISO 11898-1 | CAN data-link layer |
| ISO 11898-2 | High-speed CAN physical layer, including applicable CAN XL PHY requirements |
| CiA 610 series | Applicable CAN XL interface and CAN SIC XL specifications |
| ISO 11898-3 | Low-speed fault-tolerant CAN |
| ISO 15765-2 | CAN transport protocol |
| ISO 15765-4 | CAN-based emissions diagnostics |
| ISO 14229 | Unified Diagnostic Services |
| ISO 13400 | Diagnostics over Internet Protocol |
| ISO 13400-4 | Diagnostic Ethernet connector |
| ISO 9141-2 | Legacy automotive serial communication |
| ISO 14230-4 | Keyword Protocol 2000 |
| ISO 17987 | LIN |
| ISO 7637-2 | Automotive electrical transients |
| ISO 16750-2 | Automotive electrical loads |
| ISO 10605 | Automotive ESD testing |
| IEC 61000-4-2 | Electrostatic discharge testing |
| CISPR 25 | Automotive electromagnetic emissions |
| USB 2.0 specification | USB communication |
| USB Type-C connector specification | USB-C connector and configuration |
| IEEE 802.3 | Ethernet physical and data-link layers |
| IEEE 802.3bw | 100BASE-T1 automotive single-pair Ethernet |
| IEEE 802.3bp | 1000BASE-T1 automotive single-pair Ethernet |

## 21. Hardware Development Stages

### Stage 1: Basic modern vehicle interface

- [ ] STM32H7.
- [ ] Two CAN FD channels.
- [ ] USB High-Speed.
- [ ] Automotive power supply protection.
- [ ] Independent auxiliary DC input and power-source selection.
- [ ] OBD-II connector.
- [ ] SWD programming interface.

### Stage 2: Advanced vehicle interface

- [ ] Four CAN FD channels.
- [ ] Independent CAN XL channel.
- [ ] 100BASE-TX DoIP Ethernet.
- [ ] 100BASE-T1 and 1000BASE-T1 automotive Ethernet interfaces.
- [ ] Programmable OBD pin routing.
- [ ] USB galvanic isolation.
- [ ] OBD voltage monitoring.
- [ ] Extended electrical protection.

### Stage 3: Maximum vehicle compatibility

- [ ] K-Line and L-Line.
- [ ] SAE J1850 VPW and PWM.
- [ ] SAE J2610 SCI.
- [ ] Single-wire CAN.
- [ ] Fault-tolerant CAN.
- [ ] LIN.
- [ ] Programmable ECU programming voltage.
- [ ] Protected programmable grounding circuit and hardware interlocks.
- [ ] J2534-1 and relevant J2534-2 implementation.
- [ ] Electrical compliance and compatibility testing.

## 22. Design Validation Requirements

- [ ] Verify STM32 peripheral pin assignments and multiplexing.
- [ ] Verify simultaneous communication channel operation.
- [ ] Verify USB throughput under maximum bus utilization.
- [ ] Verify CAN FD operation at supported data rates.
- [ ] Verify CAN XL protocol operation, 2,048-byte payload handling, transceiver mode switching, supported data rates and simultaneous channel throughput.
- [ ] Verify legacy protocol voltage and timing compliance.
- [ ] Verify DoIP Ethernet signal integrity.
- [ ] Verify 100BASE-T1 and 1000BASE-T1 link establishment, signal integrity, PHY configuration and end-to-end throughput within the host-interface limitations.
- [ ] Verify correct OBD pin routing.
- [ ] Verify hardware failsafe states.
- [ ] Verify transient immunity.
- [ ] Verify ESD immunity.
- [ ] Verify electromagnetic emissions.
- [ ] Verify thermal performance.
- [ ] Verify programmable voltage accuracy.
- [ ] Verify programmable grounding current-sinking capability, enabled voltage drop, disabled-state impedance, reference ground, settling time and fault protection against applicable J2534 requirements.
- [ ] Verify grounding output defaults off at startup, reset, power loss and faults; verify mutually exclusive voltage-source, L-Line and grounding states using a protected bench fixture before vehicle connection.
- [ ] Verify power supply stability.
- [ ] Verify auxiliary-only operation, source selection, switchover, reverse-current blocking, isolation integrity and absence of unintended vehicle backfeeding.
- [ ] Verify electrical isolation.
- [ ] Verify firmware update and recovery.
- [ ] Verify operation on representative vehicle networks.
- [ ] Perform bench testing before vehicle connection.
- [ ] Perform applicable J2534 compliance testing.

## 23. Design Limitations

- Hardware support does not guarantee access to every vehicle ECU.
- Manufacturer-specific diagnostic protocols must be implemented in firmware or host software.
- OEM authentication and security gateway requirements must be satisfied.
- Some vehicle networks are inaccessible through the standard OBD-II connector, including many internal CAN XL and automotive single-pair Ethernet networks.
- Full-rate Gigabit Ethernet forwarding is not achievable through the baseline USB 2.0 HS interface; the external controller and host data path must be dimensioned for the actual diagnostic throughput required.
- Some manufacturers require proprietary connectors or adapters.
- Heavy-duty vehicles may require additional connector types.
- This specification is a preliminary engineering architecture, not a validated production schematic or certified J2534 design.
- Component selection, quantities, pin assignments, electrical ratings, and PCB layout must be verified during detailed design.

## 24. Reference Documents for Revisions 2–3

- [CAN XL — CAN in Automation](https://www.can-cia.org/canxl/).
- [CAN XL technical concepts and PHY options — CAN in Automation](https://www.can-cia.org/can-knowledge/can-xl/).
- [STM32H743/H753 peripheral overview and Ethernet MAC — ST AN4936](https://www.st.com/resource/en/application_note/an4936-migration-of-microcontroller-applications-from-stm32f7-series-to-stm32h743753-line-microelectronics.pdf).
- [100BASE-T1 PHY example — Microchip LAN8781](https://www.microchip.com/en-us/product/lan8781).
- [1000BASE-T1 PHY example — Microchip LAN8870](https://www.microchip.com/en-us/product/lan8870).

- [SAE J2534-1 v05.00 — Recommended Practice for Pass-Thru Vehicle Programming (January 2022)](https://saemobilus.sae.org/standards/j2534-1_5_00-recommended-practice-pass-thru-vehicle-programming), sections 6.7 and 7.3.16 for programmable voltage/ground behavior.
