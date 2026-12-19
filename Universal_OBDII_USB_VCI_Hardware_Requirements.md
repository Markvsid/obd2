# Universal OBD-II to USB Vehicle Communication Interface

## Hardware Requirements Specification

**Design status:** Preliminary engineering architecture, subject to detailed design, compatibility testing, and applicable standards compliance.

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
| Ethernet | 10/100 Mbps Ethernet MAC |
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
- Dedicated low-capacitance routing for CAN FD.
- Dedicated controlled-impedance routing for Ethernet.
- Protection against incorrect pin configuration.
- Support for routing programmable ECU programming voltages.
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

### Optional extended Ethernet capabilities

- 100BASE-T1 automotive Ethernet.
- 1000BASE-T1 automotive Ethernet.
- Automotive Ethernet media conversion.

These extended interfaces may require separate connectors for direct ECU communication.

## 10. Automotive Power Supply

**Primary power source:** Vehicle battery through OBD-II pin 16.

- Support nominal 12 V automotive electrical systems.
- Support nominal 24 V systems where connector compatibility permits.
- Automotive-rated power conversion circuitry.
- Stable operation during normal vehicle voltage fluctuations.
- Defined startup and shutdown behavior.
- Low-quiescent-current standby.
- USB-to-vehicle power backfeed prevention.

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

## 12. Programmable ECU Programming Voltage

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

## 13. Electrical Measurement Capabilities

| Measurement | Supporting circuitry |
|---|---|
| Vehicle battery voltage | Protected high-impedance voltage divider and ADC |
| Individual OBD signal-pin voltages | Protected voltage dividers, conditioned-signal multiplexing, ADC |
| Programmable ECU supply voltage | ADC voltage feedback |
| Programmable ECU supply current | Current-sense resistor and amplifier |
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
| L9637 K-Line transceiver | 1–2 |
| NCV7356 single-wire CAN transceiver | 1 |
| TJA1055T/3 fault-tolerant CAN transceiver | 1 |
| LIN transceiver | 1 |
| J1850 VPW interface circuit | 1 |
| J1850 PWM interface circuit | 1 |
| SAE J2610 SCI interface circuit | 1 |
| 100BASE-TX Ethernet PHY | 1 |
| Ethernet magnetics | 1 |
| USB3300 High-Speed USB PHY | 1 |
| ADuM3165 USB isolator | 1 |
| Automotive input protection circuit | 1 |
| DC-DC converters and LDOs | 2–4 |
| Programmable ECU voltage supply | 1 |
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
| ISO 11898-2 | High-speed CAN physical layer |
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

## 21. Hardware Development Stages

### Stage 1: Basic modern vehicle interface

- [ ] STM32H7.
- [ ] Two CAN FD channels.
- [ ] USB High-Speed.
- [ ] Automotive power supply protection.
- [ ] OBD-II connector.
- [ ] SWD programming interface.

### Stage 2: Advanced vehicle interface

- [ ] Four CAN FD channels.
- [ ] DoIP Ethernet.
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
- [ ] J2534-1 and relevant J2534-2 implementation.
- [ ] Electrical compliance and compatibility testing.

## 22. Design Validation Requirements

- [ ] Verify STM32 peripheral pin assignments and multiplexing.
- [ ] Verify simultaneous communication channel operation.
- [ ] Verify USB throughput under maximum bus utilization.
- [ ] Verify CAN FD operation at supported data rates.
- [ ] Verify legacy protocol voltage and timing compliance.
- [ ] Verify DoIP Ethernet signal integrity.
- [ ] Verify correct OBD pin routing.
- [ ] Verify hardware failsafe states.
- [ ] Verify transient immunity.
- [ ] Verify ESD immunity.
- [ ] Verify electromagnetic emissions.
- [ ] Verify thermal performance.
- [ ] Verify programmable voltage accuracy.
- [ ] Verify power supply stability.
- [ ] Verify electrical isolation.
- [ ] Verify firmware update and recovery.
- [ ] Verify operation on representative vehicle networks.
- [ ] Perform bench testing before vehicle connection.
- [ ] Perform applicable J2534 compliance testing.

## 23. Design Limitations

- Hardware support does not guarantee access to every vehicle ECU.
- Manufacturer-specific diagnostic protocols must be implemented in firmware or host software.
- OEM authentication and security gateway requirements must be satisfied.
- Some vehicle networks are inaccessible through the standard OBD-II connector.
- Some manufacturers require proprietary connectors or adapters.
- Heavy-duty vehicles may require additional connector types.
- This specification is a preliminary engineering architecture, not a validated production schematic or certified J2534 design.
- Component selection, quantities, pin assignments, electrical ratings, and PCB layout must be verified during detailed design.
