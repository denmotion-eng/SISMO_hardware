"""First version of the power sheet. Do not rerun once the sheet has been edited in KiCad."""
from sch_draw import Sheet

s = Sheet("power", "SISMO node - Power", "USB-C, charger link, power selector, on/off switch, 3.0 V regulator", 2, oy=-29.21)
R4, C4, C6, C8 = ("Resistor_SMD:R_0402_1005Metric", "Capacitor_SMD:C_0402_1005Metric",
                  "Capacitor_SMD:C_0603_1608Metric", "Capacitor_SMD:C_0805_2012Metric")
R6 = "Resistor_SMD:R_0603_1608Metric"
ABOVE = dict(rpos=(0, -4.6, "center"), vpos=(0, -2.5, "center"))
BELOW = dict(rpos=(0, 2.5, "center"), vpos=(0, 4.6, "center"))
SIDE = dict(rpos=(2.54, -1.27, "left"), vpos=(2.54, 1.27, "left"))


def cap(ref, val, x, y, fp, note):
    s.add("Device:C", ref, val, x, y + 3.81, fp=fp, fields={"Note": note}, **SIDE)
    s.power("GND", x, y + 7.62)


# ---- 1. USB-C ----
s.box(20.32, 45.72, 134.62, 114.3, "1. USB-C input")
j = s.add("Connector:USB_C_Receptacle_USB2.0_16P", "J1", "USB4105-GF-A", 45.72, 81.28,
          fp="Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal",
          fields={"MPN": "USB4105-GF-A", "Manufacturer": "GCT"},
          rpos=(-10.16, -21.6, "left"), vpos=(-10.16, -19.4, "left"))
f = s.add("Device:Polyfuse", "F1", "1.1A hold", 73.66, 66.04, 90, fp="Fuse:Fuse_1206_3216Metric",
          fields={"MPN": "1206L110SLYR", "Manufacturer": "Littelfuse"}, **ABOVE)
s.wire(j["A4"], (69.85, 66.04))
s.label("VBUS_IN", 61.6, 66.04)
s.wire((77.47, 66.04), (120.65, 66.04))
cap("C1", "1uF 25V", 99.06, 66.04, C6, "X7R")
s.junction((99.06, 66.04), (111.76, 66.04))
s.power("PWR_FLAG", 111.76, 66.04)
s.power("VBUS", 120.65, 66.04)
s.add("Device:R", "R1", "5.1k", 69.85, 71.12, 90, fp=R4, rpos=(-2.6, -2, "center"), vpos=(2.2, -2, "center"),
      fields={"Note": "1%"})
s.add("Device:R", "R2", "5.1k", 82.55, 73.66, 90, fp=R4, rpos=(-2.6, 2, "center"), vpos=(2.2, 2, "center"),
      fields={"Note": "1%"})
s.wire(j["A5"], (66.04, 71.12))
s.label("CC1", 61.6, 71.12)
s.wire(j["B5"], (78.74, 73.66))
s.label("CC2", 61.6, 73.66)
s.wire((73.66, 71.12), (92.71, 71.12), (92.71, 73.66), (92.71, 74.93))
s.wire((86.36, 73.66), (92.71, 73.66))
s.junction((92.71, 73.66))
s.power("GND", 92.71, 74.93)
u = s.add("Power_Protection:USBLC6-2SC6", "U1", "USBLC6-2SC6", 107.95, 83.82, fp="Package_TO_SOT_SMD:SOT-23-6",
          fields={"MPN": "USBLC6-2SC6", "Manufacturer": "STMicroelectronics"},
          rpos=(2, 7.0, "left"), vpos=(2, 9.0, "left"))
s.wire(j["B7"], (95.25, 81.28), (95.25, 83.82), u["1"])
s.wire(j["A6"], (90.17, 83.82), (90.17, 86.36), u["3"])
s.wire(j["A7"], (63.5, 78.74), (63.5, 81.28))
s.wire(j["B6"], (63.5, 86.36), (63.5, 83.82))
s.junction((63.5, 81.28), (63.5, 83.82))
s.label("USB_CON_DM", 68.58, 81.28)
s.label("USB_CON_DP", 68.58, 83.82)
s.power("VBUS", *u["5"])
s.power("GND", *u["2"])
s.wire(u["6"], (119.38, 83.82))
s.wire(u["4"], (119.38, 86.36))
s.hlabel("USB_DM", "bidirectional", 119.38, 83.82)
s.hlabel("USB_DP", "bidirectional", 119.38, 86.36)
s.nc(j["A8"], j["B8"])
s.wire(j["SH"], (38.1, 106.68), (45.72, 106.68))
s.wire(j["A1"], (45.72, 106.68))
s.junction((45.72, 106.68))
s.power("GND", 45.72, 106.68)
s.power("PWR_FLAG", 27.94, 106.68)
s.wire((27.94, 106.68), (38.1, 106.68))
s.junction((38.1, 106.68))

