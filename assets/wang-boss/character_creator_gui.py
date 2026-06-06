import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QLabel

class CharacterCreatorApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("8-bit Character Creator")
        self.resize(800, 500)
        
        # Main widget and layout
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        self.layout = QHBoxLayout(main_widget)
        
        # Sidebar (Placeholder)
        self.sidebar = QWidget()
        self.sidebar.setFixedWidth(250)
        self.sidebar_layout = QVBoxLayout(self.sidebar)
        self.sidebar_layout.addWidget(QLabel("Controls Sidebar"))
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
