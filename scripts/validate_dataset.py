#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""日本語かな漢字変換ベンチマーク v1.0 のデータ検証スクリプト。

通常入力（clean）1,000問の単一構成（タイポ補正なし）。

検証項目:
1. ファイル構成（data/ は ime-bench-v1-1000.jsonl と ime-bench-v1-manifest.json のみ）と件数 1,000
2. 凍結ファイル ime-bench-v1-1000.jsonl のサイズ・SHA-256 と manifest 記載の一致
3. 既存850問（c-0001〜c-0850）の先頭850行が改訂前とバイト単位で一致すること
4. 全レコードが `split` およびタイポ補正用フィールド（clean_input / typo）を持たないこと
5. スキーマ・タグ・文脈・acceptable / forbidden の整合（v1lib.validate_common）
6. 入力文字種・参照整合・long_context 長さ・unit（v1lib.validate_strengthened）

使い方:
    python3 scripts/validate_dataset.py
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from collections import Counter

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
sys.path.insert(0, BASE)
import v1lib as V  # noqa: E402

# 凍結データの期待ハッシュ（2026-12-21 全1,000問監査・c-0857/c-0717 修正後）
EXPECTED_SHA256 = {
    "ime-bench-v1-1000.jsonl": "5d5a2506f05e3e78322f2e7e770692c059e9af7d9b0169fe66a518fb241938cf",
}
# 先頭850問（c-0001〜c-0850）の先頭850行のハッシュ（2026-12-21 全1,000問監査・c-0717 修正後、666,632 bytes）。
EXPECTED_PREFIX850 = (666632, "9e9ab2a8e8d916f5846a16959f2f28a0f4dad5af600a135814b33974c9e91cf5")

OBSOLETE_FILES = (
    "ime-bench-v1-clean-850.jsonl",
    "ime-bench-v1-flick-150.jsonl",
    "ime-bench-v1-dev.jsonl",
    "ime-bench-v1-test.jsonl",
)

STRATUM_COUNTS = {
    "smartphone_short": 200, "spoken": 100, "business": 100, "tech_web": 100,
    "proper_noun": 100, "numeric_units": 100, "orthography": 100, "long_context": 200,
}


def load_jsonl(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def validate(data_dir: str) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    notes: list[str] = []

    data_files = sorted(f for f in os.listdir(data_dir) if os.path.isfile(os.path.join(data_dir, f)))
    expected_names = {"ime-bench-v1-1000.jsonl", "ime-bench-v1-manifest.json"}
    extra = [f for f in data_files if f not in expected_names]
    if extra:
        errors.append(f"data/ に不要なファイルがあります（通常入力1,000問一本）: {extra}")
    for obsolete in OBSOLETE_FILES:
        if os.path.exists(os.path.join(data_dir, obsolete)):
            errors.append(f"廃止したファイルが残っています: {obsolete}")

    p1000 = os.path.join(data_dir, "ime-bench-v1-1000.jsonl")
    if not os.path.exists(p1000):
        errors.append("必須ファイルがありません: ime-bench-v1-1000.jsonl")
        return errors, notes
    actual_sha = sha256_file(p1000)
    if actual_sha != EXPECTED_SHA256["ime-bench-v1-1000.jsonl"]:
        errors.append(f"ime-bench-v1-1000.jsonl の SHA-256 が一致しません: {actual_sha}")

    raw = open(p1000, "rb").read()
    lines = raw.splitlines(keepends=True)
    if len(lines) != 1000:
        errors.append(f"1000ファイルの行数が1000ではありません: {len(lines)}")
    prefix = b"".join(lines[:850])
    if (len(prefix), hashlib.sha256(prefix).hexdigest()) != EXPECTED_PREFIX850:
        errors.append("先頭850行（既存 c-0001〜c-0850）が改訂前と一致しません")

    rows = load_jsonl(p1000)
    if any("split" in r for r in rows):
        errors.append("split フィールドを持つレコードがあります（分割なし仕様）")
    if any(("clean_input" in r or "typo" in r) for r in rows):
        errors.append("タイポ補正用フィールド（clean_input / typo）を持つレコードがあります")

    ids = [r["id"] for r in rows]
    if len(ids) != len(set(ids)):
        errors.append("ID に重複があります")
    if ids != [f"ime-bench-v1-c-{i:04d}" for i in range(1, 1001)]:
        errors.append("ID 体系が c-0001〜c-1000 と一致しません")

    stratum = Counter(r["stratum"] for r in rows)
    if dict(stratum) != STRATUM_COUNTS:
        errors.append(f"stratum 件数が想定と不一致: {dict(stratum)}")
    track = Counter(r["track"] for r in rows)
    if track.get("clean") != 1000:
        errors.append(f"track が全件 clean ではありません: {dict(track)}")

    bad_license = [r["id"] for r in rows if r.get("license") != "CC BY 4.0"]
    bad_source = [r["id"] for r in rows if r.get("source") != "original"]
    if bad_license:
        errors.append(f"license が CC BY 4.0 でないレコード: {len(bad_license)}件")
    if bad_source:
        errors.append(f"source が original でないレコード: {len(bad_source)}件")

    manifest_path = os.path.join(data_dir, "ime-bench-v1-manifest.json")
    if os.path.exists(manifest_path):
        manifest = json.load(open(manifest_path, encoding="utf-8"))
        files = manifest.get("files", {})
        if set(files) != {"ime-bench-v1-1000.jsonl"}:
            errors.append(f"manifest の files が 1000 ファイルのみではありません: {sorted(files)}")
        for name, meta in files.items():
            path = os.path.join(data_dir, name)
            if os.path.exists(path):
                if sha256_file(path) != meta.get("sha256"):
                    errors.append(f"manifest の {name} の sha256 が一致しません")
                if os.path.getsize(path) != meta.get("bytes"):
                    errors.append(f"manifest の {name} の bytes が一致しません")
        if manifest.get("total_questions") != 1000:
            errors.append("manifest の total_questions が 1000 ではありません")
        for obsolete in OBSOLETE_FILES:
            if obsolete in files:
                errors.append(f"manifest の files に廃止ファイルが残っています: {obsolete}")
        notes.append("manifest の記載ハッシュと一致しました")
    else:
        errors.append("ime-bench-v1-manifest.json がありません")

    errs_common = V.validate_common(rows)
    strength = V.validate_strengthened(rows)
    errs_strength = []
    for k, v in strength.items():
        errs_strength.extend((k, e) for e in v)
    if errs_common:
        errors.append(f"validate_common エラー {len(errs_common)}件: {errs_common[:3]}")
    if errs_strength:
        errors.append(f"validate_strengthened エラー {len(errs_strength)}件: {errs_strength[:3]}")
    notes.append("v1lib 自動検証: common=%d, strengthened=%d 件のエラー" % (len(errs_common), len(errs_strength)))
    notes.append(f"件数: {len(rows)}（通常入力 clean 1,000問、分割なし）")
    return errors, notes


def main() -> int:
    ap = argparse.ArgumentParser(description="日本語かな漢字変換ベンチマーク v1.0 データ検証")
    ap.add_argument("--data-dir", default=os.path.join(ROOT, "data"), help="データディレクトリ（既定: data/）")
    args = ap.parse_args()

    errors, notes = validate(args.data_dir)
    for n in notes:
        print(f"[INFO] {n}")
    if errors:
        print(f"[NG] エラー {len(errors)}件")
        for e in errors:
            print(f"  - {e}")
        return 1
    print("[OK] すべての検証項目に合格しました")
    return 0


if __name__ == "__main__":
    sys.exit(main())
