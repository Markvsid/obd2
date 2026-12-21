# JLCPCB placement brief

**Placement can begin. Hold fabrication, vehicle connection and ECU programming.** Open [VCI.kicad_pro](VCI.kicad_pro) and [VCI.kicad_pcb](VCI.kicad_pcb). The footprints are staged by function to expose fit and clearance issues. There are no tracks or filled planes. First place the protection, high-current loops, isolation components and Ethernet paths, then the relay banks, digital parts and local bypass capacitors.

## Board and assembly

Use the [JLCPCB six-layer process](https://jlcpcb.com/6-layer-pcb/), [JLC06161H-3313 stackup](https://jlcpcb.com/impedance), 1.6 mm, green mask, [ENIG finish](https://jlcpcb.com/blog/pcb-manufacturing-process-step-by-step), impedance control, Standard assembly and filled/capped thermal via-in-pad where needed. Request fabricator review of the calculated 90 Ω USB and 100 Ω Ethernet pairs. See [layout rules and via details](LAYOUT.md).

The [mechanical drawing](Mechanical.svg) uses a proposed 280 × 220 mm outline. The 616 cm² area supersedes the earlier 200 × 150 mm pricing assumption. Positions below are footprint origins measured right and down from the upper-left corner, in mm. The KiCad page offset is (40,35). Check plug access, cable strain relief, panel thickness, fuse removal and standoff positions against enclosure CAD before freezing these anchors.

| Anchor | X | Y | Access |
|---|---:|---:|---|
| J600 vehicle harness | 125 | 9.45 | Top edge, H600 to J1962 |
| J2000 programming | 14 | 70 | Left edge, insulated socket |
| J101 USB-C | 26 | 216.325 | Bottom edge aligned with footprint marker |
| U103 isolator | 46 | 200 | Straddles 5 mm all-layer keepout |
| J801 auxiliary | 241 | 213.8 | Bottom edge |
| J1600 / J1800 | 117 / 134 | 213 | Vertical T1 service leads |
| J102 / J105 | 151 / 166 | 199 / 213 | Vertical Ethernet service and debug |
| J2300 / J703 | 60 / 273 | 199 / 42 | Companion debug and expansion |
| J2600 | 215 | 213 | Vertical standby switch cable |

Six 3.2 mm non-plated M3 holes use X positions 6, 196, 274 at Y 6 and 6, 191, 274 at Y 214. Reserve a 4.5 mm radius around each for hardware. The mounting rules exclude tracks, pours, vias, non-mechanical pads and other component footprints. Keep components outside the screw and washer envelope. USB4105_JLC keeps the library peg centers and increases ground-pad corner radius to 0.30 mm to meet 0.20 mm hole clearance. Verify paste and first-article alignment.

## Procurement for five prototypes

The [sourcing sheet](JLC_Sourcing.csv) compares 257 distinct fitted MPNs plus the Keystone 3568 holder with the 2026-12-20 [CDFER JLCPCB inventory mirror](https://github.com/CDFER/jlcpcb-parts-database). The filtered mirror excludes very low inventory. Matching uses case-insensitive part numbers, manufacturer-name screening and quantities before attrition. No order or reservation was made.

| Result | Lines | Disposition |
|---|---:|---|
| Manufacturer candidate with sufficient stock | 198 | Verify package, suffix and feeder losses in JLC's importer |
| Maker blank or uncertain | 7 | Check manufacturer traceability |
| Short for five | 4 | Source the shortfalls for C807/C808, C161/C1643, C557/C1803 and U801/U802 |
| No exact listing in snapshot | 49 | Request global sourcing or consign the exact part |

Use [Purchasing.csv](Purchasing.csv) for fitted quantities and [Accessories.csv](Accessories.csv) for the extra holders. F801/F802 locations take the holders. Insert the fuses after assembly. Exclude the optional harness, bare test points and DNP parts. The [parts budget](CostEstimate.csv) is about $498 per board for five builds. It excludes fabrication, assembly fees, attrition, shipping and harnesses. IM03GR accounts for about $128 per board at the mirrored 260-unit tier. Other lines mostly use allowances. Obtain a fresh quote after routing.

## Verification and release

Run `python3 preflight.py` inside hardware with KiCad 10. The staging baseline has 1,285 schematic references including six off-board parts, 1,248 nets, 1,279 schematic footprints on the board and six mechanical holes. There are 1,250 fitted component references. ERC, scripted connectivity, board geometry and schematic parity are clean. KiCad separately reports unrouted connections. Re-run full DRC with filled zones after routing and require zero unconnected items before release.

- [Ethernet](Straps.md) records six added RX damping resistors and R1719 DNP. Keep the switch reset and mux isolated until configured. The full LAN9374 production data, strap polarities, delay defaults and active current still require Microchip confirmation. Do not infer these from the product brief.
- [Power](PowerLimits.md) covers MOSFET stress, relay pull-in margin and regulator limits. Verify hot SOA, transient response, contact timing, termination heating and actual rail loads with a protected fixture.
- Validate the isolation requirement and assembly drawings with the intended enclosure and service environment. The preliminary spacing and component ratings alone cannot establish compliance. Do not generate production files from the staging placement.
