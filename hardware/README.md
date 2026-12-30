# KiCad project

Open `sismo_node/sismo_node.kicad_pro` with KiCad 10. All five sheets are drawn: power,
processor, flash, sensors and debug. The `tools/draw_*.py` scripts made the first versions: once a
sheet has been edited in KiCad, do not run its script again.

`sismo.kicad_sym` and `sismo.pretty` hold our own parts. They are generated: edit
`tools/make_library.py`, not the files, and check `docs/pin_tables.md` against the datasheets.

The board file is `sismo_node/sismo_node.kicad_pcb`: 40 x 54 mm, 4 layers (signals, GND, power,
signals), all surface-mount parts on top. `tools/place_board.py` made its first placement. Do not run
it again once the board has been edited or routed: it starts from nothing.

Routing: `tools/route_board.py` drew the critical tracks (USB, power, crystal, decoupling, ground and 3.0 V
vias); these are locked in KiCad. An autorouter drew the other signals, and ground stitching vias were added last.
The board file is now the reference, not the scripts. Bottom signals stay over the 3.0 V plane, top ones over ground.

Placement rules:

- Decoupling capacitors: both pads close to the IC, supply pad at the supply pin and ground pad at the
  ground pin. `tools/check_decoupling.py` measures it.
- The three lights are far apart, so it is clear which one is on.

Layout notes for the NORA-B106 footprint: the antenna end goes on the board edge, the keep-out must
be extended along that whole edge, and its end pads are 0.35 mm from the edge by design, so the
copper-to-edge rule has to allow that.

Flash: the centre pad has no electrical function; tie it to GND and put no open vias under it
(Winbond datasheet, section 9.1).

Firmware changes needed for this board, so far:

- LFXO: internal load capacitance 9 pF (the DK uses 7).
- Console UART: no RTS/CTS.
- Flash: W25Q512JV, single SPI, 4-byte addressing.
- The three LEDs and the user button: the firmware does not use them yet (checked at commit 784a262).
- VDDH tied to VDD: normal voltage mode, 3.0 V.

Drawing rules for every sheet:

- Direct wires wherever possible; sheet connectors only between sheets. A name on a wire only identifies it.
- Parts are drawn next to the pin they belong to on the PCB: damping resistors at the driving pin,
  capacitors at the pin they filter.
- I2C pull-ups sit on the processor sheet, at the master.
- Each sheet explains what its parts or signals do.
