# Part selection and footprint review

Use [Purchasing.csv](Purchasing.csv) for manufacturer numbers, selection notes, footprint evidence and sources. [BOM.csv](BOM.csv) is the KiCad export. [Accessories.csv](Accessories.csv) adds the fuse holders and cable hardware that lack separate schematic symbols. Quantities cover one assembly. Do not combine both J1962 variants. The cable wire list is in [H600](audit/H600.csv).

All 1,267 procurement references carry Manufacturer and MPN in KiCad. They include 1,250 fitted PCB references, 11 DNP and six off-board. The other 18 symbols are 16 copper test points and two excluded, unfitted pull-ups. Verify stock, lifecycle, assembly limits, operating margins and approved sourcing before ordering.

## What the checks establish

The 318 fitted groups cover 80 distinct PCB footprints plus one additional footprint for the bare test points. The [81-file manifest](audit/Footprints.csv) identifies the exact KiCad library versions by file digest. A changed digest calls for reviewing the diff before refreshing the manifest.

| Review status | Fitted groups | Evidence and limitations |
|---|---:|---|
| Verified | 116 | Package reviewers reviewed package dimensions, pitch and applicable pin or tab orientation. See the evidence per row. Some checks use family drawings. |
| Drawing checked | 30 | Compared specific vendor dimensions or implemented corrected lands, including the USB PHY, CAN controllers, crystals, protection and shunts. |
| Tolerance checked | 172 | Compared both pads with minimum terminal length, maximum body width and both length extremes. The model assumes a centered component and excludes placement error, solder spread and etch tolerances. |

The smallest calculated longitudinal overlap was 0.10 mm and the smallest toe margin was 0.23 mm. The minimum total side margin is zero, so the assembly review must verify placement tolerances. Three wider footprints cover 33 capacitor locations. The current local library contains 23 footprints.

Five Gemini Helium reviews covered active part selection, package comparison, corrections, reconciliation and IC exposed pads. The original reports in [PackageReview](audit/PackageReview.csv), [Recheck](audit/Recheck.csv) and [ICCheck](audit/ICCheck.csv) preserve findings from earlier revisions. [Corrections](audit/Corrections.csv) takes precedence. [Purchasing.csv](Purchasing.csv) combines the applicable evidence. The raw reports can contain superseded part numbers and provisional recommendations.

## Constraints for layout

- R937 uses four lands per [C&B PCSR2512 p. 2](https://s.resistor.today/shop/products/epdf/PCSR2512.pdf#page=3). Route current through 1/2 and Kelvin traces through 3/4. SHUNT_P and SHUNT_N meet the current path through the resistor terminals. Never pour GND or OBD5 over a sense pad.
- R924/R929 follow [Vishay WSL2512 p. 2](https://www.vishay.com/docs/30100/wsl.pdf#page=2). Use inner-edge Kelvin pickup. FL1600 and L1800 both follow the [TDK drawing](https://media.digikey.com/pdf/Data%20Sheets/TDK%20PDFs/ACT1210G_Type_DS.pdf#page=3). See [JLCPCB sourcing](JLCPCB.md).
- Follow the exposed-pad via instructions in Purchasing.csv, including plugged vias at U102. Confirm the DDA0008B variant for U2800. Keep the eFuse thermal return isolated from ground.
- L901 and L902 use XAL7070-103MEC because SRP7028A-100M is rated at 3.5 A RMS against the schematic's 4 A target. Verify switching loss, saturation and compensation. Allow 16.8 mm maximum can height plus assembly clearance for C807/C808.
- The four 40 MHz oscillators use 30 pF load capacitors for 18 pF effective load assuming 3 pF parasitics. Verify startup, drive level and frequency on hardware.
- Local footprints adapted from KiCad library files include USB4105_JLC, the three C_*_Wide variants, A783_MW, ECS_MPI2520, USB3300_QFN32, MCP2518FD_QBB and LT3757A_MSE. See the [KiCad library license](https://www.kicad.org/libraries/license/).

## Reproduction

Run the following in hardware with KiCad 10. Set KICAD10_FOOTPRINT_DIR if the standard library is outside the macOS installation. The last command fails on inconsistent references, field values, DNP population or changed library files.

```sh
kicad-cli sch export bom --fields Reference,Value,Footprint,Manufacturer,MPN,QUANTITY,DNP,EXCLUDE_FROM_BOARD --labels References,Value,Footprint,Manufacturer,MPN,Quantity,DNP,OffBoard --group-by Value,Footprint,Manufacturer,MPN,DNP,EXCLUDE_FROM_BOARD -o BOM.csv VCI.kicad_sch
python3 check.py --inventory
python3 purchasing.py
```
