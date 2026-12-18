#!/usr/bin/env python3
"""Azureで日本国内処理できるモデルを一覧する。

目的:
  東日本(japaneast)/西日本(japanwest)の cognitiveservices model list を
  取得し、リージョナル「Standard」（従量課金）または
  「ProvisionedManaged」（リージョンPTU）SKUのあるモデルを
  重複排除して出力する。あわせてRetail Prices API
  （serviceName='Foundry Models'、japaneast）の料金メーターを取得する。
  DataZone（APAC）/Globalは国内処理にならないため対象外として区別する。

前提:
  Azure CLIがログイン済みであること。既定では
  ~/workspace/tools/azure-cli-venv/bin/az を使う
  （環境変数 AZ_CLI で上書き可。例: AZ_CLI=az）。

実行方法:
  python3 azure_list_domestic.py [--out result.json] [--prices-out prices.json]

課金注意:
  モデル一覧と料金APIの取得のみで、デプロイや推論はしないため課金なし。
  PTUの購入・デプロイは本スクリプトでは行わない。
"""
import argparse
import json
import os
import subprocess
import sys
import urllib.parse
import urllib.request

AZ_CLI = os.environ.get(
    "AZ_CLI",
    os.path.expanduser("~/workspace/tools/azure-cli-venv/bin/az"),
)
LOCATIONS = ["japaneast", "japanwest"]
DOMESTIC_SKUS = {"Standard", "ProvisionedManaged"}


def list_models(location):
    proc = subprocess.run(
        [AZ_CLI, "cognitiveservices", "model", "list",
         "--location", location, "--output", "json"],
        capture_output=True, text=True, timeout=180,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"az cognitiveservices model list {location} failed: "
            f"{(proc.stderr or '')[-500:]}"
        )
    return json.loads(proc.stdout)


def domestic_models(entries):
    """Standard/ProvisionedManaged SKUのあるモデルを重複排除して返す。

    同一モデルがkind違い（OpenAI/AIServices等）で重複するため
    (format, name, version) で統合し、SKU集合をマージする。
    """
    merged = {}
    for entry in entries:
        model = entry.get("model") or {}
        key = (model.get("format"), model.get("name"), model.get("version"))
        skus = {s.get("name") for s in (model.get("skus") or [])}
        if key in merged:
            merged[key]["skus"] |= skus
        else:
            merged[key] = {
                "format": key[0],
                "name": key[1],
                "version": key[2],
                "lifecycleStatus": model.get("lifecycleStatus"),
                "deprecationInference": (
                    (model.get("deprecation") or {}).get("inference")
                ),
                "skus": set(skus),
            }
    result = []
    for item in merged.values():
        if item["skus"] & DOMESTIC_SKUS:
            item = dict(item)
            item["skus"] = sorted(item["skus"])
            item["standard"] = "Standard" in item["skus"]
            item["provisionedManaged"] = "ProvisionedManaged" in item["skus"]
            result.append(item)
    return sorted(result, key=lambda x: (x["name"] or "", x["version"] or ""))


def fetch_prices(location="japaneast"):
    """Retail Prices APIからFoundry Modelsの料金メーターを全件取得する。"""
    base = "https://prices.azure.com/api/retail/prices"
    flt = f"armRegionName eq '{location}' and serviceName eq 'Foundry Models'"
    url = base + "?" + urllib.parse.urlencode(
        {"$filter": flt, "currencyCode": "USD"}
    )
    items = []
    while url:
        with urllib.request.urlopen(url, timeout=60) as response:
            data = json.load(response)
        items.extend(data.get("Items", []))
        url = data.get("NextPageLink")
    return items


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", help="出力JSONファイル（省略時は標準出力）")
    parser.add_argument("--prices-out", help="料金メーターJSONの保存先（任意）")
    parser.add_argument("--skip-prices", action="store_true",
                        help="Retail Prices API取得を省略する")
    args = parser.parse_args()

    output = {}
    for location in LOCATIONS:
        models = domestic_models(list_models(location))
        output[location] = models
        print(f"{location}: domestic {len(models)} models "
              f"(Standard {sum(m['standard'] for m in models)}, "
              f"PTU {sum(m['provisionedManaged'] for m in models)})",
              file=sys.stderr)

    if not args.skip_prices:
        prices = fetch_prices("japaneast")
        print(f"prices: {len(prices)} meters (japaneast)", file=sys.stderr)
        if args.prices_out:
            with open(args.prices_out, "w", encoding="utf-8") as f:
                json.dump(prices, f, ensure_ascii=False, indent=2)
        else:
            output["priceMetersJapaneast"] = prices

    text = json.dumps(output, ensure_ascii=False, indent=2)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(text + "\n")
        print(f"wrote {args.out}", file=sys.stderr)
    else:
        print(text)


if __name__ == "__main__":
    main()
