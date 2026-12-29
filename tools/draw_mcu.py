"""Processor sheet. Do not rerun once the sheet has been edited in KiCad."""
from sch_draw import Sheet

s = Sheet("mcu", "SISMO node - Processor", "NORA-B106 (nRF5340), 32 kHz crystal, LEDs and buttons", 3)
R4, C4, C6, C8 = ("Resistor_SMD:R_0402_1005Metric", "Capacitor_SMD:C_0402_1005Metric",
                  "Capacitor_SMD:C_0603_1608Metric", "Capacitor_SMD:C_0805_2012Metric")
SIDE = dict(rpos=(2.54, -1.27, "left"), vpos=(2.54, 1.27, "left"))
ABOVE = dict(rpos=(0, -4.6, "center"), vpos=(0, -2.5, "center"))
LINE_UP = dict(rpos=(-2.8, -2, "center"), vpos=(2.6, -2, "center"))
NORA = dict(fp="sismo:u-blox_NORA-B106", fields={"MPN": "NORA-B106-00B", "Manufacturer": "u-blox"})
KMR = dict(fp="Button_Switch_SMD:SW_Push_1P1T_NO_CK_KMR2", fields={"MPN": "KMR221GLFS", "Manufacturer": "C&K"},
           rpos=(0, -5.6, "center"), vpos=(0, 2.6, "center"))


def cap(ref, val, x, y, fp, note):
    s.add("Device:C", ref, val, x, y + 3.81, fp=fp, fields={"Note": note}, **SIDE)
    s.power("GND", x, y + 7.62)


# ---- 1. Supply, USB, debug, clock ----
s.box(15.24, 15.24, 182.88, 121.92, "1. Supply, USB, debug and 32 kHz clock")
a = s.add("sismo:NORA-B106", "U3", "NORA-B106", 93.98, 71.12, unit=1,
          rpos=(0, -21.0, "center"), vpos=(0, -18.8, "center"), **NORA)
s.power("+3V0", 27.94, 35.56)
s.wire((27.94, 35.56), (68.58, 35.56), (68.58, 55.88), a["A7"])
cap("C6", "4.7uF 10V", 35.56, 35.56, C6, "X7R, near the VDD pads")
cap("C7", "100nF", 53.34, 35.56, C4, "X7R, close to the VDD pads")
s.wire((71.12, 55.88), (71.12, 58.42), a["A8"])
s.junction((35.56, 35.56), (53.34, 35.56), (71.12, 55.88))
# USB 5 V, filtered at the module
s.power("VBUS", 25.4, 60.96)
s.add("Device:R", "R3", "3.3R", 35.56, 60.96, 90, fp="Resistor_SMD:R_0603_1608Metric",
      fields={"Note": "Near the module, before C2"}, **ABOVE)
s.wire((25.4, 60.96), (31.75, 60.96))
s.wire((39.37, 60.96), a["B9"])
s.label("VBUS_MCU", 58.42, 60.96)
s.power("PWR_FLAG", 53.34, 60.96)
cap("C2", "4.7uF 16V", 45.72, 60.96, C8, "X7R, at the module's VBUS pad")
s.junction((45.72, 60.96), (53.34, 60.96))
for num, net in (("C9", "USB_DP"), ("D9", "USB_DM")):
    s.wire((72.39, a[num][1]), a[num])
    s.hlabel(net, "bidirectional", 72.39, a[num][1], left=True)
s.wire(a["A1"], (71.12, 73.66), (71.12, 76.2))
s.power("GND", 71.12, 76.2)
for num, net, shape in (("H2", "SWDIO", "bidirectional"), ("J2", "SWDCLK", "input")):
    s.wire(a[num], (116.84, a[num][1]))
    s.hlabel(net, shape, 116.84, a[num][1])
s.wire(a["J3"], (140.97, 60.96))
k = s.add("Switch:SW_Push", "SW2", "RESET", 154.94, 60.96, **KMR)
s.wire((140.97, 60.96), k["1"])
s.wire((140.97, 60.96), (140.97, 50.8), (146.05, 50.8))
s.junction((140.97, 60.96))
s.hlabel("RESET_N", "input", 146.05, 50.8)
s.wire(k["2"], (167.64, 60.96), (167.64, 63.5))
s.power("GND", 167.64, 63.5)
y = s.add("Device:Crystal", "Y1", "32.768kHz 9pF", 129.54, 69.85, 90, fp="Crystal:Crystal_SMD_3215-2Pin_3.2x1.5mm",
          fields={"MPN": "FC-135 9 pF 20 ppm", "Manufacturer": "Epson"}, rpos=(5, -1.27, "center"), vpos=(11, 1.27, "center"))
