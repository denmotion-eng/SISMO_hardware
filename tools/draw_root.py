"""Overview sheet: one box per sheet, wired together."""
import uuid

NS = uuid.uuid5(uuid.NAMESPACE_URL, "sismo/schematic")
ROOT = "6f0c1f2e-5b0a-4c53-9a1e-51570de00001"
EFF = "(effects (font (size 1.27 1.27))"
B, I, O = "bidirectional", "input", "output"
# key, title, page, x, y, w, h, left pins, right pins: (name, type, row)
SHEETS = [
    ("power", "Power", 2, 35.56, 50.8, 45.72, 35.56, [],
     [("VBUS_MCU", O, 0), ("USB_DP", B, 1), ("USB_DM", B, 2), ("VBAT_SENSE", O, 3)]),
    ("mcu", "Processor", 3, 116.84, 50.8, 50.8, 101.6,
     [("VBUS_MCU", I, 0), ("USB_DP", B, 1), ("USB_DM", B, 2), ("VBAT_SENSE", I, 3)],
     [("FLASH_CS", O, 0), ("FLASH_SCK", O, 1), ("FLASH_MOSI", O, 2), ("FLASH_MISO", I, 3),
      ("ACC_CS", O, 5), ("ACC_SCK", O, 6), ("ACC_MOSI", O, 7), ("ACC_MISO", I, 8), ("ACC_INT1", I, 9),
      ("I2C_SCL", O, 10), ("I2C_SDA", B, 11),
      ("SWDIO", B, 13), ("SWDCLK", I, 14), ("SWO", O, 15), ("RESET_N", I, 16), ("UART_TX", O, 17), ("UART_RX", I, 18)]),
]
out, ends = [], {}


def uid(s):
    return f'(uuid "{uuid.uuid5(NS, "root/" + s)}")'


for key, title, page, x, y, w, h, lp, rp in SHEETS:
    pins = []
    for side, plist in ((0, lp), (1, rp)):
        for n, t, row in plist:
            px, py = x + side * w, round(y + 7.62 + row * 5.08, 2)
            ends.setdefault(n, []).append((px, py))
            pins.append(f'(pin "{n}" {t} (at {px} {py} {0 if side else 180}) {uid(key + n)} {EFF} '
                        f'(justify {"right" if side else "left"})))')
    out.append(f'''(sheet (at {x} {y}) (size {w} {h}) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)
(stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0)) (uuid "{uuid.uuid5(NS, key + "/sheet")}")
(property "Sheetname" "{title}" (at {x} {y - 0.7} 0) {EFF} (justify left bottom)))
(property "Sheetfile" "{key}.kicad_sch" (at {x} {y + h + 0.6} 0) {EFF} (justify left top)))
{" ".join(pins)}
(instances (project "sismo_node" (path "/{ROOT}" (page "{page}")))))''')
for n, pts in ends.items():
    for a, b in zip(pts, pts[1:]):
        assert a[1] == b[1], n
        out.append(f'(wire (pts (xy {a[0]} {a[1]}) (xy {b[0]} {b[1]})) (stroke (width 0) (type default)) {uid("w" + n)})')
with open("hardware/sismo_node/sismo_node.kicad_sch", "w") as f:
    f.write(f'''(kicad_sch (version 20260306) (generator "eeschema") (generator_version "10.0")
(uuid "{ROOT}") (paper "A4")
(title_block (title "SISMO wheel sensor node") (date "2026-12-29") (rev "0.2") (comment 1 "Overview; flash, sensors and debug sheets to come"))
(lib_symbols)
''' + "\n".join(out) + '\n(sheet_instances (path "/" (page "1")))\n(embedded_fonts no))\n')
