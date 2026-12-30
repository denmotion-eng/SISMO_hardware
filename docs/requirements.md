# SISMO sensor node: hardware requirements (Phase 1 draft)

Status: draft 0.10, 2026-12-29. Not approved. Nothing is designed yet.

Board: the battery-powered wheel sensor node (SISMO_node firmware, nRF5340), 4 per car.
The receiver (Seeed XIAO nRF52840) needs no PCB, only an enclosure, later.

Source marks: **[S]** SISMO spec; **[W]** distributor or vendor web listing;
**[D]** manufacturer datasheet, read 2026-12-29;
**[F]** SISMO_node repository, commit 784a262; **[V]** from memory or estimated, to verify in the datasheet before the schematic.

## 1. What the node must do

| Need | Value | Source |
|---|---|---|
| Acceleration | ADXL313, 3 axes, 3200 Hz, SPI mode 3 at 4 MHz, INT1 to a GPIO | [S] |
| Recording | W25Q512JV, 64 MB, standard SPI, 4-byte addressing | [S] |
| Radio | Bluetooth LE 2M to the receiver | [S] |
| USB | USB-C, nRF5340 native USB: charging and log download | [S] |
| Case temperature | TMP1075DGKR, I2C 0x48, 4.7 k pull-ups, on the regulated rail | [S] |
| Humidity | SHT40 footprint, I2C 0x44, not fitted | [S] |
| Battery | EEMB 653042, 820 mAh, 30.5 x 44 x 6.8 mm (the spec said 200 to 500 mAh) | Denis; [W] |
| Charging | Adafruit 4755 board (BQ24074), 0.5 A setting = about 445 mA = 0.54 C; blocked below 0 C by a thermistor | Denis; [S], [D] |
| Temperature | Works down to -15 C; charged indoors only | [S] |
| Sealing | IP67 case, with an IP67 USB-C connector or plug | Denis; [S] |
| Mounting | On the car body, held by magnets, with tie-wrap holes in the base | Denis |
| Opening | Lid held by screws, printed TPU gasket (Bambu Lab P1S) | Denis |
| Inside | Everything rigid; a moving battery adds its own vibration | [S] |

## 2. Budgets (calculated from the spec)

- **Energy (to confirm before ordering the board, see the checklist):** 10 mA average (estimate with margin, not measured) x 20 min = 3.3 mAh per run.
  The 820 mAh cell at half capacity in the cold gives about 41 h.
- **Recording time:** 3299.5 Hz / 676 samples = 4.88 blocks/s x 4096 B = 20.0 kB/s.
  67.1 MB / 20.0 kB/s = about 56 min, against 20 min needed.

## 3. Proposed main parts

| Function | Proposal | Why | Status |
|---|---|---|---|
| MCU and radio | u-blox NORA-B106 module, 1.10 mm pad pitch, 0.60 mm pads [D] | nRF5340, PCB antenna, 48 GPIO, 10.4 x 14.3 mm, stocked at DigiKey [W]; -40 to 105 C, 32 MHz crystal and all DC-DC parts inside [D] | Proposed |
| MCU, alternate | Raytac MDBT53-P1M | 9.3 x 14.3 mm, 48 GPIO, PCB antenna [W]; DC-DC converter pins brought out, so more external parts [D] | Fallback |
| Accelerometer | ADXL313 | Driver written and tested [S] | Fixed |
| Flash | W25Q512JVEIQ, 64 MB, WSON-8 8 x 6 mm | Retained in the spec | **Decided** |
| 32.768 kHz crystal | Epson FC-135, 9 pF | Both modules need an external one for low-power timing [D] | Proposed |
| Charger | Adafruit 4755 board, 38.1 x 33.0 mm, 4 holes on 33.0 x 27.9 mm [D] | Runs the node while charging; one is on the bench already [F] | **Decided** |
| Regulator | TI TPS7A2030PDBVR, 3.0 V, SOT-23-5 | 300 mA; input up to 6.0 V, so it takes USB 5 V directly; 145 mV maximum dropout at 300 mA; 6.5 uA idle, 0.2 uA maximum off [D] | **Decided** |
| Temperature | TMP1075DGKR | Tested on the DK [S] | Fixed |

## 4. Risks found so far

- **R1, rail voltage.** Proposed: 3.0 V. The DK runs at a measured 3.0 V with the ADXL313 and
  TMP1075 [F]; the flash accepts 2.7 to 3.6 V [W]. It gives a cold cell more headroom than 3.3 V.
- **R2, factory charge current is too high.** The 4755 ships on its 1 A jumper (1 k, about
  890 mA) [D]; the cell's listed maximum is 820 mA [W]. Before connecting the cell: cut the 1.0A
  jumper, bridge 0.5A (2 k, about 445 mA).
