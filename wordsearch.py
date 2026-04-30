#!/usr/bin/env python3
"""Word search puzzle creator. Generates a transparent PNG image."""

import random
import string
import argparse
from PIL import Image, ImageDraw, ImageFont

DIRECTIONS = [
    (0, 1),   # right
    (1, 0),   # down
    (-1, 0),  # up
    (1, 1),   # down-right
    (1, -1),  # down-left
    (-1, 1),  # up-right
    (-1, -1), # up-left
]


def calculate_grid_size(words):
    total_chars = sum(len(w) for w in words)
    max_len = max(len(w) for w in words)
    size = max(max_len, int((total_chars * 2.5) ** 0.5))
    return max(size, 10)


def can_place(grid, word, row, col, dr, dc):
    size = len(grid)
    for i, ch in enumerate(word):
        r, c = row + i * dr, col + i * dc
        if not (0 <= r < size and 0 <= c < size):
            return False
        if grid[r][c] not in (' ', ch):
            return False
    return True


def place(grid, word, row, col, dr, dc):
    for i, ch in enumerate(word):
        grid[row + i * dr][col + i * dc] = ch


def place_words(grid, words, attempts=2000):
    size = len(grid)
    placed, failed = [], []
    for word in words:
        word = word.upper()
        success = False
        for _ in range(attempts):
            dr, dc = random.choice(DIRECTIONS)
            r = random.randint(0, size - 1)
            c = random.randint(0, size - 1)
            if can_place(grid, word, r, c, dr, dc):
                place(grid, word, r, c, dr, dc)
                placed.append(word)
                success = True
                break
        if not success:
            failed.append(word)
    return placed, failed


def fill_random(grid):
    for row in grid:
        for c in range(len(row)):
            if row[c] == ' ':
                row[c] = random.choice(string.ascii_uppercase)


def load_font(font_size):
    candidates = [
        "/System/Library/Fonts/Helvetica.ttc",
        "/System/Library/Fonts/Arial.ttf",
        "/Library/Fonts/Arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, font_size)
        except (IOError, OSError):
            continue
    return ImageFont.load_default()


def create_image(grid, cell_size=50, font_size=28):
    size = len(grid)
    img_px = size * cell_size
    img = Image.new('RGBA', (img_px, img_px), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    font = load_font(font_size)

    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            x = c * cell_size + cell_size // 2
            y = r * cell_size + cell_size // 2
            draw.text((x, y), ch, fill=(0, 0, 0, 255), font=font, anchor='mm')

    return img


def build_puzzle(words):
    size = calculate_grid_size(words)
    for _ in range(6):
        grid = [[' '] * size for _ in range(size)]
        placed, failed = place_words(grid, words)
        if not failed:
            break
        size += 2
    fill_random(grid)
    return grid, placed, failed, size


def main():
    parser = argparse.ArgumentParser(
        description='Create a word search puzzle with a transparent PNG output.'
    )
    parser.add_argument('words', nargs='+', help='Words to hide in the puzzle')
    parser.add_argument('-o', '--output', default='wordsearch.png', help='Output PNG file')
    parser.add_argument('--cell-size', type=int, default=50, help='Cell size in pixels (default: 50)')
    parser.add_argument('--font-size', type=int, default=28, help='Font size in pixels (default: 28)')
    args = parser.parse_args()

    words = [w.strip() for w in args.words if w.strip()]
    if not words:
        print("Error: no words provided.")
        return 1

    grid, placed, failed, size = build_puzzle(words)

    img = create_image(grid, args.cell_size, args.font_size)
    img.save(args.output, 'PNG')

    print(f"Grid: {size}x{size}  |  Output: {args.output}")
    print(f"Placed ({len(placed)}): {', '.join(placed)}")
    if failed:
        print(f"Failed to place ({len(failed)}): {', '.join(failed)}")

    return 0


if __name__ == '__main__':
    raise SystemExit(main())
