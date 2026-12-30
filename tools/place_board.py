"""Make the first version of sismo_node.kicad_pcb: outline, holes, antenna keep-out, part positions.

Runs with KiCad's own Python:  python3 tools/place_board.py NETLIST OUTPUT.kicad_pcb
Do not run it again once the board has been edited or routed in KiCad: it starts from nothing.

Positions are (u, v) in mm from the back left corner, seen from above: u to the right, v towards the
front (USB-C) edge. docs/enclosure.md counts from the front left corner, so there y = 54 - v.
"""
import re
import sys

import pcbnew

W, L, R = 40.0, 54.0, 3.0
OX, OY = 100.0, 100.0
STOCK = "/usr/share/kicad/footprints"

PLACE = {
    # Radio, antenna on the back edge
    "U3": (20.0, 8.05, 90), "C2": (13.3, 13.4, 270), "R3": (15.9, 38.6, 0),
    "C7": (17.2, 15.2, 180), "C6": (17.0, 16.7, 180), "Y1": (20.7, 16.8, 180),
    "R14": (23.4, 15.8, 90), "R15": (25.6, 15.6, 90),
    "R5": (10.4, 7.6, 0), "R6": (10.4, 8.7, 180), "C4": (12.7, 8.7, 180),
    "R12": (12.7, 6.2, 180), "R13": (12.7, 7.4, 180), "TP5": (7.6, 8.0, 0), "TP6": (7.6, 11.0, 0),
    # Accelerometer, beside the back left screw
    "U5": (7.2, 21.5, 0), "C12": (5.5, 17.9, 180), "C11": (3.5, 21.5, 90), "C10": (1.6, 21.8, 90),
    "R20": (3.5, 24.0, 90), "R21": (5.0, 25.8, 90), "R22": (11.6, 20.25, 180),
    # Temperature, and the humidity sensor that is not fitted
    "U6": (19.2, 23.8, 0), "C13": (22.95, 23.2, 270), "U7": (12.9, 22.8, 180), "C14": (11.1, 22.8, 270),
    # Flash
    "U4": (29.2, 20.2, 0), "R10": (26.8, 11.1, 180), "R11": (26.8, 8.7, 180), "R16": (26.8, 9.9, 180),
    "R19": (23.4, 18.6, 0), "R17": (27.0, 24.4, 180), "R18": (34.4, 21.4, 90),
    "C8": (32.4, 16.35, 180), "C9": (34.6, 18.85, 270),
    # Lights, each under its own lid window: Bluetooth back left, recording back right, status in the middle
    "D1": (19.5, 28.6, 90), "D2": (36.0, 5.0, 180), "D3": (4.0, 5.0, 0),
    "R7": (19.5, 31.3, 90), "R8": (33.0, 5.0, 0), "R9": (7.0, 5.0, 180),
    # Bench connectors and buttons
    "J3": (28.5, 30.0, 0), "J4": (37.0, 24.0, 0), "R23": (32.8, 24.4, 0), "R24": (32.8, 25.5, 0),
    "SW2": (24.0, 35.7, 0), "SW3": (9.0, 35.7, 0),
    # USB-C
    "J1": (13.0, 50.325, 0), "U1": (13.0, 42.6, 90), "R1": (10.3, 44.0, 90), "R2": (15.7, 44.0, 90),
    "F1": (18.2, 43.0, 90), "C1": (15.9, 41.4, 270), "TP1": (20.9, 39.2, 0),
    # Charger cable, selector, switch, regulator
    "J2": (36.7, 39.5, 90), "JP1": (30.1, 38.0, 0), "TP2": (34.0, 46.2, 0), "SW1": (24.5, 51.5, 0),
    "R4": (25.0, 47.6, 180), "C3": (25.0, 45.4, 0), "U2": (24.5, 42.0, 90), "C5": (24.0, 39.05, 0),
    "TP3": (20.9, 42.2, 0), "TP4": (20.9, 45.2, 0),
}
HOLES = [(3.5, 14.0), (36.5, 14.0), (3.5, 50.5), (36.5, 50.5)]
REF_AT = {"U1": (10.3, 41.6), "U2": (27.2, 41.6), "U3": (26.8, 6.9), "U4": (29.2, 15.9), "U5": (8.6, 17.7),
          "U6": (19.2, 21.6), "JP1": (30.1, 35.6)}  # other parts have no room for a printed reference