- **R3, no cold protection as shipped.** The 4755's THERM jumper connects a fixed resistor, so it
  charges at any temperature [D]. Cut it and fit a 10 k thermistor (103AT-2 type gives 0 to 50 C [D])
  against the cell. The listings mention no thermistor in the cell, and give 0 to 45 C for charging [W].
- **R7, battery polarity.** Buyers report EEMB connectors wired both ways [W], and Adafruit warns that
  reversed polarity destroys the 4755 [D]. Measure every cell before plugging it in.
- **R8, switching off.** The BQ24074 cannot disconnect the battery [D]. Put a load switch or slide
  switch between the 4755 output and our regulator.
- **R9, USB path.** See section 5. On the 4755, the VBUS pad comes after a Schottky diode and is
  shared with the DC jack, which accepts up to 10 V [D]; the nRF5340 needs 4.35 to 5.5 V [D]. Never
  use the 4755's own USB or DC jack once assembled.
- **R4, antenna.** Plastic lid over the antenna; no copper, battery, charger or magnet within 10 mm.
  The steel car body also costs range, so the antenna goes on the side away from the magnets.
  Test early with the DK.
- **R13, magnets.** They hold only on steel; check the chosen spot with a magnet first. The base must
  sit flat and not rock, or it adds its own vibration. The tie wrap is the backup if a magnet lets go.
- **R14, sealing.** Magnet pockets, tie-wrap holes and lid screws all stay outside the gasket line.
  A 3D-printed case is not certified: walls can be porous and a printed gasket may leak along its
  layers. Test each empty case under 1 m of water for 30 minutes. Design the groove so a
  standard silicone O-ring cord also fits. IP67 does not cover pressure washing.
- **R15, pressure.** A sealed case breathes in water as it cools. Plan a waterproof vent membrane.
- **R5, flash untested.** Firmware has run only on the DK's 8 MB flash. Test a W25Q512JV
  before ordering boards.
- **R6, sensor coupling.** The ADXL313 sits next to a mounting screw, away from the USB-C
  connector and the battery, on a stiff part of the board.

- **R10, one reflow only.** u-blox allows a single reflow pass for boards carrying the module [D], so
  every surface-mount part goes on the module's side. Through-hole parts are soldered afterwards.
- **R11, antenna layout.** Module centred on a board edge, ground plane at least 10 mm beyond its
  other three sides (that edge is then at least 30.4 mm), no copper in the keep-out on any layer, and no
  large metal parts, battery or charger within 10 mm of the antenna [D].
- **R12, assembly.** PCBWay states BGA down to 0.3 mm pitch with X-ray, 5 boards minimum, and accepts
  parts we supply. Ask them to confirm the NORA-B106, X-ray it, and handle it as MSL 3. Finish: ENIG.

## 5. USB-C and power wiring (approved 2026-12-29)

One USB-C connector, on the node board. Four wires join the node board to the 4755.

```
 USB-C on node board
   D+ / D-    -> ESD protection -> nRF5340 USB pins (never leave the board)
   CC1, CC2   -> 5.1 k each to GND
   VBUS (5 V) -> protection -+-> nRF5340 VBUS pin
                             +-> wire 1 -> 4755 VBUS pad
                             +-> JP1 pin 3
   GND        ----------------> wire 2 -> 4755 GND

 EEMB battery -> 4755 battery connector; thermistor -> 4755 THERM and GND

 4755 OUT -> wire 3 -> JP1 pin 1        4755 GND -> wire 4 -> node board GND

 JP1 pin 2 -> 3.0 V regulator -> all node parts
              (slide switch in series with the regulator input)
```

**JP1, 3-pin power selector:**

| Shunt | Node powered by | Use |
|---|---|---|
| 1-2 | 4755 (battery, or USB through the charger) | Normal, in the car |
| 2-3 | USB 5 V directly | Development: no battery or 4755 needed; stops when USB is unplugged |
| None | Nothing | Point to insert a current meter (RD-7 measurement) |

- Three pins and one shunt, so USB 5 V can never be joined to the 4755 output. Never bridge all three.
- In the car a shunt can shake loose: solder a wire link across 1-2 on the nodes that go on the road.
- First drawing: [power_v0.3.pdf](schematic/power_v0.3.pdf).
- R3 and R4 (3.3 ohm) stop the overshoot when a USB cable is plugged in. Estimate in
  `tools/usb_hotplug.py`: about 8 V worst case on the 5 V line, 5.25 V after the resistors. Limits:
  5.8 V for the nRF5340 VBUS pin, 6.5 V for the regulator input [D]. To confirm with a scope.
- Battery voltage: half of VIN_REG_SW, right after the switch, on an analog pin.
- The switch cuts the regulator input; the enable pin is tied to the input (Denis, 2026-12-29). The
  battery still charges when off. The switch is rated 100 mA [W]; the node averages about 10 mA.
  R4 limits the switch-on peak to about 1.3 A for some tens of microseconds.
