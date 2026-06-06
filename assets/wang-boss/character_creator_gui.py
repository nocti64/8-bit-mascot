import sys
import os
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, 
    QLabel, QComboBox, QCheckBox, QFormLayout, QTextEdit, 
    QPushButton, QFileDialog, QMessageBox, QLineEdit, QFrame
)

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

        self.custom_feat_edit = QLineEdit()
        self.custom_feat_edit.setPlaceholderText("e.g. holding a golden briefcase")
        form.insertRow(1, "Custom Feature:", self.custom_feat_edit) # Insert after Role
        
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
        
        # Content area
        self.content = QWidget()
        self.content_layout = QVBoxLayout(self.content)
        
        self.preview_label = QLabel()
        self.preview_label.setFixedSize(200, 200)
        self.preview_label.setStyleSheet("background-color: magenta; border: 2px solid #ccc;")
        self.preview_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Load placeholder if exists
        placeholder_path = "output/idle.png"
        if os.path.exists(placeholder_path):
            pixmap = QPixmap(placeholder_path).scaled(180, 180, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.FastTransformation)
            self.preview_label.setPixmap(pixmap)
        else:
            self.preview_label.setText("[ Preview Placeholder ]")
            
        self.content_layout.insertWidget(0, self.preview_label, alignment=Qt.AlignmentFlag.AlignCenter)

        self.prompt_text = QTextEdit()
        self.content_layout.addWidget(self.prompt_text)
        
        button_layout = QHBoxLayout()
        copy_btn = QPushButton("Copy to Clipboard")
        copy_btn.clicked.connect(self.copy_to_clipboard)
        save_btn = QPushButton("Save to File")
        save_btn.clicked.connect(self.save_to_file)
        
        button_layout.addWidget(copy_btn)
        button_layout.addWidget(save_btn)
        self.content_layout.addLayout(button_layout)
        
        self.layout.addWidget(self.content)

        # Connect signals
        self.role_cb.currentIndexChanged.connect(self.update_prompt)
        self.custom_feat_edit.textChanged.connect(self.update_prompt)
        self.suit_cb.currentIndexChanged.connect(self.update_prompt)
        self.tie_cb.currentIndexChanged.connect(self.update_prompt)
        self.hair_cb.currentIndexChanged.connect(self.update_prompt)
        self.glasses_chk.stateChanged.connect(self.update_prompt)
        self.coffee_chk.stateChanged.connect(self.update_prompt)
        
        self.update_prompt()

    def update_prompt(self):
        role = self.role_cb.currentText()
        custom = self.custom_feat_edit.text()
        suit = self.suit_cb.currentText().lower()
        tie = self.tie_cb.currentText().lower()
        hair = self.hair_cb.currentText().lower()
        glasses = "wearing glasses" if self.glasses_chk.isChecked() else ""
        coffee = "holding a coffee cup" if self.coffee_chk.isChecked() else ""
        
        tie_str = f"<font color='red'><b>sharp {tie} tie</b></font>" if tie != "none" else "no tie"
        
        prompt_html = f"""<font color='black'>High-quality 8-bit mascot, Modern Pixel Art style, </font><font color='red'><b>fixed 64x64 pixel grid</b></font><font color='black'>, </font><font color='red'><b>magenta background</b></font><font color='black'>.
<br><br>
Subject: </font><font color='red'><b>{role}</b></font><font color='black'>, male, professional and authoritative expression.
<br>
Features: {hair} black executive hair, {suit} sharp suit, white shirt, {tie_str}.
<br>
Custom: {custom}
<br>
Accessories: {glasses} {coffee}.
<br><br>
Style: Rich colors, smooth gradients for shading, clean detailed linework, selective dark outlining.
<br>
Vibe: Professional, corporate, sharp.
<br>
Reference style: Celeste, Stardew Valley pixel art depth.</font>"""
        
        # Filter and clean up (since it's HTML now, we handle it differently)
        self.prompt_text.setHtml(prompt_html)

    def copy_to_clipboard(self):
        QApplication.clipboard().setText(self.prompt_text.toPlainText())
        QMessageBox.information(self, "Success", "Prompt copied to clipboard!")

    def save_to_file(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save Prompt", "character_prompt.txt", "Text Files (*.txt)")
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(self.prompt_text.toPlainText())
            QMessageBox.information(self, "Success", f"Prompt saved to {path}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = CharacterCreatorApp()
    window.show()
    sys.exit(app.exec())
