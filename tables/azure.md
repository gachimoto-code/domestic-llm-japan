# Azure 国内処理 モデル別表（18モデル）

作成: 2026-12-19 JST。Azure CLI `az cognitiveservices model list --location japaneast/japanwest` 実測＋Azure Retail Prices API（serviceName='Foundry Models'、armRegionName='japaneast'、2026-12-19取得）。
国内処理できるのは、東日本（japaneast）でリージョナル「Standard」またはリージョンProvisioned（ProvisionedManaged、PTU）でデプロイできる18モデルのみ。西日本（japanwest）はStandard・Provisionedとも0件。
DataZoneStandardはAPACデータゾーン内処理（日本国内限定ではない）、GlobalStandardは世界中で処理されうる。
料金は入力/出力の$/100万トークン、円換算は1 USD=161.636 JPY。リージョン料金はStandardデプロイの従量課金。Provisioned（PTU）はトークン課金ではなくPTU単位課金（下記）のため、Global/DataZoneのトークン料金は参考値。
1+1=結果は未実行（Azure OpenAIリソースが現在なく、実実行にはリソース作成が必要なため空欄）。

| モデル | 東日本Standard | 東日本PTU | 入力→出力 | 対応言語 | 料金 入力/出力（$/100万トークン） | PTU割り当て（入力換算トークン/分） | 1+1=結果 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| gpt-4o 2024-11-20（Legacy・2027-04-14廃止） | ○ | ○ | テキスト・画像→テキスト | 日本語○・多言語 | $3.025 / $12.1（¥489 / ¥1,956） | 2,500 TPM/PTU（最小50 PTUで125,000 TPM） |  |
| gpt-4.1-mini 2025-04-14（Legacy・2027-04-14廃止） | ○ | ○ | テキスト・画像→テキスト | 日本語○・多言語 | $0.484 / $1.936（¥78 / ¥313） | 14,900 TPM/PTU（最小25 PTUで372,500 TPM） |  |
| text-embedding-ada-002（GA・2028-02-09） | ○ | — | テキスト→埋め込み | 日本語○・多言語 | 入力 $0.121（¥20） | — |  |
| text-embedding-3-small（GA・2028-02-09） | ○ | — | テキスト→埋め込み | 日本語○・多言語 | 入力 $0.025（¥4.0） | — |  |
| text-embedding-3-large（GA・2028-02-09） | ○ | — | テキスト→埋め込み | 日本語○・多言語 | 入力 $0.158（¥26） | — |  |
| gpt-4.1 2025-04-14（Legacy・2027-04-14廃止） | — | ○ | テキスト・画像→テキスト | 日本語○・多言語 | PTU $2.46/PTU/時（¥398） | 3,000 TPM/PTU（最小50 PTUで150,000 TPM） |  |
| gpt-4o 2024-08-06（Deprecating・2027-04-14廃止） | — | ○ | テキスト・画像→テキスト | 日本語○・多言語 | PTU $2.46/PTU/時（¥398） | 2,500 TPM/PTU（最小50 PTUで125,000 TPM） |  |
| gpt-4o 2024-05-13（Deprecating・2027-01-14廃止） | — | ○ | テキスト・画像→テキスト | 日本語○・多言語 | PTU $2.46/PTU/時（¥398） | 2,500 TPM/PTU（最小50 PTUで125,000 TPM） |  |
| gpt-4o-mini 2024-07-18（Deprecating・2027-04-14廃止） | — | ○ | テキスト・画像→テキスト | 日本語○・多言語 | PTU $2.46/PTU/時（¥398） | 37,000 TPM/PTU（最小25 PTUで925,000 TPM） |  |
| gpt-5 2025-08-07（GA・2027-02-09廃止） | — | ○ | テキスト・画像→テキスト | 日本語○・多言語 | PTU $2.46/PTU/時（¥398） | 4,750 TPM/PTU（最小50 PTUで237,500 TPM） |  |
| gpt-5-mini 2025-08-07（GA・2027-07-13廃止） | — | ○ | テキスト・画像→テキスト | 日本語○・多言語 | PTU $2.46/PTU/時（¥398） | 23,750 TPM/PTU（最小25 PTUで593,750 TPM） |  |
| gpt-5.1 2025-11-13（GA・2027-07-13廃止） | — | ○ | テキスト・画像→テキスト | 日本語○・多言語 | PTU $2.46/PTU/時（¥398） | 4,750 TPM/PTU（最小50 PTUで237,500 TPM） |  |
| gpt-5.2 2025-12-11（GA・2027-06-08廃止） | — | ○ | テキスト・画像→テキスト | 日本語○・多言語 | PTU $2.46/PTU/時（¥398） | 3,400 TPM/PTU（最小50 PTUで170,000 TPM） |  |
| gpt-5.4 2026-03-05（GA・2027-09-02廃止） | — | ○ | テキスト・画像→テキスト | 日本語○・多言語 | PTU $2.46/PTU/時（¥398） | 2,400 TPM/PTU（最小50 PTUで120,000 TPM） |  |
| gpt-5.4-mini 2026-03-17（GA・2027-09-21廃止） | — | ○ | テキスト・画像→テキスト | 日本語○・多言語 | PTU $2.46/PTU/時（¥398） | 7,900 TPM/PTU（最小25 PTUで197,500 TPM） |  |
| o1 2024-12-17（Deprecated・2026-11-19廃止） | — | ○ | テキスト・画像→テキスト | 日本語○・多言語 | PTU $2.46/PTU/時（¥398） | 230 TPM/PTU（最小25 PTUで5,750 TPM） |  |
| o3-mini 2025-01-31（Deprecated・2026-11-19廃止） | — | ○ | テキスト→テキスト | 日本語○・多言語 | PTU $2.46/PTU/時（¥398） | 2,500 TPM/PTU（最小25 PTUで62,500 TPM） |  |
| o4-mini 2025-04-16（Deprecated・2026-11-19廃止） | — | ○ | テキスト・画像→テキスト | 日本語○・多言語 | PTU $2.46/PTU/時（¥398） | 5,400 TPM/PTU（最小25 PTUで135,000 TPM） |  |

