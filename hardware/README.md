# KiCad project

Open `sismo_node/sismo_node.kicad_pro` with KiCad 10. The power sheet is drawn; MCU, flash,
sensors and debug sheets follow. `tools/draw_power.py` made its first version: once the sheet has been
edited in KiCad, do not run it again.

`sismo.kicad_sym` and `sismo.pretty` hold our own parts. They are generated: edit
`tools/make_library.py`, not the files, and check `docs/pin_tables.md` against the datasheets.

Layout notes for the NORA-B106 footprint: the antenna end goes on the board edge, the keep-out must
be extended along that whole edge, and its end pads are 0.35 mm from the edge by design, so the
copper-to-edge rule has to allow that.

Flash: the centre pad has no electrical function; tie it to GND and put no open vias under it
(Winbond datasheet, section 9.1).
