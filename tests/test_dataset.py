# -*- coding: utf-8 -*-
"""データセットと予測ログの検証テスト（通常入力1,000問・30評価行）。

- データファイルのハッシュ・件数・分割なし（split なし）・clean_input / typo フィールドなし・自動検証
- 予測ログ 30 行ぶんの件数
- score.judge による再採点結果が同梱の評価 CSV と一致すること

実行:
    python3 -m unittest discover -s tests -v
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import score  # noqa: E402
import validate_dataset  # noqa: E402

DATA_DIR = os.path.join(ROOT, "data")
PRED_DIR = os.path.join(ROOT, "predictions")
DOCS_DIR = os.path.join(ROOT, "docs")


def load_jsonl(name):
    with open(os.path.join(DATA_DIR, name), encoding="utf-8") as f:
        return [json.loads(line) for line in f]


class TestDataset(unittest.TestCase):
    def test_validate_dataset_passes(self):
        errors, _notes = validate_dataset.validate(DATA_DIR)
        self.assertEqual(errors, [])

    def test_counts_normal_only(self):
        rows = load_jsonl("ime-bench-v1-1000.jsonl")
        self.assertEqual(len(rows), 1000)
        self.assertTrue(all(r["track"] == "clean" for r in rows))
        self.assertTrue(all(r["expected_action"] == "convert" for r in rows))
        self.assertTrue(all("split" not in r for r in rows))
        self.assertTrue(all("clean_input" not in r and "typo" not in r for r in rows))
        self.assertEqual([r["id"] for r in rows], [f"ime-bench-v1-c-{i:04d}" for i in range(1, 1001)])
        strata = {}
        for r in rows:
            strata[r["stratum"]] = strata.get(r["stratum"], 0) + 1
        self.assertEqual(strata, {"smartphone_short": 200, "spoken": 100, "business": 100, "tech_web": 100,
                                  "proper_noun": 100, "numeric_units": 100, "orthography": 100, "long_context": 200})
        for obsolete in ("ime-bench-v1-clean-850.jsonl", "ime-bench-v1-flick-150.jsonl",
                         "ime-bench-v1-dev.jsonl", "ime-bench-v1-test.jsonl"):
            self.assertFalse(os.path.exists(os.path.join(DATA_DIR, obsolete)), obsolete)
        data_files = sorted(f for f in os.listdir(DATA_DIR) if os.path.isfile(os.path.join(DATA_DIR, f)))
        self.assertEqual(data_files, ["ime-bench-v1-1000.jsonl", "ime-bench-v1-manifest.json"])

    def test_frozen_1000_hash(self):
        name = "ime-bench-v1-1000.jsonl"
        data = open(os.path.join(DATA_DIR, name), "rb").read()
        self.assertEqual(len(data), 805618)
        self.assertEqual(hashlib.sha256(data).hexdigest(),
                         "cd632b20e5aadc32a5ba954f5bed28dfaa9a9c0aff504084845cce9c43898fde")
        # 先頭850問（c-0001〜c-0850）の先頭850行のハッシュ（2026-12-21 難易度調整（222問入れ替え）後）
        lines = data.splitlines(keepends=True)
        prefix = b"".join(lines[:850])
        self.assertEqual(len(prefix), 672699)
        self.assertEqual(hashlib.sha256(prefix).hexdigest(),
                         "0e95bca0e1a3c1e1756dba12b4bdcf69e68b286d0be08cf7e31e7c042fa16576")


class TestPredictions(unittest.TestCase):
    def test_30_prediction_files(self):
        files = sorted(f for f in os.listdir(PRED_DIR) if f.endswith(".json"))
        self.assertEqual(len(files), 30)
        rows = load_jsonl("ime-bench-v1-1000.jsonl")
        ids = {r["id"] for r in rows}
        for f in files:
            with open(os.path.join(PRED_DIR, f), encoding="utf-8") as fh:
                d = json.load(fh)
            self.assertEqual(set(d["predictions"]), ids, f)
            self.assertNotIn("clean_input_predictions", d, f)
            self.assertNotIn("typo_correction", d, f)

    def test_rescore_matches_eval_csv(self):
        rows = load_jsonl("ime-bench-v1-1000.jsonl")
        with open(os.path.join(PRED_DIR, "mitsume-v1-small.json"), encoding="utf-8") as fh:
            pred = json.load(fh)["predictions"]
        acc = sum(score.judge(r, pred[r["id"]])["correct"] for r in rows) / len(rows)

        csv_path = os.path.join(DOCS_DIR, "ime-bench-v1-eval-results.csv")
        with open(csv_path, encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames
            rows_csv = list(reader)
        target = next(r for r in rows_csv if r["model"] == "mitsume-v1-small")
        self.assertEqual(len(rows_csv), 30)
        self.assertAlmostEqual(acc, float(target["clean_acc_strict"]), places=4)
        self.assertEqual(int(target["clean_n"]), 1000)
        # 旧列・dev/test 列が残っていない
        self.assertFalse(any(("flick" in c or "robustness" in c or "harmful" in c or "typo" in c
                              or "dev" in c or "test" in c) for c in fieldnames), fieldnames)

        bd_path = os.path.join(DOCS_DIR, "ime-bench-v1-eval-breakdowns.csv")
        with open(bd_path, encoding="utf-8-sig") as f:
            bd_rows = list(csv.DictReader(f))
        groups = {r["group"] for r in bd_rows}
        self.assertFalse(any("split" in g or "flick" in g for g in groups), groups)
        self.assertEqual(len(bd_rows), 1560)


if __name__ == "__main__":
    unittest.main()
