# SPEC: Train an Image Model

The spec the starter code was written from. Paste it into your assistant with
the first prompt in [prompts.md](prompts.md), or change it first.

## One sentence

A small diffusion model, trained from scratch on a few hundred of my own photos
on my own laptop, so I understand how image models work.

## Inputs

- A folder of photos: JPEG, PNG, HEIC, WebP or TIFF
- Sample data: `python3 dataset.py -s 300` draws 300 invented shapes

## Outputs

- `data/photos.pt`: every image as 3 by 64 by 64 whole numbers from 0 to 255
- `samples/step-NNNNNN.png`: 16 images every 500 steps, from the same static
- `checkpoints/last.pt`: enough to continue or to generate
- `checkpoints/log.csv`: `step`, `train_loss`, `held_back_loss`
- `samples/generated.png` from `sample.py`

## Out of scope

- Text prompts
- Anything larger than 64 by 64
- Starting from someone else's trained model

## Constraints

- Runs where: local only, on MPS, CUDA or CPU, picked automatically
- Python 3.10+, PyTorch, numpy, Pillow
- The network predicts the noise. 1,000 noise levels, linear schedule
- UNet at 64, 32, 16 and 8 pixels, attention at 16 and 8
- One photo in ten is held back and never trained on
- Samples come from a running average of the weights
- Near duplicates are dropped: fingerprints that differ in 5 of 64 bits or fewer

## Milestones

### M1: Data
- Build: `dataset.py`
- Acceptance check: `python3 dataset.py -s 300` prints
  `wrote data/photos.pt: 300 images, 64 by 64`

### M2: It runs
- Build: the UNet and the training loop
- Acceptance check: `python3 train.py -n 100 -e 100` names the device, says
  `270 photos to train on, 30 held back`, and writes `samples/step-000100.png`

### M3: It learns
- Build: nothing new
- Acceptance check: after `python3 train.py -n 2000` on the shapes, the
  `held_back_loss` at step 2,000 is lower than at step 500, and the last grid
  looks less like static than the first

### M4: It continues
- Build: checkpoints and `-r`
- Acceptance check: stop with Ctrl+C, run `python3 train.py -r`, and the next step
  printed is higher than the one it stopped at

### M5: New images
- Build: `sample.py`
- Acceptance check: `python3 sample.py -s 1 -o a.png` and the same command with
  `-o b.png` give two images that look the same. `-c` puts a training image
  next to each sample

## Done means

- [ ] Every acceptance check passes on the shapes
- [ ] One day of training on my own photos, with my real steps per second noted
- [ ] An honest answer to: did it learn my photos, or remember them?
