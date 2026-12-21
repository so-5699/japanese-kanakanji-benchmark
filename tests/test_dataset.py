# -*- coding: utf-8 -*-
"""データセットと予測ログの検証テスト。

- データファイルのハッシュ・件数・分割なし（split フィールドなし）・自動検証（validate_dataset）
- 予測ログ 24 行ぶんの件数
- score.judge による再採点結果が同梱の評価 CSV と一致すること

実行:
    python3 -m unittest discover -s tests -v
"""
from __future__ import annotations

import csv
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

    def test_counts_no_split(self):
        rows = load_jsonl("ime-bench-v1-1000.jsonl")
        self.assertEqual(len(rows), 1000)
        self.assertEqual(sum(r["track"] == "clean" for r in rows), 850)
        self.assertEqual(sum(r["track"] == "flick_typo" for r in rows), 150)
        self.assertEqual(sum(r["stratum"] == "flick_repair" for r in rows), 150)
        self.assertEqual({r["stratum"] for r in rows if r["track"] == "flick_typo"}, {"flick_repair"})
        self.assertTrue(all(r["expected_action"] == "repair" for r in rows if r["track"] == "flick_typo"))
        # 分割なし仕様: 全レコードが split フィールドを持たない
        self.assertTrue(all("split" not in r for r in rows))
        clean = load_jsonl("ime-bench-v1-clean-850.jsonl")
        flick = load_jsonl("ime-bench-v1-flick-150.jsonl")
        self.assertEqual(len(clean), 850)
        self.assertEqual(len(flick), 150)
        self.assertEqual([r["id"] for r in clean], [r["id"] for r in rows if r["track"] == "clean"])
        self.assertEqual([r["id"] for r in flick], [r["id"] for r in rows if r["track"] == "flick_typo"])
        self.assertFalse(os.path.exists(os.path.join(DATA_DIR, "ime-bench-v1-dev.jsonl")))
        self.assertFalse(os.path.exists(os.path.join(DATA_DIR, "ime-bench-v1-test.jsonl")))

    def test_frozen_1000_hash(self):
        import hashlib

        expected = {
            "ime-bench-v1-1000.jsonl": (814656, "aeda565b7c6eada3a6cfd53ac8bded28ea50fff4a0f76add7ab1e61e1c54a2f4"),
            "ime-bench-v1-clean-850.jsonl": (646596, "e9a1fb335e1fa39976ea7c8f18521f15de2a2ce3b1f0c381d143784afb497ab6"),
            "ime-bench-v1-flick-150.jsonl": (168060, "45695f3d18324445d984e569e7e760502d9caaf2468c4b16c9917eda9b30feef"),
        }
        for name, (size, sha) in expected.items():
            data = open(os.path.join(DATA_DIR, name), "rb").read()
            self.assertEqual(len(data), size, name)
            self.assertEqual(hashlib.sha256(data).hexdigest(), sha, name)


class TestPredictions(unittest.TestCase):
    def test_24_prediction_files(self):
        files = sorted(f for f in os.listdir(PRED_DIR) if f.endswith(".json"))
        self.assertEqual(len(files), 24)
        rows = load_jsonl("ime-bench-v1-1000.jsonl")
        ids = {r["id"] for r in rows}
        for f in files:
            with open(os.path.join(PRED_DIR, f), encoding="utf-8") as fh:
                d = json.load(fh)
            self.assertEqual(set(d["predictions"]), ids, f)
            self.assertEqual(len(d["clean_input_predictions"]), 150, f)

    def test_rescore_matches_eval_csv(self):
        rows = load_jsonl("ime-bench-v1-1000.jsonl")
        clean = [r for r in rows if r["track"] == "clean"]
        with open(os.path.join(PRED_DIR, "mitsume-v1-small.json"), encoding="utf-8") as fh:
            pred = json.load(fh)["predictions"]
        acc = sum(score.judge(r, pred[r["id"]])["correct"] for r in clean) / len(clean)

        csv_path = os.path.join(DOCS_DIR, "ime-bench-v1-eval-results.csv")
        with open(csv_path, encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames
            rows_csv = list(reader)
        target = next(r for r in rows_csv if r["model"] == "mitsume-v1-small")
        self.assertEqual(len(rows_csv), 24)
        self.assertAlmostEqual(acc, float(target["clean_acc_strict"]), places=4)
        self.assertEqual(int(target["clean_n"]), 850)
        # 分割なし仕様: dev / test 別の列が残っていない
        self.assertFalse(any("dev" in c or "test" in c for c in fieldnames), fieldnames)

        bd_path = os.path.join(DOCS_DIR, "ime-bench-v1-eval-breakdowns.csv")
        with open(bd_path, encoding="utf-8-sig") as f:
            bd_rows = list(csv.DictReader(f))
        groups = {r["group"] for r in bd_rows}
        self.assertFalse(any("split" in g for g in groups), groups)
        self.assertEqual(len(bd_rows), 2304)


if __name__ == "__main__":
    unittest.main()
