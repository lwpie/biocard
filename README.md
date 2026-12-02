# Astra

lwpie 的彩色木纹版 Enlightened Bio Card。卡面以原照中的门沿为界，绿色阵营徽记叠印在木纹上。

<img src="astra/output/lwpie-enlightened-woodgrain-v5.png" width="300" alt="白猫从浅色木门后探头，木纹上印有绿色 Enlightened 徽记">

[高清 PNG](astra/output/lwpie-enlightened-woodgrain-v5.png) · [印刷 PDF](astra/output/lwpie-enlightened-woodgrain-v5-print.pdf) · [源文件与构建说明](astra/README.md)

---

# Gaze

lwpie 的 Ingress Enlightened Bio Card。

<img src="out/lwpie-gaze.png" width="360" alt="Gaze：一双绿色的猫眼，代号 lwpie 横跨照片的下缘">

一张猫的特写被裁到只剩两只眼睛。画面没有上边缘，从卡片自身的黑里浮现，在一条硬边上结束；代号横跨这条边，过线变色。全卡只有黑、骨白和一种绿：虹膜和阵营徽标。

## 成品

| 文件 | 用途 |
|---|---|
| `out/lwpie-gaze-print.pdf` | 送印：69 × 94 mm，含四边各 3 mm 出血，裁切后 63 × 88 mm |
| `out/lwpie-gaze-print.png` | 同一页面的 600 dpi 位图 |
| `out/lwpie-gaze.png` | 裁切后的卡面，600 dpi，用于屏幕 |

颜色按 sRGB 取值，但文件都没有嵌入 ICC 配置文件（PDF 是 DeviceRGB），送印时请按 sRGB 解读。虹膜和徽标的绿（`#03DC03`）超出常规四色印刷的色域，印出来会比屏幕上暗一些；这张卡还没有打过样。

## 源文件

| 文件 | 内容 |
|---|---|
| `gaze.tex` | 卡片本体（XeLaTeX + TikZ） |
| `enl-glyph.tex` | Enlightened 徽标的路径 |
| `eyes.jpg` | 照片层 |
| `make-eyes.py` | 从原始照片生成 `eyes.jpg` 的全部步骤 |
| `fonts/` | Martian Mono 的三个静态字重 |
| `build.sh` | 构建脚本 |

## 构建

```sh
./build.sh
```

需要 XeLaTeX（含 TikZ、fontspec）和 poppler-utils，结果写入 `out/`。

重新构建后两张 PNG 与仓库里的逐位相同；PDF 每次的日期、字体子集前缀和文件 ID 都不同，所以 `git status` 会显示 `out/lwpie-gaze-print.pdf` 已修改。页面内容不变，可用 `git restore out/lwpie-gaze-print.pdf` 还原。

照片层已经生成好，放在仓库里；原始照片不在仓库里。要重新生成照片层，需要 Python 3 以及 pillow、numpy、scipy、opencv-python-headless：

```sh
python3 make-eyes.py 原始照片.jpeg eyes.jpg
```

## 来源与许可

- 字体是 Martian Mono，© 2021 The Martian Mono Project Authors，以 SIL Open Font License 1.1 授权（`fonts/OFL-MartianMono.txt`）。这里的三个字重是从可变字体 `MartianMono[wdth,wght].ttf`（字体自身的版本号 1.000；在[上游仓库](https://github.com/evilmartians/mono)里是 v1.1.0 标签下 `fonts/variable/` 中的文件）切出的静态实例（wdth 87.5；wght 800、700、500），只改写了 name 记录。
- Enlightened 徽标（`enl-glyph.tex`）取自 [cr0ybot/ingress-logos](https://github.com/cr0ybot/ingress-logos)（作者 cr0ybot 及贡献者）的 [`enlightened_bw/enlightened_bw.svg`](https://github.com/cr0ybot/ingress-logos/blob/master/enlightened_bw/enlightened_bw.svg)，该仓库以 [CC BY-NC-SA 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/) 授权。有改动：只用了其中六条黑色路径，转成 TikZ 路径，缩放到高度 1 并居中，在卡面上填成绿色。`enl-glyph.tex` 以及卡面上的这枚徽标以同一许可（CC BY-NC-SA 3.0：署名、非商业性使用、相同方式共享）提供；这项许可只涉及这份矢量图，不涉及徽标本身的权利。
- Ingress 及其阵营徽标是其权利人的商标。这是玩家自制的卡片，与官方无关，不用于出售。

以上许可只适用于所列的第三方内容。
