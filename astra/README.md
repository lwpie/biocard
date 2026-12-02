# Astra · Woodgrain v5

An Ingress Enlightened player card: codename **lwpie**, call sign **BD1FID**, playing since **2018**.

<img src="output/lwpie-enlightened-woodgrain-v5.png" width="300" alt="A white cat peeks from behind a pale wooden door; a green Enlightened emblem is printed on the wood grain">

A bio card in colour and wood grain. The card is divided along the edge of the door in the original photo, and the green faction emblem is overprinted on the wood grain.

| Output | Specification |
| --- | --- |
| [Screen PNG](output/lwpie-enlightened-woodgrain-v5.png) | 1500 × 2100 px, 600 dpi, sRGB |
| [Print PDF](output/lwpie-enlightened-woodgrain-v5-print.pdf) | 63.5 × 88.9 mm after trimming, with 3 mm of bleed on every side. The page is 69.5 × 94.9 mm and carries a TrimBox and an sRGB profile |

## Building

Install the rendering tools and the fonts on Debian 13.

```sh
sudo apt install python3-pil python3-pypdf libcairo2 librsvg2-2 poppler-utils fontconfig \
  libgs-common fonts-inter fonts-paratype fonts-roboto-unhinted
```

Run the build from the repository root.

```sh
python3 astra/build.py
```

Both outputs are written to `astra/output/`. Pass `--output-dir <directory>` to export a proof somewhere else.

## Editing the card

[card.svg](card.svg) holds the text, the emblem paths, the clipping masks and the positions of the layers. The type is set in Inter Display Bold, Roboto Condensed Medium, and PT Mono Regular and Bold. The export embeds the fonts and writes the PDF with bleed and the trimmed PNG separately.

[assets/](assets/) holds the cut-out portrait of the cat, the pale wood grain, and a green ink texture aligned to the grain. All three have been checked and stripped of capture metadata, and once the dependencies are installed the card builds offline.

The paths of the INGRESS wordmark and the Enlightened emblem are taken from the [Ingress website](https://www.ingress.com/en).
