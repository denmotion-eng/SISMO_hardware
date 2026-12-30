# Node enclosure (rough draft)

> **Draft: do not print for use yet.** The magnet neck and the battery with its cable
> are still guesses. IP67 is a goal, not proven. Have someone qualified check the case before it is used on a car.

| Path | What it is |
|---|---|
| `enclosure_assembly.step` | The whole assembly with the routed board v0.3, for any CAD program |
| `print_draft/sismo_fit_test_P1S.3mf` | Bambu Studio project for a fit test, all six parts on two plates |
| `print_draft/` | STL files of the printed parts, in millimetres: base, lid, bridge, gasket, plug, and `node_dummy` |
| `source/` | Source text of the 3D model, one file per part; `main.asm.txt` puts them together |

- Exported on 2026-12-30 from the [3D model](https://claude.ai/artifact/ThJWkeKCCh8i3RkGGPiNwW) (private).
  The model is the reference: these are copies, so export them again after a change there.
- The STL files are in their drawn position, not turned for printing. Print the lid and the plug upside down.
- Base, lid and bridge: ASA or PETG. Gasket and plug: TPU 95A.
- U3, U4 and U7 on the board are simple blocks. Cables are not drawn.

Dimensions, fit check and open points: [docs/enclosure.md](../docs/enclosure.md).

## Fit test on the P1S

- Plate 1, PETG: base, lid, battery bridge, dummy node board. About 4 h, 130 g.
- Plate 2, TPU 95A: gasket and plug. About 25 min, 4 g. Feed soft TPU from the external spool, not the AMS.
- 0.4 mm nozzle, Textured PEI plate, no supports. Parts already lie the right way.
- Sliced without errors in Bambu Studio 2.9.2. Not printed yet.
- The dummy board has the outline, holes and tall parts of the v0.3 board. It leaves out the small parts and the
  solder pins that reach 1.4 mm below the board.
- The magnet holes use a guessed neck size. This print is for checking the fit, not for the car.
