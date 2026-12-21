# Onboard automotive Ethernet

| Path | Physical connection | Data path |
|---|---|---|
| 100BASE-TX | J102 or the [DoIP contacts](DOIP.md) | U105 LAN8742A through T101 |
| 100BASE-T1 | J1600 pins 1 and 2, shield on 3 | U1600 LAN9374 integrated PHY 1 |
| 1000BASE-T1 | J1800 pins 1 and 2 | U1800 DP83TG720S-Q1 to U1600 RGMII 1 |

The two JST GH connectors are prototype service connections. Validate impedance, shield treatment and harnesses. The [optional cable](T1.md) is separate bench equipment. Neither T1 port depends on it.

## Startup and management

R1691 holds reset low. Establish valid rails and clock before driving PF6 high. R1901 defaults the RMII path to disconnected and R1905 is DNP. Keep PF1 high while switching the [RMII multiplexers](https://www.ti.com/lit/ds/symlink/sn74cbtlv3257.pdf). PF0 low selects U105, high selects the switch. Verify reset and clocks before taking PF1 low. U105 retains STM32 hardware MDIO. PF2, PA9, PF4, PF5 and PF6 serve switch SPI4 select, IRQ, MDC, MDIO and reset. PF7–PF10 serve U1800 MDC, MDIO, reset and interrupt. Firmware must implement the GPIO management links.

U1600 port 2 is intended to drive a 50 MHz clock on pin 53. Its TXD0, TXD1 and TX_EN reach the MAC receive inputs. Its RXD0, RXD1 and RX_DV receive the MAC outputs. The [Microchip brief](https://ww1.microchip.com/downloads/aemDocuments/documents/UNG/ProductDocuments/ProductBrief/LAN9372-3-4-Product-Brief-00003905.pdf#page=15) defines the pin assignments in Table 3-3 and clock direction in Table 3-4. The symbol follows the manufacturer table where secondary CAD disagreed. VSS is 96, exposed pad 129 goes to ground, pin 122 is 1.1 V and 104/105 are MDIO/MDC. Add the thermal via field to the ZMX-128 footprint at layout. Check paste and via treatment against figure 4-3.

## Qualification still required

- Confirm the production silicon revision, R1660–R1663 and R1680–R1683 mode straps, `R1718` fitted and `R1719` DNP, VPHY, switch enable, clock output, reset timing, port enable sequence, and **§5.4 active power consumption** against the complete Microchip `LAN9372/3/4` datasheet and evaluation design. Retain `R1698` low when JTAG is unused per Microchip `DS00003905A` p. 21. Disable unused PHYs. Verify SPI4 sharing and MISO release.
- Verify the [TI PHY](https://www.ti.com/lit/ds/symlink/dp83tg720s-q1.pdf) straps and RGMII delays. Account for skew once per direction. Place R1820–R1825 next to U1800 and evaluate the 22 Ω series damping. Check the 25 MHz references, 3.3 V I/O, 1.1 V switch core, 1 V PHY core (`U1801` `TPS62160DGK` is non-automotive), supply noise and startup sequencing.
- Qualify the TDK `ACT1210G-800-2P-TL10` chokes (`FL1600`, `L1800`), provisional lands, line coupling, common-mode termination and ESD networks. Add/verify shield return on `J1800` (currently 2-pin unshielded). Test 100 Ω routing, link diagnostics, master/slave modes, return loss and EMC.
- Restrict forwarding to the intended diagnostic port. The MCU uplink is 100 Mb/s. Verify buffering, burst loss, flow control and DoIP under simultaneous traffic. A Gigabit line rate cannot pass transparently through the MCU and SPI host link.
