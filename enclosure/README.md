# Node enclosure (rough draft)

> **Draft: do not print for use yet.** The magnet neck, the battery with its cable and the charger board height
> are still guesses. IP67 is a goal, not proven. Have someone qualified check the case before it is used on a car.

| Path | What it is |
|---|---|
| `enclosure_assembly.step` | The whole assembly with the routed board v0.3, for any CAD program |
| `print_draft/` | STL files of the five printed parts, in millimetres: base, lid, bridge, gasket, plug |
| `source/` | Source text of the 3D model, one file per part; `main.asm.txt` puts them together |

- Exported on 2026-12-30 from the [3D model](https://claude.ai/artifact/ThJWkeKCCh8i3RkGGPiNwW) (private).
  The model is the reference: these are copies, so export them again after a change there.
- The STL files are in their drawn position, not turned for printing. Print the lid and the plug upside down.
- Base, lid and bridge: ASA or PETG. Gasket and plug: TPU 95A.
- U3, U4 and U7 on the board are simple blocks. Cables are not drawn.

Dimensions, fit check and open points: [docs/enclosure.md](../docs/enclosure.md).