s.wire(a["C6"], y["2"])
s.wire(a["B6"], (119.38, 68.58), (119.38, 73.66), y["1"])
s.label("XL1", 114.3, 66.04)
s.label("XL2", 114.0, 68.58)
s.text("VDD = VDDH = 3.0 V: normal voltage mode. All 19 VSS pads go to GND (18 are stacked under A1).\n"
       "R3 and C2 stop the USB plug-in spike: the VBUS pin allows 5.8 V at most.\n"
       "Y1 needs no load capacitors: the nRF5340 has 9 pF inside (firmware: load-capacitance-picofarad = <9>).\n"
       "SW2 restarts the node.", 19, 100)

# ---- 2. Signals ----
s.box(185.42, 15.24, 406.4, 185.42, "2. Signals, LEDs and user button")
b = s.add("sismo:NORA-B106", "U3", "NORA-B106", 297.18, 60.96, unit=2,
          rpos=(0, -21.0, "center"), vpos=(0, -18.8, "center"), **NORA)
L, R = b["C5"][0], b["A4"][0]
used = set()


def y_of(num):
    used.add(num)
    return b[num][1]


# left side: battery voltage, filtered at the pin
yy = y_of("D8")
s.wire((L - 30.48, yy), (L, yy))
s.hlabel("VBAT_SENSE", "input", L - 30.48, yy, left=True)
cap("C4", "100nF", L - 15.24, yy, C4, "X7R, at the module's P0.04 pad")
s.junction((L - 15.24, yy))
for num, net, shape, ref in (("B3", "SWO", "output", None), ("D2", "FLASH_MOSI", "output", "R10"),
                             ("E2", "FLASH_MISO", "input", None), ("F1", "FLASH_SCK", "output", "R11"),
                             ("E1", "FLASH_CS", "output", None), ("A5", "UART_TX", "output", None),
                             ("C8", "UART_RX", "input", None)):
    yy = y_of(num)
    if ref:
        s.add("Device:R", ref, "33R", L - 13.97, yy, 90, fp=R4, fields={"Note": "Damping, at the module's pad"}, **LINE_UP)
        s.wire((L, yy), (L - 10.16, yy))
        s.wire((L - 17.78, yy), (L - 30.48, yy))
    else:
        s.wire((L, yy), (L - 30.48, yy))
    s.hlabel(net, shape, L - 30.48, yy, left=True)
# user button
yy = y_of("D7")
k = s.add("Switch:SW_Push", "SW3", "USER", 208.28, yy, **KMR)
s.wire((L, yy), k["2"])
s.label("BUTTON", 217, yy)
s.wire(k["1"], (198.12, yy), (198.12, yy + 2.54))
s.power("GND", 198.12, yy + 2.54)
s.text("For firmware, such as starting a recording", 218, yy + 1)
# LEDs
for num, dx, dy, d, r, colour, net, use in (
        ("J8", None, 0, "D1", "R7", "Green", "LED_STATUS", "STATUS: node is on and healthy"),
        ("H7", 10.16, 17.78, "D2", "R8", "Red", "LED_REC", "RECORDING: writing to flash"),
        ("H8", 5.08, 35.56, "D3", "R9", "Yellow", "LED_BLE", "BLUETOOTH: receiver connected")):
    yy = y_of(num)
    row = b["J8"][1] + dy
    led = s.add("Device:LED", d, colour, 238.76, row, 180, fp="LED_SMD:LED_0603_1608Metric",
                fields={"Note": "Forward voltage 2.1 V maximum; no blue, white or pure green"},
                rpos=(0, -4.6, "center"), vpos=(0, 3.0, "center"))
    if dx:
        s.wire((L, yy), (L - dx, yy), (L - dx, row), led["1"])
    else:
        s.wire((L, yy), led["1"])
    s.label(net, 246, row)
    s.add("Device:R", r, "2.4k", 222.25, row, 90, fp=R4, **ABOVE)
    s.wire(led["2"], (226.06, row))
    s.wire((218.44, row), (208.28, row))
    s.power("+3V0", 208.28, row)
    s.text(use, 206, row + 5.2)
