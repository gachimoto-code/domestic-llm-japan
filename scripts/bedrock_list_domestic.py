#!/usr/bin/env python3
"""Bedrockで日本国内処理できるモデルを一覧する。

目的:
  東京(ap-northeast-1)/大阪(ap-northeast-3)の推論プロファイルと
  基盤モデルを取得し、(1) jp.プロファイル（宛先が東京+大阪のみ）
  (2) 東京In-Region（ON_DEMAND直接呼び出し可）モデルをJSON出力する。

前提:
  AWS CLIが認証済みであること。既定では ~/bin/aws ラッパーを使う
  （環境変数 AWS_CLI で上書き可。例: AWS_CLI=aws）。

実行方法:
  python3 bedrock_list_domestic.py [--out result.json]

課金注意:
  list系APIのみで推論しないため課金は発生しない。
"""
import argparse
import json
import os
import subprocess
import sys

AWS_CLI = os.environ.get("AWS_CLI", os.path.expanduser("~/bin/aws"))
TOKYO = "ap-northeast-1"
OSAKA = "ap-northeast-3"
JAPAN_REGIONS = {TOKYO, OSAKA}


def aws_json(args):
    """AWS CLIを実行しJSONを返す。失敗時は例外。"""
    proc = subprocess.run(
        [AWS_CLI, *args, "--output", "json"],
        capture_output=True, text=True, timeout=120,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"aws {' '.join(args)} failed: {proc.stderr[-500:]}")
    return json.loads(proc.stdout)


def profile_destinations(profile):
    """推論プロファイルの宛先リージョン集合をARNから抽出する。"""
    regions = set()
    for model in profile.get("models", []):
        arn = model.get("modelArn", "")
        parts = arn.split(":")
        if len(parts) > 3 and parts[3]:
            regions.add(parts[3])
    return regions


def list_jp_profiles(region):
    """指定リージョン発のjp.プロファイル（宛先が日本国内のみ）を返す。"""
    data = aws_json([
        "bedrock", "list-inference-profiles",
        "--region", region,
        "--type-equals", "SYSTEM_DEFINED",
    ])
    result = []
    for profile in data.get("inferenceProfileSummaries", []):
        pid = profile.get("inferenceProfileId", "")
        if not pid.startswith("jp."):
            continue
        destinations = profile_destinations(profile)
        result.append({
            "inferenceProfileId": pid,
            "name": profile.get("inferenceProfileName"),
            "status": profile.get("status"),
            "destinationRegions": sorted(destinations),
            "japanOnly": destinations <= JAPAN_REGIONS,
        })
    return result


def list_in_region_models(region):
    """指定リージョンでON_DEMAND直接呼び出しできるモデルを返す。"""
    data = aws_json([
        "bedrock", "list-foundation-models",
        "--region", region,
    ])
    result = []
    for model in data.get("modelSummaries", []):
        if "ON_DEMAND" not in (model.get("inferenceTypesSupported") or []):
            continue
        result.append({
            "modelId": model.get("modelId"),
            "modelName": model.get("modelName"),
            "providerName": model.get("providerName"),
            "inputModalities": model.get("inputModalities"),
            "outputModalities": model.get("outputModalities"),
            "lifecycleStatus": (model.get("modelLifecycle") or {}).get("status"),
        })
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", help="出力JSONファイル（省略時は標準出力）")
    args = parser.parse_args()

    output = {
        "jpProfilesFromTokyo": list_jp_profiles(TOKYO),
        "jpProfilesFromOsaka": list_jp_profiles(OSAKA),
        "tokyoInRegionModels": list_in_region_models(TOKYO),
        "osakaInRegionModels": list_in_region_models(OSAKA),
    }
    output["counts"] = {k: len(v) for k, v in output.items()}

    text = json.dumps(output, ensure_ascii=False, indent=2)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(text + "\n")
        print(f"wrote {args.out}: {output['counts']}", file=sys.stderr)
    else:
        print(text)


if __name__ == "__main__":
    main()
