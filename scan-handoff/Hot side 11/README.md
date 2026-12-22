# TurboExo · Hot side 11

Inspect.html opens offline. Drag to orbit, right-drag to pan and scroll to zoom. Select Turbo and move Explode to separate the stack, or use the component selector to inspect one part. Flow shows a schematic through the assembly. Scan compares the original merged crop (1,276,145 faces) at the current camera. Overlay adds it translucently. Evidence marks entire mixed-confidence components amber, even when particular regions have good scan support. Estimates hides those components. Explode resets when comparing with the scan.

Assembly.glb contains 18 named layers in metres (X,Z,−Y). Assembly.ply contains the same 512,098 triangles in registered scanner millimetres. Viewer overlays, braid shading and arrows are display features. The assembly is a packaging model with open sheets and overlapping component envelopes. No flow simulation, machining or clearance certification is implied.

## Head to downpipe

1. [BuyAParts manifold](https://www.ebay.com/itm/382735341362). Four reference ports from study 05 and visible casting bosses constrain the placement. Paired branches, passage shapes and underside are reconstructed. The [Custom Fab Shop inlet adapter](https://www.ebay.com/itm/135488910441) has a modeled 14 mm thickness between Y 249 and 263 mm. Bolt pattern, countersinks and rectangular-to-round transition are estimates.
2. The TD04L housing uses the axis from WRX study 09 and approximate radial profiles from aligned points. The turbine flange shares the modeled adapter pattern. The housing, bearing section and compressor are simplified envelopes. Reclocking, outlet plumbing, actuator, fasteners, wastegate and internals are incomplete. The flow line indicates sequence only.
3. The [five-bolt outlet](https://www.ebay.com/itm/404842812619) uses the registered combined-opening outline, three visible hardware centers and two inferred centers. See source/flange11/README.md for the assumed seat and 84.78 mm projected joint spacing. The seller's 91 mm overall callout may use different endpoints. Nominal 13 mm holes and 80 mm shoulder follow the listing. No scaling of the car scan was applied.
4. The [elbow and flex](https://www.ebay.com/itm/385528438105) retain the study 10 scan fit, 64.2 mm OD, 74 mm centerline radius and an estimated total flex envelope of 190 mm. The lower flange location is provisional. The model stops there.
5. Footwell, firewall, pedal fragments and heel plate retain study 10 registration. The upper return is mostly inferred. A gap remains where the panel junction is unknown. Sheet thickness, shielding, sensor hardware and operating motion are unresolved.

## Checks

The cast manifold, both adapters and clamp each pass a watertightness check. In the exported GLB the adapter and turbine share 366 coincident vertices. Each join from adapter to elbow, elbow to upper flex and upper flex to braid has 96 matching rim vertices within 0.001 mm. These checks validate digital alignment only. Source scripts require the original /tmp/revo18 workspace, other study data and scan caches. Previous studies are unchanged.
