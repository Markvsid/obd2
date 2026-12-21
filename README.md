# Universal Vehicle Communication Interface (VCI)

Start with the [JLCPCB placement brief](hardware/JLCPCB.md) and [board](hardware/VCI.kicad_pcb). Open the [KiCad project](hardware/VCI.kicad_pro), [schematic PDF](hardware/VCI.pdf), [review](hardware/REVIEW.md) or [layout handoff](hardware/LAYOUT.md). Fabrication and vehicle testing remain on hold.

## Project Overview

The Universal Vehicle Communication Interface (VCI) is a hardware-first project intended to give a connected laptop the greatest practical degree of communication access to vehicle electronic systems across manufacturers, model years, and vehicle architectures.

The device will act as a general-purpose, bidirectional communication interface between a computer and a vehicle. Rather than developing a conventional diagnostic scanner with a fixed set of functions, the objective is to develop a flexible hardware platform that allows computer software to communicate with vehicle networks using as many relevant electrical interfaces and communication protocols as possible.

**The central design principle is that hardware should not be the limiting factor in what a connected computer can communicate with, observe, configure, diagnose, or program through authorized vehicle interfaces.**

Computer software, diagnostic applications, device drivers, and protocol implementations may change throughout the project. The hardware should remain useful across those changes and provide a sufficiently capable physical foundation for future software development.

## Project Objectives

- Maximize communication compatibility across modern and legacy vehicle manufacturers, models, and electronic control units (ECUs).
- Support bidirectional communication, rather than only reading generic OBD-II diagnostic information.
- Enable authorized diagnostics, live data acquisition, actuator tests, ECU configuration, coding, calibration, and firmware programming where supported.
- Provide access to supported vehicle communication networks at the electrical and protocol-controller levels, not only through a predetermined set of high-level diagnostic commands.
- Support multiple independent communication channels and simultaneous communication where the vehicle exposes the corresponding networks.
- Preserve flexibility for future computer software, firmware, diagnostic standards, and manufacturer-specific protocols.
- Minimize hardware-imposed restrictions related to physical-layer compatibility, connector routing, bandwidth, latency, timing, buffering, electrical signaling, and power availability.

## Design Philosophy and Priorities

### 1. Hardware accessibility comes first

The PCB must support the broadest practical range of vehicle electrical interfaces. An absent transceiver, incompatible voltage level, missing protocol controller, inaccessible connector pin, or inadequate data path may prevent communication regardless of how capable the computer software is.

Hardware interfaces should therefore be selected for communication coverage, configurability, and future extensibility before optimizing for component count, physical size, or cost.

### 2. The laptop is the primary computing platform

The VCI is a communication platform, not a replacement for the laptop. The laptop may run custom diagnostic applications, third-party software, OEM applications, experimental tools, or future software not yet developed.

The VCI provides the physical connectivity and timing-sensitive processing that the computer cannot perform directly through a conventional USB connection.

### 3. Software must remain replaceable

No specific desktop application, graphical interface, interpretation of vehicle data, or manufacturer database is fundamental to the hardware design. Host communication should be documented and modular so different applications can use the same device.

Firmware is still responsible for time-critical communication, buffering, electrical control, and safe operation. It should be updateable and should expose supported capabilities without unnecessarily restricting legitimate host applications to a fixed set of diagnostic operations.

### 4. Avoid preventable communication bottlenecks

System performance must be evaluated across the entire data path: vehicle bus, transceiver, protocol controller, MCU or bridge, buffering, host interface, and laptop.

The design should support the intended vehicle-side data rates, simultaneous channel operation, and required message timing without silent data loss or unnecessary protocol delays. Where limits are unavoidable, they must be measured and documented, and the architecture should provide a path to remove them.

For example, USB 2.0 High-Speed is the preliminary baseline, but full-rate Gigabit Ethernet forwarding cannot be achieved through that connection. If the project requires line-rate Gigabit transfer, the host transport and internal data path must be upgraded rather than treating the link-rate limitation as acceptable by default.

### 5. Electrical safety and reliability enable accessibility

Broad network accessibility must not come at the expense of vehicle or computer protection. The interface must provide safe default states, automotive transient protection, galvanic isolation, controlled pin selection, and protection against conflicting output configurations.

Programming voltage and grounding functions must be limited to documented, authorized procedures. The device should be validated on representative bench networks before vehicle use.

