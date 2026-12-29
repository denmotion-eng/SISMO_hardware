"""Power sheet. Do not rerun once the sheet has been edited in KiCad."""
from sch_draw import Sheet

s = Sheet("power", "SISMO node - Power", "USB-C, charger link, power selector, on/off switch, 3.0 V regulator", 2)
R4, C4, C6 = ("Resistor_SMD:R_0402_1005Metric", "Capacitor_SMD:C_0402_1005Metric", "Capacitor_SMD:C_0603_1608Metric")
R6, C12 = "Resistor_SMD:R_0603_1608Metric", "Capacitor_SMD:C_1206_3216Metric"
ABOVE = dict(rpos=(0, -4.6, "center"), vpos=(0, -2.5, "center"))
SIDE = dict(rpos=(2.54, -1.27, "left"), vpos=(2.54, 1.27, "left"))


def cap(ref, val, x, y, fp, note):
    s.add("Device:C", ref, val, x, y + 3.81, fp=fp, fields={"Note": note}, **SIDE)
    s.power("GND", x, y + 7.62)


def tp(ref, net, x, y):
    s.add("Connector:TestPoint", ref, net, x, y, fp="TestPoint:TestPoint_Pad_D1.5mm",
          rpos=(1.8, -3.4, "left"), vpos=(0, 0, "center"), hide_value=True)


# ---- 1. USB-C ----
s.box(15.24, 20.32, 149.86, 99.06, "1. USB-C input")
j = s.add("Connector:USB_C_Receptacle_USB2.0_16P", "J1", "USB4105-GF-A", 45.72, 66.04,
          fp="Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal",
          fields={"MPN": "USB4105-GF-A", "Manufacturer": "GCT"},
          rpos=(-10.16, -21.6, "left"), vpos=(-10.16, -19.4, "left"))
s.add("Device:Polyfuse", "F1", "1.1A hold", 76.2, 50.8, 90, fp="Fuse:Fuse_1206_3216Metric",
      fields={"MPN": "1206L110SLYR", "Manufacturer": "Littelfuse"}, **ABOVE)
s.wire(j["A4"], (72.39, 50.8))
s.label("VBUS_IN", 61.6, 50.8)
# 5 V rail, then down to the charger cable and JP1
s.wire((80.01, 50.8), (142.24, 50.8), (142.24, 106.68), (48.26, 106.68), (48.26, 114.3), (40.64, 114.3))
cap("C1", "1uF 25V", 99.06, 50.8, C6, "X7R")
s.power("PWR_FLAG", 124.46, 50.8)
tp("TP1", "VBUS", 133.35, 50.8)
s.power("VBUS", 142.24, 50.8)
s.junction((99.06, 50.8), (114.3, 50.8), (124.46, 50.8), (133.35, 50.8), (142.24, 50.8))
s.add("Device:R", "R1", "5.1k", 69.85, 55.88, 90, fp=R4, rpos=(-2.6, -2, "center"), vpos=(2.2, -2, "center"),
      fields={"Note": "1%"})
s.add("Device:R", "R2", "5.1k", 82.55, 58.42, 90, fp=R4, rpos=(-2.6, 2, "center"), vpos=(2.2, 2, "center"),
      fields={"Note": "1%"})
s.wire(j["A5"], (66.04, 55.88))
s.wire(j["B5"], (78.74, 58.42))
s.wire((73.66, 55.88), (92.71, 55.88), (92.71, 58.42), (92.71, 59.69))
s.wire((86.36, 58.42), (92.71, 58.42))
s.junction((92.71, 58.42))
s.power("GND", 92.71, 59.69)
u = s.add("Power_Protection:USBLC6-2SC6", "U1", "USBLC6-2SC6", 114.3, 66.04, fp="Package_TO_SOT_SMD:SOT-23-6",
          fields={"MPN": "USBLC6-2SC6", "Manufacturer": "STMicroelectronics", "Note": "Place close to J1"},
          rpos=(2, 7.0, "left"), vpos=(2, 9.0, "left"))
s.wire(j["B7"], u["1"])
s.wire(j["A6"], u["3"])
s.wire(j["A7"], (63.5, 63.5), (63.5, 66.04))
s.wire(j["B6"], (63.5, 71.12), (63.5, 68.58))
s.junction((63.5, 66.04), (63.5, 68.58))
s.wire(u["5"], (114.3, 50.8))
s.power("GND", *u["2"])
s.wire(u["6"], (123.19, 66.04))
s.wire(u["4"], (123.19, 68.58))
s.hlabel("USB_DM", "bidirectional", 123.19, 66.04)
s.hlabel("USB_DP", "bidirectional", 123.19, 68.58)
s.nc(j["A8"], j["B8"])
s.power("PWR_FLAG", 25.4, 91.44)
s.wire((25.4, 91.44), (38.1, 91.44), (45.72, 91.44))
s.wire(j["SH"], (38.1, 91.44))
s.wire(j["A1"], (45.72, 91.44))
s.junction((38.1, 91.44), (45.72, 91.44))
s.power("GND", 45.72, 91.44)

# ---- 2. Charger ----
s.box(15.24, 101.6, 72.39, 158.75, "2. Adafruit 4755 cable")
c = s.add("Connector_Generic_MountingPin:Conn_01x04_MountingPin", "J2", "JST GH 4-pin", 35.56, 116.84, 0, True,
          fp="Connector_JST:JST_GH_SM04B-GHS-TB_1x04-1MP_P1.25mm_Horizontal",
          fields={"MPN": "SM04B-GHS-TB", "Manufacturer": "JST"}, rpos=(0, -7.2, "center"), vpos=(0, -5.1, "center"))
