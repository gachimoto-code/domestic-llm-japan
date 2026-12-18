#!/usr/bin/env python3
"""Vertex AI東京エンドポイントでGeminiモデルに「1+1=」を実行する。

目的:
  asia-northeast1（東京）リージョナルエンドポイントで
  gemini-3.8-flash / 3.5-flash / 2.5-pro / 2.5-flash に
  generateContent「1+1=」、埋め込み2モデルにpredict「1+1=」を実行し、
  応答・トークン数・レイテンシを記録する。
  注意: 東京エンドポイントの従量課金だけではML処理の国内保証にならない
  （保証にはSingle Zone Provisioned Throughputが必要。本スクリプトは
  PTを購入しない）。

前提:
  gcloudが認証済みで、対象プロジェクトで aiplatform.googleapis.com が
  有効・課金有効であること。既定では ~/google-cloud-sdk/bin/gcloud を使う
  （環境変数 GCLOUD_CLI で上書き可）。
  プロジェクトは引数 --project か環境変数 GCP_PROJECT で指定する。

実行方法:
  python3 gemini_1plus1.py --project YOUR_PROJECT
  GCP_PROJECT=YOUR_PROJECT python3 gemini_1plus1.py [--location asia-northeast1]

課金注意:
  実推論のため従量課金が発生する。チャット4モデル+埋め込み2モデルで
  合計1円程度（思考トークン分を含む）。PT購入はしない。
"""
import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

GCLOUD_CLI = os.environ.get(
    "GCLOUD_CLI", os.path.expanduser("~/google-cloud-sdk/bin/gcloud")
)
CHAT_MODELS = [
    "gemini-3.8-flash",
    "gemini-3.5-flash",
    "gemini-2.5-pro",
    "gemini-2.5-flash",
]
EMBEDDING_MODELS = [
    "text-embedding-004",
    "text-multilingual-embedding-002",
]


def access_token():
    proc = subprocess.run(
        [GCLOUD_CLI, "auth", "print-access-token"],
        capture_output=True, text=True, timeout=60,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"gcloud auth print-access-token failed: {(proc.stderr or '')[-300:]}"
        )
    return proc.stdout.strip()


def post_json(url, token, body):
    request = urllib.request.Request(
        url,
        data=json.dumps(body).encode(),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
    )
    start = time.time()
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return response.status, json.load(response), int(
                (time.time() - start) * 1000
            )
    except urllib.error.HTTPError as error:
        return error.code, error.read().decode()[:500], int(
            (time.time() - start) * 1000
        )


def chat_1plus1(project, location, token, model):
    url = (
        f"https://{location}-aiplatform.googleapis.com/v1/projects/{project}"
        f"/locations/{location}/publishers/google/models/{model}:generateContent"
    )
    body = {
        "systemInstruction": {
            "parts": [{"text": "Reply with only the answer number."}]
        },
        "contents": [{"role": "user", "parts": [{"text": "1+1="}]}],
        # 思考トークンで上限到達しないよう余裕を持たせる
        "generationConfig": {"maxOutputTokens": 1024, "temperature": 0},
    }
    status, data, latency = post_json(url, token, body)
    if status != 200:
        return {"model": model, "status": "error", "httpStatus": status,
                "error": str(data)[:300], "latencyMs": latency}
    candidate = (data.get("candidates") or [{}])[0]
    parts = candidate.get("content", {}).get("parts", [])
    text = "".join(p.get("text", "") for p in parts if not p.get("thought"))
    return {"model": model, "status": "ok", "outputText": text,
            "usageMetadata": data.get("usageMetadata"), "latencyMs": latency}


def embedding_1plus1(project, location, token, model):
    url = (
        f"https://{location}-aiplatform.googleapis.com/v1/projects/{project}"
        f"/locations/{location}/publishers/google/models/{model}:predict"
    )
    status, data, latency = post_json(
        url, token, {"instances": [{"content": "1+1="}]}
    )
    if status != 200:
        return {"model": model, "status": "error", "httpStatus": status,
                "error": str(data)[:300], "latencyMs": latency}
    embeddings = data["predictions"][0]["embeddings"]
    return {"model": model, "status": "ok",
            "dimensions": len(embeddings["values"]),
            "statistics": embeddings.get("statistics"),
            "latencyMs": latency}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", default=os.environ.get("GCP_PROJECT"),
                        help="GCPプロジェクトID（環境変数 GCP_PROJECT でも可）")
    parser.add_argument("--location", default="asia-northeast1")
    parser.add_argument("--out", default="gemini-1plus1-result.json")
    args = parser.parse_args()
    if not args.project:
        parser.error("--project か環境変数 GCP_PROJECT でプロジェクトを指定してください")

    token = access_token()
    results = []
    for model in CHAT_MODELS:
        result = chat_1plus1(args.project, args.location, token, model)
        results.append(result)
        print(model, result["status"], repr(result.get("outputText", "")),
              result.get("usageMetadata"), f"{result['latencyMs']}ms")
    for model in EMBEDDING_MODELS:
        result = embedding_1plus1(args.project, args.location, token, model)
        results.append(result)
        print(model, result["status"],
              f"dim={result.get('dimensions')}", f"{result['latencyMs']}ms")

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"wrote {args.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