## System Architecture

```text
Laptop
  |  Replaceable diagnostic, programming, and research software
  |
  |  Documented bidirectional host communication interface
  v
Vehicle Communication Interface
  |-- Host transport, isolation, and power-domain protection
  |-- MCU / dedicated protocol controllers / Ethernet bridge
  |-- Real-time communication, buffering, timing, and timestamps
  |-- Vehicle-specific physical-layer transceivers
  |-- Programmable pin routing and electrical monitoring
  |-- Protected programming voltage and grounding functions
  |-- Vehicle or independent auxiliary power input
  |
  v
OBD-II connector / compatible extension or service connector
  |
  v
Accessible vehicle networks and ECUs
```

## Target Hardware Capabilities

| Subsystem | Target capability |
|---|---|
| MCU | STM32H7-based starting architecture with external controllers or bridges where required |
| Classical CAN and CAN FD | Four independent channels; configurable timing, filtering, standby, listen-only operation, and termination |
| Automotive Ethernet | 100BASE-TX for DoIP, 100BASE-T1, and 1000BASE-T1 with compatible PHYs and data paths |
| Legacy interfaces | K-Line, L-Line, J1850 VPW/PWM, SAE J2610 SCI, single-wire CAN, fault-tolerant CAN, and LIN |
| Vehicle connector | J1962 OBD-II, configurable signal routing, and additional documented service connectors where needed |
| ECU programming | Programmable voltage output and protected programmable grounding |
| Computer interface | Bidirectional high-speed host communication, with bandwidth upgrades if demanded by target workloads |
| Power | Protected vehicle supply and independent auxiliary DC power input |
| Monitoring and protection | Electrical measurements, transient protection, current limiting, isolation, and fail-safe switching |
| Firmware | Upgradeable, real-time protocol handling and a documented host command interface |

The detailed technical requirements, preliminary component selections, hardware development stages, and validation criteria are maintained in the companion [Hardware Requirements Specification](Universal_OBDII_USB_VCI_Hardware_Requirements_v3.md).

## Hardware–Software Boundary

The VCI should provide a general-purpose mechanism for the laptop to:

- Discover the hardware's available interfaces and supported configurations.
- Configure documented communication channels, electrical interfaces, bit rates, and timing parameters.
- Transmit and receive supported protocol frames and diagnostic messages.
- Receive timestamps, buffer status, communication errors, and electrical fault information.
- Request appropriate, interlocked electrical configurations and supported programming functions.
- Update firmware and use compatible host applications without redesigning the PCB.

The specific host operating system, application architecture, graphical interface, diagnostic databases, and supported OEM workflows are not fixed at this stage. SAE J2534 pass-through functionality and relevant extensions are design targets; additional APIs may be evaluated based on future software compatibility requirements.

## Success Criteria

The project succeeds when the interface provides broad, reliable, and extensible communication capability without preventable hardware restrictions.

Acceptance testing should demonstrate:

- Reliable bidirectional communication over every implemented physical layer.
- Correct electrical and timing behavior across supported bit rates.
- Sustained operation of supported simultaneous channels under representative traffic loads.
- Measured host-interface bandwidth, latency, queue capacity, and overflow reporting.
- Safe and accurate signal routing, programming outputs, and power-source selection.
- Firmware and host software replacement without loss of supported hardware capabilities.
- Documented compatibility with representative vehicle networks and authorized programming workflows.

A missing software feature should be addressable through software or firmware development whenever the existing electrical interfaces and processing resources support it. If a limitation instead requires a new physical layer, controller, connector, or data path, it should be identified as a hardware coverage gap.

## Project Scope and Limitations

The scope is vehicle-network communication and programming accessibility, not an all-in-one diagnostic tablet or standalone oscilloscope/waveform generator.

Universal compatibility is a design objective, not a guarantee of unrestricted access. Vehicle gateways, OEM authentication requirements, unavailable networks, manufacturer-specific connectors, proprietary protocols, licensing, and supported service procedures can limit access even with electrically capable hardware. Diagnostic and programming operations must respect those boundaries.

The project is currently at the requirements and preliminary architecture stage. Component selection, pin multiplexing, signal integrity, resource allocation, throughput, electrical compliance, and interoperability remain to be validated. No completed hardware, certified compliance, or tested vehicle coverage is implied.

