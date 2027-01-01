# DangerMoon starter kit

Make one shot of a brick film, from phone footage to the finished picture with sound. This page takes you there, step by step. You do not need to know how to code: you copy a few lines, and you look at what happens.

![The shot that you will make: two astronauts on the Moon, and a red brick that falls from the sky](docs/shot.webp)

The footage is from **DangerMoon**, three short brick films by [Log Cabin Studio](https://www.youtube.com/@logcabinstudio), with visual effects by [AInVFX](https://ainvfx.com). Watch [the making-of on YouTube](https://youtu.be/-aI8sbrfI9k) to see how we made them. Watch the films: [episode 1](https://www.youtube.com/watch?v=7RoMvxcX8fo) and [episode 2](https://www.youtube.com/watch?v=Ck2DS7DJGQs).

**You need:** a computer with Windows, macOS or Linux, about 1 GB of free space, and the internet for the first run. A simple laptop is enough, and everything is free.

**The steps:**

- Get ready, only once: [A. Get the kit](#a-get-the-kit), [B. Install uv](#b-install-uv), [C. Open a terminal in the folder](#c-open-a-terminal-in-the-folder-of-the-kit)
- Make the shot: [Step 1. Cut out](#step-1-cut-out-the-astronauts), [Step 2. The Moon](#step-2-put-them-on-the-moon), [Step 3. The sound](#step-3-add-the-sound)
- Make it yours: [your first change](#your-first-change-the-brick-falls-earlier), [your voice](#your-own-voice), [your own toy](#your-own-toy), [your own brick](#your-own-brick-with-blender)
- [If something goes wrong](#if-something-goes-wrong)

---

## Get ready (only once)

### A. Get the kit

Choose one of the two ways.

**Way 1: download it.** This is the easiest way.

1. Open [the page of the kit](https://github.com/AInVFX/dangermoon-starter-kit) on GitHub.
2. Click the green button **Code**, then **Download ZIP**.
3. Unpack the ZIP file. Windows: right-click on it, then **Extract All**. macOS: double-click on it. Linux: right-click on it, then **Extract**.
4. Open the new folder. If there is only one other folder inside, open that one, too. You are in the right place when you see the file `shot.py`.

**Way 2: clone it with Git.** Git is a program that copies projects from GitHub. If you have it, open a terminal and type these two lines. The first one copies the kit into a new folder, and the second one goes into that folder.

```bash
git clone https://github.com/AInVFX/dangermoon-starter-kit.git
cd dangermoon-starter-kit
```

You do not have Git? Take way 1, or get it from [git-scm.com](https://git-scm.com/downloads).

### B. Install uv

[uv](https://docs.astral.sh/uv/) is a small, free program. It runs the steps of this kit, and it gets everything they need by itself, Python too.

1. Open a terminal. This is a window in which you type commands.
   - **Windows:** press the Windows key, type `powershell`, and press Enter.
   - **macOS:** press Command and the space bar, type `terminal`, and press Enter.
   - **Linux:** open the app Terminal.
2. Copy the line for your computer, paste it into the terminal, and press Enter.

   Windows:

   ```powershell
   powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
   ```

   macOS and Linux:

   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

3. Close the terminal and open a new one. Then check it:

   ```bash
   uv --version
   ```

   You see a number, for example `uv 0.11.32`. Now uv works.

### C. Open a terminal in the folder of the kit

The steps work only when the terminal is in the folder of the kit.

- **Windows:** open the folder. Click on the address bar at the top of the window, type `powershell`, and press Enter.
- **macOS:** open a terminal. Type `cd` and a space. Drag the folder of the kit into the terminal, and press Enter.
- **Linux:** right-click on an empty place in the folder, then **Open in Terminal**.

Check it: type `ls` and press Enter. You see a list of files, and `shot.py` is one of them.

---

## Make the shot

### Step 1. Cut out the astronauts

Type this line and press Enter:

```bash
uv run step1_cut_out.py
```

The first time, uv downloads three libraries (up to 150 MB), so give it a moment. Then you see this:

```text
navy
   11 pictures mixed into one
   out/navy.png  262 x 487
blue
   11 pictures mixed into one
   out/blue.png  279 x 505
```

**Look at it:** there is a new folder, `out`. Open `navy.png` and `blue.png` in it. These are the two astronauts, without the background.

![The two astronauts, cut out](docs/step1_cut_out.jpg)

<details>
<summary>What does this step do?</summary>

The footage is two seconds from a phone. Somebody drew an outline around each astronaut, on one single picture. The step takes 11 pictures of the same moment, puts them exactly on top of each other, and mixes them, so the noise goes away. Then it looks for the real edge of the character, close to the outline. At the end, it takes away the green light that the baseplate throws on the legs.

![The outlines on the footage](docs/step1_outline.jpg)

</details>

### Step 2. Put them on the Moon

```bash
uv run step2_on_the_moon.py
```

This draws 210 pictures, one after the other. You see the number go up. It takes a minute or two.

**Look at it:** open `shot.mp4` in the folder `out`. It has no sound yet.

<details>
<summary>What does this step do?</summary>

It puts the layers on top of each other, the farthest first: the sky, the Earth, the ground, the astronauts, the brick. It moves the astronauts 15 times a second, as a hand would do it. And it does the three small things that make a picture look real: a shadow under the feet, the light of the place on the characters, and the same sharpness everywhere.

Do you want to see what a shadow does? Open `step2_on_the_moon.py` in a text editor, and find the line `SHADOW, LIGHT, SOFT = True, True, True`. Change the first `True` to `False`, save, and draw one single picture, the one at 3.3 seconds:

```bash
uv run step2_on_the_moon.py 3.3
```

Open `out/picture.jpg`. The astronauts float. Then change the word back.

![Without the shadow, and with it](docs/shadow.jpg)

</details>

### Step 3. Add the sound

```bash
uv run step3_add_the_sound.py
```

**Look at it:** open `shot_with_sound.mp4` in the folder `out`. **This is your shot. You made it.**

<details>
<summary>What does this step do?</summary>

There is no sound file in this kit. Every sound is made with a few lines of maths: the hops, the clicks, the crash and the music. The gold lines are the moments of the shot. They come from the same list as the picture, so the sound always fits.

![The sound, with the moments of the shot in gold](docs/step3_sound.jpg)

</details>

---

## Make it yours

All the settings of the shot are in one file, `shot.py`. This line opens it in a simple text editor:

- **Windows:** `notepad shot.py`
- **macOS:** `open -e shot.py`
- **Linux:** `xdg-open shot.py`

### Your first change: the brick falls earlier

1. Open `shot.py`, and find the line that begins with `BRICK_LANDS = 4.0`.
2. Change `4.0` to `3.0`, and save the file.
3. Run step 2 and step 3 again. You can copy both in one line:

   ```bash
   uv run step2_on_the_moon.py; uv run step3_add_the_sound.py
   ```

4. Open `out/shot_with_sound.mp4`. The brick, the jump and the crash come one second earlier, all together.

More things to change in `shot.py`. After each change, save the file, and run the line above again:

| What you want | What you change |
| --- | --- |
| Move an astronaut to the left or to the right | `x`: 0 is the left side, 1 is the right side |
| Make an astronaut smaller or taller | `tall` |
| Hop at another moment, or more often | the numbers in `HOPS`: who, and at which second |
| Smooth movement | `POSES = 30`. Which one looks more like a toy in a hand? |

### Your own voice

1. Record one line with your phone. It can be up to 6 seconds long.
2. Copy the recording into the folder `footage`, and name it `voice`. The ending can stay as it is: `voice.m4a`, `voice.mp3` and `voice.wav` all work.
3. Run step 3 again:

   ```bash
   uv run step3_add_the_sound.py
   ```

### Your own toy

1. **Film it.** Film your toy with your phone, standing still, from the front, for three seconds. Use good light, and keep your hands out of the picture.
2. **Copy the video** into the folder `footage`, and name it `my_video.mp4`. If your phone makes `.mov` files, name it `my_video.mov`, and write this name in the next line.
3. **Take one picture out of it.** Here, the picture at 1.5 seconds:

   ```bash
   uv run step0_take_a_picture.py footage/my_video.mp4 1.5
   ```

4. **Draw the outline.** Double-click on `draw_outline.html`. It opens in your browser, and it works without the internet.
   - Click **Open a picture**. Go to the folder `out`, and take the picture whose name begins with `to_draw_on`.
   - Click around your toy, point after point, just on its edge. 40 to 80 points are enough.
   - Click **Save the outline**. Your browser puts the file `outline_mine.json` into your Downloads folder.

   ![The outline tool, with an astronaut of this kit](docs/draw_outline.jpg)

5. **Move the file** `outline_mine.json` from your Downloads folder into the folder `footage`.
6. **Tell the shot about it.** Open `shot.py`, and find the line that begins with `# "mine"`. Take away the `#`, and save.
7. **Run all three steps again:**

   ```bash
   uv run step1_cut_out.py; uv run step2_on_the_moon.py; uv run step3_add_the_sound.py
   ```

Your toy stands on the Moon, on the right. Is your toy green? Then write `is_green=True` into its line in `shot.py`, like this: `tall=0.47, is_green=True),`

### Your own brick, with Blender

1. Install [Blender](https://www.blender.org/download/) (free, version 4.2 or newer), and open it.
2. Click the tab **Scripting** at the top of the window.
3. In the text editor in the middle, click **Open**, and choose the file `one_brick.py` in the folder `blender` of the kit.
4. Change the colour in the line `COLOUR = (0.62, 0.012, 0.010)`. The numbers are red, green and blue, from 0 to 1. For a blue brick: `(0.01, 0.08, 0.62)`.
5. Press the play button above the text. Blender stops for a moment, and then it writes `out/brick.png`.
6. Run step 2 and step 3 again. Your brick falls from the sky.

To get the red brick back, delete `out/brick.png`.

---

## If something goes wrong

| What you see | What to do |
| --- | --- |
| `uv` is not found, or not recognized | Close the terminal, open a new one, and try again. If it still does not work, do part B again. |
| `Failed to spawn`, or `No such file or directory` | Your terminal is in another folder. Do part C again. |
| A file `is missing` | The message tells you which step to run first. |
| A file `is open in another program` | Close the film in your video player, and run the step again. |
| `SyntaxError` in `shot.py` | A comma, a quote or a bracket got lost in your last change. Compare your line with the lines around it. |
| The edge of your toy is not clean | Draw the outline closer to it, with more points, and film in more light. |
| Your toy looks blurred or double | Take another second of the video, in which neither the phone nor the toy moves, and draw the outline again. |
| The colours of your video look pale | Switch off HDR video in the camera settings of your phone, and film again. |
| You want to begin again | Delete the folder `out`, and get a fresh copy of the kit. |

Are you still stuck? Open the tab [Issues](https://github.com/AInVFX/dangermoon-starter-kit/issues) on GitHub, click **New issue**, and copy the text of your terminal into it. Say if you have Windows, macOS or Linux.

## Show us

Change it, break it, and show us. Write the link of your film in a comment under [the making-of on YouTube](https://youtu.be/-aI8sbrfI9k).

---

## When you film your own story: what helps

- **Start with the story.** If you can tell it in one minute, you can film it in one afternoon.
- **Take your hands away.** Before and after each move, leave the toy alone for one second. One clean picture from this second is enough to cut the character out.
- **Film every character once, alone, standing still, from the front.** In your best take, a hand may cover a part of the character. Then you take the same part from this clean picture, and lay it over the hand.
- **Keep one second of silence before and after each line.** Then you can move the line to another place in the film without cutting a word in two.
- **Stand near a window, and keep the phone low.** At the height of the toy, a small world looks big.
- **Say the lines while you play.** The best voices are not read from paper.
- **If a child is in the film,** ask a parent before you put it online. No face and no family name are needed to tell a good story.

## How this compares with the real films

| In this kit | In the films |
| --- | --- |
| 1 shot, 7 seconds | 259 shots, 16 and a half minutes |
| 2 outlines | An outline for every character that is cut out |
| 1 piece of the Moon | Dozens of sets, made in Blender |
| A few sounds, and a few notes | Every sound of three episodes, and a written score |
| About 800 lines of code | About 13,000 lines |

No picture and no sound in this kit was generated by AI. They come from a phone, from Blender, and from a few pages of code that you can read. AI was used as a tool, to help with the code.

## For people who use Python already

You can leave out uv: run `pip install -r requirements.txt`, and write `python` instead of `uv run` in all steps.

## Licence

- The code: MIT. Do what you want with it.
- The footage and the pictures: [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/). Use them to learn and to play, not to sell. Name the source: "DangerMoon, by Log Cabin Studio and AInVFX".

LEGO® is a trademark of the LEGO Group of companies which does not sponsor, authorize or endorse this project.
