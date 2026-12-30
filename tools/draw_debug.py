"""Debug sheet. Do not rerun once the sheet has been edited in KiCad."""
from sch_draw import Sheet

s = Sheet("debug", "SISMO node - Debug", "Programming connector and serial console", 6)
R4 = "Resistor_SMD:R_0402_1005Metric"
UP = dict(rpos=(-2.8, -2, "center"), vpos=(2.6, -2, "center"))
DOWN = dict(rpos=(-2.8, 2.3, "center"), vpos=(2.6, 2.3, "center"))

s.box(15.24, 25.4, 142.24, 96.52, "1. Programming and debugging (SWD)")
j = s.add("Connector:Conn_ARM_JTAG_SWD_10", "J3", "SWD 2x5 1.27 mm", 96.52, 60.96, 0, True,
          fp="Connector_PinHeader_1.27mm:PinHeader_2x05_P1.27mm_Vertical_SMD",
          fields={"Note": "Mark pin 1 on the board"}, rpos=(13.5, -9, "left"), vpos=(13.5, -6.8, "left"))
for num, net, shape in (("10", "RESET_N", "output"), ("4", "SWDCLK", "output"), ("2", "SWDIO", "bidirectional"),
                        ("6", "SWO", "input")):
    s.wire((45.72, j[num][1]), j[num])
    s.hlabel(net, shape, 45.72, j[num][1], left=True)
s.nc(j["8"])
s.power("+3V0", *j["1"])
s.wire(j["3"], (j["3"][0], 78.74))
s.wire(j["9"], (j["9"][0], 78.74), (j["3"][0], 78.74))
s.junction((j["3"][0], 78.74))
s.power("GND", j["3"][0], 78.74)

s.box(144.78, 25.4, 281.94, 96.52, "2. Serial console (UART)")
c = s.add("Connector_Generic:Conn_01x04", "J4", "UART 1x4 2.54 mm", 220.98, 60.96,
          fp="Connector_PinHeader_2.54mm:PinHeader_1x04_P2.54mm_Vertical",
          fields={"Note": "Print TX, RX, GND and 3V0 OUT on the board"}, rpos=(2.5, -1.1, "left"), vpos=(2.5, 1.1, "left"))
for num, ref, net, shape, pos, x in (("1", "R23", "UART_TX", "input", UP, 200.66), ("2", "R24", "UART_RX", "output", DOWN, 187.96)):
    yy = c[num][1]
    s.add("Device:R", ref, "1k", x, yy, 90, fp=R4, fields={"Note": "At the connector"}, **pos)
    s.wire((172.72, yy), (x - 3.81, yy))
    s.wire((x + 3.81, yy), c[num])
    s.hlabel(net, shape, 172.72, yy, left=True)
s.wire(c["3"], (203.2, c["3"][1]), (203.2, 66.04))
s.power("GND", 203.2, 66.04)
s.wire(c["4"], (210.82, c["4"][1]), (210.82, 68.58))
s.power("+3V0", 210.82, 68.58, down=True)
s.text("TX = out of the node, RX = into the node.\nDirect: USB to serial adapter with 3.3 V or 3.0 V signals, never 5 V.\n"
       "Other voltages: use a voltage translator, with its node side on pin 4 (3.0 V).", 150, 82)

s.box(15.24, 99.06, 281.94, 157.48, "3. What each part does")
rows = (("J3", "Standard 10-pin ARM connector: programs and debugs both cores of the nRF5340"),
        ("J3 with the DK", "Flat cable to \"Debug out\" (P19) of the nRF5340 DK. Pin 3 at GND makes the DK program this board"),
        ("J3 supply", "Pin 1 only tells the debugger the signal voltage. The node must be on, from its battery or USB"),
        ("J4", "Text console at the bench, for messages from the firmware"),
        ("J4 pin 4", "3.0 V output for a voltage translator. Never connect a supply to it, such as the adapter's VCC"),
        ("R23, R24", "Protect the node and the adapter: wrong wiring, or one of them powered off"),
        ("Both", "Inside the case, for the bench only. Unplug before closing the lid"))
for i, (sig, use) in enumerate(rows):
    s.text(sig, 19, 109 + i * 6)
    s.text(use.replace('"', "'"), 52, 109 + i * 6)
s.save("hardware/sismo_node/debug.kicad_sch", "0.2", "2026-12-30")
