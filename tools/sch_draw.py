"""Small helper to write KiCad 10 schematic sheets from Python.

Only used to make the first version of a sheet. Once a sheet has been edited in KiCad, do not
regenerate it. KICAD_SYMBOLS must point to a copy of KiCad's symbols folder.
"""
import copy
import math
import os
import re
import uuid

NS = uuid.uuid5(uuid.NAMESPACE_URL, "sismo/schematic")
ROOT = "6f0c1f2e-5b0a-4c53-9a1e-51570de00001"
LOCAL = "hardware/sismo_node/sismo.kicad_sym"


def parse(text):
    stack = [[]]
    for t in re.findall(r'"(?:[^"\\]|\\.)*"|[()]|[^\s()]+', text):
        if t == "(":
            stack.append([])
        elif t == ")":
            x = stack.pop()
            stack[-1].append(x)
        else:
            stack[-1].append(t)
    return stack[0][0]


def dump(x):
    return "(" + " ".join(dump(i) if isinstance(i, list) else i for i in x) + ")"


def sub(x, key):
    return [i for i in x if isinstance(i, list) and i[0] == key]


def lib_symbol(lib, name):
    path = LOCAL if lib == "sismo" else f"{os.environ['KICAD_SYMBOLS']}/{lib}.kicad_sym"
    syms = {s[1].strip('"'): s for s in sub(parse(open(path).read()), "symbol")}
    s = copy.deepcopy(syms[name])
    if sub(s, "extends"):
        parent = sub(s, "extends")[0][1].strip('"')
        base = copy.deepcopy(syms[parent])
        own = {p[1]: p for p in sub(s, "property")}
        base = [own.pop(i[1], i) if isinstance(i, list) and i[0] == "property" else i for i in base]
        for u in sub(base, "symbol"):
            u[1] = u[1].replace(parent, name)
        s = base
    s[1] = f'"{lib}:{name}"'
    return s


