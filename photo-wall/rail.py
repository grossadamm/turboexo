from rib import c76, c77, camera, p, intersect, folded_panel, np, least_squares

c78 = camera(
    p[[236, 234, 149, 233, 141, 179]],
    [[434, 40], [610, 96], [799, 151], [461, 129], [684, 522], [479, 545]],
)
cameras = [c77, c76, c78]
# Pixel traces at 900 by 675, measured along the upper rear and upper front corners.
traces = [
    [[258, 261, 345, 316], [314, 354, 431, 381], [380, 310, 581, 382]],
    [[267, 307, 362, 364], [328, 375, 444, 402], [400, 341, 592, 408]],
    [[280, 367, 383, 432], [336, 411, 456, 430], [400, 367, 592, 431]],
]