s.text("LEDs light when the pin is low, about 0.5 mA each. Same pins as LED1, LED2, LED3 and button 1 of the nRF5340 DK.",
       206, 178)

# right side: I2C with pull-ups at the master
sda, scl = y_of("B4"), y_of("A3")
for ref, x, yy in (("R14", R + 17.78, sda), ("R15", R + 30.48, scl)):
    s.add("Device:R", ref, "4.7k", x, sda - 7.62, fp=R4, fields={"Note": "I2C pull-up, at the module"}, **SIDE)
    s.wire((x, sda - 3.81), (x, yy))
    s.junction((x, yy))
s.wire((R + 17.78, sda - 11.43), (R + 30.48, sda - 11.43))
s.power("+3V0", R + 17.78, sda - 11.43)
s.junction((R + 17.78, sda - 11.43))
for net, shape, yy in (("I2C_SDA", "bidirectional", sda), ("I2C_SCL", "output", scl)):
    s.wire((R, yy), (R + 45.72, yy))
    s.hlabel(net, shape, R + 45.72, yy)
yy = y_of("G4")
s.wire((R, yy), (R + 45.72, yy))
s.hlabel("ACC_INT1", "input", R + 45.72, yy)
# spare pins, straight to test pads
for num, ref, net in (("G5", "TP5", "SPARE1"), ("G7", "TP6", "SPARE2")):
    yy = y_of(num)
    s.add("Connector:TestPoint", ref, net, R + 15.24, yy, 270, fp="TestPoint:TestPoint_Pad_D1.5mm",
          rpos=(6.2, 0, "center"), vpos=(0, 0, "center"), hide_value=True)
    s.wire((R, yy), (R + 15.24, yy))
    s.label(net, R + 3.5, yy)
s.text("Free pins, for timing tests", R + 25, b["G5"][1] + 0.4)
# accelerometer SPI, fanned out to leave room for the damping resistors
cs, mosi, miso, sck = (y_of(n) for n in ("G8", "G9", "F8", "F9"))
s.wire((R, cs), (R + 5.08, cs), (R + 5.08, cs - 5.08), (R + 45.72, cs - 5.08))
s.hlabel("ACC_CS", "output", R + 45.72, cs - 5.08)
s.add("Device:R", "R12", "33R", R + 13.97, mosi, 90, fp=R4, fields={"Note": "Damping, at the module's pad"}, **LINE_UP)
s.wire((R, mosi), (R + 10.16, mosi))
s.wire((R + 17.78, mosi), (R + 45.72, mosi))
s.hlabel("ACC_MOSI", "output", R + 45.72, mosi)
s.wire((R, miso), (R + 45.72, miso))
s.hlabel("ACC_MISO", "input", R + 45.72, miso)
s.add("Device:R", "R13", "33R", R + 13.97, sck + 5.08, 90, fp=R4, fields={"Note": "Damping, at the module's pad"}, **LINE_UP)
s.wire((R, sck), (R + 5.08, sck), (R + 5.08, sck + 5.08), (R + 10.16, sck + 5.08))
s.wire((R + 17.78, sck + 5.08), (R + 45.72, sck + 5.08))
s.hlabel("ACC_SCK", "output", R + 45.72, sck + 5.08)
s.nc(*[p for n, p in b.items() if n not in used])

# ---- 3. Functions ----
s.box(15.24, 124.46, 182.88, 185.42, "3. What each signal group does")
rows = (("ACC_*", "Accelerometer (SPI, 3200 samples/s). INT1 = samples ready"),
        ("I2C_*", "Enclosure temperature, optional humidity sensor. R14, R15: pull-ups"),
        ("FLASH_*", "64 MB recording memory (standard SPI)"),
        ("USB_*, VBUS_MCU", "Download of recordings, USB cable detection"),
        ("VBAT_SENSE", "Half of the battery voltage (analog input), filtered by C4"),
        ("UART_*", "Text console for development"),
        ("SWDIO, SWDCLK, SWO", "Programming and debugging"),
        ("RESET_N", "Restart, from SW2 or the debugger"),
        ("BUTTON, LED_*", "User button and the three LEDs"),
        ("R10 to R13", "Damping resistors, placed at the module's driver pins"))
for i, (sig, use) in enumerate(rows):
    s.text(sig, 19, 134 + i * 4.6)
    s.text(use, 52, 134 + i * 4.6)
s.save("hardware/sismo_node/mcu.kicad_sch", "0.3", "2026-12-29", "A3")
