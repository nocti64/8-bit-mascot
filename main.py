import sys
from pathlib import Path
from PyQt6.QtWidgets import QApplication
from config_loader import load_config
from character import Character


def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    characters = []
    for config_path in sorted(Path("characters").glob("*.yaml")):
        config = load_config(str(config_path))
        char = Character(config)
        char.show()
        characters.append(char)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
