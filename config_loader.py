from dataclasses import dataclass
from typing import Optional
import yaml


@dataclass
class CharacterConfig:
    name: str
    sprite_dir: str
    speed: int = 2
    scale: int = 2
    start_x: int = 200
    start_y: Optional[int] = None
    fps: int = 8


def load_config(path: str) -> CharacterConfig:
    with open(path, encoding="utf-8") as f:
        data = yaml.safe_load(f)
    known = set(CharacterConfig.__dataclass_fields__)
    return CharacterConfig(**{k: v for k, v in data.items() if k in known})