# ---- 2. nRF VBUS ----
s.box(139.7, 45.72, 276.86, 76.2, "2. USB 5 V for the nRF5340 (USB supply and detection)")
s.power("VBUS", 149.86, 60.96)
s.add("Device:R", "R3", "3.3R", 160.02, 60.96, 90, fp=R6, **ABOVE)
s.wire((149.86, 60.96), (156.21, 60.96))
s.wire((163.83, 60.96), (193.04, 60.96))
cap("C2", "4.7uF 16V", 172.72, 60.96, C8, "X7R, place at the NORA-B106 VBUS pad")
s.power("PWR_FLAG", 187.96, 60.96)
s.junction((172.72, 60.96), (187.96, 60.96))
s.hlabel("VBUS_MCU", "output", 193.04, 60.96)
s.text("R3 stops the voltage spike when the cable is plugged in.\nThe pin's absolute maximum is 5.8 V.", 212, 55)

# ---- 3. Battery voltage ----
s.box(139.7, 78.74, 276.86, 114.3, "3. Battery voltage measurement (half of the supply)")
s.wire((146.05, 88.9), (160.02, 88.9))
s.label("VIN_REG_SW", 146.05, 88.9)
s.add("Device:R", "R5", "1M 1%", 160.02, 92.71, fp=R4, **SIDE)
s.add("Device:R", "R6", "1M 1%", 160.02, 100.33, fp=R4, **SIDE)
s.power("GND", 160.02, 104.14)
s.wire((160.02, 96.52), (193.04, 96.52))
cap("C4", "100nF", 177.8, 96.52, C4, "X7R")
s.junction((160.02, 96.52), (177.8, 96.52))
s.hlabel("VBAT_SENSE", "output", 193.04, 96.52)
s.text("Taken after the switch, so it draws nothing when off.\nJP1 1-2, USB unplugged: battery voltage.\n"
       "USB plugged in: charger output, not the battery.", 212, 90)

# ---- 4. Charger ----
s.box(20.32, 116.84, 86.36, 175.26, "4. Cable to the Adafruit 4755")
c = s.add("Connector_Generic_MountingPin:Conn_01x04_MountingPin", "J2", "JST GH 4-pin", 66.04, 139.7,
          fp="Connector_JST:JST_GH_SM04B-GHS-TB_1x04-1MP_P1.25mm_Horizontal",
          fields={"MPN": "SM04B-GHS-TB", "Manufacturer": "JST"}, rpos=(0, -7.4, "center"), vpos=(0, -5.3, "center"))
s.wire(c["1"], (52.07, 137.16), (52.07, 133.35))
s.power("VBUS", 52.07, 133.35)
s.wire(c["2"], (44.45, 139.7), (44.45, 144.78), (44.45, 149.86))
s.wire(c["4"], (44.45, 144.78))
s.junction((44.45, 144.78))
s.power("GND", 44.45, 149.86)
s.wire(c["3"], (52.07, 142.24))
s.label("VSYS", 52.07, 142.24)
s.power("GND", *c["MP"])
s.text("1: 5 V to 4755 VBUS pad\n2: GND\n3: from 4755 OUT (battery or USB)\n4: GND", 23, 159)

# ---- 5. Selector, switch, regulator ----
s.box(88.9, 116.84, 276.86, 175.26, "5. Power selector, on/off switch and 3.0 V regulator")
jp = s.add("Jumper:Jumper_3_Bridged12", "JP1", "BAT / USB", 111.76, 129.54,
           fp="Connector_PinHeader_2.54mm:PinHeader_1x03_P2.54mm_Vertical",
           rpos=(0, -5.8, "center"), vpos=(0, -3.7, "center"))
s.wire((97.79, 129.54), jp["1"])
s.label("VSYS", 97.79, 129.54)
s.wire(jp["3"], (124.46, 129.54))
s.power("VBUS", 124.46, 129.54)
sw = s.add("Switch:SW_SPDT", "SW1", "ON / OFF", 142.24, 137.16,
           fp="Button_Switch_THT:SW_Slide_SPDT_Angled_CK_OS102011MA1Q",
           fields={"MPN": "OS102011MA1QN1", "Manufacturer": "C&K"},
           rpos=(0, -7.0, "center"), vpos=(0, -5.0, "center"))
