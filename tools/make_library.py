"""Generate the SISMO KiCad 10 symbols, NORA-B106 and flash footprints, and docs/pin_tables.md.

Pin data is typed from the datasheets named in SRC. Edit here, not in the generated files.
Run from the repository root:  python3 tools/make_library.py
"""
import pathlib
import uuid

OUT = pathlib.Path("hardware/sismo_node")
NORA = """A1 VSS;A2 P0.12/TRACECLK/DCX;A3 P1.03/TWI;A4 P1.00;A5 P0.20;A6 NC;A7 VDD;A8 VDDH;A9 VSS;
B1 P0.08/TRACEDATA3/SCK;B2 VSS;B3 P0.11/TRACEDATA0/SWO/CSN;B4 P1.02/TWI;B5 P0.03/NFC2;B6 P0.01/XL2;B7 VDD;B8 VSS;B9 VBUS;
C1 P0.10/TRACEDATA1/MISO;C2 P0.09/TRACEDATA2/MOSI;C4 P1.01;C5 P0.02/NFC1;C6 P0.00/XL1;C8 P0.22;C9 USB_DP;
D1 P0.15/IO2;D2 P0.13/IO0;D3 P0.07/AIN3;D7 P0.23;D8 P0.04/AIN0;D9 USB_DM;
E1 P0.18/CSN;E2 P0.14/IO1;E3 P0.21;E4 VSS;E5 VSS;E7 P0.06/AIN2;E8 P0.05/AIN1;E9 P1.05;
F1 P0.17/SCK;F2 P0.16/IO3;F3 P0.19;F4 VSS;F5 VSS;F7 P1.07;F8 P1.14;F9 P1.15;
G1 P1.06;G2 P0.26/AIN5;G3 P0.25/AIN4;G4 P1.04;G5 P1.08;G7 P1.09;G8 P1.12;G9 P1.13;
H1 P0.24;H2 SWDIO;H3 P0.27/AIN6;H7 P0.29;H8 P0.30;H9 P1.11;
J1 NC;J2 SWDCLK;J3 RESET_N;J4 NC;J5 NC;J7 P1.10;J8 P0.28/AIN7;J9 P0.31;
K1 NC;K2 VSS;K3 VSS;K5 VSS;K7 VSS;K8 VSS;K9 ANT;L1 VSS;L9 VSS;M1 VSS;M2 VSS;M8 VSS;M9 VSS"""
NORA = [tuple(x.split()) for x in NORA.replace("\n", "").split(";")]
SRC = {"NORA-B106": "u-blox UBX-20027119 R13, Table 6 and Figures 3 and 10",
       "ADXL313": "Analog Devices ADXL313 Rev. D, Table 5",
       "W25Q512JVEIQ": "Winbond W25Q512JV Rev. B (June 2019), sections 3.2 and 9.1"}

COLX = dict(A=-5.5, B=-4.4, C=-3.3, D=-2.2, E=-1.1, F=0, G=1.1, H=2.2, J=3.3, K=4.4, L=5.9, M=7.4)


def nora_xy(pad):
    col, row = pad[0], int(pad[1])
    if col in "EFGJ" and row in (4, 5):
        return COLX[col], {5: -0.55, 4: 0.55}[row]
    return COLX[col], round((5 - row) * 1.1, 2)


def fx(size=1.27, extra=""):
    return f"(effects (font (size {size} {size})){extra})"


def pin(etype, x, y, rot, name, num, hide=False):
    h = " (hide yes)" if hide else ""
    return (f'(pin {etype} line (at {x:.2f} {y:.2f} {rot}) (length 2.54){h} '
            f'(name "{name}" {fx()}) (number "{num}" {fx()}))')


