# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "opencv-python-headless", "imageio-ffmpeg"]
# [tool.uv]
# no-build = true
# ///
"""Step 2. Put the characters on the Moon, and make them move.

    uv run step2_on_the_moon.py              draws the whole shot: out/shot.mp4
    uv run step2_on_the_moon.py 2.1          draws one picture, at 2.1 seconds: out/picture.jpg

What makes it look right is small: a shadow under the feet, the light of the place on the figure,
and the same sharpness everywhere. Switch them off one by one (SHADOW, LIGHT, SOFT) and look."""
import math
import os
import subprocess
import sys
from pathlib import Path

import cv2
import imageio_ffmpeg
import numpy as np

import shot

os.chdir(Path(__file__).resolve().parent)        # all names below are inside the folder of the kit
OUT = Path("out")
W, H = shot.WIDTH, shot.HEIGHT
SHADOW, LIGHT, SOFT = True, True, True


def dark_corners():
    y, x = np.mgrid[-1:1:H * 1j, -1:1:W * 1j].astype(np.float32)
    return (1 - 0.34 * np.clip(x * x * 0.7 + y * y * 0.5, 0, 1) ** 1.4)[..., None]


CORNERS = dark_corners()


def smooth(v):
    """From 0 to 1, with a soft start and a soft end."""
    v = max(0.0, min(1.0, v))
    return v * v * (3 - 2 * v)


