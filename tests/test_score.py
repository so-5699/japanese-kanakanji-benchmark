# -*- coding: utf-8 -*-
"""採点スクリプト score.py の単体テスト。

仕様書 第6章の境界（正規化・forbidden 優先・acceptable・width 正規化・空文字・
漢数字/算用数字の表記境界）を確認する。

実行:
    python3 -m unittest discover -s tests -v
"""
from __future__ import annotations

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import score  # noqa: E402


def item(expected="今日のごはんは何にする", acceptable=None, forbidden=None):
    return {
        "id": "test-1",
        "track": "clean",
        "stratum": "smartphone_short",
        "category": "daily_chat",
        "expected": expected,
        "acceptable": acceptable or [],
        "forbidden": forbidden or [],
        "difficulty": 1,
        "context_type": "none",
    }


class TestNormalize(unittest.TestCase):
    def test_normalize_clean_strips_spaces_and_newlines(self):
        self.assertEqual(score.normalize_clean("  今日のごはん \n"), "今日のごはん")
        self.assertEqual(score.normalize_clean("\u3000今日のごはん\u3000"), "今日のごはん")
        self.assertEqual(score.normalize_clean("今日の\r\nごはん"), "今日のごはん")

    def test_normalize_width_maps_fullwidth_ascii_only(self):
        self.assertEqual(score.normalize_width("３時"), "3時")
        self.assertEqual(score.normalize_width("ＡＢＣ！"), "ABC!")
        # NFKC ではないので、丸数字・半角カナは変換しない
        self.assertEqual(score.normalize_width("①"), "①")
        self.assertEqual(score.normalize_width("ｶﾀｶﾅ"), "ｶﾀｶﾅ")
        self.assertEqual(score.normalize_width("カタカナ"), "カタカナ")


class TestJudge(unittest.TestCase):
    def test_exact_match(self):
        r = score.judge(item(), "今日のごはんは何にする")
        self.assertTrue(r["correct"])
        self.assertEqual(r["reason"], "exact")
        self.assertEqual(r["mincer"], 0.0)

    def test_acceptable_match(self):
        it = item(acceptable=["今日のご飯は何にする"])
        r = score.judge(it, "今日のご飯は何にする")
        self.assertTrue(r["correct"])
        self.assertEqual(r["reason"], "acceptable")

    def test_mismatch(self):
        r = score.judge(item(), "今日のごはんは何だった")
        self.assertFalse(r["correct"])
        self.assertEqual(r["reason"], "mismatch")
        self.assertGreater(r["mincer"], 0.0)

    def test_forbidden_takes_priority_over_acceptable(self):
        it = item(expected="A", acceptable=["B"], forbidden=["B"])
        r = score.judge(it, "B")
        self.assertFalse(r["correct"])
        self.assertEqual(r["reason"], "forbidden")
        self.assertEqual(r["forbidden_hit"], "B")

    def test_forbidden_is_substring_match(self):
        it = item(expected="今日は晴れ", forbidden=["晴れ"])
        r = score.judge(it, "明日も晴れ")
        self.assertFalse(r["correct"])
        self.assertEqual(r["reason"], "forbidden")

    def test_empty_hypothesis(self):
        r = score.judge(item(expected="今日は晴れ"), "")
        self.assertFalse(r["correct"])
        self.assertEqual(r["reason"], "mismatch")
        self.assertEqual(r["mincer"], 1.0)

    def test_width_mode_recovers_fullwidth_digits(self):
        it = item(expected="3時")
        self.assertFalse(score.judge(it, "３時", mode="clean")["correct"])
        self.assertTrue(score.judge(it, "３時", mode="width")["correct"])

    def test_kanji_numeral_boundary(self):
        # 表記「3時」を acceptable に持つ問題で「３時」は strict では不一致、width では一致
        it = item(expected="三時", acceptable=["3時"])
        r_clean = score.judge(it, "３時", mode="clean")
        r_width = score.judge(it, "３時", mode="width")
        self.assertFalse(r_clean["correct"])
        self.assertEqual(r_clean["reason"], "mismatch")
        self.assertTrue(r_width["correct"])
        self.assertEqual(r_width["reason"], "acceptable")

    def test_kanji_numeral_mismatch_is_not_auto_accepted(self):
        it = item(expected="三時", acceptable=["3時"])
        r = score.judge(it, "三時半", mode="width")
        self.assertFalse(r["correct"])


class TestAggregate(unittest.TestCase):
    def test_aggregate_counts(self):
        results = [
            score.judge(item(), "今日のごはんは何にする"),
            score.judge(item(acceptable=["今日のご飯は何にする"]), "今日のご飯は何にする"),
            score.judge(item(expected="今日は晴れ", forbidden=["晴れ"]), "明日も晴れ"),
            score.judge(item(), "全然ちがう"),
        ]
        a = score.aggregate(results)
        self.assertEqual(a["n"], 4)
        self.assertAlmostEqual(a["acc@1"], 0.5)
        self.assertAlmostEqual(a["exact"], 0.25)
        self.assertAlmostEqual(a["acceptable"], 0.25)
        self.assertAlmostEqual(a["forbidden_rate"], 0.25)


if __name__ == "__main__":
    unittest.main()
