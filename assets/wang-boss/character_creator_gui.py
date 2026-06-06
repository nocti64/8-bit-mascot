import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QLabel, QComboBox, QCheckBox, QFormLayout

class CharacterCreatorApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("8-bit Character Creator")
        self.resize(800, 500)
        
        # Main widget and layout
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        self.layout = QHBoxLayout(main_widget)
        
        # Sidebar
        self.sidebar = QWidget()
        self.sidebar.setFixedWidth(250)
        self.sidebar_layout = QVBoxLayout(self.sidebar)
        
        form = QFormLayout()
        
        self.role_cb = QComboBox()
        self.role_cb.addItems(["Senior Manager", "Junior Exec", "Creative Director", "Adventurer"])
        form.addRow("Role:", self.role_cb)
        
        self.suit_cb = QComboBox()
        self.suit_cb.addItems(["Dark Gray", "Navy Black", "Light Blue", "Brown"])
        form.addRow("Suit:", self.suit_cb)
        
        self.tie_cb = QComboBox()
        self.tie_cb.addItems(["Red", "Blue", "None"])
        form.addRow("Tie:", self.tie_cb)
        
        self.hair_cb = QComboBox()
        self.hair_cb.addItems(["Slick-back", "Messy", "Short", "Long"])
        form.addRow("Hair:", self.hair_cb)
        
        self.glasses_chk = QCheckBox("Glasses")
        self.coffee_chk = QCheckBox("Coffee Cup")
        form.addRow(self.glasses_chk)
        form.addRow(self.coffee_chk)
        
        self.sidebar_layout.addLayout(form)
        self.sidebar_layout.addStretch()
        
        self.layout.addWidget(self.sidebar)
        
        # Content area (Placeholder)
        self.content = QWidget()
        self.content_layout = QVBoxLayout(self.content)
        self.content_layout.addWidget(QLabel("Prompt Display Area"))
        self.layout.addWidget(self.content)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = CharacterCreatorApp()
    window.show()
    sys.exit(app.exec())
