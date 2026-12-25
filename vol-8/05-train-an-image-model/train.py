#!/usr/bin/env python3
"""Train a small diffusion model from scratch on data/photos.pt.

    python3 train.py                    until you press Ctrl+C
    python3 train.py -n 2000            stop at step 2,000
    python3 train.py -r                 carry on from the last checkpoint

Every 500 steps it saves a grid to samples/ and a checkpoint to checkpoints/.
"""
import argparse
import copy
import os
import sys
import time
from pathlib import Path

import torch

from dataset import normalize
from diffusion import STEPS, Diffusion, UNet, pick_device, save_grid


@torch.no_grad()
def check(model, diffusion, photos, batch):
    """Loss on photos the model never trains on, with the same noise every time."""
    rng = torch.Generator().manual_seed(1)
    total = 0.0
    for start in range(0, len(photos), batch):
        part = photos[start:start + batch]
        t = torch.randint(0, STEPS, (len(part),), generator=rng).to(part.device)
        noise = torch.randn(part.shape, generator=rng).to(part.device)
        total += diffusion.loss(model, part, t, noise).item() * len(part)
    return total / len(photos)


def main():
    parser = argparse.ArgumentParser(description="Train a small diffusion model from scratch")
    parser.add_argument("-d", dest="data", type=Path, default=Path("data/photos.pt"))
    parser.add_argument("-n", dest="steps", type=int, default=200_000, help="stop at this step")
    parser.add_argument("-e", dest="every", type=int, default=500, help="save samples every N steps")
    parser.add_argument("-b", dest="batch", type=int, default=32, help="lower it if memory runs out")
    parser.add_argument("-w", dest="width", type=int, default=64, help="model width, a multiple of 8")
    parser.add_argument("-l", dest="rate", type=float, default=2e-4, help="learning rate")
    parser.add_argument("-r", dest="resume", action="store_true", help="carry on from checkpoints/last.pt")
    parser.add_argument("-D", dest="device", help="mps, cuda or cpu, picked for you by default")
    args = parser.parse_args()
    if not args.data.exists():
        sys.exit(f"{args.data} not found, run dataset.py first")

    device = pick_device(args.device)
    torch.manual_seed(0)
    images = torch.load(args.data, weights_only=True)
    held = max(4, len(images) // 10)        # one photo in ten is never trained on
    test = normalize(images[:held]).to(device)
    train = images[held:]

    last = Path("checkpoints/last.pt")
    saved = torch.load(last, map_location="cpu", weights_only=True) if args.resume and last.exists() else None
    if args.resume and saved is None:
        sys.exit(f"nothing to resume, {last} does not exist")
    width = saved["width"] if saved else args.width
    model = UNet(width).to(device)
    average = copy.deepcopy(model).eval().requires_grad_(False)     # a smoothed copy, better samples
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.rate)
    step = 0
    if saved:
        model.load_state_dict(saved["model"])
        average.load_state_dict(saved["average"])
        optimizer.load_state_dict(saved["optimizer"])
        step = saved["step"]

    diffusion = Diffusion(device)
    # The same static every time, so the grids show one image forming across training.
    static = torch.randn(16, 3, 64, 64, generator=torch.Generator().manual_seed(7)).to(device)
    size = sum(p.numel() for p in model.parameters())
    print(f"{len(train)} photos to train on, {held} held back, {size / 1e6:.1f} million parameters, {device}")

    def save():
        last.parent.mkdir(exist_ok=True)
        state = {"model": model.state_dict(), "average": average.state_dict(),
                 "optimizer": optimizer.state_dict(), "step": step, "width": width}
        torch.save(state, last.with_suffix(".tmp"))     # never leave half a checkpoint behind
        os.replace(last.with_suffix(".tmp"), last)

    log = Path("checkpoints/log.csv")
    log.parent.mkdir(exist_ok=True)
    if not saved or not log.exists():
        log.write_text("step,train_loss,held_back_loss\n", encoding="utf-8")

    losses, clock = [], time.time()
    try:
        while step < args.steps:
            pick = torch.randint(0, len(train), (args.batch,))
            photos = normalize(train[pick]).to(device)
            flip = torch.rand(args.batch, device=device) < 0.5      # mirror half of them
            photos = torch.where(flip[:, None, None, None], photos.flip(3), photos)

            loss = diffusion.loss(model, photos)
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            step += 1

            with torch.no_grad():
                keep = min(0.999, step / (step + 10))       # average faster at the start
                for slow, fast in zip(average.parameters(), model.parameters()):
                    slow.lerp_(fast, 1 - keep)
            losses.append(loss.detach())

            if step % 50 == 0:
                print(f"step {step}, loss {torch.stack(losses[-50:]).mean().item():.4f}", flush=True)
            if step % args.every == 0 or step == args.steps:
                speed = len(losses) / (time.time() - clock)
                train_loss = torch.stack(losses).mean().item()
                held_loss = check(average, diffusion, test, args.batch)
                save_grid(diffusion.sample(average, static), Path(f"samples/step-{step:06d}.png"), 4)
                save()
                with log.open("a", encoding="utf-8") as handle:
                    handle.write(f"{step},{train_loss:.5f},{held_loss:.5f}\n")
                print(f"step {step}, train {train_loss:.4f}, held back {held_loss:.4f}, "
                      f"{speed:.2f} steps a second, saved samples/step-{step:06d}.png", flush=True)
                losses, clock = [], time.time()
    except KeyboardInterrupt:
        save()
        print(f"\nstopped at step {step}, saved. Carry on with: python3 train.py -r")
    except RuntimeError as error:
        # macOS stops long GPU work when other apps need the screen. The weights in
        # memory may be damaged by then, so nothing is saved and the last checkpoint stands.
        if "command buffer" not in str(error).lower():
            raise
        sys.exit(f"\nmacOS stopped the GPU at step {step}: {str(error)[:120]}\n"
                 "Carry on from the last checkpoint with: python3 train.py -r")


if __name__ == "__main__":
    main()
