import sys
from pathlib import Path
from PyQt6.QtWidgets import QApplication
from config_loader import load_config
from character import Character
from pet_controller import PetController


def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    characters = [
        Character(load_config(str(p)))
        for p in sorted(Path("characters").glob("*.yaml"))
    ]
    controller = PetController(characters)
    for char in characters:
        char.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
