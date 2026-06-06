import os

PROMPT = """
High-quality 8-bit mascot, Modern Pixel Art style, 64x64 resolution feel.
Subject: Senior Manager, male, professional and authoritative expression.
Features: Slicked-back black executive hair, dark gray sharp suit, white shirt, sharp red tie.
Style: Rich colors, smooth gradients for shading, clean detailed linework, selective dark outlining.
Vibe: Professional, corporate, sharp.
Background: Transparent or solid neutral color.
Reference style: Celeste, Stardew Valley pixel art depth.
"""

def save_prompt():
    with open("senior_manager_prompt.txt", "w", encoding="utf-8") as f:
        f.write(PROMPT)
    print("Prompt saved to senior_manager_prompt.txt")

if __name__ == "__main__":
    save_prompt()
