# Design Spec: Senior Manager 8-bit Mascot (Modern Pixel Art)

## 1. Overview
This project aims to generate a high-quality 8-bit mascot character representing a "Senior Manager" persona. The character will be used as a decoration or mascot, following the "Modern Pixel Art" aesthetic.

## 2. Character Profile
- **Role:** Senior Manager (高級經理)
- **Gender:** Male (男性)
- **Atmosphere:** Professional, authoritative, and sharp.
- **Visual Style:** Modern Pixel Art. This implies richer colors, smooth gradients for shading, and more detailed linework compared to classic 8-bit styles (e.g., Celeste, Stardew Valley vibe).

## 3. Visual Requirements
### 3.1. Physical Features
- **Face:** Determined expression, perhaps with subtle glasses (optional but suggested for professionalism).
- **Hair:** Slicked-back "executive" hairstyle (oil-slick style), dark color (black or very dark brown).
- **Stance:** Standing confidently, possibly with arms crossed or one hand in a pocket.

### 3.2. Clothing & Palette
- **Suit:** Deep gray (#2d3436) or Navy Black (#1e272e).
- **Shirt:** Crisp white (#ffffff) or very light blue (#f1f2f6).
- **Tie:** Sharp red (#d63031) or Royal blue (#0984e3) to provide a professional pop of color.
- **Shoes:** Polished black leather shoes.

### 3.3. Pixel Art Technical Specs
- **Resolution:** Targeted at 64x64 or 48x48 pixels for the character sprite (to allow for "Modern" detail).
- **Shading:** 3-4 levels of shading per color to achieve the "Modern Pixel Art" look. Use of "dithering" is allowed but should be minimal to keep the look clean.
- **Outlines:** Selective outlining (using darker versions of the fill color rather than pure black) to make the character pop without looking too "flat."

## 4. Success Criteria
- The character must look distinct from the existing "wang-boss" while maintaining a similar "office" theme.
- The "Modern Pixel Art" style must be evident through the use of color depth and shading.
- The persona should clearly read as "Senior Manager."

## 5. Implementation Details
- **Output Directory:** `output_senior_manager/`
- **Generation Script:** `generate_senior_manager.py`
- **Prompt File:** `senior_manager_prompt.txt`

## 6. Future Extensions
- Once the base sprite is approved, we can consider basic animations:
  - Idle (breathing/blinking)
  - Nodding (approving)
  - Thinking (adjusting glasses)
