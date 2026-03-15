# World Temperature Anomaly Map

Visualizes global temperature anomalies from 1880 to present, showing the progression of global warming through an animated heatmap and graph.

## Features

- Interactive world map with temperature anomaly heatmap
- Time-series animation from 1880 to 2025
- Play/pause, speed control, and year slider
- Global average temperature anomaly graph
- Responsive design (9:16 portrait orientation)

## Quick Start

```bash
docker compose up -d
# Open http://localhost:8888
```

## Data Sources

- **Global Data**: NASA GISTEMP v4 (Land-Ocean Temperature Index)
- **Country Data**: Berkeley Earth via [compgeolab/temperature-data](https://github.com/compgeolab/temperature-data)

Baseline period: 1951-1980

## Tech Stack

- HTML5 Canvas
- Vanilla JavaScript (no frameworks)
- CSS3 animations
- Nginx + Docker

---

# 世界気温偏差マップ

1880年から現在までの世界の気温偏差を可視化し、地球温暖化の進行をアニメーションヒートマップとグラフで表示します。

## 機能

- 気温偏差ヒートマップ付き世界地図
- 1880年〜2025年の時系列アニメーション
- 再生/一時停止、速度調整、年スライダー
- 全球平均気温偏差グラフ
- レスポンシブデザイン（9:16縦長対応）

## クイックスタート

```bash
docker compose up -d
# http://localhost:8888 を開く
```

## データソース

- **グローバルデータ**: NASA GISTEMP v4（陸海気温指数）
- **国別データ**: Berkeley Earth（compgeolab/temperature-data経由）

基準期間: 1951-1980年
