# domestic-llm-japan

日本国内で処理できるLLMの一覧表と再現スクリプト（2026-12-19実測）。

AWS Bedrock / Azure OpenAI / Google Gemini（Vertex AI）について、日本リージョンで処理が完結するモデル、料金、入出力の種類、対応言語、「1+1=」実実行結果をまとめています。

## 結論

- **AWS Bedrock**: 従量課金のまま国内処理が保証される。`jp.`（東京＋大阪）9モデル＋東京In-Region 45モデル＝54モデル。
- **Azure OpenAI**: 東日本Standard（従量課金）は5モデル（チャットはgpt-4oとgpt-4.1-mini、どちらも2027-04-14廃止）。他はPTU（月142万円〜）。
- **Google Gemini**: 東京エンドポイントの従量課金では国内処理の保証なし。保証にはSingle Zone Provisioned Throughput（月約48万円〜）が必要。従量で保証があるのはレガシー埋め込み2モデルのみ。

## 内容

- `tables/bedrock.md` / `tables/bedrock.csv` — Bedrock 54モデル表
- `tables/azure.md` — Azure 東日本Standard/PTU表
- `tables/gemini.md` — Gemini 東京/大阪・PT表
- `data/` — 1+1=実実行の生データJSON
- `scripts/` — 再現スクリプト（詳細は `scripts/README.md`）

料金は2026-12-19時点の実測値です。円換算は1 USD=161.636 JPY。
