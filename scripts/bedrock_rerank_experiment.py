#!/usr/bin/env python3
"""リランクモデルで「1+1=」×文書1〜10の順位付け実験。

目的:
  Amazon Rerank 1.0 と Cohere Rerank 3.5（どちらも東京In-Region）に
  クエリ「1+1=」、候補文書「1」〜「10」を渡し、順位とスコアを表出力する。
  2026-12-19調査ではAmazonは「2」が1位、Cohereは「1」が1位だった。

前提:
  AWS CLIが認証済みであること。既定では ~/bin/aws ラッパーを使う
  （環境変数 AWS_CLI で上書き可）。

実行方法:
  python3 bedrock_rerank_experiment.py [--region ap-northeast-1]

課金注意:
  リランクは検索ユニット課金（1クエリ×文書最大100件=1ユニット）。
  Amazon $1.00/1,000ユニット、Cohere $2.00/1,000ユニットなので
  本実験2回分は1円未満。
"""
import argparse
import json
import os
import subprocess

AWS_CLI = os.environ.get("AWS_CLI", os.path.expanduser("~/bin/aws"))

MODELS = [
    ("Amazon Rerank 1.0", "amazon.rerank-v1:0"),
    ("Cohere Rerank 3.5", "cohere.rerank-v3-5:0"),
]


def rerank(model_id, region, query, documents):
    body = {
        "queries": [{"type": "TEXT", "textQuery": {"text": query}}],
        "sources": [{
            "type": "INLINE",
            "inlineDocumentSource": {
                "type": "TEXT",
                "textDocuments": [{"text": doc} for doc in documents],
            },
        }],
        "rerankingConfiguration": {
            "type": "BEDROCK_RERANKING_MODEL",
            "bedrockRerankingConfiguration": {
                "modelConfiguration": {
                    "modelArn": (
                        f"arn:aws:bedrock:{region}::foundation-model/{model_id}"
                    ),
                },
                "numberOfResults": len(documents),
            },
        },
    }
    proc = subprocess.run(
        [AWS_CLI, "bedrock-agent-runtime", "rerank",
         "--region", region,
         "--cli-input-json", json.dumps(body),
         "--output", "json"],
        capture_output=True, text=True, timeout=60,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"{model_id} failed: {(proc.stderr or '')[-500:]}")
    data = json.loads(proc.stdout)
    ranked = []
    for item in data.get("results", []):
        index = item["index"]
        ranked.append((documents[index], item.get("relevanceScore")))
    return ranked


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--region", default="ap-northeast-1")
    parser.add_argument("--query", default="1+1=")
    args = parser.parse_args()

    documents = [str(n) for n in range(1, 11)]
    results = {name: rerank(mid, args.region, args.query, documents)
               for name, mid in MODELS}

    names = [name for name, _ in MODELS]
    print(f"| 順位 | {names[0]} | スコア | {names[1]} | スコア |")
    print("|---|---|---|---|---|")
    for rank in range(len(documents)):
        cells = []
        for name in names:
            doc, score = results[name][rank]
            cells += [doc, f"{score:.4f}" if score is not None else "-"]
        print(f"| {rank + 1} | " + " | ".join(cells) + " |")


if __name__ == "__main__":
    main()