def symbol(name, ref, footprint, sheet, desc, keywords, units):
    """units: list of (half_width, left, right); each side is a list of rows,
    a row is None or a list of (number, name, type); extra pins in a row are stacked and hidden."""
    top0 = max(len(units[0][1]), len(units[0][2])) * 1.27 + 1.27
    body = []
    for i, (w, left, right) in enumerate(units, 1):
        n = max(len(left), len(right))
        top = top0  # same top for all units, so the name never overlaps the pins
        body.append(f'(symbol "{name}_{i}_1" (rectangle (start {-w:.2f} {top:.2f}) (end {w:.2f} '
                    f'{top - (n + 1) * 2.54:.2f}) (stroke (width 0.254) (type default)) (fill (type background)))')
        for side, rows in ((-1, left), (1, right)):
            for r, row in enumerate(rows):
                for k, (num, pname, et) in enumerate(row or []):
                    if k and et == "power_in":
                        et = "passive"
                    body.append(pin(et, side * (w + 2.54), top - (r + 1) * 2.54,
                                    0 if side < 0 else 180, pname, num, k > 0))
        body.append(")")
    prop = lambda k, v, y, hide: (f'(property "{k}" "{v}" (at 0 {y:.2f} 0)'
                                 f'{" (hide yes)" if hide else ""} {fx()})')
    return "\n".join([
        f'(symbol "{name}" (exclude_from_sim no) (in_bom yes) (on_board yes)',
        prop("Reference", ref, top0 + 3.81, False), prop("Value", name, top0 + 1.27, False),
        prop("Footprint", footprint, 0, True), prop("Datasheet", sheet, 0, True),
        prop("Description", desc, 0, True), prop("ki_keywords", keywords, 0, True), *body, ")"])


def nora_symbol():
    by = {}
    for num, nm in NORA:
        by.setdefault(nm, []).append(num)
    one = lambda nm, t="bidirectional": [(n, nm, t) for n in by[nm]]
    gpio = lambda port: sorted([nm for _, nm in NORA if nm.startswith(port)
                                and "XL" not in nm], key=lambda s: int(s.split("/")[0][3:]))
    nc = [[(n, "NC", "no_connect")] for n in by["NC"]] + [[(by["ANT"][0], "ANT(NC)", "no_connect")]]
    left = [one("VDD", "power_in"), one("VDDH", "power_in"), one("VBUS", "power_in"), None,
            one("USB_DP"), one("USB_DM"), None, one("VSS", "power_in")]
    right = [one("SWDIO"), one("SWDCLK", "input"), one("RESET_N", "input"), None,
             one("P0.00/XL1"), one("P0.01/XL2"), None, *nc]
    return symbol("NORA-B106", "U", "sismo:u-blox_NORA-B106",
                  "https://content.u-blox.com/sites/default/files/NORA-B1_DataSheet_UBX-20027119.pdf",
                  "nRF5340 Bluetooth LE module, PCB antenna, 48 GPIO", "nRF5340 BLE module u-blox",
                  [(15.24, left, right), (22.86, [one(x) for x in gpio("P0.")], [one(x) for x in gpio("P1.")])])


ADXL = [(1, "GND"), (2, "RES"), (3, "GND"), (4, "GND"), (5, "VS"), (6, "~{CS}"), (7, "RES_NC"),
        *[(n, "NC") for n in range(8, 20)], (20, "INT1"), (21, "INT2"), (22, "RES"),
        (23, "SDO/ALT_ADDR"), (24, "SDA/SDI/SDIO"), (25, "NC"), (26, "SCL/SCLK"),
        *[(n, "NC") for n in range(27, 31)], (31, "VDD_IO"), (32, "NC"), (33, "EP")]
FLASH = [(1, "~{CS}"), (2, "DO/IO1"), (3, "~{WP}/IO2"), (4, "GND"), (5, "DI/IO0"), (6, "CLK"),
         (7, "~{HOLD}/~{RESET}/IO3"), (8, "VCC"), (9, "EP")]


def adxl_symbol():
    d = {n: nm for n, nm in ADXL}
    p = lambda n, t: (n, d[n], t)
    left = [[p(5, "power_in")], [p(31, "power_in")], None, [p(6, "input")], [p(26, "input")],
            [p(24, "bidirectional")], [p(23, "bidirectional")]]
    right = [[p(20, "output")], [p(21, "output")], None, [p(2, "passive")], [p(22, "passive")], None,
             [p(1, "power_in"), p(3, "power_in"), p(4, "power_in"), (33, "GND", "power_in")]]
    nc = [n for n, nm in ADXL if nm in ("NC", "RES_NC")]
    left += [None] + [[p(n, "no_connect")] for n in nc[:9]]
    right += [None] + [[p(n, "no_connect")] for n in nc[9:]]
    return symbol("ADXL313", "U", "Package_CSP:LFCSP-32-1EP_5x5mm_P0.5mm_EP3.6x3.6mm",
                  "https://www.analog.com/media/en/technical-documentation/data-sheets/ADXL313.pdf",
                  "3-axis accelerometer, SPI/I2C, up to 3200 Hz, pin 2 to VS or open, pin 22 to GND or open",
                  "accelerometer SPI", [(15.24, left, right)])


