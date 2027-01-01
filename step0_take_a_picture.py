# /// script
# dependencies = ["numpy", "opencv-python-headless"]
# ///
"""Step 0, only for your own film. Takes one picture out of a video, so that you can draw an outline on it.

    uv run step0_take_a_picture.py my_video.mp4 3.5        the picture at 3.5 seconds: out/to_draw_on.jpg

Then open draw_outline.html in your browser (a double click is enough), and load that picture."""
import sys
from pathlib import Path

import cv2

if len(sys.argv) != 3:
    raise SystemExit(__doc__)
video, moment = sys.argv[1], float(sys.argv[2])
clip = cv2.VideoCapture(video)
clip.set(cv2.CAP_PROP_POS_FRAMES, round(moment * clip.get(cv2.CAP_PROP_FPS)))
ok, picture = clip.read()
if not ok:
    raise SystemExit(f"No picture at {moment} seconds in {video}")
out = Path(__file__).resolve().parent / "out"
out.mkdir(exist_ok=True)
cv2.imwrite(str(out / "to_draw_on.jpg"), picture, [cv2.IMWRITE_JPEG_QUALITY, 95])
print("out/to_draw_on.jpg")
