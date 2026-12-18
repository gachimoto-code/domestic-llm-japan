# Gemini（Vertex AI）国内処理 モデル別表（7モデル）

作成: 2026-12-19 JST。公式ドキュメント確認（2026-12-18クロール版）: Deployments and endpoints https://docs.cloud.google.com/gemini/platform/resources/locations 、Data residency https://docs.cloud.google.com/gemini/platform/resources/data-residency 、料金 https://cloud.google.com/model-garden/pricing 、各モデルページ。
Vertex AIは現在「Gemini platform / Gemini Enterprise Agent Platform」に改称されている。

**重要な前提**: 東京 asia-northeast1 エンドポイントを従量課金で呼ぶだけでは、ML処理が日本国内に留まる保証にならない。公式Data residency文書に「USおよびEU以外でのリージョナルなオンラインML処理にはSingle Zone Provisioned Throughput（SZPT）が必要」と明記されている。Gemini 3.8 Flash / 3.5 Flashは東京がStandard PayGo対象外（PayGoはglobal/us/euのみ）で、東京で国内処理を保証させる経路はSZPT購入のみ（購入はGoogle Cloudアカウント担当者経由、セルフサービスなし）。例外はレガシー埋め込み text-embedding-004 / text-multilingual-embedding-002 で、モデル別表で日本（asia-northeast1）のML処理がコミットされている（2027-04-01退役まで）。
大阪 asia-northeast2 は生成AIモデルのリージョナルエンドポイント自体がなく、Gemini系モデルは使えない。
Gemini API（AI Studioキー）は公式にグローバルエンドポイントのみでリージョン指定・データレジデンシーなしのため対象外。
Gemini 4系（Neon/Hydrogen/Carbon/Argon）は東京対応なし（global/us/euのみ）。gemini-embedding-001 / gemini-embedding-2 も東京なし（ML処理コミットメントはUS/EUのみ）。text-embedding-005 は東京のML処理コミットメントなし（呼べるか未確認）、multimodalembedding@001 は東京対応未確認のため表に入れていない。

料金は入力/出力の$/100万トークン、円換算は1 USD=161.636 JPY。Gemini 3以降はNon-global（リージョナル）がGlobal比+10%。
Provisioned Throughput単価（Non-global）: 1週間契約$7.854/GSU/時、1か月$4.068/GSU/時（月換算約$2,970≒¥480,000）、3か月$3.616/GSU/時、1年$3.014/GSU/時（月換算約$2,200≒¥355,600）。最低購入増分1 GSU。1 GSUの処理量はモデル別（例: 3.8 Flash 675トークン/秒、出力は5倍換算）。
1+1=結果は未実行。既定プロジェクトは aiplatform.googleapis.com が無効で、API有効な別プロジェクトは課金無効のため、実測・実実行できなかった（API有効化はしていない）。

| モデル | 東京 asia-northeast1（従量） | 大阪 asia-northeast2（従量） | Provisioned Throughput（国内保証） | 入力→出力 | 対応言語 | 料金 入力/出力（$/100万トークン） | PT割り当て（1 GSUあたり） | 1+1=結果 |
|---|---|---|---|---|---|---|---|---|
| Gemini 3.8 Flash `gemini-3.8-flash` | ○（実測で呼べた。国内保証なし） | — | ○（SZPT） | テキスト・画像・音声・動画→テキスト | 日本語○・約80言語 | Non-global $1.65 / $8.25（¥267 / ¥1,333）、2026-12-31まで半額 $0.825 / $4.125 | 675 トークン/秒/GSU（40,500 TPM、出力5倍換算） | 2（入11/出1・思考71） |
| Gemini 3.5 Flash `gemini-3.5-flash` | ○（実測で呼べた。国内保証なし） | — | ○（SZPT） | テキスト・画像・音声・動画→テキスト | 日本語○・約80言語 | Non-global $1.65 / $9.90（¥267 / ¥1,600） | 675 トークン/秒/GSU（40,500 TPM、出力6倍換算） | 2（入11/出1・思考66） |
| Gemini 2.5 Pro `gemini-2.5-pro`（退役日2026-10-20経過） | ×（404・実行不可） | — | ○ | テキスト・画像・音声・動画→テキスト | 日本語○・約80言語 | $1.25 / $10（¥202 / ¥1,616）、入力20万超 $2.50 / $15 | 650 トークン/秒/GSU（39,000 TPM、出力8倍換算） | 実行不可（404） |
| Gemini 2.5 Flash `gemini-2.5-flash`（退役日2026-10-20経過） | ×（404・実行不可） | — | ○ | テキスト・画像・音声・動画→テキスト | 日本語○・約80言語 | $0.30 / $2.50（¥48 / ¥404）、音声入力$1.00 | 2,690 トークン/秒/GSU（161,400 TPM、出力9倍換算） | 実行不可（404） |
| Virtual Try-On `virtual-try-on-001`（2027-03-15退役） | ○ | — | ○ | 人物画像＋衣服画像→画像 | 言語概念なし | $0.06/画像（¥9.7） | — |  |
| text-embedding-004（2027-04-01退役） | ○（ML処理コミットあり） | — | 不要（従量で国内保証） | テキスト→埋め込み | 未確認 | 入力 $0.025/100万文字（¥4.0） | — | 実行OK（768次元） |
| text-multilingual-embedding-002（2027-04-01退役） | ○（ML処理コミットあり） | — | 不要（従量で国内保証） | テキスト→埋め込み（768次元） | 日本語○・多言語 | 入力 $0.025/100万文字（¥4.0） | — | 実行OK（768次元） |

注記:
- SZPTは購入リージョン内で全リクエストが処理され、購入量超過分もリージョン内バッファで処理され従量課金される。オンライン推論SLA対象外、ファインチューニング非対応。
- 2.5 Pro / 2.5 Flashはモデルページに退役日2026-10-20と明記され、2026-12-19時点で経過している。現在も呼べるかは未確認で、新規採用の前提にしない方がよい。
- 全体表のチェックマークがテキスト抽出できなかったため、3.6/3.7 Flash・画像系・Veo・TTS等の東京対応は未確認。確認できたモデルだけを表に入れた。


## 1+1=実実行（2026-12-19、東京 asia-northeast1）

Vertex AI APIを有効化して実行。Gemini 3.8 Flash / 3.5 Flashは公式文書では東京PayGo対象外とされていたが、実測では東京エンドポイントで従量課金（ON_DEMAND）で呼べた。ただし国内処理の保証はない。2.5 Pro / 2.5 Flashは404で実行不可（退役済み）。埋め込み2モデルは実行OK。概算費用は合計約$0.0019（約¥0.3）。
