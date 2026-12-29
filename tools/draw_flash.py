"""Flash sheet. Do not rerun once the sheet has been edited in KiCad."""
from sch_draw import Sheet

s = Sheet("flash", "SISMO node - Flash", "64 MB recording memory, standard SPI", 4)
R4, C4, C6 = ("Resistor_SMD:R_0402_1005Metric", "Capacitor_SMD:C_0402_1005Metric", "Capacitor_SMD:C_0603_1608Metric")
SIDE = dict(rpos=(2.54, -1.27, "left"), vpos=(2.54, 1.27, "left"))
BELOW = dict(rpos=(-2.8, 2.3, "center"), vpos=(2.6, 2.3, "center"))


def cap(ref, val, x, y, fp, note):
    s.add("Device:C", ref, val, x, y + 3.81, fp=fp, fields={"Note": note}, **SIDE)
    s.power("GND", x, y + 7.62)


s.box(15.24, 25.4, 281.94, 96.52, "1. Recording memory")
u = s.add("sismo:W25Q512JVEIQ", "U4", "W25Q512JVEIQ", 121.92, 71.12, fp="sismo:Winbond_WSON-8-1EP_8x6mm_P1.27mm_EP4.65x5.2mm",
          fields={"MPN": "W25Q512JVEIQ", "Manufacturer": "Winbond"}, rpos=(0, -11.6, "center"), vpos=(0, -9.4, "center"))
X0 = 50.8
for num, net in (("1", "FLASH_CS"), ("6", "FLASH_SCK"), ("5", "FLASH_MOSI")):
    s.wire((X0, u[num][1]), u[num])
    s.hlabel(net, "input", X0, u[num][1], left=True)
# chip select pull-up
cs = u["1"][1]
s.power("+3V0", 76.2, 54.61)
s.add("Device:R", "R16", "100k", 76.2, 58.42, fp=R4, **SIDE)
s.wire((76.2, 62.23), (76.2, cs))
s.junction((76.2, cs))
# data out, damped at the flash
do = u["2"][1]
s.add("Device:R", "R19", "33R", 91.44, do, 90, fp=R4, fields={"Note": "Damping, at the flash DO pad"}, **BELOW)
s.wire((X0, do), (87.63, do))
s.wire((95.25, do), u["2"])
s.hlabel("FLASH_MISO", "output", X0, do, left=True)
# supply
s.wire(u["8"], (144.78, u["8"][1]), (144.78, 50.8), (210.82, 50.8))
s.power("+3V0", 210.82, 50.8)
cap("C8", "100nF", 152.4, 50.8, C4, "X7R, at the VCC pad")
cap("C9", "1uF 25V", 167.64, 50.8, C6, "X7R, near the VCC pad")
for ref, x, num in (("R17", 185.42, "3"), ("R18", 198.12, "7")):
    s.add("Device:R", ref, "10k", x, 58.42, fp=R4, **SIDE)
    s.wire((x, 50.8), (x, 54.61))
    s.wire((x, 62.23), (x, u[num][1]), u[num])
    s.junction((x, 50.8))
s.junction((152.4, 50.8), (167.64, 50.8))
s.wire(u["4"], (144.78, u["4"][1]), (144.78, u["9"][1]), u["9"])
s.junction((144.78, u["9"][1]))
s.power("GND", 144.78, u["9"][1])

s.box(15.24, 99.06, 281.94, 157.48, "2. What each part does")
rows = (("U4", "64 MB memory for the recordings, on standard SPI (one data line each way)"),
        ("R16", "Keeps the flash deselected while the node starts, resets or is being programmed"),
        ("R17, R18", "Hold the two unused quad-SPI pins high, so they cannot pause or protect the memory"),
        ("R19", "Damps the data line from the flash; placed at the flash because the flash drives it"),
        ("R10, R11", "Damping for data in and clock: on the processor sheet, at the module's pins"),
        ("C8, C9", "Local supply for the current peaks while writing (25 mA maximum); C8 closest to the chip"),
        ("Centre pad", "No electrical function: tied to GND, with no open vias under it"))
for i, (sig, use) in enumerate(rows):
    s.text(sig, 19, 109 + i * 6)
    s.text(use, 45, 109 + i * 6)
s.save("hardware/sismo_node/flash.kicad_sch", "0.1", "2026-12-29")
