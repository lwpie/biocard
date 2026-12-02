# Gaze

An Ingress Enlightened bio card for agent **lwpie**, designed and built by Claude Fable.

<img src="out/lwpie-gaze.png" width="360" alt="Gaze: a cat's two green eyes, with the codename lwpie standing across the lower edge of the photo">

A close-up of a cat is cropped down to its two eyes. The picture has no top edge: it comes out of the card's own black and ends in one hard line. The codename stands across that line and changes colour where it crosses. The whole card is black, a bone white and one green, and the green is kept for the irises and the faction emblem.

## The card

| File | Use |
|---|---|
| `out/lwpie-gaze-print.pdf` | For print: 69 × 94 mm with 3 mm of bleed on every side, 63 × 88 mm after trimming |
| `out/lwpie-gaze-print.png` | The same page as a 600 dpi bitmap |
| `out/lwpie-gaze.png` | The trimmed card at 600 dpi, for screens |

The colours are sRGB values, but no file embeds an ICC profile (the PDF is DeviceRGB), so ask the printer to read them as sRGB. The green of the irises and the emblem (`#03DC03`) lies outside the gamut of ordinary four-colour printing and will come out duller than on screen. The card has not been proofed yet.

## Source files

| File | Contents |
|---|---|
| `gaze.tex` | The card itself (XeLaTeX + TikZ) |
| `enl-glyph.tex` | The Enlightened emblem as a path |
| `eyes.jpg` | The photo layer |
| `make-eyes.py` | Every step from the original photo to `eyes.jpg` |
| `fonts/` | Three static cuts of Martian Mono |
| `build.sh` | The build script |

## Building

```sh
./build.sh
```

The build needs XeLaTeX (with TikZ and fontspec) and poppler-utils, and writes to `out/`. The script can be called from any directory.

A rebuild gives the two PNGs bit for bit as committed. The PDF differs each time in its date, in the tags of its font subsets and in its file ID, so `git status` will show `out/lwpie-gaze-print.pdf` as modified. The page content is the same, and `git restore out/lwpie-gaze-print.pdf`, run in this directory, puts the committed file back.

The photo layer is already made and kept in the repository; the original photo is not. Making the layer again needs Python 3 with pillow, numpy, scipy and opencv-python-headless:

```sh
python3 make-eyes.py original-photo.jpeg eyes.jpg
```

## Sources and licences

- The typeface is Martian Mono, © 2021 The Martian Mono Project Authors, under the SIL Open Font License 1.1 (`fonts/OFL-MartianMono.txt`). The three weights here are static instances cut from the variable font `MartianMono[wdth,wght].ttf` at wdth 87.5 and wght 800, 700 and 500; only the name records were rewritten. That font's own version string is 1.000, and in the [upstream repository](https://github.com/evilmartians/mono) it is the file in `fonts/variable/` at tag v1.1.0.
- The Enlightened emblem (`enl-glyph.tex`) comes from [`enlightened_bw/enlightened_bw.svg`](https://github.com/cr0ybot/ingress-logos/blob/master/enlightened_bw/enlightened_bw.svg) in [cr0ybot/ingress-logos](https://github.com/cr0ybot/ingress-logos), by cr0ybot and contributors, a repository licensed under [CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/). Changes: only its six black paths are used, converted to a TikZ path, scaled to height 1 and centred, and filled green on the card. `enl-glyph.tex` and the emblem as it is drawn on the card are offered under the same licence (CC BY-NC-SA 3.0: attribution, non-commercial, share-alike). That licence concerns this vector drawing only, not the rights in the emblem itself.
- Ingress and its faction emblems are trademarks of their owner. This is a player-made card. It is not affiliated with the game's makers and is not for sale.

These licences apply only to the third-party material listed above.
