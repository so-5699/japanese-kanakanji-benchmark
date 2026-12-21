#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""日本語フリック入力 かな漢字変換ベンチマーク v1.0 のデータ検証スクリプト。

次の項目を検証し、エラーが 0 件なら終了コード 0 を返す:

1. ファイル構成・件数（1,000問 = Clean 850 + Flick Typo 150、split は dev 600 / test 400）
2. 凍結ファイル（ime-bench-v1-1000.jsonl / clean-850 / flick-150）のサイズ・SHA-256 と
   manifest の記載の一致
3. dev / test ファイルが 1000 ファイルの完全な行分割になっていること（1バイトも改変しない）
4. スキーマ・タグ・文脈・acceptable/forbidden の整合（v1lib.validate_common）
5. Flick Typo の 12 キー物理整合（v1lib.validate_flick_physical）
6. 入力文字種・参照整合・long_context 長さ・単一要素変化（v1lib.validate_strengthened）

Flick Typo Track は 2026-12-21 に旧・正常入力保持区分 38問（f-0113〜f-0150）を flick_repair 38問へ差し替え、
150問すべて flick_repair になっている（旧区分は廃止）。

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

# 凍結データの期待ハッシュ（v1.0・2026-12-21 Flick 38問差し替え後）
EXPECTED_SHA256 = {
    "ime-bench-v1-1000.jsonl": "3c1591a3e981bd4fc97bdfc28a42f9fc4542364f7765c535c1941854e5451bf7",
    "ime-bench-v1-clean-850.jsonl": "527080b9a60e543b39eb586e29dc5f7725b875a12e0b6124ae4a66327481e9bc",
    "ime-bench-v1-flick-150.jsonl": "063bde76a0c3fbf18951c3ff40859cd4e3fb8c69f24a48e2831c07712f407590",
    "ime-bench-v1-dev.jsonl": "0fb50c020c8432dfa187f783227fd1a87b60de9957c43a00451d1b8ba942b223",
    "ime-bench-v1-test.jsonl": "4805d449bc1120e804c0aedd85eb97cf65a0cd9138f35bbca4a1fddf374e02e2",
}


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


def check_split_files(data_dir: str, errors: list[str], notes: list[str]) -> None:
    p1000 = os.path.join(data_dir, "ime-bench-v1-1000.jsonl")
    pdev = os.path.join(data_dir, "ime-bench-v1-dev.jsonl")
    ptest = os.path.join(data_dir, "ime-bench-v1-test.jsonl")
    pclean = os.path.join(data_dir, "ime-bench-v1-clean-850.jsonl")
    pflick = os.path.join(data_dir, "ime-bench-v1-flick-150.jsonl")

    lines = read_lines(p1000)
    rows = load_jsonl(p1000)
    dev_expect = [l for l in lines if json.loads(l)["split"] == "dev"]
    test_expect = [l for l in lines if json.loads(l)["split"] == "test"]
    clean_expect = [l for l in lines if json.loads(l)["track"] == "clean"]
    flick_expect = [l for l in lines if json.loads(l)["track"] == "flick_typo"]

    if len(lines) != 1000:
        errors.append(f"1000ファイルの行数が1000ではありません: {len(lines)}")
    if len(dev_expect) != 600:
        errors.append(f"dev の期待行数が600ではありません: {len(dev_expect)}")
    if len(test_expect) != 400:
        errors.append(f"test の期待行数が400ではありません: {len(test_expect)}")

    for path, expected in (
        (pdev, dev_expect),
        (ptest, test_expect),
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

    # 件数・内訳
    from collections import Counter

    _CLEAN_STRATA_SET = {"smartphone_short", "spoken", "business", "tech_web", "proper_noun", "numeric_units", "orthography", "long_context"}

    track = Counter(r["track"] for r in rows)
    split = Counter(r["split"] for r in rows)
    stratum = Counter(r["stratum"] for r in rows)
    if track.get("clean") != 850 or track.get("flick_typo") != 150:
        errors.append(f"track 件数が想定と不一致: {dict(track)}")
    if split.get("dev") != 600 or split.get("test") != 400:
        errors.append(f"split 件数が想定と不一致: {dict(split)}")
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

    notes.append(f"件数: 1000 (clean {track.get('clean')} / flick_typo {track.get('flick_typo')}), dev {split.get('dev')} / test {split.get('test')}")


def validate(data_dir: str) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    notes: list[str] = []

    paths = {
        "ime-bench-v1-1000.jsonl": os.path.join(data_dir, "ime-bench-v1-1000.jsonl"),
        "ime-bench-v1-clean-850.jsonl": os.path.join(data_dir, "ime-bench-v1-clean-850.jsonl"),
        "ime-bench-v1-flick-150.jsonl": os.path.join(data_dir, "ime-bench-v1-flick-150.jsonl"),
        "ime-bench-v1-dev.jsonl": os.path.join(data_dir, "ime-bench-v1-dev.jsonl"),
        "ime-bench-v1-test.jsonl": os.path.join(data_dir, "ime-bench-v1-test.jsonl"),
    }
    for name, path in paths.items():
        if not os.path.exists(path):
            errors.append(f"必須ファイルがありません: {name}")
            continue
        actual = sha256_file(path)
        expected = EXPECTED_SHA256.get(name)
        if expected and actual != expected:
            errors.append(f"{name} の SHA-256 が一致しません: {actual} (期待 {expected})")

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
        notes.append("manifest の記載ハッシュと一致しました")
    else:
        errors.append("ime-bench-v1-manifest.json がありません")

    p1000 = paths["ime-bench-v1-1000.jsonl"]
    if not os.path.exists(p1000):
        return errors, notes

    check_split_files(data_dir, errors, notes)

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
