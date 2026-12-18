# 国内処理LLM調査 再現スクリプト

2026-12-19に作成した「日本国内で処理できるLLMモデル」表（Bedrock / Azure / Gemini）の
根拠取得と実実行確認を再現するためのスクリプト群。

## 表ファイルとの対応

| 表 | 対応スクリプト |
|---|---|
| Bedrock国内処理モデル一覧（54モデル） | `bedrock_list_domestic.py`（モデル列挙）、`bedrock_1plus1.py`（1+1=結果）、`bedrock_rerank_experiment.py`（リランク実験）、`bedrock_voxtral_konnichiwa.py`（音声実験） |
| Azure国内処理モデル一覧（東日本18モデル） | `azure_list_domestic.py`（モデル列挙＋料金メーター取得） |
| Gemini国内処理モデル一覧（東京） | `gemini_1plus1.py`（1+1=結果） |

料金・対応言語・入出力種別の一部は各社の公式料金ページ／モデルカードで確認したもので、
スクリプトだけでは表全体は再生成できない（Azure料金メーター取得は含む）。

## スクリプト一覧

### bedrock_list_domestic.py
AWS CLIで東京/大阪の推論プロファイルと基盤モデルを取得し、
jp.プロファイル（宛先が東京+大阪のみ）と東京/大阪In-Region
（ON_DEMAND直接呼び出し可）モデルをJSON出力する。推論しないため課金なし。

```bash
python3 bedrock_list_domestic.py --out bedrock-domestic.json
# AWS CLIのパスを変える場合: AWS_CLI=aws python3 bedrock_list_domestic.py
```

### bedrock_1plus1.py
指定モデル群へConverse APIで「1+1=」を実行し、応答・トークン数・
レイテンシをJSON保存する。既定はjp. 9モデル、引数でモデル指定可。

```bash
python3 bedrock_1plus1.py
python3 bedrock_1plus1.py amazon.nova-lite-v1:0 --max-tokens 64
```

### bedrock_rerank_experiment.py
Amazon Rerank 1.0 / Cohere Rerank 3.5（東京In-Region）に
クエリ「1+1=」、候補文書「1」〜「10」を渡して順位表を出力する。

```bash
python3 bedrock_rerank_experiment.py
```

### bedrock_voxtral_konnichiwa.py
Polly（東京、Mizuki）で「こんにちは」を合成し、Voxtral Mini 3B /
Small 24BへConverse APIで音声入力する。
Nova Sonic系は双方向ストリーム専用のため対象外。

```bash
python3 bedrock_voxtral_konnichiwa.py
```

### azure_list_domestic.py
Azure CLIで東日本/西日本のモデル一覧を取得し、リージョナル
「Standard」（従量課金）または「ProvisionedManaged」（リージョンPTU）
SKUのあるモデルを重複排除して出力する。Retail Prices API
（serviceName='Foundry Models'、東日本）の料金メーター取得も含む。
デプロイや推論はしないため課金なし。PTU購入もしない。

```bash
python3 azure_list_domestic.py --out azure-domestic.json --prices-out azure-prices.json
# Azure CLIのパスを変える場合: AZ_CLI=az python3 azure_list_domestic.py
```

### gemini_1plus1.py
Vertex AI東京（asia-northeast1）エンドポイントで
Gemini 3.8 Flash / 3.5 Flash / 2.5 Pro / 2.5 Flashに「1+1=」、
埋め込み2モデルにpredict「1+1=」を実行する。
プロジェクトは引数か環境変数で指定する（コードに埋め込まない）。
対象プロジェクトで aiplatform.googleapis.com が有効・課金有効なことが前提。

```bash
python3 gemini_1plus1.py --project YOUR_PROJECT
# または GCP_PROJECT=YOUR_PROJECT python3 gemini_1plus1.py
```

注意: 東京エンドポイントの従量課金だけではML処理の国内保証にならない。
保証にはSingle Zone Provisioned Throughputが必要だが、本スクリプトは
PTを購入しない。

## 課金目安

- 一覧取得系（bedrock_list_domestic.py / azure_list_domestic.py）: 無料
- 1+1=実実行（bedrock_1plus1.py / gemini_1plus1.py）: 合計数円程度
  （最小トークン・各モデル1回。思考モデルの出力トークンで多少増える）
- リランク実験・音声実験: 1円未満
- PT（Gemini Provisioned Throughput）/ PTU（Azure）の購入は一切しない。
  どちらも最小構成で月数十万〜数百万円規模のため、調査では料金確認のみ。

## 前提・注意

- 各CLI（AWS CLI / Azure CLI / gcloud）が認証済みであること。
  認証情報・トークン・APIキーはスクリプトに含めない。
- CLIのパスは環境変数（AWS_CLI / AZ_CLI / GCLOUD_CLI）で上書きできる。
- モデルの提供状況・料金は変わるため、再実行時点の結果が
  2026-12-19の表と異なる場合がある。