class Sheet:
    def __init__(self, key, title, comment, page, oy=0):
        self.key, self.title, self.comment, self.page = key, title, comment, page
        self.uuid = str(uuid.uuid5(NS, key + "/file"))
        self.sheet_uuid = str(uuid.uuid5(NS, key + "/sheet"))
        self.path = f"/{ROOT}/{self.sheet_uuid}"
        self.libs, self.items, self.n, self.pwr = {}, [], 0, 0
        self.oy = oy  # vertical shift applied to everything when written

    def uid(self):
        self.n += 1
        return f'(uuid "{uuid.uuid5(NS, f"{self.key}/{self.n}")}")'

    def add(self, libid, ref, value, x, y, rot=0, mirror=False, fp="", fields=None,
            rpos=None, vpos=None, unit=1, hide_value=False, dnp=False):
        """Place a symbol and return {pin number: (x, y)}. rpos and vpos: (dx, dy, justify)."""
        if libid not in self.libs:
            self.libs[libid] = lib_symbol(*libid.split(":"))
        s = self.libs[libid]
        hidden_ref = ref.startswith("#")
        rpos, vpos = rpos or (2.54, -1.27, "left"), vpos or (2.54, 1.27, "left")
        # KiCad turns the text with the symbol; counter-rotate so that it reads horizontally
        ta = 90 if rot in (90, 270) else 0

        def prop(k, v, pos, hide):
            j = pos[2]
            if rot == 180 or mirror:
                j = {"left": "right", "right": "left"}.get(j, j)
            jj = "" if j == "center" else f" (justify {j})"
            return (f'(property "{k}" "{v}" (at {x + pos[0]:.2f} {y + self.oy + pos[1]:.2f} {ta})'
                    f'{" (hide yes)" if hide else ""} (effects (font (size 1.27 1.27)){jj}))')
        ds = next((p[2] for p in sub(s, "property") if p[1] == '"Datasheet"'), '""').strip('"')
        out = [f'(symbol (lib_id "{libid}") (at {x} {y + self.oy:.2f} {rot})', "(mirror y)" if mirror else "",
               f'(unit {unit}) (exclude_from_sim no) (in_bom {"no" if hidden_ref else "yes"}) '
               f'(on_board yes) (dnp {"yes" if dnp else "no"}) {self.uid()}',
               prop("Reference", ref, rpos, hidden_ref), prop("Value", value, vpos, hide_value),
               prop("Footprint", fp, (0, 0, "center"), True), prop("Datasheet", ds, (0, 0, "center"), True)]
        out += [prop(k, v, (0, 0, "center"), True) for k, v in (fields or {}).items()]
        pins = {}
        a = math.radians(rot)
        for u in sub(s, "symbol"):
            if int(u[1].strip('"').split("_")[-2]) not in (0, unit):
                continue
            for p in sub(u, "pin"):
                num = sub(p, "number")[0][1].strip('"')
                px, py = (float(v) for v in sub(p, "at")[0][1:3])
                qx, qy = px * math.cos(a) - py * math.sin(a), px * math.sin(a) + py * math.cos(a)
                if mirror:
                    qx = -qx
                pins[num] = (round(x + qx, 2), round(y - qy, 2))
                out.append(f'(pin "{num}" {self.uid()})')
        out.append(f'(instances (project "sismo_node" (path "{self.path}" (reference "{ref}") (unit {unit})))))')
        self.items.append(" ".join(out))
        return pins

    def power(self, name, x, y, down=False):
        self.pwr += 1
        ref = f"#{'FLG' if name == 'PWR_FLAG' else 'PWR'}{self.page:02d}{self.pwr:02d}"
        gnd = name == "GND"
        dy = 3.81 if gnd != down else -3.81
        self.add(f"power:{name}", ref, name, x, y, 180 if down else 0, rpos=(0, 0, "center"),
                 vpos=(0, dy, "center"))

    def wire(self, *pts):
        for a, b in zip(pts, pts[1:]):
            self.items.append(f'(wire (pts (xy {a[0]} {a[1] + self.oy:.2f}) (xy {b[0]} {b[1] + self.oy:.2f})) '
                              f'(stroke (width 0) (type default)) {self.uid()})')

    def junction(self, *pts):
        for x, y in pts:
            self.items.append(f'(junction (at {x} {y + self.oy:.2f}) (diameter 0) (color 0 0 0 0) {self.uid()})')

    def nc(self, *pts):
        for x, y in pts:
            self.items.append(f'(no_connect (at {x} {y + self.oy:.2f}) {self.uid()})')

    def label(self, name, x, y, left=False):
        self.items.append(f'(label "{name}" (at {x} {y + self.oy:.2f} {180 if left else 0}) (effects (font (size 1.27 1.27)) '
                          f'(justify {"right" if left else "left"} bottom)) {self.uid()})')

    def hlabel(self, name, shape, x, y, left=False):
        self.items.append(f'(hierarchical_label "{name}" (shape {shape}) (at {x} {y + self.oy:.2f} {180 if left else 0}) '
                          f'(effects (font (size 1.27 1.27)) (justify {"right" if left else "left"})) {self.uid()})')

    def text(self, s, x, y, size=1.27, bold=False):
        s = s.replace("\n", "\\n")
        self.items.append(f'(text "{s}" (exclude_from_sim no) (at {x} {y + self.oy:.2f} 0) (effects (font (size {size} {size})'
                          f'{" (bold yes)" if bold else ""}) (justify left top)) {self.uid()})')

    def box(self, x1, y1, x2, y2, title):
        self.items.append(f'(rectangle (start {x1} {y1 + self.oy:.2f}) (end {x2} {y2 + self.oy:.2f}) (stroke (width 0.15) (type dash)) '
                          f'(fill (type none)) {self.uid()})')
        self.text(title, x1 + 1.5, y1 + 1.5, 1.8, True)

    def save(self, path, rev, date, paper="A4"):
        libs = " ".join(dump(s) for s in self.libs.values())
        with open(path, "w") as f:
            f.write(f'(kicad_sch (version 20260306) (generator "eeschema") (generator_version "10.0")\n'
                    f'(uuid "{self.uuid}") (paper "{paper}")\n(title_block (title "{self.title}") (date "{date}") '
                    f'(rev "{rev}") (comment 1 "{self.comment}"))\n(lib_symbols {libs})\n'
                    + "\n".join(self.items) + "\n(embedded_fonts no))\n")
