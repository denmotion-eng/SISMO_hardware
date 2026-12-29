# Node board: main parts (Phase 2, draft 0.1, 2026-12-29)

Rule: where there is a choice, take the package that is easier to solder and rework by hand.
Sources: [D] datasheet, [W] web or distributor listing, [K] footprint seen in the KiCad 10.0.9
library, [V] still to verify. Stock and prices change; check again before ordering.

| Function | Part | Package | Hand soldering | Footprint | To verify |
|---|---|---|---|---|---|
| MCU and radio | u-blox NORA-B106 | 10.4 x 14.3 mm LGA [D] | No, PCBWay | To create | PCBWay confirmation |
| Accelerometer | ADXL313WACPZ-RL7 | LFCSP-32, 5 x 5 mm, 3.6 mm pad [D] | No, PCBWay | LFCSP-32 EP3.6 [K] | - |
| Flash, 64 MB | W25Q512JVFIQ | SOIC-16 wide, 1.27 mm pitch [W] | Easy | SOIC-16W [K] | Datasheet not read; pinout differs from the 8-pin type |
| Temperature | TMP1075DGKR | VSSOP-8, 0.65 mm pitch | Fine tip | VSSOP-8 3x3 [K] | - |
| Humidity, optional | SHT40 | DFN-4, 1.5 mm | No; left unfitted | SHT4x [K] | - |
| 3.0 V regulator | TPS7A2030PDBVR [D] | SOT-23-5, 0.95 mm pitch | Easy | SOT-23-5 [K] | Stock |
| USB-C | GCT USB4105-GF-A | 16-pin, shell legs through the board [W] | Fine tip | USB4105 [K] | Drawing against footprint |
| USB protection | ST USBLC6-2SC6 | SOT-23-6 | Easy | SOT-23-6 [K] | Genuine ST part |
| USB 5 V fuse | Littelfuse 1206L110, resettable, 1.1 A | 1206 | Easy | 1206 [K] | Hold current when hot, about 0.8 A at 60 C [W] |
| Crystal, 32.768 kHz | Epson FC-135, 9 pF, 20 ppm | 3.2 x 1.5 mm | Fine tip | Crystal 3215 [K] | nRF5340 limits; full order code |
| On/off switch | C&K OS102011MA1QN1 | Through-hole, right angle [W] | Easy | OS102011MA1Q [K] | Minimum temperature: -30 C or -10 C, listings disagree [W] |
| Power selector JP1 | 1x3 pin header and shunt | Through-hole, 2.54 mm | Easy | PinHeader 1x03 [K] | - |
| Charger cable | JST GH, 4-pin, locking | 1.25 mm pitch, SMD | Fine tip | SM04B-GHS-TB [K] | - |
| Debug | 10-pin SWD header | 1.27 mm pitch, SMD | Fine tip | PinHeader 2x05 1.27 [K] | - |
| Resistors, capacitors | - | 0603; 0805 for larger capacitors | Easy | Standard | - |

## Notes

- PCM12SMTR was rejected for the switch: distributor listings show last-time-buy or obsolete [W].
- ADXL313 supply: 1 uF tantalum at VS, 0.1 uF ceramic at VDD I/O, with footprints for the optional
  10 uF and series resistor (100 ohm at most) [D].
- NORA-B106 takes one reflow only [D]: all SMD parts on its side; through-hole parts soldered after.
- The switch drives the regulator's enable pin. Off, the regulator draws 0.2 uA at most [D]; the
  charger still draws a few uA from the battery.
- The USB-C and the switch sit side by side on one board edge, away from the antenna edge.
  A plug seals both. Neither part is waterproof itself, so they are exposed while it is open.