- **Risk, vibration:** if the switch contact opens for longer than about 1 ms (estimate at 3.7 V and
  10 mA, with C3 = 22 uF), the node resets and the recording stops. Check on a shaker or in the car.
- Wires 1 and 2 carry up to about 0.5 A. Locking connector on the node board, soldered at the 4755.
- To stay within a 500 mA USB port, the 4755's EN1/EN2 jumpers can set a 500 mA input limit [D].
- PGOOD and CHG are pulled towards OUT (up to 4.4 V) through their LEDs [D]; do not wire them
  directly to a 3.0 V nRF5340 pin.
- USB 5 V present with the node switched off: a Nordic forum answer says this does not damage the
  nRF5340 [W]. Confirm in the product specification.

## 6. Pin map

Starting point: the DK pins used by the firmware [F]. All exist on the NORA-B106 [D]. Keeping them
means a small overlay change; pins may still move for easier routing.

| Signal | nRF5340 pin |
|---|---|
| ADXL313 CS / MOSI / MISO / SCK (SPIM4) | P1.12 / P1.13 / P1.14 / P1.15 |
| ADXL313 INT1 | P1.04 |
| I2C SDA / SCL (TWIM1; TMP1075, SHT40) | P1.02 / P1.03 |
| Flash, single SPI on the QSPI peripheral: IO0 / IO1 / SCK / CS | P0.13 / P0.14 / P0.17 / P0.18 |
| Freed (flash IO2, IO3 pulled up, not routed) | P0.15 / P0.16 |
| Console UART TX / RX (no flow control) | P0.20 / P0.22 |
| SWO | P0.11 |
| 32.768 kHz crystal | P0.00 / P0.01 |
| USB D+ / D- / VBUS, SWDIO / SWDCLK / RESET | dedicated |
| LEDs, on when low: status / recording / Bluetooth | P0.28 / P0.29 / P0.30, as LED1 to LED3 on the DK |
| User button, to GND | P0.23, as button 1 on the DK |
| Battery voltage | P0.04 (AIN0) |
| Spare, on test pads | P1.08 / P1.09 |
| Charger status | not connected |

## 7. Decisions

| # | Decision | Owner | Status |
|---|---|---|---|
| D0 | Board is the sensor node, not the receiver | Denis | Decided 2026-12-29 |
| D1 | Mounting: car body, magnets plus tie-wrap holes | Denis | Decided 2026-12-29; exact spot open |
| D2 | Radio module: NORA-B106, assembled by PCBWay, ENIG finish | Denis | After PCBWay confirms |
| D3 | Battery: EEMB 653042, 820 mAh | Denis | Decided 2026-12-29 |
| D4 | Charger: Adafruit 4755 board | Denis | Decided 2026-12-29 |
| D5 | 3.0 V rail, TPS7A2030PDBVR in SOT-23 | Denis | Decided 2026-12-29 |
| D6 | On/off: slide switch beside the USB-C, behind the same sealed plug | Denis | Decided 2026-12-29 |
| D10 | Parts list approved; easy-to-solder packages; 0402 resistors and capacitors where possible | Denis | Decided 2026-12-29 |
| D11 | Flash: standard SPI, not quad | Denis | Decided 2026-12-29 |
| D12 | Flash chip: W25Q512JVEIQ, 64 MB, WSON-8 | Denis | Decided 2026-12-29 |
| D13 | Magnets: 3 rubber-coated pot magnets, 22 x 6 mm, M4 screw socket, plus the tie wrap | Denis | Decided 2026-12-30; pull test to do |
| D7 | One USB-C, on the node board, wired as in section 5, with power selector JP1 | Denis | Decided 2026-12-29 |
| D8 | KiCad 10 | Claude proposes | In use |
| D9 | Enclosure: IP67 target, screwed lid, printed TPU gasket | Denis | Decided 2026-12-29 |

## 8. Datasheets read

- TI BQ2407x, SLUS810N (October 2021)
- u-blox NORA-B1, UBX-20027119 R13
- u-blox NORA-B1 system integration manual, UBX-20027617 R10 (antenna and soldering sections)
- TI TPS7A20, SBVS338H (July 2024)
- Adafruit BQ24074 charger guide (2026-02-04)
- PCBWay assembly capabilities page
- Nordic nRF5340 DK user guide, "Programming an external board" (P19: needs 3 V and pin 3 at GND)
- ADXL313 (supply and package only)
- Raytac MDBT53-1M / P1M, Ver. D (searched for the points above, not read in full)

- Winbond W25Q512JV, Rev. B (June 2019; pinout, package and timing sections)

Not read yet: EEMB LP653042, nRF5340 product specification.
