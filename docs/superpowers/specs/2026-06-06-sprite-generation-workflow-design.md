# Sprite Generation Workflow — Design Spec

**Date:** 2026-06-06
**Status:** Approved

---

## Overview

A step-by-step workflow for generating 8-bit sprite sheet PNGs from reference photos of real people or virtual/anime characters. Designed for non-technical users — requires only a browser and an AI chat tool. Outputs sprite sheets in the format expected by the existing `sprite_sheet.py` loader (horizontal PNG, one frame per equal-width column).

---

## Target Output Format

| Property | Value |
|---|---|
| Frame size | 64×64 px |
| Layout | Horizontal sprite sheet (all frames in one PNG) |
| Style | 8-bit pixel art, bold outlines, flat colors |
| Background | Transparent |
| Naming | `idle.png`, `walk_right.png`, etc. → drop into `assets/[character]/` |

---

## Animation Sets

### Batch 1 — MVP (generate first)

| Animation | Frames | Description |
|---|---|---|
| idle | 2 | Neutral stand, slight breathing shift |
| walk_right | 4 | Full walk cycle moving right |
| walk_left | 4 | Dedicated sprite (not a code flip) |
| jump | 3 | Crouch → air → land |
| happy | 4 | Bounce/cheer reaction |
| look_right | 2 | Head turn right |
| look_left | 2 | Head turn left |
| sit_down | 3 | Stand → sit transition |
| sit_idle | 2 | Sitting breathing loop |
| stand_up | 3 | Sit → stand transition |
| wave | 3 | Greeting wave |
| eat_fries | 4 | Bite → chew → satisfied → swallow |

### Batch 2 — Later additions

| Animation | Frames | Description |
|---|---|---|
| run_right | 4 | Exaggerated run cycle |
| run_left | 4 | Dedicated or mirrored |
| sleep | 4 | Eyes close → zzz loop |
| sad | 3 | Slouch, head down |
| surprised | 2 | Startle jump |
| scoop_fries | 4 | Scoop → lift → ready to eat |
| drink | 3 | Raise cup → drink → lower |
| peek | 3 | Peek in from screen edge |
| think | 3 | Hand on chin |

---

## Pipeline

### Step 1 — Analyze Character (AI chat)

Upload photo(s) to ChatGPT or Gemini and send:

```
Look at this photo. List the character's visual features in short English bullet points:
- Hair: style, color
- Face: notable features, skin tone
- Outfit: colors, style, key items
- Body: build, height feel
- Accessories: glasses, hat, etc.

Keep it brief. This will be used as a reference for illustration.
```

Save the output — used in Step 2.

---

### Step 2 — Generate Master Reference (AI image generation)

In the same conversation (or new Midjourney prompt), send:

```
Create a clean full-body cartoon character illustration based on:
[paste Step 1 description]

Requirements:
- Front-facing, neutral standing pose, arms slightly relaxed at sides
- Bold outlines, flat colors, clean cartoon style
- Pure white background, no shadows, no background details
- Suitable for pixel art conversion
```

> **Important:** Iterate on this image until the likeness is satisfying. All 12+ animations will reference this image — a poor Master Reference degrades every animation.

---

### Step 3 — Generate Animation Frames (AI image generation)

For each animation: attach the Master Reference image + send the prompt below.

**Base prompt wrapper:**
```
Using the attached character as strict visual reference, create [N] animation frames for "[animation name]":
[frame descriptions below]

Layout: all frames side by side in one image, equal width, white background.
Style: same cartoon style as the reference. Do NOT change the character's appearance.
```

**Frame descriptions per animation:**

**idle (2 frames)**
```
Frame 1: neutral standing pose.
Frame 2: very slight upward shift (2-3px), as if breathing in.
```

**walk_right (4 frames)**
```
Frame 1: right foot forward, arms swinging.
Frame 2: upright, feet together, slight upward.
Frame 3: left foot forward, arms swinging opposite.
Frame 4: upright, feet together, slight downward.
Character moving right.
```

**walk_left (4 frames)**
```
Same as walk_right but character facing and moving left.
```

**jump (3 frames)**
```
Frame 1: crouch preparation, knees bent.
Frame 2: mid-air, arms raised, full extension.
Frame 3: landing crouch, knees bent to absorb impact.
```

**happy (4 frames)**
```
Frame 1: neutral stand.
Frame 2: arms raised up, slight jump.
Frame 3: peak of jump, big smile, arms wide.
Frame 4: landing, arms out to sides, happy expression.
```

**look_right (2 frames)**
```
Frame 1: facing forward, neutral.
Frame 2: head and eyes turned to the right.
```

**look_left (2 frames)**
```
Frame 1: facing forward, neutral.
Frame 2: head and eyes turned to the left.
```

**sit_down (3 frames)**
```
Frame 1: standing upright.
Frame 2: mid-crouch, knees bending.
Frame 3: fully seated on ground, legs crossed or extended forward.
```

**sit_idle (2 frames)**
```
Frame 1: seated, upright posture.
Frame 2: seated, very slight forward lean (breathing).
```

**stand_up (3 frames)**
```
Reverse of sit_down: seated → mid-rise → standing upright.
```

**wave (3 frames)**
```
Frame 1: standing, one arm at side.
Frame 2: arm raised to shoulder height, elbow bent.
Frame 3: arm fully raised, hand open, waving.
```

**eat_fries (4 frames)**
```
Frame 1: holding fries near mouth.
Frame 2: taking a bite, mouth open.
Frame 3: chewing, eyes slightly closed in satisfaction.
Frame 4: swallowing, content expression.
```

---

### Step 4 — Pixel Art Conversion

**Tool:** [Pixelator (free, browser)](https://pixelator.app)

1. Crop each AI-generated image into individual frames (one square crop per frame).
2. Upload to Pixelator.
3. Set output size: **64×64 px**, adjust pixel block size to taste.
4. Download each frame as PNG.

> Tip: keep pixel block size consistent across all animations for a uniform look.

---

### Step 5 — Assemble Sprite Sheets

**Tool:** [Free Sprite Sheet Packer (browser)](https://www.codeandweb.com/free-online-sprite-sheet-packer)

1. Upload all frames for one animation (e.g., all 4 walk_right frames).
2. Set layout: **horizontal**.
3. Confirm all frames are **64×64 px**.
4. Export PNG.
5. Name the file to match the animation (`walk_right.png`, `idle.png`, etc.).
6. Place in `assets/[character_name]/`.

---

## Adding a New Character to the App

Once all Batch 1 sprite sheets are in `assets/[name]/`:

1. Create `characters/[name].yaml`:
```yaml
name: YourCharacter
sprite_dir: assets/[name]
speed: 2
scale: 2
start_x: 400
fps: 8
```

2. Run `python main.py` — the character appears automatically.

---

## Notes

- `walk_left` is now a dedicated sprite (Batch 1). The code currently generates it via `flip_horizontal(walk_right)` — this will need updating when the dedicated sprite is ready.
- Batch 2 animations require new behavior states in `character.py` before they can be triggered.
