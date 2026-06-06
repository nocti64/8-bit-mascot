# 8-bit Character Creator GUI v2.0 Enhancements Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Enhance the GUI with custom inputs, image preview, fixed specifications (magenta background/64x64 grid), and red highlighting for key terms.

**Architecture:** Update `character_creator_gui.py` to include new widgets and a more sophisticated prompt generation function using HTML for highlighting.

**Tech Stack:** Python, PyQt6.

---

### Task 1: Add Custom Feature Input & Preview Area

**Files:**
- Modify: `character_creator_gui.py`

- [x] **Step 1: Add QLineEdit and QLabel (Preview)**

```python
from PyQt6.QtWidgets import QLineEdit, QFrame
from PyQt6.QtGui import QPixmap

# Inside __init__ in Sidebar setup:
        self.custom_feat_edit = QLineEdit()
        self.custom_feat_edit.setPlaceholderText("e.g. holding a golden briefcase")
        form.insertRow(1, "Custom Feature:", self.custom_feat_edit) # Insert after Role

# Inside __init__ in Content Area setup (above prompt_text):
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
```

- [x] **Step 2: Connect Custom Feature signal**

```python
        self.custom_feat_edit.textChanged.connect(self.update_prompt)
```

- [x] **Step 3: Verify UI layout**

Run: `python character_creator_gui.py`
Expected: Custom input field in sidebar and magenta preview box at the top of the content area.

- [x] **Step 4: Commit**

```bash
git add character_creator_gui.py
git commit -m "feat: add custom feature input and image preview area"
```

---

### Task 2: Update Generation Engine with Red Highlighting & Fixed Specs

**Files:**
- Modify: `character_creator_gui.py`

- [ ] **Step 1: Update `update_prompt` to use HTML and include new specs**

```python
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
```

- [ ] **Step 2: Verify red highlighting and fixed specs**

Run: `python character_creator_gui.py`
Expected: Prompt box shows red text for key terms. Background and pixel size are present.

- [ ] **Step 3: Commit**

```bash
git add character_creator_gui.py
git commit -m "feat: implement red highlighting and fixed prompt specs"
```

---

### Task 3: Ensure Plain Text Export

**Files:**
- Modify: `character_creator_gui.py`

- [ ] **Step 1: Verify `copy_to_clipboard` and `save_to_file` use `.toPlainText()`**

(They already do in the current implementation, but double-check to be sure they strip the HTML tags).

- [ ] **Step 2: Commit**

```bash
git commit -m "chore: verify plain text export for GUI v2.0"
```
