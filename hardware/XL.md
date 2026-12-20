# CAN XL controller and physical layer

U1500 is a Digilent Cmod A7-35T on the vehicle side. See the [module manual](https://digilent.com/reference/_media/programmable-logic/cmod-a7/cmod_a7_rm.pdf), [Digilent pin assignments](https://github.com/Digilent/digilent-xdc/blob/master/Cmod-A7-Master.xdc) and [project constraints](fpga/cmod.xdc). The XDC covers the active pins and 12 MHz clock. Its pin assignments were compared with Digilent's master file. It still needs FPGA I/O delays, clock-domain analysis and implementation timing constraints.

| DIP | FPGA | Connection |
|---|---|---|
| 26, 27 | R3, T3 | U450 transmit and receive through R1500 and R1501 |
| 28 | R2 | Active-high standby request via U1501 |
| 29 | T1 | Active-low reset from U700 P05 via U1503 |
| 32 | W2 | Active-low interrupt via U1502 to U101 PF12 |
| 33, 34 | V2, W3 | SPI3 MISO and MOSI on PC11 and PC12 |
| 35, 36 | V3, W5 | Active-low select PE9 and clock PC10 |

U2107 and U2604 combine FPGA standby, U700 P04 and route inhibit. Any high input puts [TCAN6062V-Q1](https://www.ti.com/lit/ds/sllsfs2/sllsfs2.pdf) into standby. Verify pull states through FPGA configuration, reset and partial power loss. J451 is the direct service connection. K657 can connect the same network to pins 6 and 14. Prevent simultaneous attachment to separate networks.

The intended engine is [Bosch XS_CAN](https://www.bosch-semiconductors.com/products/ip-modules/can-ip-modules/xs-can/). There is no IP delivery, RTL wrapper, bitstream or implementation report in this project. Obtain the core and license, confirm Artix-7 fit and implement the SPI target, clock generation, dual-clock buffering, timestamps, backpressure, interrupt and mode control. At 20 Mb/s a 2,048-byte payload alone takes 819.2 µs. A 25 MHz SPI transfer of those bytes alone takes 655.36 µs. Check framing, DMA latency and sustained concurrent traffic before choosing clocks and queue depths.

The module is for prototyping. Qualify or replace it for −40 to +85 °C. Do not attach an ordinary grounded USB cable to its programming port while the vehicle side is connected. This can bypass the isolation barrier and introduce another power source. Check socket orientation, mechanical clearance and module power sequencing.