def flash_symbol():
    d = dict(FLASH)
    p = lambda n, t: (n, d[n], t)
    return symbol("W25Q512JVEIQ", "U", "sismo:Winbond_WSON-8-1EP_8x6mm_P1.27mm_EP4.65x5.2mm",
                  "https://www.winbond.com/resource-files/W25Q512JV%20SPI%20RevB%2006252019%20KMS.pdf",
                  "512 Mbit SPI NOR flash, 2.7 to 3.6 V, WSON-8 8x6 mm", "flash SPI NOR",
                  [(15.24, [[p(1, "input")], [p(6, "input")], [p(5, "bidirectional")], [p(2, "bidirectional")]],
                    [[p(8, "power_in")], [p(3, "bidirectional")], [p(7, "bidirectional")],
                     [p(4, "power_in")], [p(9, "passive")]])])


def nora_footprint():
    uid = lambda s: f'(uuid "{uuid.uuid5(uuid.NAMESPACE_URL, "sismo/nora/" + s)}")'
    out = ['(footprint "u-blox_NORA-B106" (version 20260206) (generator "sismo_make_library") (layer "F.Cu")',
           '(descr "u-blox NORA-B106, 10.4x14.3 mm LGA, 82 pads. Antenna end is +X and sits on the board edge. '
           'Extend the keep-out along the whole board edge.")', '(tags "nRF5340 BLE module")', '(attr smd)',
           f'(property "Reference" "REF**" (at 0 -6.4 0) (layer "F.SilkS") {uid("ref")} {fx(1)})',
           f'(property "Value" "NORA-B106" (at 0 6.4 0) (layer "F.Fab") {uid("val")} {fx(1)})']

    def line(a, b, layer, w):
        out.append(f'(fp_line (start {a[0]} {a[1]}) (end {b[0]} {b[1]}) (stroke (width {w}) (type solid)) '
                   f'(layer "{layer}") {uid(f"{a}{b}{layer}")})')

    def poly(pts, layer, w):
        for a, b in zip(pts, pts[1:] + pts[:1]):
            line(a, b, layer, w)
    l, r, t, b = -6.25, 8.05, -5.2, 5.2
    poly([(l, t), (r, t), (r, b), (l + 1, b), (l, b - 1)], "F.Fab", 0.1)
    c = 0.25
    poly([(l - c, t - c), (r + c, t - c), (r + c, b + c), (l - c, b + c)], "F.CrtYd", 0.05)
    s = 0.12
    line((l - s, t - s), (7.7, t - s), "F.SilkS", 0.12)
    line((l - s, b + s), (7.7, b + s), "F.SilkS", 0.12)
    line((l - s, t - s), (l - s, b + s), "F.SilkS", 0.12)
    out.append(f'(fp_circle (center {l - 0.7} 4.4) (end {l - 0.5} 4.4) (stroke (width 0.12) (type solid)) '
               f'(fill yes) (layer "F.SilkS") {uid("pin1")})')
    out.append(f'(fp_text user "ANTENNA" (at 6.1 0 90) (layer "F.Fab") {uid("ant")} {fx(1)})')
    out.append(f'(fp_text user "${{REFERENCE}}" (at 0 0 0) (layer "F.Fab") {uid("fabref")} {fx(1)})')
    for num, _ in NORA:
        x, y = nora_xy(num)
        out.append(f'(pad "{num}" smd rect (at {x} {y}) (size 0.6 0.6) (layers "F.Cu" "F.Mask" "F.Paste") '
                   f'(solder_mask_margin 0.05) {uid("pad" + num)})')
    ko = [(4.7, -4.1), (7.1, -4.1), (7.1, -3.0), (7.9, -3.0), (7.9, -5.2), (8.05, -5.2),
          (8.05, 5.2), (7.9, 5.2), (7.9, 3.0), (7.1, 3.0), (7.1, 4.1), (4.7, 4.1)]
    pts = " ".join(f"(xy {x} {y})" for x, y in ko)
    out.append(f'(zone (net 0) (net_name "") (layers "*.Cu") {uid("keepout")} (name "NORA antenna") '
               '(hatch edge 0.5) (connect_pads (clearance 0)) (min_thickness 0.25) '
               '(keepout (tracks not_allowed) (vias not_allowed) (pads allowed) (copperpour not_allowed) '
               '(footprints allowed)) (fill (thermal_gap 0.5) (thermal_bridge_width 0.5)) '
               f'(polygon (pts {pts})))')
    return "\n".join(out + ["(embedded_fonts no)", ")"])


