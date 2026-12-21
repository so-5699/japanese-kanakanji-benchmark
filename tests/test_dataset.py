# -*- coding: utf-8 -*-
"""データセットと予測ログの検証テスト。

- データファイルのハッシュ・件数・split 分割・自動検証（validate_dataset）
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

    def test_counts_and_split(self):
        rows = load_jsonl("ime-bench-v1-1000.jsonl")
        self.assertEqual(len(rows), 1000)
        self.assertEqual(sum(r["split"] == "dev" for r in rows), 600)
        self.assertEqual(sum(r["split"] == "test" for r in rows), 400)
        self.assertEqual(sum(r["track"] == "clean" for r in rows), 850)
        self.assertEqual(sum(r["track"] == "flick_typo" for r in rows), 150)
        self.assertEqual(sum(r["stratum"] == "flick_repair" for r in rows), 150)
        self.assertEqual({r["stratum"] for r in rows if r["track"] == "flick_typo"}, {"flick_repair"})
        self.assertTrue(all(r["expected_action"] == "repair" for r in rows if r["track"] == "flick_typo"))
        dev = load_jsonl("ime-bench-v1-dev.jsonl")
        test = load_jsonl("ime-bench-v1-test.jsonl")
        self.assertEqual(len(dev), 600)
        self.assertEqual(len(test), 400)
        self.assertEqual([r["id"] for r in dev], [r["id"] for r in rows if r["split"] == "dev"])
        self.assertEqual([r["id"] for r in test], [r["id"] for r in rows if r["split"] == "test"])
        self.assertEqual({r["id"] for r in dev} | {r["id"] for r in test}, {r["id"] for r in rows})

    def test_frozen_1000_hash(self):
        import hashlib

        path = os.path.join(DATA_DIR, "ime-bench-v1-1000.jsonl")
        data = open(path, "rb").read()
        self.assertEqual(len(data), 831056)
        self.assertEqual(hashlib.sha256(data).hexdigest(),
                         "3c1591a3e981bd4fc97bdfc28a42f9fc4542364f7765c535c1941854e5451bf7")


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
            rows_csv = list(csv.DictReader(f))
        target = next(r for r in rows_csv if r["model"] == "mitsume-v1-small")
        self.assertEqual(len(rows_csv), 24)
        self.assertAlmostEqual(acc, float(target["clean_acc_strict"]), places=4)
        self.assertEqual(int(target["clean_n"]), 850)
        self.assertEqual(int(target["clean_dev_n"]), 510)
        self.assertEqual(int(target["clean_test_n"]), 340)


if __name__ == "__main__":
    unittest.main()
