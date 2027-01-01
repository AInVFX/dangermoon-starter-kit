"""The settings of the shot. Change a number, save this file, run step 2 and step 3 again, and look at what happens."""

FOOTAGE = "footage/astronauts.mp4"

WIDTH, HEIGHT = 1920, 1080   # the size of the picture
FPS = 30                     # pictures in one second
POSES = 15                   # how many times a character moves in one second. 30 is smooth, 15 looks more like a toy in a hand
LENGTH = 7.0                 # how long the shot is, in seconds

# The characters.
#   outline  the file with the outline. You can draw your own with draw_outline.html
#   x, feet  where the character stands. 0, 0 is the top left corner of the picture, 1, 1 the bottom right one
#   tall     how tall it is. 1 is as tall as the picture
CHARACTERS = {
    "navy": dict(outline="footage/outline_navy.json", x=0.36, feet=0.78, tall=0.48),
    "blue": dict(outline="footage/outline_blue.json", x=0.61, feet=0.80, tall=0.51),
    # Your own toy: when its outline is in the folder footage, take away the # in front of the next line.
    # "mine": dict(outline="footage/outline_mine.json", x=0.84, feet=0.83, tall=0.47),
}

# The moments. The picture and the sound read the same list.
# So when you change a time here, both change, and they always fit.
HOPS = [
    ("navy", 0.8), ("navy", 1.2),      # who hops, and when (seconds)
    ("blue", 2.0), ("blue", 2.4),
]
BRICK_LANDS = 4.0                      # a red brick falls from the sky, and lands at this moment
BRICK_X, BRICK_FEET = 0.485, 0.855     # where it lands
EVERYBODY_JUMPS = BRICK_LANDS + 0.12   # a small surprise
