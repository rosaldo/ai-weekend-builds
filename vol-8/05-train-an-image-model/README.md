# 05: Train an Image Model

**Status: starter code, smoke tested.** The checks in [SPEC.md](SPEC.md) passed on
my laptop with the 300 invented shapes, in a shorter version: 1,500 steps with
the half-width network, `-w 32`. Nobody has trained it for a day on real photos
yet, so everything below about long runs is an estimate and marked as such.

You train a small image model from nothing, on your own photos, on your own
laptop. In the beginning it produces static. Some hours later there are blurry
shapes with the colors of your pictures, because those are the only pictures it
has ever seen.

**This is a toy, built from scratch to understand the method. It does not
replace a trained model.** The ones you know learned from millions of images and
understand text. This one learns from a few hundred, takes no prompt, and draws
at 64 by 64 pixels.

| Difficulty | Time | Suggested stack |
|-|-|-|
| Advanced | Full day | Python, PyTorch, Apple Silicon (MPS) or CPU |

## What you will have at the end

- `dataset.py`: a folder of photos becomes one file of small square images,
  without the near duplicates
- `train.py`: the training loop, with a grid of samples every 500 steps, so you
  can watch the static turn into something
- `sample.py`: new images from your checkpoint, next to the training photo each
  one is closest to
- A folder of grids that shows the whole day, from step 500 to the last

## What you will learn, and why it matters

- **Diffusion**: the idea behind most image generators. It fits in one short
  function, `loss` in `diffusion.py`
- **Overfitting, where you can see it**: with text it hides, and with your own
  photos you recognize it, because the model starts handing them back to you
- **Why data decides**: 300 photos of one garden give you a better result than
  300 photos of everything, and after a day of training you will know why

## Diffusion in plain words

Take a photo and add a little noise. Add more, and keep going until only static
is left. Destroying a photo is easy, and you know exactly what you added.

So you make a game out of it. Show the network a noisy photo, tell it how noisy
it is, and ask which part is the noise. You know the answer, because you put it
there, so you can score the guess. Repeat that thousands of times and the
network gets good at one thing: **removing noise**.

Then comes the trick. **Start from pure static**, with no photo behind it, and
ask the same question. The network takes away what it thinks is noise, and what
is left looks a little more like the photos it knows. Do that 50 times and you
have an image that never existed.

It has to see big shapes and small details at once, which is why the network is
a **UNet**: it shrinks the image to a summary, then grows it back, and hands the
details across at every size.

## Prerequisites

- Python 3.10+ and the packages in `requirements.txt`
- A Mac with Apple Silicon and 16 GB of memory is comfortable. A CPU works, at
  roughly a tenth of the speed
- A few hundred of your own photos, ideally of one subject: your garden, your
  cat, the view from one window
- A charger, and a day when the laptop can stay on
- No API key

## What runs where

| Part | Runs where |
|-|-|
| Your photos | Read where they are, never changed |
| `data/photos.pt` | Local, small copies of your photos, ignored by git |
| Training and samples | 100% local, on your GPU or CPU |
| Checkpoints | Local, about 180 MB, ignored by git |

Nothing leaves the machine. A model trained on a few hundred photos can
reproduce some of them, so **sharing the checkpoint is close to sharing the
photos**. Keep that in mind when there are people in them.

## Honest numbers

I measured the two speeds on a MacBook Pro with an M2 Pro and 16 GB of memory, in
runs of a few minutes. The rest are estimates.

| What | Expect |
|-|-|
| Photos to see anything | 300 to 500 of one subject |
| Photos for some variety | 2,000 and up |
| Size of the network | 11.4 million parameters, or 2.8 million with `-w 32` |
| Speed, full network | 3.1 to 3.3 steps a second, measured while other programs used the GPU |
| Speed, half width with `-w 32` | 9.5 to 9.8 steps a second, measured |
| Steps in 8 hours at 3 a second | 86,400, if the laptop does not slow down from the heat |
| Speed on a CPU | roughly ten times slower, so use `-w 32` and be patient |

And what those steps look like at 64 by 64, on one subject:

| Steps | In the grid |
|-|-|
| 500 | Static, or flat patches of color |
| 2,000 to 5,000 | Your colors in roughly the right places |
| 10,000 to 20,000 | Shapes you can name if you know the photos |
| 50,000 | The best this setup gives you: small, soft, sometimes convincing |

Faces, hands and text will look wrong. If your photos are all different, expect
color and mood, and no objects.

## How it works

```
your photos
   |   dataset.py: turn upright, center crop, 64 by 64, drop near duplicates
   v
data/photos.pt          10% held back, never trained on
   |
   |   train.py, thousands of times:
   |     take 32 photos, mirror half of them
   |     pick a noise level from 0 to 999 for each, add that much noise
   |     UNet guesses the noise
   |     compare with the real noise, nudge the network
   |
   |   every 500 steps: samples/step-000500.png and checkpoints/last.pt
   v
sample.py               static, 100 steps of removing noise, an image
```

## Start with this prompt

Paste this into Claude Code or Codex, opened in this folder:

