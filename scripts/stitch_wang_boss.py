"""Stitch wang-boss individual frame PNGs into sprite sheets for the app."""
from pathlib import Path
from PIL import Image

SRC = Path("assets/wang-boss")
OUT = Path("assets/wang")

# state -> frames to use (duplicate/loop to hit required count)
STATES = {
    "idle":        ["idle.png",         "idle.png"],
    "walk_right":  ["walk_right_1.png", "walk_right_2.png", "walk_right_3.png", "walk_right_2.png"],
    "jump":        ["jump_1.png",       "jump_2.png",        "jump_1.png"],
    "happy":       ["happy_1.png",      "happy_2.png",       "happy_1.png",      "happy_2.png"],
    "look_right":  ["look_right.png",   "look_right.png"],
    "look_left":   ["look_left.png",    "look_left.png"],
}


def stitch(filenames: list[str]) -> Image.Image:
    frames = [Image.open(SRC / f).convert("RGBA") for f in filenames]
    w = max(f.width for f in frames)
    h = max(f.height for f in frames)
    sheet = Image.new("RGBA", (w * len(frames), h), (0, 0, 0, 0))
    for i, frame in enumerate(frames):
        x_off = (w - frame.width) // 2
        y_off = (h - frame.height) // 2
        sheet.paste(frame, (i * w + x_off, y_off), frame)
    return sheet


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for state, files in STATES.items():
        sheet = stitch(files)
        path = OUT / f"{state}.png"
        sheet.save(path)
        print(f"{state}.png → {sheet.size[0]}×{sheet.size[1]}px ({len(files)} frames)")
    print("Done.")