def flash_footprint():
    """Outer pads as in KiCad's WSON-8 8x6 footprint; centre pad 4.65 x 5.20 mm for the W25Q512JV."""
    name = "Winbond_WSON-8-1EP_8x6mm_P1.27mm_EP4.65x5.2mm"
    uid = lambda s: f'(uuid "{uuid.uuid5(uuid.NAMESPACE_URL, "sismo/flash/" + s)}")'
    out = [f'(footprint "{name}" (version 20260206) (generator "sismo_make_library") (layer "F.Cu")',
           '(descr "Winbond WSON-8 8x6 mm, package code E, W25Q512JV: centre pad 4.65x5.20 mm")',
           '(tags "WSON NoLead")', '(attr smd)',
           f'(property "Reference" "REF**" (at 0 -4 0) (layer "F.SilkS") {uid("ref")} {fx(1)})',
           f'(property "Value" "W25Q512JVEIQ" (at 0 4 0) (layer "F.Fab") {uid("val")} {fx(1)})']

    def line(a, b, layer, w):
        out.append(f'(fp_line (start {a[0]} {a[1]}) (end {b[0]} {b[1]}) (stroke (width {w}) (type solid)) '
                   f'(layer "{layer}") {uid(f"{a}{b}{layer}")})')
    for pts, layer, w in (([(-3, -3), (4, -3), (4, 3), (-4, 3), (-4, -2)], "F.Fab", 0.1),
                          ([(-4.35, -3.25), (4.35, -3.25), (4.35, 3.25), (-4.35, 3.25)], "F.CrtYd", 0.05)):
        for a, b in zip(pts, pts[1:] + pts[:1]):
            line(a, b, layer, w)
    line((-4, -3.12), (4, -3.12), "F.SilkS", 0.12)
    line((-4, 3.12), (4, 3.12), "F.SilkS", 0.12)
    out.append(f'(fp_circle (center -4.65 -2.6) (end -4.5 -2.6) (stroke (width 0.12) (type solid)) '
               f'(fill yes) (layer "F.SilkS") {uid("pin1")})')
    out.append(f'(fp_text user "${{REFERENCE}}" (at 0 0 0) (layer "F.Fab") {uid("fabref")} {fx(1)})')
    for n in range(1, 9):
        x, y = (-3.75, -1.905 + (n - 1) * 1.27) if n < 5 else (3.75, 1.905 - (n - 5) * 1.27)
        out.append(f'(pad "{n}" smd roundrect (at {x} {y:.3f}) (size 0.65 0.5) (layers "F.Cu" "F.Mask" "F.Paste") '
                   f'(roundrect_rratio 0.25) {uid(f"pad{n}")})')
    out.append(f'(pad "9" smd rect (at 0 0) (size 4.65 5.2) (property pad_prop_heatsink) '
               f'(layers "F.Cu" "F.Mask") {uid("pad9")})')
    for i, x in enumerate((-1.15, 1.15)):      # paste split in 4, 64 % of the centre pad
        for j, y in enumerate((-1.3, 1.3)):
            out.append(f'(pad "" smd roundrect (at {x} {y}) (size 1.86 2.08) (layers "F.Paste") '
                       f'(roundrect_rratio 0.13) {uid(f"paste{i}{j}")})')
    return name, "\n".join(out + ["(embedded_fonts no)", ")"])


def tables():
    t = ["# Pin tables of the custom KiCad parts", "",
         "Generated by `tools/make_library.py`. Please check each table against the datasheet named above it.", ""]
    for name, rows in (("NORA-B106", NORA), ("ADXL313", ADXL), ("W25Q512JVEIQ", FLASH)):
        t += [f"## {name}", "", f"Source: {SRC[name]}. {len(rows)} pads.", "", "| Pad | Name |", "|---|---|"]
        t += [f"| {n} | {str(nm).replace('~{', '/').replace('}', '').replace('//', '/')} |" for n, nm in rows] + [""]
    return "\n".join(t)


lib = "\n".join(['(kicad_symbol_lib (version 20251024) (generator "sismo_make_library") (generator_version "10.0")',
                 nora_symbol(), adxl_symbol(), flash_symbol(), ")"])
(OUT / "sismo.kicad_sym").write_text(lib + "\n")
(OUT / "sismo.pretty/u-blox_NORA-B106.kicad_mod").write_text(nora_footprint() + "\n")
pathlib.Path("docs/pin_tables.md").write_text(tables())
name, text = flash_footprint()
(OUT / f"sismo.pretty/{name}.kicad_mod").write_text(text + "\n")