# (text, u, v, size, side the text ends on: 0 centred, 1 right)
LABELS = [
    ("USB", 13, 49.5, 1.0, 0), ("POWER", 30.2, 47.7, 0.8, 0), ("SWD", 28.5, 25.6, 0.8, 0),
    ("UART", 37, 21.5, 0.8, 0), ("TX", 35.2, 24, 0.8, 1), ("RX", 35.2, 26.54, 0.8, 1),
    ("GND", 35.2, 29.08, 0.8, 1), ("3V0", 35.2, 31.62, 0.8, 1), ("CHARGER", 36.5, 34.1, 0.8, 0),
    ("5V", 34.0, 41.38, 0.8, 1), ("G", 34.0, 40.13, 0.8, 1), ("OUT", 34.0, 38.88, 0.8, 1),
    ("G", 34.0, 37.63, 0.8, 1), ("BAT", 28.3, 38, 0.8, 1), ("USB", 30.1, 45.7, 0.8, 0),
    ("STAT", 19.5, 26.4, 0.8, 0), ("REC", 36, 3.4, 0.8, 0), ("BLE", 4, 3.4, 0.8, 0),
    ("RESET", 21.8, 33.4, 0.8, 0), ("USER", 9, 33.4, 0.8, 0), ("VBUS", 19.3, 37.5, 0.8, 0),
    ("3V0", 20.9, 40.7, 0.8, 0), ("GND", 20.9, 43.7, 0.8, 0), ("VSYS", 34, 44.8, 0.8, 0),
    ("P1.08", 7.6, 6.5, 0.8, 0), ("P1.09", 7.6, 9.5, 0.8, 0),
    ("SISMO NODE", 6, 39.6, 0.9, 0), ("v0.3", 6, 41.2, 0.9, 0),
    ("X", 10.5, 27.0, 0.9, 0), ("Y", 5.6, 31.5, 0.9, 0),
]
# ADXL313 axes as mounted (datasheet Rev. D, figure 28; pin 1 is at the back left)
ARROWS = [((10.5, 31.5), (10.5, 28.0)), ((10.5, 31.5), (6.6, 31.5))]


def pt(u, v):
    return pcbnew.VECTOR2I_MM(OX + u, OY + v)


def blocks(text, key):
    """Every (key ...) block of an S-expression text, with nesting respected."""
    for m in re.finditer(r"\(%s[\s)]" % key, text):
        depth, i, quoted = 0, m.start(), False
        while True:
            c = text[i]
            if c == '"' and text[i - 1] != "\\":
                quoted = not quoted
            elif not quoted:
                depth += (c == "(") - (c == ")")
            i += 1
            if depth == 0:
                break
        yield text[m.start():i]


def first(text, key):
    m = re.search(r'\(%s "([^"]*)"' % key, text)
    return m[1] if m else ""


