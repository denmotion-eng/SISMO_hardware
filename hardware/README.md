# KiCad project

Open `sismo_node/sismo_node.kicad_pro` with KiCad 10. The power and processor sheets are drawn;
flash, sensors and debug sheets follow. The `tools/draw_*.py` scripts made the first versions: once a
sheet has been edited in KiCad, do not run its script again.

`sismo.kicad_sym` and `sismo.pretty` hold our own parts. They are generated: edit
`tools/make_library.py`, not the files, and check `docs/pin_tables.md` against the datasheets.

Layout notes for the NORA-B106 footprint: the antenna end goes on the board edge, the keep-out must
be extended along that whole edge, and its end pads are 0.35 mm from the edge by design, so the
copper-to-edge rule has to allow that.

Flash: the centre pad has no electrical function; tie it to GND and put no open vias under it
(Winbond datasheet, section 9.1).

Firmware changes needed for this board, so far:

- LFXO: internal load capacitance 9 pF (the DK uses 7).
- Console UART: no RTS/CTS.
- Flash: W25Q512JV, single SPI, 4-byte addressing.
- VDDH tied to VDD: normal voltage mode, 3.0 V.

Drawing rules for every sheet:

- Direct wires wherever possible; sheet connectors only between sheets. A name on a wire only identifies it.
- Parts are drawn next to the pin they belong to on the PCB: damping resistors at the driving pin,
  capacitors at the pin they filter.
- I2C pull-ups sit on the processor sheet, at the master.
- Each sheet explains what its parts or signals do.
