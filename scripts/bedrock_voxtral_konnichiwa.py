#!/usr/bin/env python3
"""「こんにちは」の音声をVoxtral Mini/Smallに入力する実験。

目的:
  Amazon Polly（東京、Mizuki）で「こんにちは」を合成し、東京In-Regionの
  Voxtral Mini 3B / Small 24B へConverse APIで音声入力して応答を見る。
  2026-12-19調査ではSmallは「Hello!」、Miniは聞き取り失敗だった。
  なおNova Sonic系は双方向ストリーム専用のため本スクリプト対象外。

前提:
  AWS CLIが認証済みであること。既定では ~/bin/aws ラッパーを使う
  （環境変数 AWS_CLI で上書き可）。

実行方法:
  python3 bedrock_voxtral_konnichiwa.py [--region ap-northeast-1]
                                        [--audio-out konnichiwa.mp3]

課金注意:
  Polly合成（5文字）とVoxtral推論2回で合計1円未満程度。
"""
import argparse
import base64
import json
import os
import subprocess
import time

AWS_CLI = os.environ.get("AWS_CLI", os.path.expanduser("~/bin/aws"))

MODELS = [
    ("Voxtral Mini 3B", "mistral.voxtral-mini-3b-2507"),
    ("Voxtral Small 24B", "mistral.voxtral-small-24b-2507"),
]


def synthesize(region, text, out_path):
    proc = subprocess.run(
        [AWS_CLI, "polly", "synthesize-speech",
         "--region", region,
         "--voice-id", "Mizuki",
         "--text", text,
         "--output-format", "mp3",
         out_path],
        capture_output=True, text=True, timeout=60,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"polly failed: {(proc.stderr or '')[-500:]}")


def converse_audio(model_id, region, audio_b64):
    body = {
        "modelId": model_id,
        "messages": [{
            "role": "user",
            "content": [
                {"audio": {"format": "mp3", "source": {"bytes": audio_b64}}},
                {"text": "Transcribe and reply to this audio."},
            ],
        }],
        "inferenceConfig": {"maxTokens": 64},
    }
    start = time.time()
    proc = subprocess.run(
        [AWS_CLI, "bedrock-runtime", "converse",
         "--region", region,
         "--cli-input-json", json.dumps(body),
         "--output", "json"],
        capture_output=True, text=True, timeout=60,
    )
    latency = int((time.time() - start) * 1000)
    if proc.returncode != 0:
        return f"ERROR: {(proc.stderr or '')[-300:]}", None, latency
    data = json.loads(proc.stdout)
    content = (data.get("output", {}).get("message", {})
               .get("content", []))
    text = "".join(block.get("text", "") for block in content)
    return text, data.get("usage"), latency


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--region", default="ap-northeast-1")
    parser.add_argument("--text", default="こんにちは")
    parser.add_argument("--audio-out", default="konnichiwa.mp3")
    args = parser.parse_args()

    synthesize(args.region, args.text, args.audio_out)
    with open(args.audio_out, "rb") as f:
        audio_b64 = base64.b64encode(f.read()).decode()

    for name, model_id in MODELS:
        text, usage, latency = converse_audio(model_id, args.region, audio_b64)
        print(name, repr(text), usage, f"{latency}ms")


if __name__ == "__main__":
    main()