def main(netlist, out):
    net = open(netlist).read()
    board = pcbnew.CreateEmptyBoard()
    board.SetCopperLayerCount(4)
    ds = board.GetDesignSettings()
    ds.SetBoardThickness(pcbnew.FromMM(1.6))
    ds.SetAuxOrigin(pt(0, L))
    for layer, name in ((pcbnew.In1_Cu, "GND"), (pcbnew.In2_Cu, "PWR")):
        board.SetLayerName(layer, name)
        board.SetLayerType(layer, pcbnew.LT_POWER)

    lib = net[net.index("(components"):net.index("(libparts")]
    for comp in blocks(lib, "comp"):
        ref, value, fpid = first(comp, "ref"), first(comp, "value"), first(comp, "footprint")
        nick, name = fpid.split(":")
        fp = pcbnew.FootprintLoad("hardware/sismo_node/sismo.pretty" if nick == "sismo"
                                  else f"{STOCK}/{nick}.pretty", name)
        fp.SetFPID(pcbnew.LIB_ID(nick, name))
        fp.SetReference(ref)
        fp.SetValue(value)
        sheet = re.search(r'\(sheetpath\s*\(names "([^"]*)"\)\s*\(tstamps "([^"]*)"', comp)
        own = re.findall(r'\(tstamps "([^"]*)"', comp)[-1]
        fp.SetPath(pcbnew.KIID_PATH(sheet[2] + own))
        fp.SetSheetname(sheet[1])
        fp.SetDNP('(name "dnp")' in comp)
        for f in ("Datasheet", "Description"):
            v = first(comp, f.lower())
            if fp.HasField(f):
                fp.SetField(f, "" if f == "Description" else v)
        for fld in re.finditer(r'\(field\s*\(name "([^"]*)"\)\s*(?:"([^"]*)")?\)', comp):
            if fld[1] not in ("Footprint", "Datasheet", "Description"):
                fp.SetField(fld[1], fld[2] or "")
                fp.GetField(fld[1]).SetVisible(False)
        if ref.startswith("TP"):
            fp.SetAttributes(fp.GetAttributes() & ~pcbnew.FP_EXCLUDE_FROM_BOM)
        u, v, rot = PLACE[ref]
        board.Add(fp)
        fp.SetPosition(pt(u, v))
        fp.SetOrientationDegrees(rot)
        fp.Value().SetVisible(False)
        r = fp.Reference()
        r.SetTextSize(pcbnew.VECTOR2I_MM(0.8, 0.8))
        r.SetTextThickness(pcbnew.FromMM(0.12))
        if ref in REF_AT:
            r.SetPosition(pt(*REF_AT[ref]))
            r.SetTextAngleDegrees(0)
            r.SetKeepUpright(True)
        else:
            r.SetVisible(False)

    for n in blocks(net[net.index("(nets"):], "net"):
        item = pcbnew.NETINFO_ITEM(board, first(n, "name"))
        board.Add(item)
        for ref, num in re.findall(r'\(ref "([^"]*)"\)\s*\(pin "([^"]*)"', n):
            for pad in board.FindFootprintByReference(ref).Pads():
                if pad.GetNumber() == num:
                    pad.SetNet(item)

    for i, (u, v) in enumerate(HOLES, 1):
        h = pcbnew.FootprintLoad(f"{STOCK}/MountingHole.pretty", "MountingHole_3.2mm_M3")
        h.SetFPID(pcbnew.LIB_ID("MountingHole", "MountingHole_3.2mm_M3"))
        h.SetReference(f"H{i}")
        h.Reference().SetVisible(False)
        h.SetAttributes(pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_POS_FILES | pcbnew.FP_EXCLUDE_FROM_BOM)
        board.Add(h)
        h.SetPosition(pt(u, v))

    outline = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_RECT)
    outline.SetStart(pt(0, 0))
    outline.SetEnd(pt(W, L))
    outline.SetCornerRadius(pcbnew.FromMM(R))
    outline.SetLayer(pcbnew.Edge_Cuts)
    outline.SetWidth(pcbnew.FromMM(0.1))
    board.Add(outline)

    # u-blox UBX-20027617, figure 11: no copper under the antenna, on any layer.
    def keepout(name, pts, layers, tracks=True):
        z = pcbnew.ZONE(board)
        z.SetIsRuleArea(True)
        z.SetZoneName(name)
        z.SetDoNotAllowZoneFills(True)
        z.SetDoNotAllowTracks(tracks)
        z.SetDoNotAllowVias(True)
        z.SetDoNotAllowPads(False)
        z.SetDoNotAllowFootprints(False)
        z.SetLayerSet(layers)
        poly = z.Outline()
        poly.NewOutline()
        for u, v in pts:
            poly.Append(pt(u, v))
        board.Add(z)

    allcu = pcbnew.LSET.AllCuMask(4)
    keepout("Antenna", [(15.9, 3.35), (24.1, 3.35), (24.1, 0.95), (23.0, 0.95), (23.0, 0), (17.0, 0),
                        (17.0, 0.95), (15.9, 0.95)], allcu)

    for text, u, v, size, right in LABELS:
        s = pcbnew.PCB_TEXT(board)
        s.SetText(text)
        s.SetLayer(pcbnew.F_SilkS)
        s.SetTextSize(pcbnew.VECTOR2I_MM(size, size))
        s.SetTextThickness(pcbnew.FromMM(0.12))
        s.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_RIGHT if right else pcbnew.GR_TEXT_H_ALIGN_CENTER)
        s.SetPosition(pt(u, v))
        board.Add(s)

    def silk(a, b):
        s = pcbnew.PCB_SHAPE(board, pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(pt(*a))
        s.SetEnd(pt(*b))
        s.SetLayer(pcbnew.F_SilkS)
        s.SetWidth(pcbnew.FromMM(0.15))
        board.Add(s)

    for (a, b), (c, d) in ARROWS:
        silk((a, b), (c, d))
        dx, dy = (c > a) - (c < a), (d > b) - (d < b)
        for side in (-0.4, 0.4):
            silk((c, d), (c - 0.7 * dx + side * dy, d - 0.7 * dy + side * dx))
    pcbnew.SaveBoard(out, board)


main(*sys.argv[1:3])
