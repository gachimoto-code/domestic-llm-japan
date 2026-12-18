import json, os

# jp 9: name, tokyo-inregion, modalities, language, price(geo in/out per 1M), 1+1
jp = [
 ("Claude Haiku 5.5","—","テキスト・画像→テキスト","日本語○・多言語（公表表15言語）","$0.11 / $0.55","2（入22/出2）"),
 ("Claude Haiku 4.5","○（mantle）","テキスト・画像→テキスト","日本語○・多言語","$1.10 / $5.50","2（入19/出5）"),
 ("Claude Sonnet 5.5","—","テキスト・画像→テキスト","日本語○・多言語（公表表15言語）","$2.20 / $11.00","2（入23/出1）"),
 ("Claude Sonnet 4.6","—","テキスト・画像→テキスト","日本語○・多言語（評価42言語）","$3.30 / $16.50","2（入20/出5）"),
 ("Claude Sonnet 4.5（Legacy）","—","テキスト・画像→テキスト","日本語○・多言語（評価42言語）","$3.30 / $16.50","実行不可（Legacy未使用）"),
 ("Claude Opus 5.5","—","テキスト・画像→テキスト","日本語○・多言語（公表表15言語）","$4.40 / $22.00","2（入23/出1）"),
 ("Claude Opus 4.7","○（mantle）","テキスト・画像→テキスト","日本語○・多言語（評価42言語）","$5.50 / $27.50","2（入27/出6）"),
 ("Claude Opus 4.8","○（mantle）","テキスト・画像→テキスト","日本語○・多言語（評価42言語）","$5.50 / $27.50","2（入21/出1）"),
 ("Amazon Nova 2 Lite","—","テキスト・画像・動画→テキスト","日本語○・200+言語（最適化15）","$0.396 / $3.311","文章で2（入57/出20）"),
]

# in-region: modelId -> (language, price)
info = {
 "amazon.nova-2-sonic-v1:0":("日本語×・音声7言語","音声入$3.63/音声出$14.52・テキスト出$3.311"),
 "amazon.nova-2-5-sonic":("日本語×・音声7言語","音声入$3.74/音声出$14.96・テキスト入$0.396/出$3.311"),
 "amazon.nova-lite-v1:0":("日本語○・200+言語（最適化15）","$0.072 / $0.288"),
 "amazon.rerank-v1:0":("公式一覧なし","$1.00/1,000検索ユニット"),
 "amazon.titan-embed-text-v1":("英語中心・25言語で学習","入力$0.20"),
 "amazon.titan-embed-text-v2:0":("日本語○・英語最適化100+言語プレビュー","入力$0.029"),
 "cohere.embed-english-v3":("英語のみ","入力$0.10"),
 "cohere.embed-multilingual-v3":("100+言語（日本語明記なし）","入力$0.10"),
 "cohere.embed-v4:0":("日本語○・100+言語","入力$0.12"),
 "cohere.rerank-v3-5:0":("日本語○・100+言語（109）","$2.00/1,000検索ユニット"),
 "deepseek.v3.2":("公式一覧なし","$0.74 / $2.22"),
 "deepseek.v3-v1:0":("公式一覧なし","$0.70 / $2.03"),
 "google.gemma-3-12b-it":("140+言語（日本語明記なし）","$0.11 / $0.35"),
 "google.gemma-3-27b-it":("140+言語（日本語明記なし）","$0.28 / $0.46"),
 "google.gemma-3-4b-it":("140+言語（日本語明記なし）","$0.05 / $0.10"),
 "minimax.minimax-m2":("多言語（詳細明記なし）","$0.36 / $1.45"),
 "minimax.minimax-m2.1":("公式一覧なし","$0.36 / $1.44"),
 "minimax.minimax-m2.5":("公式一覧なし","$0.36 / $1.44"),
 "mistral.devstral-2-123b":("公式一覧なし","$0.48 / $2.40"),
 "mistral.magistral-small-2509":("日本語○・数十言語（24明示）","$0.61 / $1.82"),
 "mistral.ministral-3-14b-instruct":("日本語○・数十言語（11明示）","$0.24 / $0.24"),
 "mistral.ministral-3-8b-instruct":("日本語○・数十言語（11明示）","$0.18 / $0.18"),
 "mistral.ministral-3-3b-instruct":("日本語○・数十言語（11明示）","$0.12 / $0.12"),
 "mistral.mistral-large-3-675b-instruct":("日本語○・数十言語","$0.61 / $1.82"),
 "mistral.voxtral-mini-3b-2507":("日本語×・音声8言語","$0.05 / $0.05"),
 "mistral.voxtral-small-24b-2507":("日本語×・音声8言語","$0.12 / $0.36"),
 "moonshot.kimi-k2-thinking":("公式一覧なし","$0.73 / $3.03"),
 "moonshotai.kimi-k2.5":("多言語（詳細明記なし）","$0.72 / $3.60"),
 "nvidia.nemotron-super-3-120b":("日本語○・7言語","$0.18 / $0.78"),
 "nvidia.nemotron-nano-12b-v2":("ベンダー記載が割れる","$0.24 / $0.73"),
 "nvidia.nemotron-nano-9b-v2":("日本語○・6言語","$0.07 / $0.28"),
 "nvidia.nemotron-nano-3-30b":("日本語○・6言語","$0.07 / $0.29"),
 "openai.gpt-oss-safeguard-120b":("日本語○（評価14言語）","$0.18 / $0.73"),
 "openai.gpt-oss-safeguard-20b":("日本語○（評価14言語）","$0.08 / $0.24"),
 "openai.gpt-oss-120b-1:0":("日本語○（評価14言語）","$0.18 / $0.73"),
 "openai.gpt-oss-20b-1:0":("日本語○（評価14言語）","$0.08 / $0.36"),
 "qwen.qwen3-235b-a22b-2507-v1:0":("日本語○・119言語/方言","$0.27 / $1.06"),
 "qwen.qwen3-32b-v1:0":("日本語○・119言語/方言","$0.18 / $0.73"),
 "qwen.qwen3-coder-480b-a35b-v1:0":("公式一覧なし","$0.54 / $2.18"),
 "qwen.qwen3-next-80b-a3b":("公式一覧なし","$0.168 / $1.44"),
 "qwen.qwen3-vl-235b-a22b":("公式一覧なし（OCR32言語）","$0.64 / $3.22"),
 "qwen.qwen3-coder-30b-a3b-v1:0":("公式一覧なし","$0.18 / $0.73"),
 "zai.glm-4.7":("日本語×・英中2言語","$0.72 / $2.64"),
 "zai.glm-4.7-flash":("日本語×・英中2言語","$0.08 / $0.48"),
 "zai.glm-5":("日本語×・英中2言語","$1.20 / $3.84"),
}

