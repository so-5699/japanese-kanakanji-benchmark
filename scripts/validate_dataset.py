#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""日本語フリック入力 かな漢字変換ベンチマーク v1.0 のデータ検証スクリプト。

次の項目を検証し、エラーが 0 件なら終了コード 0 を返す:

1. ファイル構成・件数（分割なしの計1,000問 = 通常入力 Clean 850 + フリック誤り Flick Typo 150）
2. 凍結ファイル（ime-bench-v1-1000.jsonl / clean-850 / flick-150）のサイズ・SHA-256 と
   manifest の記載の一致
3. clean-850 / flick-150 が 1000 ファイルの完全な行分割（track 別）になっていること
4. 全レコードが `split` フィールドを持たないこと（dev / test 分割なし）と、
   旧 dev / test ファイルが data/ に残っていないこと
5. スキーマ・タグ・文脈・acceptable/forbidden の整合（v1lib.validate_common）
6. Flick Typo の 12 キー物理整合（v1lib.validate_flick_physical）
7. 入力文字種・参照整合・long_context 長さ・単一要素変化（v1lib.validate_strengthened）

Flick Typo Track は 2026-12-21 に旧・正常入力保持区分 38問（f-0113〜f-0150）を flick_repair 38問へ差し替え、
150問すべて flick_repair になっている（旧区分は廃止）。同日、dev / test の分割を廃止し、
全レコードから `split` フィールドを削除した（分割なしの計1,000問）。

使い方:
    python3 scripts/validate_dataset.py
    python3 scripts/validate_dataset.py --data-dir data
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
sys.path.insert(0, BASE)
import v1lib as V  # noqa: E402

# 凍結データの期待ハッシュ（v1.0・2026-12-21 dev/test 分割廃止後）
EXPECTED_SHA256 = {
    "ime-bench-v1-1000.jsonl": "aeda565b7c6eada3a6cfd53ac8bded28ea50fff4a0f76add7ab1e61e1c54a2f4",
    "ime-bench-v1-clean-850.jsonl": "e9a1fb335e1fa39976ea7c8f18521f15de2a2ce3b1f0c381d143784afb497ab6",
    "ime-bench-v1-flick-150.jsonl": "45695f3d18324445d984e569e7e760502d9caaf2468c4b16c9917eda9b30feef",
}

LEGACY_SPLIT_FILES = ("ime-bench-v1-dev.jsonl", "ime-bench-v1-test.jsonl")


def read_lines(path: str) -> list[bytes]:
    with open(path, "rb") as f:
        return f.read().splitlines(keepends=True)


