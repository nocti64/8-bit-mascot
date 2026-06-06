"""Generate solid-color placeholder sprite sheets for dev/testing."""
from pathlib import Path
from PIL import Image

SPRITE_FILES = {
    "idle": 2,
    "walk_right": 6,
    "walk_left": 6,
    "jump": 3,
    "happy": 4,
    "look_right": 2,
    "look_left": 2,
    "sit_down": 3,
    "sit_idle": 2,
    "stand_up": 3,
    "wave": 3,
    "eat_fries": 4,
}

CHARACTERS = {
    "tim": (100, 149, 237, 255),      # cornflower blue
    "melody": (255, 105, 180, 255),   # hot pink
}

FRAME_SIZE = 64


def make_sheet(path: Path, frame_count: int, color: tuple):
    img = Image.new("RGBA", (FRAME_SIZE * frame_count, FRAME_SIZE), (0, 0, 0, 0))
    for i in range(frame_count):
        frame = Image.new("RGBA", (FRAME_SIZE, FRAME_SIZE), color)
        img.paste(frame, (i * FRAME_SIZE, 0))
    img.save(path)


if __name__ == "__main__":
    for char_name, color in CHARACTERS.items():
        char_dir = Path("assets") / char_name
        char_dir.mkdir(parents=True, exist_ok=True)
        for state, count in SPRITE_FILES.items():
            make_sheet(char_dir / f"{state}.png", count, color)
        print(f"Generated {char_name} sprites → {char_dir}/")
