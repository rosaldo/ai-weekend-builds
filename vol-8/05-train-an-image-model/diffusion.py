"""The model and the method: a compact UNet, how noise goes in, how it comes out."""
import math

import torch
import torch.nn.functional as F
from torch import nn

STEPS = 1000    # how many levels of noise there are between a photo and pure static


def pick_device(name=None):
    if name:
        return torch.device(name)
    if torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cuda" if torch.cuda.is_available() else "cpu")


# ===== the network =====

class Block(nn.Module):
    """Two convolutions with the noise level mixed in between, plus a shortcut around them."""

    def __init__(self, inside, outside, time_size, dropout=0.1):
        super().__init__()
        self.first = nn.Sequential(nn.GroupNorm(8, inside), nn.SiLU(),
                                   nn.Conv2d(inside, outside, 3, padding=1))
        self.time = nn.Linear(time_size, outside)
        self.second = nn.Sequential(nn.GroupNorm(8, outside), nn.SiLU(), nn.Dropout(dropout),
                                    nn.Conv2d(outside, outside, 3, padding=1))
        self.shortcut = nn.Conv2d(inside, outside, 1) if inside != outside else nn.Identity()

    def forward(self, x, time):
        h = self.first(x) + self.time(time)[:, :, None, None]
        return self.second(h) + self.shortcut(x)


class Attention(nn.Module):
    """Lets far apart parts of the image look at each other, so a sky agrees with itself."""

    def __init__(self, channels, heads=4):
        super().__init__()
        self.heads = heads
        self.norm = nn.GroupNorm(8, channels)
        self.qkv = nn.Conv2d(channels, channels * 3, 1)
        self.out = nn.Conv2d(channels, channels, 1)

    def forward(self, x):
        b, c, height, width = x.shape
        qkv = self.qkv(self.norm(x)).reshape(b, 3, self.heads, c // self.heads, height * width)
        q, k, v = qkv.transpose(3, 4).unbind(1)
        h = F.scaled_dot_product_attention(q, k, v)
        return x + self.out(h.transpose(2, 3).reshape(b, c, height, width))


class UNet(nn.Module):
    """Down to a small summary of the image, then back up, with the details handed across.

    Input: noisy images and their noise level. Output: a guess at the noise in them.
    """

    def __init__(self, base=64, widths=(1, 2, 3, 4)):
        super().__init__()
        self.base = base
        time_size = base * 4
        self.time = nn.Sequential(nn.Linear(base, time_size), nn.SiLU(),
                                  nn.Linear(time_size, time_size))
        channels = [base * w for w in widths]       # at 64, 32, 16 and 8 pixels
        self.start = nn.Conv2d(3, base, 3, padding=1)

        self.down, self.shrink = nn.ModuleList(), nn.ModuleList()
        now = base
        for level, wide in enumerate(channels):
            attend = Attention(wide) if level >= 2 else nn.Identity()
            self.down.append(nn.ModuleList([Block(now, wide, time_size), attend]))
            last = level == len(channels) - 1
            self.shrink.append(nn.Identity() if last else nn.Conv2d(wide, wide, 3, stride=2, padding=1))
            now = wide

        self.middle = nn.ModuleList([Block(now, now, time_size), Attention(now),
                                     Block(now, now, time_size)])

        self.up, self.grow = nn.ModuleList(), nn.ModuleList()
        for level, wide in reversed(list(enumerate(channels))):
            attend = Attention(wide) if level >= 2 else nn.Identity()
            self.up.append(nn.ModuleList([Block(now + wide, wide, time_size), attend]))
            self.grow.append(nn.Identity() if level == 0 else nn.Sequential(
                nn.Upsample(scale_factor=2, mode="nearest"), nn.Conv2d(wide, wide, 3, padding=1)))
            now = wide

        self.end = nn.Sequential(nn.GroupNorm(8, now), nn.SiLU(), nn.Conv2d(now, 3, 3, padding=1))
        nn.init.zeros_(self.end[2].weight)
        nn.init.zeros_(self.end[2].bias)

    def forward(self, x, t):
        half = self.base // 2
        speeds = torch.exp(-math.log(10000) * torch.arange(half, device=x.device) / half)
        angles = t.float()[:, None] * speeds[None]
        time = self.time(torch.cat([angles.sin(), angles.cos()], dim=1))

        x, details = self.start(x), []
        for (block, attend), shrink in zip(self.down, self.shrink):
            x = attend(block(x, time))
            details.append(x)
            x = shrink(x)
        x = self.middle[2](self.middle[1](self.middle[0](x, time)), time)
        for (block, attend), grow in zip(self.up, self.grow):
            x = attend(block(torch.cat([x, details.pop()], dim=1), time))
            x = grow(x)
        return self.end(x)


# ===== noise in, noise out =====

class Diffusion:
    def __init__(self, device):
        steps = torch.linspace(1e-4, 0.02, STEPS)
        # kept[t] is how much of the photo is left at level t: almost all at 0, almost none at 999
        self.kept = torch.cumprod(1 - steps, dim=0).to(device)

    def add_noise(self, photos, noise, t):
        kept = self.kept[t][:, None, None, None]
        return kept.sqrt() * photos + (1 - kept).sqrt() * noise

    def loss(self, model, photos, t=None, noise=None):
        """The whole training idea: add noise you know, ask for it back, score the guess."""
        if t is None:
            t = torch.randint(0, STEPS, (len(photos),), device=photos.device)
        if noise is None:
            noise = torch.randn_like(photos)
        return F.mse_loss(model(self.add_noise(photos, noise, t), t), noise)

    @torch.no_grad()
    def sample(self, model, noise, steps=50):
        """Start from static. Guess the photo, step to slightly less noise, repeat (DDIM)."""
        x = noise
        levels = torch.linspace(STEPS - 1, 0, steps).round().long().tolist()
        for i, level in enumerate(levels):
            t = torch.full((len(x),), level, device=x.device, dtype=torch.long)
            kept = self.kept[level]
            guess = model(x, t)
            photo = ((x - (1 - kept).sqrt() * guess) / kept.sqrt()).clamp(-1, 1)
            if i == len(levels) - 1:
                return photo
            guess = (x - kept.sqrt() * photo) / (1 - kept).sqrt()   # agrees with the clamped photo
            after = self.kept[levels[i + 1]]
            x = after.sqrt() * photo + (1 - after).sqrt() * guess
        return x


def save_grid(images, path, columns, scale=2):
    """Images from -1 to 1 become one PNG, a white line between them."""
    from PIL import Image
    pixels = ((images.clamp(-1, 1) + 1) * 127.5).round().byte().cpu().permute(0, 2, 3, 1).numpy()
    size = pixels.shape[1]
    rows = math.ceil(len(pixels) / columns)
    sheet = Image.new("RGB", (columns * (size + 2) - 2, rows * (size + 2) - 2), "white")
    for i, picture in enumerate(pixels):
        sheet.paste(Image.fromarray(picture), (i % columns * (size + 2), i // columns * (size + 2)))
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.resize((sheet.width * scale, sheet.height * scale), Image.NEAREST).save(path)
