# Yellow guide check

Open RailAngles.html. IMG_3078 is the source of the annotated crop. The traced yellow guides were transferred to the 900 × 675 image using a similarity fit with 1,009 feature inliers. The lower guide runs from (21.78,251.97) to (247.73,292.01). Its angle is 10.05° down to the right. The projected centerline of the 16 mm model is 18.61°. The other views help trace the adjacent segment, but the loom and engine hide the junction. The guides are approximate, and these are image angles only.

The dashed extension holds the rail axis fixed beyond the Y 46 mm crop. It is a diagnostic. In the aligned point cloud there are zero returns within 25 mm of its axis over −150 < Y < 30 mm in the inspected crop, and zero inside the candidate upright box X 210–280, Y −190 to −50, Z −275 to −95 mm. Missing returns do not establish free space. No upright, bend or connection is asserted. Run anglecrop.py then angles.py after the normal rail study setup.

The original handoff archive's Cameras.json stores forward and up directions with length 0.001 rather than 1. Normalize each direction before use. The original viewer already normalizes the up vector and uses the forward vector as a look-at offset. Camera positions remain in metres.
