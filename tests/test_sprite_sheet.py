from sprite_sheet import load_frames, flip_horizontal


def test_load_frames_count(qapp):
    frames = load_frames("assets/tim/idle.png", 2)
    assert len(frames) == 2


def test_load_frames_width(qapp):
    frames = load_frames("assets/tim/walk_right.png", 6)
    assert all(f.width() == 64 for f in frames)


def test_load_frames_height(qapp):
    frames = load_frames("assets/tim/walk_right.png", 6)
    assert all(f.height() == 64 for f in frames)


def test_flip_horizontal_count(qapp):
    frames = load_frames("assets/tim/walk_right.png", 6)
    flipped = flip_horizontal(frames)
    assert len(flipped) == 6


def test_flip_horizontal_preserves_dimensions(qapp):
    frames = load_frames("assets/tim/walk_right.png", 6)
    flipped = flip_horizontal(frames)
    assert all(f.width() == 64 and f.height() == 64 for f in flipped)
