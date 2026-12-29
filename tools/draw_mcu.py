"""First version of the processor sheet. Do not rerun once the sheet has been edited in KiCad."""
from sch_draw import Sheet

s = Sheet("mcu", "SISMO node - Processor", "NORA-B106 (nRF5340), 32 kHz crystal, reset, LED and button", 3)
R4, C4, C6 = ("Resistor_SMD:R_0402_1005Metric", "Capacitor_SMD:C_0402_1005Metric", "Capacitor_SMD:C_0603_1608Metric")
SIDE = dict(rpos=(2.54, -1.27, "left"), vpos=(2.54, 1.27, "left"))
ABOVE = dict(rpos=(0, -4.6, "center"), vpos=(0, -2.5, "center"))
NORA = dict(fp="sismo:u-blox_NORA-B106", fields={"MPN": "NORA-B106-00B", "Manufacturer": "u-blox"})


def cap(ref, val, x, y, fp, note):
    s.add("Device:C", ref, val, x, y + 3.81, fp=fp, fields={"Note": note}, **SIDE)
    s.power("GND", x, y + 7.62)


# ---- 1. Supply, USB, debug, clock ----
s.box(15.24, 15.24, 147.32, 104.14, "1. Supply, USB, debug and 32 kHz clock")
a = s.add("sismo:NORA-B106", "U3", "NORA-B106", 91.44, 63.5, unit=1,
          rpos=(0, -21.0, "center"), vpos=(0, -18.8, "center"), **NORA)
s.power("+3V0", 22.86, 48.26)
s.wire((22.86, 48.26), a["A7"])
cap("C6", "4.7uF 10V", 30.48, 48.26, C6, "X7R, near the VDD pads")
cap("C7", "100nF", 46.99, 48.26, C4, "X7R, close to the VDD pads")
s.wire((68.58, 48.26), (68.58, 50.8), a["A8"])
s.junction((30.48, 48.26), (46.99, 48.26), (68.58, 48.26))
s.wire((71.12, 53.34), a["B9"])
s.hlabel("VBUS_MCU", "input", 71.12, 53.34, left=True)
s.wire((71.12, 58.42), a["C9"])
s.hlabel("USB_DP", "bidirectional", 71.12, 58.42, left=True)
s.wire((71.12, 60.96), a["D9"])
s.hlabel("USB_DM", "bidirectional", 71.12, 60.96, left=True)
s.wire(a["A1"], (68.58, 66.04), (68.58, 68.58))
s.power("GND", 68.58, 68.58)
for num, net, shape in (("H2", "SWDIO", "bidirectional"), ("J2", "SWDCLK", "input"), ("J3", "RESET_N", "input")):
    s.wire(a[num], (114.3, a[num][1]))
    s.hlabel(net, shape, 114.3, a[num][1])
y = s.add("Device:Crystal", "Y1", "32.768kHz 9pF", 127, 62.23, 90, fp="Crystal:Crystal_SMD_3215-2Pin_3.2x1.5mm",
          fields={"MPN": "FC-135 9 pF 20 ppm", "Manufacturer": "Epson"}, rpos=(5, -1.27, "center"), vpos=(11, 1.27, "center"))
s.wire(a["C6"], y["2"])
s.wire(a["B6"], (116.84, 60.96), (116.84, 66.04), y["1"])
s.label("XL1", 111.76, 58.42)
s.label("XL2", 111.0, 60.96)
s.text("VDD = VDDH = 3.0 V: normal voltage mode.\\nAll VSS pads go to GND (18 stacked under A1).", 18, 84)
s.text("Y1: no load capacitors, use the nRF5340's internal 9 pF.\\nFirmware: load-capacitance-picofarad = <9>.", 18, 91)

# ---- 2. GPIO ----
s.box(149.86, 15.24, 281.94, 119.38, "2. Signals")
b = s.add("sismo:NORA-B106", "U3", "NORA-B106", 215.9, 45.72, unit=2,
          rpos=(0, -21.0, "center"), vpos=(0, -18.8, "center"), **NORA)
left = {"D8": ("VBAT_SENSE", "input"), "B3": ("SWO", "output"), "D2": ("FLASH_MOSI", "output"),
        "E2": ("FLASH_MISO", "input"), "F1": ("FLASH_SCK", "output"), "E1": ("FLASH_CS", "output"),
        "A5": ("UART_TX", "output"), "C8": ("UART_RX", "input")}
right = {"B4": ("I2C_SDA", "bidirectional"), "A3": ("I2C_SCL", "output"), "G4": ("ACC_INT1", "input"),
         "G8": ("ACC_CS", "output"), "G9": ("ACC_MOSI", "output"), "F8": ("ACC_MISO", "input"),
         "F9": ("ACC_SCK", "output")}
