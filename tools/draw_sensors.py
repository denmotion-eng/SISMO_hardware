"""Sensors sheet. Do not rerun once the sheet has been edited in KiCad."""
from sch_draw import Sheet

s = Sheet("sensors", "SISMO node - Sensors", "Accelerometer, temperature, optional humidity", 5)
R4, C4 = "Resistor_SMD:R_0402_1005Metric", "Capacitor_SMD:C_0402_1005Metric"
SIDE = dict(rpos=(2.54, -1.27, "left"), vpos=(2.54, 1.27, "left"))
ABOVE = dict(rpos=(0, -4.6, "center"), vpos=(0, -2.5, "center"))
BELOW = dict(rpos=(-2.8, 2.3, "center"), vpos=(2.6, 2.3, "center"))


def cap(ref, val, x, y, note, sym="Device:C", fp=C4, **kw):
    s.add(sym, ref, val, x, y + 3.81, fp=fp, fields={"Note": note}, **SIDE, **kw)
    s.power("GND", x, y + 7.62)


# ---- 1. Accelerometer ----
s.box(15.24, 12.7, 281.94, 96.52, "1. Accelerometer (SPI)")
u = s.add("sismo:ADXL313", "U5", "ADXL313", 152.4, 66.04, fp="Package_CSP:LFCSP-32-1EP_5x5mm_P0.5mm_EP3.6x3.6mm",
          fields={"MPN": "ADXL313WACPZ-RL7", "Manufacturer": "Analog Devices"},
          rpos=(0, -27.4, "center"), vpos=(0, -25.2, "center"))
VS, IO = 25.4, 38.1
s.power("+3V0", 53.34, VS)
s.wire((53.34, VS), (71.12, VS))
s.add("Device:R", "R20", "10R", 74.93, VS, 90, fp=R4, fields={"Note": "Supply filter; 100 ohm maximum"}, **ABOVE)
s.wire((78.74, VS), (129.54, VS), (129.54, u["5"][1]), u["5"])
s.label("ACC_VS", 80.5, VS)
cap("C10", "10uF 10V", 91.44, VS, "Tantalum, near pin 5", "Device:C_Polarized",
    "Capacitor_Tantalum_SMD:CP_EIA-3216-18_Kemet-A")
cap("C11", "100nF", 109.22, VS, "X7R, at pin 5")
s.power("PWR_FLAG", 121.92, VS)
s.wire((60.96, VS), (60.96, IO), (124.46, IO), (124.46, u["31"][1]), u["31"])
cap("C12", "100nF", 114.3, IO, "X7R, at pin 31")
s.junction((60.96, VS), (91.44, VS), (109.22, VS), (121.92, VS), (99.06, IO), (114.3, IO))
X0 = 45.72
for num, net in (("6", "ACC_CS"), ("26", "ACC_SCK"), ("24", "ACC_MOSI")):
    s.wire((X0, u[num][1]), u[num])
    s.hlabel(net, "input", X0, u[num][1], left=True)
cs = u["6"][1]
s.add("Device:R", "R21", "100k", 99.06, 45.72, fp=R4, **SIDE)
s.wire((99.06, IO), (99.06, 41.91))
s.wire((99.06, 49.53), (99.06, cs))
s.junction((99.06, cs))
do = u["23"][1]
s.add("Device:R", "R22", "33R", 121.92, do, 90, fp=R4, fields={"Note": "Damping, at pin 23"}, **BELOW)
s.wire((X0, do), (118.11, do))
s.wire((125.73, do), u["23"])
s.hlabel("ACC_MISO", "output", X0, do, left=True)
s.wire(u["20"], (195.58, u["20"][1]))
s.hlabel("ACC_INT1", "output", 195.58, u["20"][1])
s.nc(u["21"], u["2"], u["22"])
s.wire(u["1"], (180.34, u["1"][1]))
s.power("GND", 180.34, u["1"][1])
s.text("Pins 2, 7, 22 and all NC pins stay open,\nas the datasheet allows.\nINT2 is not used.", 205, 50)
s.text("PCB: next to a mounting screw, axes marked\non the board, away from the USB-C connector.", 205, 62)