s.wire(c["2"], (44.45, 116.84), (44.45, 121.92), (44.45, 127))
s.wire(c["4"], (44.45, 121.92))
s.junction((44.45, 121.92))
s.power("GND", 44.45, 127)
s.power("GND", *c["MP"])
s.text("1: 5 V to the 4755 VBUS pad\\n2: GND\\n3: from the 4755 OUT\\n    (battery, or USB)\\n4: GND".replace("\\n", "\n"), 18, 138)

# ---- 3. Selector, switch, regulator ----
s.box(74.93, 101.6, 281.94, 158.75, "3. Power selector, switch and regulator")
jp = s.add("Jumper:Jumper_3_Bridged12", "JP1", "BAT / USB", 88.9, 114.3, 90,
           fp="Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical",
           rpos=(-6.5, -1.1, "center"), vpos=(-7.5, 1.1, "center"))
s.wire(c["3"], (62.23, 119.38), jp["1"])
s.label("VSYS", 68, 119.38)
tp("TP2", "VSYS", 62.23, 119.38)
s.junction((62.23, 119.38))
s.wire(jp["3"], (88.9, 106.68))
s.junction((88.9, 106.68))
sw = s.add("Switch:SW_SPDT", "SW1", "ON / OFF", 116.84, 114.3,
           fp="Button_Switch_THT:SW_Slide_SPDT_Angled_CK_OS102011MA1Q",
           fields={"MPN": "OS102011MA1QN1", "Manufacturer": "C&K"},
           rpos=(-1, 6.0, "center"), vpos=(-1, 8.0, "center"))
s.wire(jp["2"], sw["2"])
s.label("VIN_REG", 96.52, 114.3)
s.nc(sw["3"])
s.text("ON", 122.5, 108.8)
s.text("OFF", 123.5, 117.4)
s.wire(sw["1"], (129.54, 111.76), (129.54, 114.3), (170.18, 114.3))
s.label("VIN_REG_SW", 151, 114.3)
# battery voltage divider, straight on the switched supply
s.wire((139.7, 114.3), (139.7, 119.38))
s.add("Device:R", "R5", "1M 1%", 139.7, 123.19, fp=R4, **SIDE)
s.add("Device:R", "R6", "1M 1%", 139.7, 130.81, fp=R4, **SIDE)
s.power("GND", 139.7, 134.62)
s.wire((139.7, 127), (152.4, 127))
s.junction((139.7, 114.3), (139.7, 127))
s.hlabel("VBAT_SENSE", "output", 152.4, 127)
s.add("Device:R", "R4", "3.3R", 173.99, 114.3, 90, fp=R6, **ABOVE)
s.wire((177.8, 114.3), (209.55, 114.3))
s.label("VIN_LDO", 185.42, 114.3)
cap("C3", "22uF 16V", 182.88, 114.3, C12, "X7R or X5R, place at U2 pin 1; rides through switch bounce")
s.power("PWR_FLAG", 200.66, 114.3)
r = s.add("Regulator_Linear:TPS7A20xxxDBV", "U2", "TPS7A2030PDBVR", 217.17, 116.84,
          fp="Package_TO_SOT_SMD:SOT-23-5", fields={"MPN": "TPS7A2030PDBVR", "Manufacturer": "Texas Instruments"},
          rpos=(0, -8.0, "center"), vpos=(0, -6.0, "center"))
s.wire((205.74, 114.3), (205.74, 116.84), r["3"])
s.junction((182.88, 114.3), (200.66, 114.3), (205.74, 114.3))
s.power("GND", *r["2"])
s.wire(r["5"], (264.16, 114.3))
cap("C5", "4.7uF 10V", 234.95, 114.3, C6, "X7R, place at U2 pin 5")
tp("TP3", "+3V0", 251.46, 114.3)
s.junction((234.95, 114.3), (251.46, 114.3))
s.power("+3V0", 264.16, 114.3)
tp("TP4", "GND", 264.16, 137.16)
s.wire((264.16, 137.16), (264.16, 139.7))
s.power("GND", 264.16, 139.7)
s.text("JP1 1-2: battery or charger (normal; solder a link for driving). JP1 2-3: USB 5 V only (development).\n"
       "JP1 open: insert a current meter. Never bridge all three pins.", 78, 150.5)

# ---- 4. Functions ----
s.box(152.4, 20.32, 281.94, 99.06, "4. What each part does")
rows = (("F1", "Resettable fuse on USB 5 V"),
        ("R1, R2", "Ask the charger or PC for 5 V"),
        ("U1", "Protects the USB lines from static discharge"),
        ("J2", "Cable to the charger board: 5 V out, battery supply in"),
        ("JP1", "Selects battery / charger, or USB 5 V only"),
        ("SW1", "On/off. The battery still charges when off"),
        ("R5, R6", "Half of the battery voltage, for the processor.\nWith USB plugged in: charger output, not the battery"),
        ("R4", "Limits the inrush through SW1 and the USB plug-in spike"),
        ("C3", "Large, so a brief SW1 bounce does not reset the node"),
        ("U2, C5", "3.0 V supply for the whole node, 300 mA maximum"))
y = 31
for sig, use in rows:
    s.text(sig, 155.5, y)
    s.text(use, 172, y)
    y += 5 if "\n" not in use else 7.5
s.save("hardware/sismo_node/power.kicad_sch", "0.3", "2026-12-29")
