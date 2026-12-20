# H600 • detachable J1962 harness

Use one of the two vehicle plugs below. Build separate keyed harnesses. Keep the plug shells marked with the intended vehicle voltage. Connector fit alone does not qualify the board for 24 V.

| Quantity | Item | Selection |
|---|---|---|
| 1 | Board header J600 | Molex 43045-1600 |
| 1 | Harness receptacle | [Molex 43025-1600](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/430/43025/430251600_sd.pdf) |
| 13 | Signal contacts | [43030-0007](https://www.molex.com/content/dam/molex/molex-dot-com/products/automated/en-us/salesdrawingpdf/430/43030/430300010_sd.pdf), 22 AWG stranded copper |
| 3 | Supply and return contacts | 43030-0038, 18 AWG stranded copper, insulation diameter ≤1.85 mm |
| 1 | Type A build | [KDS 33114-PVC kit](https://kds-online.de/en/obd-2-connector-44-pvc-j1962-typ-a-12v-male-with-35mm-pvc-strain-relief.html) |
| 1 | Type B build | [KDS 32010 kit](https://kds-online.de/en/obd-2-connector-08-j1962-typ-b-24v-male.html) |

The [wire list](audit/H600.csv) uses molded cavity numbers. Trace each cavity independently from the mating face. A view from the termination side reverses the pattern. Keep the two ground wires separate through the cable. Use flexible thin-wall wire rated for the required environment, jacket and strain relief at both ends. Initial fixture length is 0.30 m. Confirm cable diameter, contact plating and wire compatibility on samples.

Maintain twisted pairs through the backshell. For the diagnostic Ethernet pairs use nominal 100 Ω differential cable. Verify the resulting CAN impedance discontinuity and insertion loss on all shared paths. Use a separate CAN-optimized harness if the measured margin requires it. No T1 signals use this cable.

Before attaching hardware, verify 16 independent end-to-end paths, all 120 pairwise isolation combinations, crimp pull force, contact heating and pin 16 polarity. Check ground drop under single-return faults. Measure the harness and header temperature rise against the selected fuse curve at maximum ambient. The board fuse cannot protect a short upstream of it. Confirm vehicle-side branch protection.