s.wire(jp["2"], (111.76, 137.16), sw["2"])
s.label("VIN_REG", 114.3, 137.16)
s.nc(sw["3"])
s.text("ON", 148.5, 131.9)
s.text("OFF", 149, 140.2)
s.wire(sw["1"], (154.94, 134.62), (154.94, 137.16), (175.26, 137.16))
s.label("VIN_REG_SW", 156.21, 137.16)
s.add("Device:R", "R4", "3.3R", 179.07, 137.16, 90, fp=R6, **ABOVE)
s.wire((182.88, 137.16), (205.74, 137.16))
s.label("VIN_LDO", 183.5, 137.16)
cap("C3", "22uF 16V", 187.96, 137.16, "Capacitor_SMD:C_1206_3216Metric",
    "X7R or X5R, place at U2 pin 1; rides through switch bounce")
s.power("PWR_FLAG", 196.85, 137.16)
s.wire((201.93, 137.16), (201.93, 139.7), (205.74, 139.7))
s.junction((187.96, 137.16), (196.85, 137.16), (201.93, 137.16))
r = s.add("Regulator_Linear:TPS7A20xxxDBV", "U2", "TPS7A2030PDBVR", 213.36, 139.7,
          fp="Package_TO_SOT_SMD:SOT-23-5", fields={"MPN": "TPS7A2030PDBVR", "Manufacturer": "Texas Instruments"},
          rpos=(0, -8.0, "center"), vpos=(0, -6.0, "center"))
s.power("GND", *r["2"])
s.wire(r["5"], (246.38, 137.16))
cap("C5", "4.7uF 10V", 231.14, 137.16, C6, "X7R, place at U2 pin 5")
s.junction((231.14, 137.16))
s.power("+3V0", 246.38, 137.16)
s.text("R4 limits the inrush through SW1 and the USB plug-in spike.\nC3 is large so that a brief contact bounce does not reset the node.", 91.5, 153)
for i, (ref, net) in enumerate((("TP1", "VBUS"), ("TP2", "VSYS"), ("TP3", "+3V0"), ("TP4", "GND"))):
    x = 220.98 + i * 13.97
    s.add("Connector:TestPoint", ref, net, x, 160.02, fp="TestPoint:TestPoint_Pad_D1.5mm",
          rpos=(1.8, -3.4, "left"), vpos=(0, 0, "center"), hide_value=True)
    s.wire((x, 160.02), (x, 163.83))
    if net == "VSYS":
        s.label(net, x, 163.83)
    else:
        s.power(net, x, 163.83, down=net != "GND")
s.text("JP1 1-2: battery / charger (normal, solder a link for driving)     JP1 2-3: USB 5 V only (development)\n"
       "JP1 open: insert a current meter     Never bridge all three pins.", 91.5, 168.6)
s.save("hardware/sismo_node/power.kicad_sch", "0.2", "2026-12-29")

# ---- Root sheet ----
root = Sheet("root", "", "", 1)
sheet_pins = [("VBUS_MCU", "output"), ("VBAT_SENSE", "output"), ("USB_DP", "bidirectional"), ("USB_DM", "bidirectional")]
x0, y0, w, h = 50.8, 50.8, 45.72, 30.48
eff = "(effects (font (size 1.27 1.27))"
p = " ".join(f'(pin "{n}" {t} (at {x0 + w} {y0 + 7.62 + i * 5.08} 0) {root.uid()} {eff} (justify right)))'
             for i, (n, t) in enumerate(sheet_pins))
with open("hardware/sismo_node/sismo_node.kicad_sch", "w") as fh:
    fh.write(f'''(kicad_sch (version 20260306) (generator "eeschema") (generator_version "10.0")
(uuid "6f0c1f2e-5b0a-4c53-9a1e-51570de00001") (paper "A4")
(title_block (title "SISMO wheel sensor node") (date "2026-12-29") (rev "0.1") (comment 1 "Overview; more sheets to come"))
(lib_symbols)
(sheet (at {x0} {y0}) (size {w} {h}) (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)
(stroke (width 0.1524) (type solid)) (fill (color 0 0 0 0)) (uuid "{s.sheet_uuid}")
(property "Sheetname" "Power" (at {x0} {y0 - 0.7} 0) {eff} (justify left bottom)))
(property "Sheetfile" "power.kicad_sch" (at {x0} {y0 + h + 0.6} 0) {eff} (justify left top)))
{p}
(instances (project "sismo_node" (path "/6f0c1f2e-5b0a-4c53-9a1e-51570de00001" (page "2")))))
(sheet_instances (path "/" (page "1")))
(embedded_fonts no))
''')
