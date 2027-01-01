# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "opencv-python-headless", "imageio-ffmpeg"]
# [tool.uv]
# no-build = true
# ///
"""Step 1. Cut the characters out of the footage.

    uv run step1_cut_out.py

It writes one picture with a transparent background for each character: out/navy.png and out/blue.png."""
import json
import os
from pathlib import Path

import cv2
import numpy as np

import shot

os.chdir(Path(__file__).resolve().parent)        # all names below are inside the folder of the kit
OUT = Path("out")
OUT.mkdir(exist_ok=True)
HOW_MANY = 11        # how many pictures are mixed into one
BIGGER = 2           # the result is twice as large as the footage


def read_pictures(video, moment, count):
    """Reads the pictures around one moment (in seconds) of a video."""
    clip = cv2.VideoCapture(video)
    fps = clip.get(cv2.CAP_PROP_FPS)
    last = int(clip.get(cv2.CAP_PROP_FRAME_COUNT)) - 1
    middle = min(last, round(moment * fps))
    first = max(0, min(middle - count // 2, last - count + 1))
    clip.set(cv2.CAP_PROP_POS_FRAMES, first)
    pictures = []
    for _ in range(count):
        ok, picture = clip.read()
        if ok:
            pictures.append(picture)
    if not pictures:
        raise SystemExit(f"{video} cannot be read. Is it in the folder footage, and is its name right?")
    return pictures, min(len(pictures) - 1, middle - first)


def mix(pictures, middle, box):
    """Puts the pictures exactly on top of each other and mixes them. The noise goes away, the details stay."""
    x0, y0, x1, y1 = box
    grey = lambda p: cv2.GaussianBlur(cv2.cvtColor(p[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY), (0, 0), 1).astype(np.float32)
    goal = grey(pictures[middle])
    size = ((x1 - x0) * BIGGER, (y1 - y0) * BIGGER)
    total, used = np.zeros((size[1], size[0], 3), np.float32), 0
    for picture in pictures:
        move = np.eye(2, 3, dtype=np.float32)
        try:                                     # how did the phone move between the two pictures?
            stop = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 60, 1e-5)
            _, move = cv2.findTransformECC(goal, grey(picture), move, cv2.MOTION_AFFINE, stop, None, 5)
        except cv2.error:
            continue                             # this picture does not fit: leave it out
        move[:, :2] /= BIGGER
        part = cv2.warpAffine(picture[y0:y1, x0:x1], move, size, flags=cv2.INTER_CUBIC | cv2.WARP_INVERSE_MAP,
                              borderMode=cv2.BORDER_REPLICATE)
        total, used = total + part, used + 1
    print(f"   {used} pictures mixed into one")
    result = total / max(1, used)
    sharper = result + 0.8 * (result - cv2.GaussianBlur(result, (0, 0), 2.0))
    return np.clip(sharper, 0, 255).astype(np.uint8)


def find_edge(picture, points):
    """The outline is drawn by hand, so it is only almost right. The computer looks for the real edge close to it."""
    height, width = picture.shape[:2]
    shape = np.zeros((height, width), np.uint8)
    cv2.fillPoly(shape, [np.round(points).astype(np.int32)], 255)
    band = max(3, round(width * 0.018))
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (band, band))
    inside, around = cv2.erode(shape, kernel), cv2.dilate(shape, kernel)
    mask = np.full((height, width), cv2.GC_BGD, np.uint8)       # far away: background
    mask[around > 0] = cv2.GC_PR_BGD                            # just outside the outline: probably background
    mask[shape > 0] = cv2.GC_PR_FGD                             # just inside: probably the character
    mask[inside > 0] = cv2.GC_FGD                               # well inside: the character
    cv2.grabCut(picture, mask, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK)
    found = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    # keep the largest piece, smooth the edge, and go in a little, so that no background is left on it
    count, label, stats, _ = cv2.connectedComponentsWithStats(found)
    if count > 1:
        found = np.where(label == 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA]), 255, 0).astype(np.uint8)
    found = cv2.morphologyEx(found, cv2.MORPH_CLOSE, kernel)
    soft = cv2.GaussianBlur(found.astype(np.float32), (0, 0), 1.6)
    return np.clip((soft - 150) * 255 / 70, 0, 255).astype(np.uint8)


def remove_green(picture):
    """The green baseplate shines on the characters. There is nothing green on them, so green may never be
    stronger than red and blue. (If your own character is green, leave this step out.)"""
    blue, green, red = cv2.split(picture)
    return cv2.merge([blue, cv2.min(green, cv2.max(blue, red)), red])


def main():
    for name, character in shot.CHARACTERS.items():
        print(name)
        if not Path(character["outline"]).exists():
            raise SystemExit(f"{character['outline']} is missing. It belongs to {name!r} in shot.py.")
        outline = json.loads(Path(character["outline"]).read_text())
        video = outline.get("footage", shot.FOOTAGE)
        pictures, middle = read_pictures(video, outline["moment"], HOW_MANY)
        height, width = pictures[0].shape[:2]
        points = np.array(outline["points"]) * [width, height]      # from 0..1 to pixels
        border = 0.02 * width
        x0, y0 = np.maximum(points.min(0) - border, 0).astype(int)
        x1, y1 = np.minimum(points.max(0) + border, [width, height]).astype(int)
        picture = mix(pictures, middle, (x0, y0, x1, y1))
        alpha = find_edge(picture, (points - [x0, y0]) * BIGGER)
        if not character.get("is_green"):
            picture = remove_green(picture)
        ys, xs = np.nonzero(alpha > 20)
        cut = np.dstack([picture, alpha])[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
        cv2.imwrite(str(OUT / f"{name}.png"), cut)
        print(f"   out/{name}.png  {cut.shape[1]} x {cut.shape[0]}")


if __name__ == "__main__":
    main()
