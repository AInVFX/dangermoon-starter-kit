# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "opencv-python-headless"]
# [tool.uv]
# no-build = true
# ///
"""Step 0, only for your own toy. It takes one picture out of your video, so that you can draw an outline on it.

    uv run step0_take_a_picture.py footage/my_video.mp4 1.5          the picture at 1.5 seconds

Your video has to be in the folder footage. The picture goes into the folder out."""
import os
import sys
from pathlib import Path

import cv2

os.chdir(Path(__file__).resolve().parent)        # all names below are inside the folder of the kit

if len(sys.argv) != 3:
    raise SystemExit(__doc__)
video = Path("footage") / Path(sys.argv[1]).name
moment = float(sys.argv[2].replace(",", "."))
if not video.exists():
    there = [f.name for f in sorted(Path("footage").iterdir()) if f.suffix != ".json"]
    raise SystemExit(f"{video.as_posix()} is not there. In the folder footage I see: {', '.join(there)}")

clip = cv2.VideoCapture(str(video))
clip.set(cv2.CAP_PROP_POS_FRAMES, round(moment * clip.get(cv2.CAP_PROP_FPS)))
ok, picture = clip.read()
if not ok:
    raise SystemExit(f"There is no picture at {moment:g} seconds in {video.as_posix()}. Try a smaller number.")

# The name of the picture holds the name of the video and the second. draw_outline.html reads them from it.
Path("out").mkdir(exist_ok=True)
name = f"out/to_draw_on__{video.name}__{moment:g}.jpg"
cv2.imwrite(name, picture, [cv2.IMWRITE_JPEG_QUALITY, 95])
print(name)
print("Now double-click on draw_outline.html, and open this picture there.")
