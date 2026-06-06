from PyQt6.QtGui import QPixmap, QTransform


def load_frames(path: str, frame_count: int) -> list[QPixmap]:
    sheet = QPixmap(path)
    if sheet.isNull():
        raise FileNotFoundError(f"Sprite sheet not found or unreadable: {path}")
    frame_width = sheet.width() // frame_count
    return [
        sheet.copy(i * frame_width, 0, frame_width, sheet.height())
        for i in range(frame_count)
    ]


def flip_horizontal(frames: list[QPixmap]) -> list[QPixmap]:
    transform = QTransform().scale(-1, 1)
    return [f.transformed(transform) for f in frames]