local = {"D7": "BUTTON", "J8": "LED_STATUS", "H7": "LED_REC", "H8": "LED_BLE", "H1": "SPARE1", "J9": "SPARE2"}
for num, (px, py) in b.items():
    if num in left:
        s.wire((px, py), (px - 5.08, py))
        s.hlabel(*left[num], px - 5.08, py, left=True)
    elif num in right:
        s.wire((px, py), (px + 5.08, py))
        s.hlabel(*right[num], px + 5.08, py)
    elif num in local:
        s.wire((px, py), (px - 25.4, py))
        s.label(local[num], px - 25.4, py)
    else:
        s.nc((px, py))

# ---- 3. LED, buttons ----
s.box(15.24, 106.68, 147.32, 193.04, "3. LEDs, buttons and spare pins")
LEDS = (("D1", "R7", "Green", "LED_STATUS", "STATUS: node is on and healthy"),
        ("D2", "R8", "Red", "LED_REC", "RECORDING: writing to flash"),
        ("D3", "R9", "Yellow", "LED_BLE", "BLUETOOTH: receiver connected"))
for i, (ref, res, colour, net, use) in enumerate(LEDS):
    y0 = 127 + i * 17.78
    s.power("+3V0", 22.86, y0)
    s.add("Device:R", res, "2.4k", 33.02, y0, 90, fp=R4, **ABOVE)
    s.wire((22.86, y0), (29.21, y0))
    d = s.add("Device:LED", ref, colour, 46.99, y0, 180, fp="LED_SMD:LED_0603_1608Metric",
              fields={"Note": "Forward voltage 2.1 V maximum; no blue, white or pure green"},
              rpos=(0, -4.6, "center"), vpos=(0, 3.0, "center"))
    s.wire((36.83, y0), d["2"])
    s.wire(d["1"], (55.88, y0))
    s.label(net, 55.88, y0)
    s.text(use, 22, y0 + 5.2)
KMR = "Button_Switch_SMD:SW_Push_1P1T_NO_CK_KMR2"
for ref, name, net, y0, use in (("SW2", "RESET", "RESET_N", 127, "Restarts the node"),
                                ("SW3", "USER", "BUTTON", 147.32, "For firmware, such as\\nstarting a recording")):
    k = s.add("Switch:SW_Push", ref, name, 104.14, y0, fp=KMR, fields={"MPN": "KMR221GLFS", "Manufacturer": "C&K"},
              rpos=(0, -5.6, "center"), vpos=(0, 2.6, "center"))
    s.wire((86.36, y0), k["1"])
    s.label(net, 86.36, y0)
    s.wire(k["2"], (114.3, y0), (114.3, y0 + 2.54))
    s.power("GND", 114.3, y0 + 2.54)
    s.text(use, 86, y0 + 5.2)
for ref, net, x in (("TP5", "SPARE1", 90.17), ("TP6", "SPARE2", 110.49)):
    s.add("Connector:TestPoint", ref, net, x, 172.72, fp="TestPoint:TestPoint_Pad_D1.5mm",
          rpos=(1.8, -3.4, "left"), vpos=(0, 0, "center"), hide_value=True)
    s.wire((x, 172.72), (x, 177.8))
    s.label(net, x, 177.8)
s.text("Free pins on test pads, for timing tests", 86, 181)
s.text("LEDs light when the pin is low, about 0.5 mA each.\\nSame pins as LED1, LED2 and LED3 of the nRF5340 DK.", 22, 182)

# ---- 4. Functions ----
s.box(149.86, 121.92, 281.94, 163.83, "4. What each signal group does")
rows = (("ACC_*", "Accelerometer (SPI, 3200 samples/s). INT1 = samples ready"),
        ("I2C_*", "Enclosure temperature, optional humidity sensor"),
        ("FLASH_*", "64 MB recording memory (standard SPI)"),
        ("USB_*, VBUS_MCU", "Download of recordings, USB cable detection"),
        ("VBAT_SENSE", "Half of the battery voltage (analog input)"),
        ("UART_*", "Text console for development"),
        ("SWDIO, SWDCLK, SWO", "Programming and debugging"),
        ("RESET_N", "Restart, from SW2 or the debugger"),
        ("BUTTON, LED_*", "User button and the three LEDs"))
for i, (sig, use) in enumerate(rows):
    s.text(sig, 153, 130.2 + i * 3.5)
    s.text(use, 183, 130.2 + i * 3.5)
s.save("hardware/sismo_node/mcu.kicad_sch", "0.2", "2026-12-29")
