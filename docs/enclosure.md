# Node enclosure (Phase 4, rough draft, 2026-12-30)

3D model: <https://claude.ai/artifact/ThJWkeKCCh8i3RkGGPiNwW> (private to Denis)  
Copies of the files: [enclosure/](../enclosure/)

A two-part 3D-printed case: base and screwed lid, printed gasket, one soft plug over the USB-C and
the switch. The battery lies beside the node board, under a screwed bridge that carries the charger.
Three rubber-coated magnets and the tie-wrap slots are outside the gasket line.

- Overall: 130 x 90 x 41 mm with feet and magnets. Weight about 210 g (calculated).
- IP67 is the goal, not proven.

## Values for the PCB layout

Millimetres, seen from above, origin at the front left corner; the USB-C edge is the front.

| Item | Value |
|---|---|
| Outline | 40 wide x 54 deep, 1.6 thick, corner radius 3 |
| M3 holes, 3.2 diameter | (3.5, 3.5), (36.5, 3.5), (3.5, 40), (36.5, 40) |
| Clear area under each hole | 8 diameter |
| Two plain rests, no metal, 5 diameter | (3, 51), (37, 51) |
| USB-C | centre x = 13, face flush with the front edge |
| Slide switch | body centre x = 26.5, pin row 2.5 behind the front edge |
| Radio module | centre x = 20, antenna end on the back edge |
| ADXL313 | centre (7.2, 32.5), beside the hole at (3.5, 40); +X points to the back edge, +Y to the left |
| Tallest part above the board | 12 |
| Leads below the board | 3 |
| Light windows in the lid, 6 diameter | Bluetooth (4, 49), recording (36, 49), status (19.5, 25.4) |

## Fit check with the routed board v0.3 (2026-12-30)

The model now holds the board as exported from KiCad, with its real parts (U3, U4 and U7 are simple blocks).
Nothing collides. Smallest gaps, calculated from the models, in mm:

| Between | Gap |
|---|---|
| Header pins and lid | 7.9 |
| Charger cable connector and bridge / charger board | 5.0 / 5.3 |
| Switch leads and the board's post | 1.7 |
| Switch lever and closed plug | 0.9 |
| Charger board (12.75 high, measured) and lid | 1.45 |
| Charger jack and the front bridge screw | 2.8 |

With the plug out, the lever's tip is 3.8 mm inside the outer face, and the USB-C mouth 7.5 mm inside.

## Guesses to replace with measurements

- Magnet neck: diameter (8 mm guessed) and thread depth
- Battery with its cable
- Charger jack and connector positions: from photos, to about 0.5 mm (the jack sticks out about 4 mm)

## Open points for the final case (Phase 7)

- The lid may bend 0.1 to 0.5 mm between screws (hand estimate) while the gasket is squeezed only 0.4 mm.
  Try 2 mm silicone cord first (it fits the same groove); stiffen the lid or add screws if it leaks.
- Filament: ASA (better with sun and heat) or PETG.
- Charger screws: 5 mm nylon. Their holes are blind, so they should not reach the battery below.
