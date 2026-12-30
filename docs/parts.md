# Node board: main parts (Phase 2, draft 0.3, 2026-12-29)

Rule: where there is a choice, take the package that is easier to solder and rework by hand.
Sources: [D] datasheet, [W] web or distributor listing, [K] footprint seen in the KiCad 10.0.9
library, [V] still to verify. Stock and prices change; check again before ordering.

| Function | Part | Package | Hand soldering | Footprint | To verify |
|---|---|---|---|---|---|
| MCU and radio | u-blox NORA-B106 | 10.4 x 14.3 mm LGA [D] | No, PCBWay | Created, see hardware/ | PCBWay confirmation |
| Accelerometer | ADXL313WACPZ-RL7 | LFCSP-32, 5 x 5 mm, 3.6 mm pad [D] | No, PCBWay | LFCSP-32 EP3.6 [K] | - |
| Flash, 64 MB | W25Q512JVEIQ (**decided**) | WSON-8, 8 x 6 mm | No, PCBWay | Created: centre pad 4.65 x 5.20 mm [D]; the KiCad one (3.4 x 4.3) is for the 32 MB chip | Centre pad size in the newer Rev. G datasheet |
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
| Power sheet passives | See the schematic | 3.3 ohm 0603, 22 uF 16 V 1206, 4.7 uF 16 V 0805, 1 uF 25 V 0603, rest 0402 | Easy | Standard | Exact part numbers |
| Processor sheet passives | See the schematic | 0402, except 4.7 uF 10 V 0603 | Easy | Standard | Exact part numbers. SPI damping 33 ohm, I2C pull-ups 4.7 k |
| Flash and sensor sheet passives | See the schematic | 0402, except 1 uF 0603 and the tantalum | Easy | Standard | Exact part numbers |
| ADXL313 supply capacitor C10 | 10 uF 10 V tantalum | 3216-18 (case A) | Easy, polarized | CP_EIA-3216-18 [K] | Exact part |
| Reset and user buttons | C&K KMR221GLFS | SMD, 4 pads | Easy | SW_Push KMR2 [K] | Stock |
| LEDs: status, recording, Bluetooth | Yellow-green, red, yellow; about 0.5 mA with 2.4 k | 0603 | Easy | LED_0603 [K] | Exact parts: 2.1 V maximum at low current, bright enough at 0.5 mA |
| Debug | 10-pin SWD header | 1.27 mm pitch, SMD | Fine tip | PinHeader 2x05 1.27 [K] | Exact part, with a keyed shroud if it fits the pads |
| Serial console, with 3.0 V output | 1x4 pin header | Through-hole, 2.54 mm | Easy | PinHeader 1x04 [K] | - |
| Resistors, capacitors | - | 0402 where possible (Denis); larger where value or voltage needs it | Fine tip | Standard | - |

## Notes

- PCM12SMTR was rejected for the switch: distributor listings show last-time-buy or obsolete [W].
- ADXL313 supply: 1 uF tantalum at VS, 0.1 uF ceramic at VDD I/O, with footprints for the optional
  10 uF and series resistor (100 ohm at most) [D].
- NORA-B106 takes one reflow only [D]: all SMD parts on its side; through-hole parts soldered after.
- The switch cuts the regulator input. When off, only the charger draws a few uA from the battery.
- The USB-C and the switch sit side by side on one board edge, away from the antenna edge.
  A plug seals both. Neither part is waterproof itself, so they are exposed while it is open.
- 0402 exceptions: regulator input and 5 V capacitors (0603 or larger, since small ceramics lose
  capacitance under voltage), 10 uF parts, the ADXL313 tantalum, the fuse.

## Flash choice

W25Q512JV is listed only in SOIC-16, WSON-8 and TFBGA-24, not SOIC-8 [W]. No 512 Mbit, 3 V part in
SOIC-8 was found. Recording times: 4.88 blocks/s, 4 blocks reserved, whole chip used for the log.

| Option | Body area | Recording | 20 min drives before download |
|---|---|---|---|
| W25Q512JV, SOIC-16 | about 106 mm2 | 56 min | 2 |
| W25Q512JV, WSON-8 8 x 6 | 48 mm2 | 56 min | 2 |
| MX25L25645G, SOP-8 200 mil | about 42 mm2 | 28 min | 1 |

Bus: standard SPI (one data line each way), Denis 2026-12-29. Same nRF5340 QSPI pins; IO2 and IO3 are
pulled up to 3.0 V instead of routed, which frees P0.15 and P0.16.

W25Q512JV figures [D, Rev. B]: page program 0.7 ms typical, 3.5 ms maximum; 4 KB erase 50 / 400 ms;
64 KB erase 150 / 2000 ms; 25 mA maximum while writing; 20 uA maximum in power-down.
