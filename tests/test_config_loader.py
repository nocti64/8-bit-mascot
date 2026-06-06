from config_loader import CharacterConfig, load_config


def test_load_required_fields(tmp_path):
    f = tmp_path / "char.yaml"
    f.write_text("name: TestChar\nsprite_dir: assets/test\n")
    config = load_config(str(f))
    assert config.name == "TestChar"
    assert config.sprite_dir == "assets/test"


def test_load_defaults(tmp_path):
    f = tmp_path / "char.yaml"
    f.write_text("name: A\nsprite_dir: assets/a\n")
    config = load_config(str(f))
    assert config.speed == 2
    assert config.scale == 2
    assert config.start_x == 200
    assert config.start_y is None
    assert config.fps == 8


def test_load_overrides(tmp_path):
    f = tmp_path / "char.yaml"
    f.write_text(
        "name: B\nsprite_dir: assets/b\n"
        "speed: 4\nscale: 3\nstart_x: 500\nstart_y: 100\nfps: 12\n"
    )
    config = load_config(str(f))
    assert config.speed == 4
    assert config.scale == 3
    assert config.start_x == 500
    assert config.start_y == 100
    assert config.fps == 12


def test_unknown_keys_are_ignored(tmp_path):
    f = tmp_path / "char.yaml"
    f.write_text("name: C\nsprite_dir: assets/c\nunknown_key: 99\n")
    config = load_config(str(f))
    assert config.name == "C"