def load_jsonl(path: str) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def sha256_file(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def check_track_files(data_dir: str, errors: list[str], notes: list[str]) -> None:
    p1000 = os.path.join(data_dir, "ime-bench-v1-1000.jsonl")
    pclean = os.path.join(data_dir, "ime-bench-v1-clean-850.jsonl")
    pflick = os.path.join(data_dir, "ime-bench-v1-flick-150.jsonl")

    lines = read_lines(p1000)
    rows = load_jsonl(p1000)
    clean_expect = [l for l in lines if json.loads(l)["track"] == "clean"]
    flick_expect = [l for l in lines if json.loads(l)["track"] == "flick_typo"]

    if len(lines) != 1000:
        errors.append(f"1000ファイルの行数が1000ではありません: {len(lines)}")
    if len(clean_expect) != 850:
        errors.append(f"clean の期待行数が850ではありません: {len(clean_expect)}")
    if len(flick_expect) != 150:
        errors.append(f"flick_typo の期待行数が150ではありません: {len(flick_expect)}")

    for path, expected in (
        (pclean, clean_expect),
        (pflick, flick_expect),
    ):
        name = os.path.basename(path)
        if not os.path.exists(path):
            errors.append(f"ファイルがありません: {name}")
            continue
        actual = read_lines(path)
        if actual != expected:
            errors.append(f"{name} が 1000 ファイルの行分割と一致しません（件数 {len(actual)} / 期待 {len(expected)}）")

    # 分割なし仕様: split フィールドが残っていないこと、旧 dev / test ファイルが無いこと
    with_split = [r["id"] for r in rows if "split" in r]
    if with_split:
        errors.append(f"split フィールドを持つレコードが {len(with_split)}件あります（分割なし仕様）: {with_split[:3]}")
    for legacy in LEGACY_SPLIT_FILES:
        if os.path.exists(os.path.join(data_dir, legacy)):
            errors.append(f"分割廃止に伴い削除したはずのファイルが残っています: {legacy}")

    # 件数・内訳
    from collections import Counter

    _CLEAN_STRATA_SET = {"smartphone_short", "spoken", "business", "tech_web", "proper_noun", "numeric_units", "orthography", "long_context"}

    track = Counter(r["track"] for r in rows)
    stratum = Counter(r["stratum"] for r in rows)
    if track.get("clean") != 850 or track.get("flick_typo") != 150:
        errors.append(f"track 件数が想定と不一致: {dict(track)}")
    other_flick = sorted(s for s in stratum if s not in _CLEAN_STRATA_SET and s != "flick_repair")
    if stratum.get("flick_repair") != 150 or other_flick:
        errors.append(f"Flick 層の件数が想定と不一致: repair={stratum.get('flick_repair')}, other_flick_strata={other_flick}")

    # ライセンス・出典
    bad_license = [r["id"] for r in rows if r.get("license") != "CC BY 4.0"]
    bad_source = [r["id"] for r in rows if r.get("source") != "original"]
    if bad_license:
        errors.append(f"license が CC BY 4.0 でないレコード: {len(bad_license)}件")
    if bad_source:
        errors.append(f"source が original でないレコード: {len(bad_source)}件")

    # ID の一意性と体系
    ids = [r["id"] for r in rows]
    if len(ids) != len(set(ids)):
        errors.append("ID に重複があります")
    clean_ids = [r["id"] for r in rows if r["track"] == "clean"]
    flick_ids = [r["id"] for r in rows if r["track"] == "flick_typo"]
    if clean_ids != [f"ime-bench-v1-c-{i:04d}" for i in range(1, 851)]:
        errors.append("Clean Track の ID 体系が c-0001〜c-0850 と一致しません")
    if flick_ids != [f"ime-bench-v1-f-{i:04d}" for i in range(1, 151)]:
        errors.append("Flick Typo Track の ID 体系が f-0001〜f-0150 と一致しません")

    notes.append(f"件数: 1000 (clean {track.get('clean')} / flick_typo {track.get('flick_typo')}), 分割なし (split フィールド {len(with_split)}件)")


def validate(data_dir: str) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    notes: list[str] = []

    paths = {
        "ime-bench-v1-1000.jsonl": os.path.join(data_dir, "ime-bench-v1-1000.jsonl"),
        "ime-bench-v1-clean-850.jsonl": os.path.join(data_dir, "ime-bench-v1-clean-850.jsonl"),
        "ime-bench-v1-flick-150.jsonl": os.path.join(data_dir, "ime-bench-v1-flick-150.jsonl"),
    }
    for name, path in paths.items():
        if not os.path.exists(path):
            errors.append(f"必須ファイルがありません: {name}")
            continue
        actual = sha256_file(path)
        expected = EXPECTED_SHA256.get(name)
        if expected and actual != expected:
            errors.append(f"{name} の SHA-256 が一致しません: {actual} (期待 {expected})")

    for legacy in LEGACY_SPLIT_FILES:
        if os.path.exists(os.path.join(data_dir, legacy)):
            errors.append(f"分割廃止に伴い削除したはずのファイルが残っています: {legacy}")

    manifest_path = os.path.join(data_dir, "ime-bench-v1-manifest.json")
    if os.path.exists(manifest_path):
        manifest = json.load(open(manifest_path, encoding="utf-8"))
        for name, meta in manifest.get("files", {}).items():
            path = os.path.join(data_dir, name)
            if os.path.exists(path):
                if sha256_file(path) != meta.get("sha256"):
                    errors.append(f"manifest の {name} の sha256 が一致しません")
                if os.path.getsize(path) != meta.get("bytes"):
                    errors.append(f"manifest の {name} の bytes が一致しません")
        for legacy in LEGACY_SPLIT_FILES:
            if legacy in manifest.get("files", {}):
                errors.append(f"manifest の files に旧ファイルが残っています: {legacy}")
        if "split" in manifest.get("counts", {}):
            errors.append("manifest の counts に split が残っています（分割なし仕様）")
        notes.append("manifest の記載ハッシュと一致しました")
    else:
        errors.append("ime-bench-v1-manifest.json がありません")

    p1000 = paths["ime-bench-v1-1000.jsonl"]
    if not os.path.exists(p1000):
        return errors, notes

    check_track_files(data_dir, errors, notes)

    rows = load_jsonl(p1000)
    errs_common = V.validate_common(rows)
    errs_phys = V.validate_flick_physical(rows)
    strength = V.validate_strengthened(rows)
    errs_strength = []
    for k, v in strength.items():
        if isinstance(v, list):
            errs_strength.extend((k, e) for e in v)
    if errs_common:
        errors.append(f"validate_common エラー {len(errs_common)}件: {errs_common[:3]}")
    if errs_phys:
        errors.append(f"validate_flick_physical エラー {len(errs_phys)}件: {errs_phys[:3]}")
    if errs_strength:
        errors.append(f"validate_strengthened エラー {len(errs_strength)}件: {errs_strength[:3]}")
    notes.append("v1lib 自動検証: common=%d, flick_physical=%d, strengthened=%d 件のエラー"
                 % (len(errs_common), len(errs_phys), len(errs_strength)))
    return errors, notes


def main() -> int:
    ap = argparse.ArgumentParser(description="IME ベンチマーク v1.0 データ検証")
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
