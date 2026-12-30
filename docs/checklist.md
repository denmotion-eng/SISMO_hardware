# Denis's checklist

Things only you can do or decide. Claude adds items as the design moves on.
To tick one: edit this file on GitHub and change `[ ]` to `[x]`, or just tell Claude.

Last update: 2026-12-30

## Now, while the schematic is drawn

- [ ] Install KiCad 10 and open `hardware/sismo_node/sismo_node.kicad_pro`
- [ ] Ask PCBWay to confirm they can solder the NORA-B106: 10.4 x 14.3 mm LGA, 82 pads of 0.60 mm
      at 1.10 mm pitch, one reflow only, no-clean paste, no washing, ENIG finish, X-ray check
- [ ] Check the ADXL313 table in [pin_tables.md](pin_tables.md) against its datasheet, Table 5
- [ ] Check the W25Q512JVEIQ table against its datasheet, section 3.2
- [ ] Open the 2022 (Rev. G) W25Q512JV datasheet, section 9.1: D2 should be 4.65 mm, E2 5.20 mm
      <https://www.mouser.com/datasheet/2/949/Winbond_W25Q512JV_Datasheet-3240039.pdf>
- [x] Review the power sheet (v0.2 approved 2026-12-29)
- [x] Review the redrawn power sheet (v0.3 approved 2026-12-29)
- [x] Review the processor sheet (v0.3 approved 2026-12-29)
- [x] Review the flash sheet (v0.1 approved 2026-12-29)
- [x] Review the sensors sheet (v0.1 approved 2026-12-29)
- [x] Review the debug sheet (v0.2 approved 2026-12-30): the schematic is complete
- [ ] Have a 10-pin 1.27 mm flat cable (dev kit "Debug out" to the node) and a 3.3 V USB to serial adapter
- [ ] Spot-check about ten NORA-B106 pins against the u-blox datasheet, Table 6

## Before the enclosure draft (Phase 4)

- [ ] Choose the exact spot on the car body, away from direct wheel spray and hot parts
- [ ] Check with a magnet that the spot is steel
- [ ] Send a photo and the free space there (length x width x height)
- [ ] Check there is something nearby to pass a tie wrap around
- [x] Magnets chosen 2026-12-30: 3 rubber-coated neodymium pot magnets, 22 mm x 6 mm, M4 screw socket
      (supermagnete TCNG-22 or the same)
- [ ] Buy 1 first and test it on the chosen spot: pull it straight off and sideways with a luggage scale.
      Sideways it should hold at least 0.8 kg (node about 210 g); if not, tell Claude
- [x] Measure the total height of the Adafruit board with its connectors (12.75 mm, 2026-12-30)
- [ ] Measure the real battery, with its cable
- [ ] Measure one magnet: neck diameter and thread depth
- [x] Review the rough enclosure: [enclosure.md](enclosure.md) (approved 2026-12-30)

## During the board layout (Phase 5)

- [x] Review the part placement: [placement_v0.2.pdf](placement_v0.2.pdf) (approved 2026-12-30)
- [ ] Review the routed board: [routing_v0.3.pdf](routing_v0.3.pdf)
- [ ] When a slide switch arrives, check with a multimeter which side is ON (pins 1 and 2 joined),
      so the case can be marked correctly

## To buy or test before assembly

- [ ] Battery EEMB 653042: check the plug polarity with a multimeter before connecting it.
      Reversed polarity destroys the charger board
- [ ] 10 k thermistor (103AT-2 type), to block charging when the cell is too cold or too hot
- [ ] Adafruit 4755: cut the 1.0A jumper and bridge 0.5A
- [ ] Adafruit 4755: cut the THERM jumper once the thermistor is ready to fit
- [ ] Slide switch OS102011MA1QN1: try one at -15 C (its sources disagree, -30 C or -10 C)
- [ ] Waterproof vent membrane, and silicone O-ring cord as a backup for the TPU gasket

## Before ordering the board (Phase 6)

- [ ] PCBWay has confirmed the NORA-B106
- [ ] All pin tables checked
- [x] Schematic PDFs reviewed and approved (2026-12-30)
- [ ] **Power consumption of the whole circuit confirmed. No order before this.**
  - [ ] Claude: table of every part, from the datasheets, for off, idle, connected, recording and
        USB download; typical and worst case, average and peak
  - [ ] Denis: measure the dev kit and sensor boards running the real firmware while recording
  - [ ] Compare both with the limits: battery runtime, 100 mA switch, 300 mA regulator, 3.3 ohm R4
- [ ] Layout and 3D view reviewed and approved
- [ ] Stock checked for the NORA-B106, ADXL313 and W25Q512JVEIQ
- [ ] Quantity decided (PCBWay assembly minimum: 5 boards; the car needs 4 nodes)

## Before driving with it

- [ ] Empty case passes 30 minutes under 1 m of water, with a paper towel inside
- [ ] JP1 soldered in position 1-2
- [ ] Recording runs without a reset over rough road (checks the switch contact)
- [ ] Bluetooth range checked with the node mounted on the car
- [ ] Magnets and tie wrap both fitted