def load(path):
    """A picture with a transparent background. The colours are multiplied with it once, so that layers add up well."""
    if not path.exists():
        raise SystemExit(f"{path.as_posix()} is missing. Run step 1 first:  uv run step1_cut_out.py")
    picture = cv2.imread(str(path), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
    picture[..., :3] *= picture[..., 3:]
    return picture


def fit(layer, tall):
    """A cut-out from a large video has many more points than the picture needs. Made smaller once, it looks softer."""
    k = 1.5 * tall * H / layer.shape[0]
    return layer if k >= 1 else cv2.resize(layer, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)


def place(canvas, layer, matrix, soft=0.0):
    """Puts a layer on the canvas. matrix: how it is moved, turned and scaled. Only the part it covers is drawn."""
    h, w = layer.shape[:2]
    corners = matrix @ np.array([[0, w, w, 0], [0, 0, h, h], [1, 1, 1, 1]])
    edge = 3 * soft + 2
    x0, y0 = np.maximum(np.floor(corners.min(1) - edge), 0).astype(int)
    x1, y1 = np.minimum(np.ceil(corners.max(1) + edge), [W, H]).astype(int)
    if x1 <= x0 or y1 <= y0:
        return
    shifted = matrix - np.float32([[0, 0, x0], [0, 0, y0]])
    moved = cv2.warpAffine(layer, shifted, (int(x1 - x0), int(y1 - y0)), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    if soft:
        moved = cv2.GaussianBlur(moved, (0, 0), soft)
    part = canvas[y0:y1, x0:x1]
    part *= 1 - moved[..., 3:]
    part += moved[..., :3]


def standing(layer, x, feet, tall, turn=0.0, squash=1.0):
    """The matrix for a figure: its feet at x, feet (0..1), its height tall (0..1), leaning by some degrees."""
    h, w = layer.shape[:2]
    k = tall * H / h
    a = math.radians(turn)
    left = np.array([[k * math.cos(a) / squash, -k * math.sin(a) * squash],
                     [k * math.sin(a) / squash, k * math.cos(a) * squash]])
    goal = np.array([x * W, feet * H])
    return np.hstack([left, (goal - left @ [w / 2, h])[:, None]]).astype(np.float32)


def make_sky():
    """Dark violet, a soft cloud of light, and stars."""
    random = np.random.default_rng(7)
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    cloud = np.exp(-(((x - W * 0.68) / (W * 0.30)) ** 2 + ((y - H * 0.18) / (H * 0.30)) ** 2))
    sky = np.array([0.075, 0.022, 0.035], np.float32) + cloud[..., None] * np.array([0.20, 0.035, 0.11], np.float32)
    for _ in range(260):
        sx, sy = random.random() * W, random.random() * H * 0.62
        cv2.circle(sky, (int(sx * 8), int(sy * 8)), int(random.uniform(0.7, 2.0) * 8),
                   (float(random.uniform(0.4, 1)),) * 3, -1, cv2.LINE_AA, 3)
    return sky


def make_brick():
    """The red brick: a real one from Blender (pictures/brick.png), or the one you made yourself (out/brick.png)."""
    own = OUT / "brick.png"
    if not own.exists():
        return load(Path("pictures/brick.png"))
    print("   with your own brick: out/brick.png")
    brick = load(own)
    ys, xs = np.nonzero(brick[..., 3] > 0.05)                       # take the empty border away, so that it stands on the ground
    return brick[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def hop(time, moments, long=0.30, high=0.045):
    """How high a figure is, in parts of the picture, and how it leans. It moves shot.POSES times a second."""
    time = math.floor(time * shot.POSES + 1e-6) / shot.POSES
    up, lean = 0.0, 0.0
    for number, start in enumerate(moments):
        u = (time - start) / long
        if 0 <= u <= 1:
            up = max(up, high * 4 * u * (1 - u))
            lean = (5 if number % 2 == 0 else -5) * math.sin(u * math.pi)
    return up, lean


def draw(time, sky, earth, ground, brick, figures):
    """One picture of the shot."""
    canvas = sky.copy()
    push = 1 + 0.07 * smooth(time / shot.LENGTH)                    # the camera moves in, slowly

    # The Earth is far away: it hardly moves. The ground is near: it moves with the camera.
    size = 0.20 * H / earth.shape[0]
    place(canvas, earth, np.float32([[size, 0, W * 0.15], [0, size, H * (0.18 - 0.02 * (push - 1) / 0.07)]]))
    k = push * W / ground.shape[1] * 1.12
    place(canvas, ground, np.float32([[k, 0, W / 2 - k * ground.shape[1] / 2],
                                      [0, k, H * 0.62 - k * ground.shape[0] * 0.50]]), 1.2 if SOFT else 0)

    def on_screen(x, y):                                            # where a point is after the camera move
        return 0.5 + (x - 0.5) * push, 0.62 + (y - 0.62) * push

    things = []                                                     # who stands where, the farthest first
    for name, figure in figures.items():
        c = shot.CHARACTERS[name]
        moments = [t for who, t in shot.HOPS if who == name]
        up, lean = hop(time, moments)
        up2, lean2 = hop(time, [shot.EVERYBODY_JUMPS], 0.42, 0.085)
        things.append((c["feet"], figure, c["x"], c["tall"], max(up, up2), lean + lean2, 1.0))
    fall = (shot.BRICK_LANDS - time) / 0.45
    if fall < 1:
        after = max(0.0, time - shot.BRICK_LANDS)
        up = 1.1 * max(0, fall) ** 1.0 if fall > 0 else 0.03 * abs(math.sin(after * 14)) * math.exp(-after * 9)
        turn = 60 * max(0, fall) + 4 * math.sin(after * 30) * math.exp(-after * 10)
        things.append((shot.BRICK_FEET, brick, shot.BRICK_X, 0.13, up, turn, 1.0))

    for feet, figure, x, tall, up, lean, squash in sorted(things, key=lambda t: t[0]):
        sx, sy = on_screen(x, feet)
        size = tall * push
        if SHADOW:
            # The shadow of the sun: the same figure, black, lying on the ground to the right, because the sun
            # of this Moon is on the left. The higher the figure, the farther away and the softer its shadow.
            black = np.zeros_like(figure)
            black[..., 3] = figure[..., 3] * 0.62
            m = standing(figure, sx + up * 0.9, sy, size, lean)
            h, w = figure.shape[:2]
            foot = m @ [w / 2, h, 1]
            lie = np.array([[1, -1.15], [0, 0.20]])                 # upright becomes flat and long
            flat = np.hstack([lie @ m[:, :2], (foot - lie @ m[:, :2] @ [w / 2, h])[:, None]]).astype(np.float32)
            place(canvas, black, flat, 5 + 60 * up)
            # and a small dark spot exactly under the feet: without it, everybody floats
            spot = np.zeros((H // 4, W // 4), np.float32)
            wide = size * H / h * w * 0.40 / 4
            cv2.ellipse(spot, (int(sx * W / 4), int((sy - 0.004) * H / 4)), (int(wide), int(wide * 0.20)), 0, 0, 360, 1, -1)
            spot = cv2.resize(cv2.GaussianBlur(spot, (0, 0), 3 + 40 * up), (W, H))
            canvas *= 1 - (0.75 * math.exp(-up * 22) * spot)[..., None]
        lit = figure
        if LIGHT:
            # The light of the place: a little darker and bluer, brighter on the left, where the sun is
            h, w = figure.shape[:2]
            side = np.linspace(1.34, 0.88, w, dtype=np.float32)[None, :, None]
            lit = figure.copy()
            lit[..., :3] *= side * np.array([1.05, 0.96, 0.92], np.float32)
        place(canvas, lit, standing(figure, sx, sy - up, size, lean), 0.8 if SOFT else 0)

    # The film look: a soft glow, dark corners, fine grain, and black strips above and below
    glow = cv2.GaussianBlur(cv2.resize(np.clip(canvas - 0.62, 0, 1), (W // 4, H // 4)), (0, 0), 9)
    canvas += 0.45 * cv2.resize(glow, (W, H))
    canvas *= CORNERS
    grain = np.random.default_rng(int(time * shot.FPS)).normal(0, 0.011, (H // 2, W // 2, 1)).astype(np.float32)
    canvas += cv2.resize(grain, (W, H))[..., None]
    strip = round((H - W / 2.39) / 2)
    canvas[:strip] = canvas[H - strip:] = 0
    fade = smooth(time / 0.35) * smooth((shot.LENGTH - time) / 0.45)
    return (np.clip(canvas * fade, 0, 1) * 255).astype(np.uint8)


def main():
    figures = {name: fit(load(OUT / f"{name}.png"), c["tall"]) for name, c in shot.CHARACTERS.items()}
    parts = (make_sky(), load(Path("pictures/earth.png")), load(Path("pictures/moon_ground.png")), make_brick(), figures)
    if len(sys.argv) > 1:
        cv2.imwrite(str(OUT / "picture.jpg"), draw(float(sys.argv[1].replace(",", ".")), *parts))
        print("out/picture.jpg")
        return
    try:
        (OUT / "shot.mp4").unlink(missing_ok=True)
    except PermissionError:
        raise SystemExit("out/shot.mp4 is open in another program. Close it, and run this step again.")
    ffmpeg = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
                               "-s", f"{W}x{H}", "-r", str(shot.FPS), "-i", "-", "-c:v", "libx264", "-crf", "17",
                               "-pix_fmt", "yuv420p", str(OUT / "shot.mp4")], stdin=subprocess.PIPE)
    total = round(shot.LENGTH * shot.FPS)
    for number in range(total):
        picture = draw(number / shot.FPS, *parts)
        ffmpeg.stdin.write(cv2.cvtColor(picture, cv2.COLOR_BGR2RGB).tobytes())
        print(f"\r   picture {number + 1} of {total}", end="", flush=True)
    ffmpeg.stdin.close()
    ffmpeg.wait()
    print("\nout/shot.mp4")


if __name__ == "__main__":
    main()
