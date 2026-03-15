# アーキテクチャドキュメント

## ディレクトリ構成

```
world-temperature-anomaly/
├── PROMPT.md                 # 要求仕様
├── README.md                 # プロジェクト説明
├── CONVERSATION.md           # 設計・実装の記録
├── Dockerfile                # Dockerイメージ定義
├── docker-compose.yml        # Docker Compose設定
├── nginx.conf                # Nginx設定
├── .gitignore
├── doc/
│   └── architecture.md       # 本ドキュメント
├── scripts/
│   ├── fetch_data.py         # データ取得スクリプト
│   └── calculate_global.py   # グローバルデータ計算
└── src/
    ├── index.html            # メインアプリ
    ├── summary.html          # サマリーページ
    ├── js/
    │   └── app.js            # アプリケーションロジック
    └── data/
        ├── countries.geojson # 世界地図GeoJSON
        ├── country_anomalies.json # 国別気温偏差
        ├── global_anomalies.json  # グローバル気温偏差
        └── metadata.json     # メタデータ
```

## 使用ライブラリ

| ライブラリ | バージョン | 用途 |
|-----------|-----------|------|
| なし | - | バニラJSのみ使用 |

## コンテナレベルのデータフロー

```mermaid
graph LR
    subgraph Docker["Docker Container (nginx:alpine)"]
        Nginx["Nginx<br/>:80"]
        HTML["index.html"]
        JS["app.js"]
        Data["data/*.json"]
    end

    Browser["Browser<br/>:8888"] -->|HTTP| Nginx
    Nginx --> HTML
    HTML --> JS
    JS -->|fetch| Data
```

## モジュールレベルのデータフロー

```mermaid
graph TD
    subgraph Data["Data Files"]
        GeoJSON["countries.geojson"]
        CountryData["country_anomalies.json"]
        GlobalData["global_anomalies.json"]
    end

    subgraph App["TemperatureMap Class"]
        Init["init()"]
        LoadData["loadData()"]
        SetupCanvas["setupCanvas()"]
        SetupControls["setupControls()"]
        Render["render()"]

        subgraph Rendering
            RenderMap["renderMap()"]
            RenderGraph["renderGraph()"]
            UpdateUI["updateUI()"]
        end
    end

    subgraph UI["User Interface"]
        MapCanvas["Map Canvas"]
        GraphCanvas["Graph Canvas"]
        Controls["Controls<br/>(Play, Slider, Speed)"]
    end

    Init --> LoadData
    LoadData --> GeoJSON
    LoadData --> CountryData
    LoadData --> GlobalData
    Init --> SetupCanvas
    Init --> SetupControls
    Init --> Render

    Render --> RenderMap
    Render --> RenderGraph
    Render --> UpdateUI

    RenderMap --> MapCanvas
    RenderGraph --> GraphCanvas
    UpdateUI --> Controls

    Controls -->|User Input| Render
```

## アニメーションフロー

```mermaid
sequenceDiagram
    participant User
    participant Controls
    participant App
    participant Canvas

    User->>Controls: Click Play
    Controls->>App: startAnimation()

    loop Every {speed}ms
        App->>App: currentYear++
        App->>Canvas: renderMap()
        App->>Canvas: renderGraph()
        App->>Controls: updateUI()
    end

    User->>Controls: Click Pause
    Controls->>App: stopAnimation()
```

## データ構造

### country_anomalies.json

```json
{
    "USA": {
        "1880": -0.15,
        "1881": -0.22,
        ...
    },
    "JPN": {
        "1880": -0.31,
        ...
    }
}
```

### global_anomalies.json

```json
{
    "1880": -0.16,
    "1881": -0.08,
    ...
    "2025": 1.35
}
```

## カラーマッピング

| 気温偏差 | 色 |
|---------|-----|
| -2°C以下 | 青 (#0066ff) |
| 0°C | 白 (#ffffff) |
| +2°C以上 | 赤 (#ff4400) |
