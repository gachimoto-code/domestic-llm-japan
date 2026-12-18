#!/usr/bin/env python3
"""Bedrockモデルに「1+1=」を実行して結果をJSON保存する。

目的:
  指定モデルID群へConverse APIで system「Reply with only the answer
  number.」+ user「1+1=」を送り、応答・トークン数・レイテンシを記録する。
  国内処理モデルの実実行確認（2026-12-19調査の再現）用。

前提:
  AWS CLIが認証済みであること。既定では ~/bin/aws ラッパーを使う
  （環境変数 AWS_CLI で上書き可）。

実行方法:
  python3 bedrock_1plus1.py                      # 既定のjp. 9モデル
  python3 bedrock_1plus1.py MODEL_ID [MODEL_ID...] [--max-tokens 64]
  python3 bedrock_1plus1.py --region ap-northeast-1 --out result.json

課金注意:
  実推論のため従量課金が発生する。1モデル1回・最小トークンなら
  9モデル合計でも1円未満程度。思考モデルは出力トークンが増える場合がある。
"""
import argparse
import json
import os
import subprocess
import time

AWS_CLI = os.environ.get("AWS_CLI", os.path.expanduser("~/bin/aws"))

# 2026-12-19実測時点のjp.（東京+大阪）プロファイル9件
DEFAULT_MODELS = [
    "jp.anthropic.claude-haiku-5-5",
    "jp.amazon.nova-2-lite-v1:0",
    "jp.anthropic.claude-haiku-4-5-20251001-v1:0",
    "jp.anthropic.claude-sonnet-5-5",
    "jp.anthropic.claude-sonnet-4-5-20250929-v1:0",
    "jp.anthropic.claude-sonnet-4-6",
    "jp.anthropic.claude-opus-5-5",
    "jp.anthropic.claude-opus-4-7",
    "jp.anthropic.claude-opus-4-8",
]


def converse(model_id, region, max_tokens, timeout):
    body = {
        "modelId": model_id,
        "system": [{"text": "Reply with only the answer number."}],
        "messages": [{"role": "user", "content": [{"text": "1+1="}]}],
        "inferenceConfig": {"maxTokens": max_tokens, "temperature": 0},
    }
    start = time.time()
    try:
        proc = subprocess.run(
            [AWS_CLI, "bedrock-runtime", "converse",
             "--region", region,
             "--cli-input-json", json.dumps(body),
             "--output", "json"],
            capture_output=True, text=True, timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return {"modelId": model_id, "status": "timeout",
                "latencyMs": int((time.time() - start) * 1000)}
    latency = int((time.time() - start) * 1000)
    if proc.returncode != 0:
        return {"modelId": model_id, "status": "error",
                "error": (proc.stderr or "")[-500:], "latencyMs": latency}
    data = json.loads(proc.stdout)
    content = (data.get("output", {}).get("message", {})
               .get("content", []))
    text = "".join(block.get("text", "") for block in content)
    return {
        "modelId": model_id,
        "status": "ok",
        "outputText": text,
        "stopReason": data.get("stopReason"),
        "usage": data.get("usage"),
        "latencyMs": latency,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("models", nargs="*", help="モデルID（省略時はjp. 9モデル）")
    parser.add_argument("--region", default="ap-northeast-1")
    parser.add_argument("--max-tokens", type=int, default=64)
    parser.add_argument("--timeout", type=int, default=60, help="1モデルあたり秒")
    parser.add_argument("--out", default="bedrock-1plus1-result.json")
    args = parser.parse_args()

    models = args.models or DEFAULT_MODELS
    results = []
    for model_id in models:
        result = converse(model_id, args.region, args.max_tokens, args.timeout)
        results.append(result)
        print(model_id, result["status"], repr(result.get("outputText", "")),
              result.get("usage"), f"{result['latencyMs']}ms")
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
