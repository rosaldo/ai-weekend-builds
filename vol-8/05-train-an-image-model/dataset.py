#!/usr/bin/env python3
"""A folder of photos becomes one file of 64 by 64 training images.

    python3 dataset.py ~/Pictures/garden    your photos, only ever read
    python3 dataset.py -s 300               300 invented shapes, to test the pipeline

Center crop, resize, drop near duplicates, save to data/photos.pt.
"""
import argparse
import random
import sys
from pathlib import Path

import numpy as np
import torch
from PIL import Image, ImageDraw, ImageOps

try:
    import pillow_heif
    pillow_heif.register_heif_opener()      # lets Pillow open iPhone photos
except ImportError:
    pass

SIZE = 64
SUFFIXES = {".jpg", ".jpeg", ".png", ".heic", ".heif", ".webp", ".tif", ".tiff"}
SAME = 5        # two photos whose fingerprints differ in this many bits or fewer are one photo


def square(image):
    """Turn it the right way up, cut the middle square, shrink it to 64 by 64."""
    image = ImageOps.exif_transpose(image).convert("RGB")
    return ImageOps.fit(image, (SIZE, SIZE), Image.LANCZOS)


def fingerprint(image):
    """64 bits: is each spot brighter than the one to its right? Bursts come out nearly equal."""
    small = np.asarray(image.convert("L").resize((9, 8), Image.LANCZOS), dtype=np.int16)
    bits = (small[:, 1:] > small[:, :-1]).flatten()
    return int("".join("1" if bit else "0" for bit in bits), 2)


def invented_shapes(count, seed=0):
    """One circle or square on a plain background. Enough to see whether training works."""
    rng = random.Random(seed)
    for _ in range(count):
        image = Image.new("RGB", (SIZE, SIZE), tuple(rng.randint(150, 255) for _ in range(3)))
        size = rng.randint(18, 40)
        x, y = rng.randint(2, SIZE - size - 2), rng.randint(2, SIZE - size - 2)
        draw = ImageDraw.Draw(image)
        shape = draw.ellipse if rng.random() < 0.5 else draw.rectangle
        shape((x, y, x + size, y + size), fill=tuple(rng.randint(0, 140) for _ in range(3)))
        yield image


def load_folder(folder):
    images, prints, repeats, broken = [], [], 0, 0
    for path in sorted(folder.rglob("*")):
        if path.suffix.lower() not in SUFFIXES or path.name.startswith("."):
            continue
        try:
            with Image.open(path) as opened:
                image = square(opened)
        except Exception:
            broken += 1
            continue
        mark = fingerprint(image)
        if any(bin(mark ^ other).count("1") <= SAME for other in prints):
            repeats += 1
            continue
        prints.append(mark)
        images.append(image)
        if len(images) % 100 == 0:
            print(f"  {len(images)} photos", flush=True)
    print(f"kept {len(images)}, dropped {repeats} near duplicates, {broken} would not open")
    return images


def normalize(batch):
    """Stored as 0 to 255 to stay small. The model wants numbers from -1 to 1."""
    return batch.float() / 127.5 - 1


def main():
    parser = argparse.ArgumentParser(description="Prepare a folder of photos for training")
    parser.add_argument("folder", type=Path, nargs="?")
    parser.add_argument("-s", dest="shapes", type=int, help="make this many invented shapes instead")
    parser.add_argument("-o", dest="out", type=Path, default=Path("data/photos.pt"))
    args = parser.parse_args()

    if args.shapes:
        images = list(invented_shapes(args.shapes))
    elif args.folder and args.folder.expanduser().is_dir():
        images = load_folder(args.folder.expanduser())
    else:
        sys.exit("give me a folder of photos, or -s 300 for invented shapes")
    if len(images) < 20:
        sys.exit(f"only {len(images)} images, which is too few to train on")
    if len(images) < 200 and not args.shapes:
        print("under 200 photos the model will mostly memorize them, see the README")

    # Shuffled once here, so the photos held back for checking are a fair mix.
    random.Random(0).shuffle(images)
    pixels = torch.from_numpy(np.stack([np.asarray(image) for image in images]))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    torch.save(pixels.permute(0, 3, 1, 2).contiguous(), args.out)
    print(f"wrote {args.out}: {len(images)} images, {SIZE} by {SIZE}")


if __name__ == "__main__":
    main()
