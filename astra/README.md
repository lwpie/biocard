# Astra · Woodgrain v5

Ingress Enlightened 玩家卡，代号 **lwpie**，呼号 **BD1FID**，自 **2018** 年起。

| 成品 | 规格 |
| --- | --- |
| [屏幕版 PNG](output/lwpie-enlightened-woodgrain-v5.png) | 1500 × 2100 像素，600 dpi，sRGB |
| [印刷版 PDF](output/lwpie-enlightened-woodgrain-v5-print.pdf) | 裁切后 63.5 × 88.9 mm，四边各含 3 mm 出血。页面为 69.5 × 94.9 mm，内含 TrimBox 和 sRGB 配置文件 |

## 构建

在 Debian 13 上安装渲染工具与字体。

```sh
sudo apt install python3-pil python3-pypdf libcairo2 librsvg2-2 poppler-utils fontconfig \
  libgs-common fonts-inter fonts-paratype fonts-roboto-unhinted
```

在仓库根目录运行以下命令。

```sh
python3 astra/build.py
```

两份成品会写入 `astra/output/`。可用 `--output-dir <目录>` 将试印稿导出到其他位置。

## 编辑卡面

[card.svg](card.svg) 包含文字、徽记路径、裁切蒙版和图层位置。排版使用 Inter Display Bold、Roboto Condensed Medium、PT Mono Regular 与 Bold。导出会嵌入字体，并分别生成带出血的 PDF 和裁切后的 PNG。

[assets/](assets/) 收录已抠出的猫像、浅色木纹，以及与木纹对齐的绿色油墨纹理。三份素材均已检查并去除拍摄元数据，安装依赖后可离线构建。

INGRESS 字标和 Enlightened 徽记的路径取自 [Ingress 官网](https://www.ingress.com/en)。