mod_jp = {"TEXT":"テキスト","IMAGE":"画像","VIDEO":"動画","SPEECH":"音声","EMBEDDING":"埋め込み"}
ms = json.load(open('/tmp/foundation-ap-northeast-1.json'))
ond = [m for m in ms if 'ON_DEMAND' in m.get('inferenceTypesSupported',[])]
res = {r['modelId']: r for r in json.load(open(os.path.expanduser('~/workspace/bedrock-jp-test/results-2026-12-19-inregion-1plus1.json')))}
runtime_only = {'amazon.nova-2-sonic-v1:0','amazon.nova-2-5-sonic','amazon.nova-lite-v1:0','amazon.rerank-v1:0','amazon.titan-embed-text-v1','amazon.titan-embed-text-v2:0','cohere.embed-english-v3','cohere.embed-multilingual-v3','cohere.embed-v4:0','cohere.rerank-v3-5:0'}

rows = []
for name, tokyo, mod, lang, price, ans in jp:
    rows.append(f"| {name} | ○ | {tokyo} | — | {mod} | {lang} | {price} | {ans} |")
for m in sorted(ond, key=lambda x:(x['providerName'], x['modelName'])):
    mid = m['modelId']
    tokyo = '○' if mid in runtime_only else '○（runtime/mantle）'
    osaka = '○' if mid == 'amazon.titan-embed-text-v2:0' else '—'
    mod = '・'.join(mod_jp[x] for x in m['inputModalities']) + '→' + '・'.join(mod_jp[x] for x in m['outputModalities'])
    if 'rerank' in mid: mod = 'テキスト→順位付け'
    lang, price = info[mid]
    r = res.get(mid)
    if r is None:
        ans = '対象外'
    elif r['ok']:
        out = (r.get('output') or '').strip()
        u = r.get('usage') or {}
        if out == '2' or out == '**2**':
            ans = f"2（入{u.get('inputTokens')}/出{u.get('outputTokens')}）"
        elif r.get('stopReason') == 'max_tokens':
            ans = f"上限到達・答えなし（入{u.get('inputTokens')}/出{u.get('outputTokens')}）"
        else:
            ans = f"{out[:20]}（入{u.get('inputTokens')}/出{u.get('outputTokens')}）"
    else:
        ans = '応答なし（タイムアウト）'
    rows.append(f"| {m['providerName']} {m['modelName']} | — | {tokyo} | {osaka} | {mod} | {lang} | {price} | {ans} |")

header = "| モデル | jp.（東京＋大阪） | 東京In-Region | 大阪In-Region | 入力→出力 | 対応言語 | 料金 入力/出力（$/100万トークン） | 1+1=結果 |"
sep = "|---|---|---|---|---|---|---|---|"
text = header + "\n" + sep + "\n" + "\n".join(rows)
doc = f"""# Bedrock 国内処理 モデル別表（54モデル）

作成: 2026-12-19 JST。AWS CLI実測＋公式リージョン対応表＋AWS Price List API（東京・標準オンデマンド）＋公式/ベンダー公式の言語記載。
jp.は東京＋大阪のどちらかで処理（固定不可）、In-Regionはそのリージョンのみ。料金はjp.がGeo料金、In-Regionが東京標準料金。
1+1=は2026-12-19実実行（システム「Reply with only the answer number.」、jp.は答えが出る条件、In-Regionテキスト36モデルはmaxTokens=64・temperature=0）。入/出はトークン数。埋め込み・リランク・音声対話は対象外。
対応言語の「公式一覧なし」はBedrock公式カードにもベンダー公式にも言語一覧の明記がなかったという意味で、日本語非対応ではない。

{text}

注記:
- Claude Haiku 5.5は長文脈（入力10万トークン超）で $0.55 / $2.75。
- Nova Sonic系の料金は音声/テキスト別。埋め込みは入力のみ。リランクは検索ユニット課金（1検索ユニット=クエリ1件×文書最大100件）。
- 応答なし4モデル（Gemma 3 27B PT、MiniMax M2、Nemotron 3 Super 120B、GLM 4.7）は45〜120秒待っても応答が返らなかった（GLM 4.7はConverseでモデルID無効エラー、InvokeModelでも無応答）。
- Nemotron Nano 9B v2は思考文を出力し続けmaxTokens=64で打ち切られ、答えに到達しなかった。
- gpt-oss系は入力82トークン（システムプロンプトの展開が大きい）。
"""
open(os.path.expanduser('~/workspace/your_files/bedrock-domestic-by-model-2026-12-19.md'),'w').write(doc)
print(text)
print('rows', len(rows))
