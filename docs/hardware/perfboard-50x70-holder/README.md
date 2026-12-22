# 50 × 70 mm perfboard holder

Print `perfboard-50x70-holder.stl` at 100%, units millimetres, flat base on the bed. The STL contains one holder, not the PCB. Overall size is 60 × 96 × 12.5 mm. No support is intended; the small underside nut-pocket roofs require short bridges. Starting slicer settings: 0.2 mm layers, 4 walls, 5 top/bottom layers, 25% infill. Material must suit the actual mounting temperature; this has not been qualified for vehicle heat or vibration.

## Board and hardware

Designed for the common 50 × 70 × 1.6 mm perfboard with 18 × 24 holes, labels 01–18 and A–X. Four 6 mm diameter corner posts support the board at 12.5 mm above the bottom, leaving 9.5 mm clear above the 3 mm base. All sides and the top stay open for connectors. The base protects underside wiring but is not an enclosure.

- Board mounting centres: 46.4 × 66 mm.
- Board fasteners: four M2 × 14 mm machine screws and four standard M2 nuts. Use low-profile heads; check nearby copper clearance. Do not substitute M3 screws through the PCB holes.
- Holder screw passages: 2.6 mm diameter, allowing a little positional tolerance.
- M2 nut pockets: underside, 4.4 mm across flats, 1.8 mm deep. Insert nuts before mounting the holder. Snug the screws without bending the board; verify screw ends do not project below the base on the actual hardware.
- Four external mounting ears: 3.4 mm holes on a 40 × 86 mm rectangle. Choose M3 mounting hardware length for the mounting surface.

The particular user's mounting holes and solder clearances have not been physically measured. Check the first print against the PCB before tightening. Posts must contact clear corner areas, and underside wires must not be pinched. This holder does not establish that the earlier 30 × 22-hole circuit diagram fits this smaller board.

## Evidence

- Adafruit product 4786: 5 × 7 cm, 18 × 24 holes, 2 mm mounting-hole diameter, 66 × approximately 46.4 mm mounting-hole centres: https://www.adafruit.com/product/4786
- Addicore AD253: 70 × 50 × 1.6 mm, 432 holes: https://www.addicore.com/collections/perfboards-breakouts/products/5-x-7cm-perfboard-double-sided-and-through-hole-plated
- Exact A–X / 01–18 marking match: https://store.easyware.id/produk/pcb-lubang-double-side-5x7-cm-perfboard-hijau-pth-matrix-board-2-54mm-18x24-lubang-untuk-prototipe-rangkaian/

## Validation and regeneration

`validation.json` records mesh dimensions, volume and connectivity. The generated mesh is checked for watertightness, consistent winding, positive volume and exactly one connected solid. No physical test print has been made.

Run `generate.py` with Python packages trimesh, manifold3d, numpy and networkx to regenerate the STL. All CAD dimensions in the source are millimetres.