# ---- 2. I2C sensors ----
s.box(15.24, 99.06, 121.92, 195.58, "2. Temperature and humidity (I2C)")
t = s.add("Sensor_Temperature:TMP1075DGK", "U6", "TMP1075DGKR", 88.9, 127, 0, True, fp="Package_SO:VSSOP-8_3x3mm_P0.65mm",
          fields={"MPN": "TMP1075DGKR", "Manufacturer": "Texas Instruments"},
          rpos=(-3, -9.4, "right"), vpos=(-3, -7.2, "right"))
h = s.add("Sensor_Humidity:SHT4x", "U7", "SHT40 (not fitted)", 88.9, 165.1,
          fp="Sensor_Humidity:Sensirion_DFN-4_1.5x1.5mm_P0.8mm_SHT4x_NoCentralPad",
          fields={"MPN": "SHT40-AD1B-R2", "Manufacturer": "Sensirion"},
          rpos=(-1, -9.6, "right"), vpos=(-1, -7.4, "right"), dnp=True)
sda, scl = t["1"][1], t["2"][1]
s.wire((40.64, sda), t["1"])
s.hlabel("I2C_SDA", "bidirectional", 40.64, sda, left=True)
s.wire((40.64, scl), t["2"])
s.hlabel("I2C_SCL", "input", 40.64, scl, left=True)
s.wire((50.8, sda), (50.8, h["1"][1]), h["1"])
s.wire((58.42, scl), (58.42, h["2"][1]), h["2"])
s.junction((50.8, sda), (58.42, scl))
s.nc(t["3"])
s.power("GND", *t["4"])
for n in "765":
    s.wire(t[n], (109.22, t[n][1]))
s.wire((109.22, t["7"][1]), (109.22, t["6"][1]), (109.22, t["5"][1]), (109.22, 132.08))
s.junction((109.22, t["6"][1]), (109.22, t["5"][1]))
s.power("GND", 109.22, 132.08)
s.wire(t["8"], (88.9, 109.22), (115.57, 109.22))
s.power("+3V0", 115.57, 109.22)
cap("C13", "100nF", 101.6, 109.22, "X7R, at pin 8")
s.junction((101.6, 109.22))
s.wire(h["3"], (91.44, 149.86), (115.57, 149.86))
s.power("+3V0", 115.57, 149.86)
cap("C14", "100nF", 101.6, 149.86, "X7R, at U7 pin 3; fit only with U7", dnp=True)
s.junction((101.6, 149.86))
s.power("GND", *h["4"])
s.text("Address 0x48", 64, 134)
s.text("Address 0x44", 64, 173)
s.text("Red cross: pads on the board, part not fitted.\nPull-ups R14 and R15 are on the processor sheet, at the module.", 19, 185)

# ---- 3. Functions ----
s.box(124.46, 99.06, 281.94, 162.56, "3. What each part does")
rows = (("U5", "Measures vibration on 3 axes, 3200 samples/s. INT1 = samples ready"),
        ("R20, C10, C11", "Filter the analog supply of U5, for lower measurement noise"),
        ("C12", "Digital supply of U5, taken before the filter"),
        ("R21", "Keeps U5 deselected while the node starts"),
        ("R22", "Damps the data line from U5; placed at U5 because U5 drives it"),
        ("R12, R13", "Damping for data in and clock: processor sheet, at the module"),
        ("U6", "Case temperature. A0 to A2 at GND set the address; ALERT not used"),
        ("U7, C14", "Optional humidity sensor, to detect a leak in the sealed case"))
for i, (sig, use) in enumerate(rows):
    s.text(sig, 128, 109 + i * 6)
    s.text(use, 150, 109 + i * 6)
s.save("hardware/sismo_node/sensors.kicad_sch", "0.1", "2026-12-29")