```
I want to train a small diffusion model from scratch on my own photos, to
understand how image models work. The starter is in this folder: dataset.py,
diffusion.py, train.py, sample.py, and SPEC.md.

Read them first. Then explain, with the line numbers, where the noise is added,
what the network is asked to predict, and how sample.py gets from static to an
image. After that, make 300 invented shapes with python3 dataset.py -s 300,
train for 200 steps, and tell me the steps per second on this machine and how
many steps that makes in 8 hours. Do not touch my photos until I confirm the
shapes run works.
```

## Build it

### Step 1: Test it on invented shapes

```
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python3 dataset.py -s 300
python3 train.py -n 2000
```

Circles and squares on plain backgrounds. In my short run the grid was static at
step 300 and had colored blobs and squares by step 1,500, and the loss on the held
back shapes fell from 0.044 to 0.011. If the grids do not move away from
static here, something is broken, and you found out before lunch. The first line
names your device, so check that it says `mps` on a Mac.

### Step 2: Prepare your own photos

```
python3 dataset.py ~/Pictures/garden
```

It prints how many it kept and how many near duplicates it dropped. Ten shots of
the same second would teach the model that this second is ten times as important.

### Step 3: Train

```
python3 train.py
```

Without `-r` it starts over from zero and replaces the last checkpoint, which is
what you want after the shapes. On a Mac, `caffeinate -i python3 train.py` keeps
it awake. Press Ctrl+C whenever you like, and continue with:

```
python3 train.py -r
```

### Step 4: Read the grids and the log

Every grid starts from the same static, so you can put step 5,000 next to step
20,000 and compare square by square. When you are not sure what you see:

```
Here is checkpoints/log.csv: {paste it}
And here is what I see in the latest grid in samples/: {describe it, or attach
the grid of shapes}

Tell me which of these is happening: still learning, overfitting, or stuck.
Point at the rows that show it. Then give me one thing to change, what I should
see in the next 5,000 steps if you are right, and what I would see if you are
wrong. Do not change any code yet.
```

### Step 5: Make new images

```
python3 sample.py -s 1
python3 sample.py -c -o samples/compare.png
```

The second command puts each image next to the closest photo in your set. This is
the one that tells you whether the model learned or memorized.

### Step 6: Take a piece out

You understand a part once you have seen what happens without it:

```
Change one thing in diffusion.py so I can see what it does: take the attention
blocks out. Keep everything else the same, train on the 300 shapes for 5,000
steps with and without them, in two separate folders, and put the two final
grids and the two held back losses side by side. Tell me what the comparison
can and cannot show with one run each.
```

## What overfitting looks like

The model has two ways to get a better score. It can learn what your garden
looks like, or it can remember your photos. With a few hundred photos and enough
hours, it will do more and more of the second.

- **In the log:** `train_loss` keeps falling and `held_back_loss` stops, then
  climbs. The held back photos are the ones it never saw. Look at the trend over
  many rows, because single rows jump around
- **In the grid:** the samples get sharper and you start recognizing them
- **In `sample.py -c`:** the pairs match

More photos help most. After that, stop earlier. The script already mirrors half
the photos and uses dropout for the same reason. `last.pt` is overwritten on
every save, so copy it when you see a grid you like.

## Verify checklist

- [ ] The first line of training names the device you expected
- [ ] The shapes run moves from static to flat colors and blobs
- [ ] `dataset.py` keeps a believable number of your photos
- [ ] Ctrl+C, then `-r`, continues at the same step
- [ ] The same `-s` gives the same images twice on the same machine
- [ ] You looked at the pairs from `sample.py -c` before showing anyone

## Extend it

- Tell it what to draw: give each photo a label, such as a season, and add it to
  the noise level the network already gets
- Save the image at every tenth step of sampling, and make a strip that goes
  from static to photo
- Train on two subjects and see whether it mixes them
- Compare 10, 50 and 250 sampling steps from the same static

## Common pitfalls

- **macOS stops the GPU.** It happened to me at around step 400, while a local model
  was running next to it. The script exits and tells you to carry on with `-r`,
  and you lose the steps since the last checkpoint. For a run you do not watch,
  let the shell restart it: `until python3 train.py -r; do sleep 5; done`. That
  needs one checkpoint to exist.
- **It runs out of memory.** Lower the batch with `-b 16`, then the width with
  `-w 32`. A new width needs a new run, because the old checkpoint does not fit.
- **The loss looks stuck.** It drops fast and then barely moves, while the
  samples keep getting better. Judge by the grids.
- **It trains on the CPU of a Mac.** Your Python may be an Intel build. Check the
  first line of output, and install a native one.
- **The laptop is hot and slow.** Laptops slow down when they heat up. Give it
  air, and expect the speed to drop after the first minutes.
- **Too many subjects.** Start with one.

## Files

- `dataset.py`: crop, resize, dedupe, normalize, and the invented shapes
- `diffusion.py`: the UNet, the noise, and the sampling
- `train.py`: the loop, the grids, the log and the checkpoints
- `sample.py`: new images, and the closest photo to each
- `requirements.txt`: PyTorch, numpy, Pillow, and HEIC support
- [SPEC.md](SPEC.md): the spec, with acceptance checks
- [prompts.md](prompts.md): every prompt on this page

## Made by

[@qendresahhoti](https://instagram.com/qendresahhoti) on Instagram, [@qbuilder](https://tiktok.com/@qbuilder) on TikTok.
