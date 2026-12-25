#!/usr/bin/env python3
"""Make images from a trained checkpoint.

    python3 sample.py               16 images in samples/generated.png
    python3 sample.py -s 3          different static, different images
    python3 sample.py -c            each image next to the training photo closest to it
"""
import argparse
import sys
from pathlib import Path

import torch

from dataset import normalize
from diffusion import Diffusion, UNet, pick_device, save_grid


def closest(images, photos):
    """For each image, the most similar photo pixel by pixel, mirrored ones included."""
    both = torch.cat([photos, photos.flip(3)])
    return torch.stack([both[((both - image) ** 2).mean(dim=(1, 2, 3)).argmin()] for image in images])


def main():
    parser = argparse.ArgumentParser(description="Generate images from a checkpoint")
    parser.add_argument("-k", dest="checkpoint", type=Path, default=Path("checkpoints/last.pt"))
    parser.add_argument("-n", dest="count", type=int, default=16)
    parser.add_argument("-s", dest="seed", type=int, default=0, help="which static to start from")
    parser.add_argument("-t", dest="steps", type=int, default=100, help="how many steps to remove the noise in")
    parser.add_argument("-c", dest="compare", action="store_true", help="show the closest training photo")
    parser.add_argument("-d", dest="data", type=Path, default=Path("data/photos.pt"))
    parser.add_argument("-o", dest="out", type=Path, default=Path("samples/generated.png"))
    parser.add_argument("-D", dest="device", help="mps, cuda or cpu")
    args = parser.parse_args()
    if not args.checkpoint.exists():
        sys.exit(f"{args.checkpoint} not found, run train.py first")

    device = pick_device(args.device)
    saved = torch.load(args.checkpoint, map_location="cpu", weights_only=True)
    model = UNet(saved["width"]).to(device).eval()
    model.load_state_dict(saved["average"])

    rng = torch.Generator().manual_seed(args.seed)
    diffusion, images = Diffusion(device), []
    for start in range(0, args.count, 16):
        static = torch.randn(min(16, args.count - start), 3, 64, 64, generator=rng).to(device)
        images.append(diffusion.sample(model, static, args.steps).cpu())
    images = torch.cat(images)

    columns = 4
    if args.compare:
        photos = normalize(torch.load(args.data, weights_only=True))
        images = torch.stack([images, closest(images, photos)], dim=1).flatten(0, 1)
        print("in each pair, the left one is generated and the right one is your closest photo")
    save_grid(images, args.out, columns)
    print(f"wrote {args.out} from step {saved['step']}")


if __name__ == "__main__":
    main()
