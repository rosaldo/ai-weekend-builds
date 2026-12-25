# Prompts: Train an Image Model

Every prompt from the [README](README.md), in order. Each one asks the agent to
look first and holds back the next step, for the reason in the
[build guide](../BUILD-GUIDE.md).

## Prompt 1: Start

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

## Prompt 2: Read the training

```
Here is checkpoints/log.csv: {paste it}
And here is what I see in the latest grid in samples/: {describe it, or attach
the grid of shapes}

Tell me which of these is happening: still learning, overfitting, or stuck.
Point at the rows that show it. Then give me one thing to change, what I should
see in the next 5,000 steps if you are right, and what I would see if you are
wrong. Do not change any code yet.
```

## Prompt 3: Take a piece out

```
Change one thing in diffusion.py so I can see what it does: take the attention
blocks out. Keep everything else the same, train on the 300 shapes for 5,000
steps with and without them, in two separate folders, and put the two final
grids and the two held back losses side by side. Tell me what the comparison
can and cannot show with one run each.
```

## Tuning

- **It downloads a trained model to get better pictures**: add "from scratch only.
  I want to understand it, and ugly is fine."
- **It changes five settings at once**: add "one change per run, or we learn
  nothing."
- **It promises a time**: ask for the steps per second it measured, and do the
  division yourself.
- **It raises the resolution**: add "64 by 64 stays. 128 has four times the
  pixels, so every step takes about four times as long."

## A note on privacy

Your photos stay on your disk, and so should the grids, because a model this
small can repeat what it saw. Describe a grid to a cloud assistant in words, or
show it the one with the shapes.
