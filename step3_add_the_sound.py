# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "imageio-ffmpeg"]
# [tool.uv]
# no-build = true
# ///
"""Step 3. Add the sound.

    uv run step3_add_the_sound.py

Every sound is made here, with a few lines of maths. There is no sound file to download.
It reads the moments in shot.py, the same list as the picture. The result is out/shot_with_sound.mp4.

Want your own voice in it? Record it with your phone, put the file in the folder footage, and name it voice
(voice.m4a, voice.mp3 and voice.wav all work). Then run this step again."""
import os
import subprocess
import wave
from pathlib import Path

import imageio_ffmpeg
import numpy as np

import shot

os.chdir(Path(__file__).resolve().parent)        # all names below are inside the folder of the kit
OUT = Path("out")
RATE = 48000                 # a sound is 48,000 numbers in one second
random = np.random.default_rng(3)


def time_line(seconds):
    return np.arange(int(seconds * RATE)) / RATE


def tone(pitch, seconds, fade):
    """A tone that gets quieter. fade: how fast."""
    t = time_line(seconds)
    return np.sin(2 * np.pi * pitch * t) * np.exp(-t * fade)


def click():
    """Two bricks that touch: a very short noise, and the plastic that rings for a moment."""
    t = time_line(0.12)
    noise = random.normal(size=len(t)) * np.exp(-t * 420)
    return 0.7 * noise + 0.5 * tone(2350, 0.12, 95) + 0.4 * tone(3480, 0.12, 120)


def jump():
    """A hop: a tone that goes up."""
    t = time_line(0.16)
    pitch = 260 + 420 * t / 0.16
    return 0.45 * np.sin(2 * np.pi * np.cumsum(pitch) / RATE) * np.sin(np.pi * t / 0.16) ** 0.6


def whistle(seconds):
    """Something falls: a tone that goes down."""
    t = time_line(seconds)
    pitch = 1500 - 900 * (t / seconds) ** 1.4
    return 0.30 * np.sin(2 * np.pi * np.cumsum(pitch) / RATE) * (t / seconds) ** 0.7


def crash():
    """A big brick lands: a deep thump, and a lot of clicks."""
    t = time_line(0.7)
    thump = np.sin(2 * np.pi * np.cumsum(62 + 130 * np.exp(-t * 28)) / RATE) * np.exp(-t * 7)
    result = 1.3 * thump
    for _ in range(9):
        c, start = click(), int(random.uniform(0, 0.22) * RATE)
        result[start:start + len(c)] += 0.5 * c
    return result


def boop():
    """You know this one."""
    t = time_line(0.26)
    pitch = 415 + 150 * np.exp(-t * 34)
    return (np.sin(2 * np.pi * np.cumsum(pitch) / RATE)) * np.exp(-t * 15) * np.minimum(1, t / 0.004)


def string(pitch, seconds):
    """A plucked string: a short noise that runs round and round, and loses a little brightness each time."""
    length = int(RATE / pitch)
    ring = random.uniform(-1, 1, length)
    result = np.empty(int(seconds * RATE))
    for i in range(0, len(result), length):
        part = result[i:i + length]
        part[:] = ring[:len(part)]
        ring = 0.4985 * (ring + np.roll(ring, 1))
    return result * np.minimum(1, np.linspace(6, 0, len(result)))


def add(track, sound, moment, loud=1.0):
    start = int(max(0, moment) * RATE)
    if start >= len(track):
        return                                   # this moment comes after the end of the shot
    end = min(len(track), start + len(sound))
    track[start:end] += loud * sound[:end - start]


def main():
    film, result = OUT / "shot.mp4", OUT / "shot_with_sound.mp4"
    if not film.exists():
        raise SystemExit("out/shot.mp4 is missing. Run step 2 first:  uv run step2_on_the_moon.py")
    try:
        result.unlink(missing_ok=True)
    except PermissionError:
        raise SystemExit("out/shot_with_sound.mp4 is open in another program. Close it, and run this step again.")
    track = np.zeros(int(shot.LENGTH * RATE))

    # The music: eight notes on tiptoe, then a stop, because something falls from the sky
    note = {"D": 146.83, "F": 174.61, "A": 220.0, "Ab": 207.65, "C#": 138.59}
    for number, name in enumerate(["D", "A", "F", "D", "Ab", "A", "D", "C#", "D", "A"]):
        moment = 0.4 + number * 0.35
        if moment < shot.BRICK_LANDS - 0.4:
            add(track, string(note[name], 0.8), moment, 0.30)
    for number, name in enumerate(["D", "F", "A", "D"]):
        add(track, string(note[name] * (2 if number == 3 else 1), 1.6), shot.BRICK_LANDS + 1.4 + number * 0.12, 0.34)

    # The sound of the picture, at the moments of shot.py
    for who, moment in shot.HOPS:
        if who in shot.CHARACTERS:
            add(track, jump(), moment, 0.5 if who == "navy" else 0.6)
            add(track, click(), moment + 0.30, 0.8)
    add(track, whistle(0.45), shot.BRICK_LANDS - 0.45)
    add(track, crash(), shot.BRICK_LANDS, 0.9)
    add(track, jump(), shot.EVERYBODY_JUMPS, 0.7)
    add(track, click(), shot.EVERYBODY_JUMPS + 0.42)
    add(track, boop(), shot.BRICK_LANDS + 1.1, 0.8)

    # Your voice, if there is one
    voice = next((f for f in sorted(Path("footage").glob("voice.*"))), OUT / "voice.wav")
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    if voice.exists():
        print(f"   with your voice: {voice.as_posix()}")
        raw = subprocess.run([ffmpeg, "-v", "error", "-i", str(voice), "-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"],
                             capture_output=True, check=True).stdout
        speech = np.frombuffer(raw, np.float32)
        track *= 0.6
        add(track, speech / max(0.01, np.abs(speech).max()), 0.2)

    track *= 0.8 / max(0.8, np.abs(track).max())
    with wave.open(str(OUT / "sound.wav"), "wb") as file:
        file.setnchannels(1)
        file.setsampwidth(2)
        file.setframerate(RATE)
        file.writeframes((track * 32767).astype(np.int16).tobytes())
    subprocess.run([ffmpeg, "-v", "error", "-y", "-i", str(film), "-i", str(OUT / "sound.wav"), "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "192k", "-shortest", str(result)], check=True)
    print("out/shot_with_sound.mp4")


if __name__ == "__main__":
    main()
