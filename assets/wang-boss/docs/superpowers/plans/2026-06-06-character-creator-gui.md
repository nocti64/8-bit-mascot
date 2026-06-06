# 8-bit Character Creator GUI Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a PyQt6 desktop application for customizing 8-bit character prompts.

**Architecture:** A main window with a sidebar (QVBoxLayout/QFormLayout) for controls and a main area (QVBoxLayout) for the editable prompt text box and utility buttons.

**Tech Stack:** Python, PyQt6.

---

### Task 1: Basic Window Setup

**Files:**
- Create: `character_creator_gui.py`

- [x] **Step 1: Create the skeleton of the PyQt6 application**

```python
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
```

- [x] **Step 2: Verify the window opens**

Run: `python character_creator_gui.py` (Manual check: Window should appear with two sections).

- [x] **Step 3: Commit**

```bash
git add character_creator_gui.py
git commit -m "feat: initial character creator GUI window structure"
```

---

### Task 2: Implement Sidebar Controls

**Files:**
- Modify: `character_creator_gui.py`

- [ ] **Step 1: Add ComboBoxes and CheckBoxes to the sidebar**

```python
from PyQt6.QtWidgets import QComboBox, QCheckBox, QFormLayout

# Inside __init__ after creating self.sidebar_layout:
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
```

- [ ] **Step 2: Verify controls appear in the sidebar**

Run: `python character_creator_gui.py`

- [ ] **Step 3: Commit**

```bash
git add character_creator_gui.py
git commit -m "feat: add sidebar controls to character creator GUI"
```

---

### Task 3: Implement Prompt Generation Engine

**Files:**
- Modify: `character_creator_gui.py`

- [x] **Step 1: Implement the mapping and update function**

```python
from PyQt6.QtWidgets import QTextEdit

# Inside __init__ after creating self.content_layout:
        self.prompt_text = QTextEdit()
        self.content_layout.addWidget(self.prompt_text)
        
        # Connect signals
        self.role_cb.currentIndexChanged.connect(self.update_prompt)
        self.suit_cb.currentIndexChanged.connect(self.update_prompt)
        self.tie_cb.currentIndexChanged.connect(self.update_prompt)
        self.hair_cb.currentIndexChanged.connect(self.update_prompt)
        self.glasses_chk.stateChanged.connect(self.update_prompt)
        self.coffee_chk.stateChanged.connect(self.update_prompt)
        
        self.update_prompt()

# Inside CharacterCreatorApp class:
    def update_prompt(self):
        role = self.role_cb.currentText()
        suit = self.suit_cb.currentText().lower()
        tie = self.tie_cb.currentText().lower()
        hair = self.hair_cb.currentText().lower()
        glasses = "wearing glasses" if self.glasses_chk.isChecked() else ""
        coffee = "holding a coffee cup" if self.coffee_chk.isChecked() else ""
        
        tie_str = f"sharp {tie} tie" if tie != "none" else "no tie"
        
        prompt = f"""High-quality 8-bit mascot, Modern Pixel Art style, 64x64 resolution feel.
Subject: {role}, male, professional and authoritative expression.
Features: {hair} black executive hair, {suit} sharp suit, white shirt, {tie_str}.
Accessories: {glasses} {coffee}.
Style: Rich colors, smooth gradients for shading, clean detailed linework, selective dark outlining.
Vibe: Professional, corporate, sharp.
Reference style: Celeste, Stardew Valley pixel art depth."""
        
        # Filter out empty accessory strings
        prompt = "\n".join([line for line in prompt.split("\n") if line.strip() and not line.strip().endswith(":")])
        
        self.prompt_text.setPlainText(prompt)
```

- [x] **Step 2: Verify real-time updates**

Run: `python character_creator_gui.py`
Expected: Changing a dropdown should immediately change the text in the box.

- [x] **Step 3: Commit**

```bash
git add character_creator_gui.py
git commit -m "feat: implement real-time prompt generation engine"
```

---

### Task 4: Implement Utility Buttons (Copy & Save)

**Files:**
- Modify: `character_creator_gui.py`

- [ ] **Step 1: Add Copy and Save buttons and their functionality**

```python
from PyQt6.QtWidgets import QPushButton, QFileDialog, QMessageBox

# Inside __init__ after adding self.prompt_text:
        button_layout = QHBoxLayout()
        copy_btn = QPushButton("Copy to Clipboard")
        copy_btn.clicked.connect(self.copy_to_clipboard)
        save_btn = QPushButton("Save to File")
        save_btn.clicked.connect(self.save_to_file)
        
        button_layout.addWidget(copy_btn)
        button_layout.addWidget(save_btn)
        self.content_layout.addLayout(button_layout)

# Inside CharacterCreatorApp class:
    def copy_to_clipboard(self):
        QApplication.clipboard().setText(self.prompt_text.toPlainText())
        QMessageBox.information(self, "Success", "Prompt copied to clipboard!")

    def save_to_file(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save Prompt", "character_prompt.txt", "Text Files (*.txt)")
        if path:
            with open(path, "w", encoding="utf-8") as f:
                f.write(self.prompt_text.toPlainText())
            QMessageBox.information(self, "Success", f"Prompt saved to {path}")
```

- [ ] **Step 2: Verify buttons work**

Run: `python character_creator_gui.py`
Expected: "Copy" should alert success and text should be in clipboard. "Save" should open a file dialog.

- [ ] **Step 3: Commit**

```bash
git add character_creator_gui.py
git commit -m "feat: add copy and save functionality to character creator GUI"
```

---

### Task 5: Final Review & Directory Cleanup

- [ ] **Step 1: Final verification of the tool**
- [ ] **Step 2: Clean up any temporary session files if necessary**
- [ ] **Step 3: Commit**

```bash
git commit -m "chore: finalize character creator GUI"
```