## PTU（ProvisionedManaged）料金（東日本）

- リージョンPTU従量: $2.46/PTU/時（¥398/PTU/時）
- リージョンPTU予約: 1か月 $352/PTU（¥56,896/PTU）、1年 $3,588/PTU（¥579,950/PTU、月換算$299＝¥48,329）
- 参考: DataZone PTU従量 $1.20/PTU/時（¥194）、Global PTU従量 $1.00/PTU/時（¥162）。予約はDataZone 1か月$312/1年$3,180、Global 1か月$260/1年$2,652。
- 最低PTU数はモデルにより異なる（mini系25 PTU〜等）。リージョンPTUで国内処理するには最低でも月数十万円規模になる。

## 注記

- 東日本（Standard/PTU）（従量課金で国内処理）は5モデルのみ: チャットはgpt-4o 2024-11-20とgpt-4.1-mini（どちらもLegacy、2027-04-14推論廃止）、残りは埋め込み3モデル（GA、2028-02-09）。
- リージョン料金はGlobal比+21%（gpt-4o: $2.50→$3.025、gpt-4.1-mini: $0.40→$0.484、埋め込みも同率）。DataZone料金はGlobal比+20%（埋め込み・gpt-5.2/5.4系で確認）。ただしgpt-4o 1120のDataZone価格メーターは存在するが、東日本モデル一覧にDataZoneStandard SKUはないため表では—とした。同様にgpt-5.1・o4-miniにもDataZone価格メーターはあるがSKUがない。
- o1/o3-mini/o4-miniはDeprecatedで2026-11-19推論廃止日を過ぎている。モデル一覧には残っているが新規デプロイ可否は未確認。
- 入出力の画像対応はMicrosoft公式Transparency Noteで確認（GPT-4o/4.1/5系・o1・o4-miniはVision対応、o3-miniはテキストのみ）。
- 料金メーター略号: Inp/Inpt=入力、Outp/opt=出力、glbl/Gl=Global、DZ/Data Zone=DataZone、regnl/regional=リージョン、cd/cchd/cached=キャッシュ入力（表には含めていない）、pp=Priority Processing（表には含めていない）、Batchも除外。
- Bedrockとの対比: Bedrockはjp.（東京＋大阪）9モデル＋東京In-Region 45モデルが従量課金で国内処理できるのに対し、Azureは従量課金の国内処理が5モデル（チャット2モデルはLegacyで2027-04-14廃止）のみ。新しめのモデル（gpt-5系）を国内処理するにはリージョンPTU（高額）しかない。
