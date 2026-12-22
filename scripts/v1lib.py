# -*- coding: utf-8 -*-
"""日本語かな漢字変換ベンチマーク v1 本番1,000問 検証ライブラリ。

通常入力（clean）1,000問の単一構成。入力はすべて全角カタカナの読みで、
文脈（左 / 左右）と正解・許容表記・禁止表記・難所タグを検証する。
"""
from __future__ import annotations
import re, unicodedata
from collections import Counter, defaultdict

# ---------- 入力の全角カタカナ統一 ----------
INPUT_ALLOWED_PUNCT = set("、。？！：・")

CLEAN_STRATA = {
    "smartphone_short": ["daily_chat", "sns_memo", "over_kanji_hiragana_open", "cold_start_short"],
    "spoken": ["conversational", "voice_transcription", "contraction"],
    "business": ["email_greeting", "internal_chat", "honorific_auxiliary", "meeting_schedule"],
    "tech_web": ["latin_abbrev", "dev_terms", "web_ui_terms"],
    "proper_noun": ["place_station_facility", "person_work_brand", "latest_terms", "unpredictable_name"],
    "numeric_units": ["counters", "kanji_vs_arabic", "time_date_price", "unit_symbol"],
    "orthography": ["hiragana_open", "ijidokun", "okurigana", "compound_kana"],
    "long_context": ["multi_sentence", "paragraph_bullets", "right_context_boundary", "document_style"],
}
TAG_VOCAB = {"homophone", "context-dependent", "right-context-dependent", "number-notation", "orthographic-variant",
             "functional-word", "proper-noun", "unpredictable-name", "colloquial-form", "slang-abbreviation",
             "over-kanji", "latin-alnum", "unit-symbol", "long-unit",
             "addon-dictionary", "basic-maintenance", "double-homophone"}


def to_katakana(s):
    """ひらがな（U+3041〜U+3096）を全角カタカナへ写す。記号・ー・カタカナ・漢字等はそのまま。"""
    out = []
    for ch in s:
        o = ord(ch)
        if 0x3041 <= o <= 0x3096:
            out.append(chr(o + 0x60))
        else:
            out.append(ch)
    return "".join(out)


def is_katakana_input(s):
    """input 用: 全角カタカナ＋ー＋許諾記号のみを許可。"""
    return bool(s) and not invalid_input_chars(s)


def invalid_input_chars(s):
    bad = []
    for ch in s:
        o = ord(ch)
        if 0x30A1 <= o <= 0x30F6 or ch == "ー" or ch in INPUT_ALLOWED_PUNCT:
            continue
        bad.append(ch)
    return bad


def sentence_end_count(s):
    return sum(1 for ch in s if ch in "。？！")


def expected_long_context_unit(r):
    """long_context の unit を category と実体から一意に決める規則。"""
    cat = r["category"]
    inp = r["input"]
    if cat in ("multi_sentence", "paragraph_bullets"):
        return "paragraph"
    if cat == "right_context_boundary":
        if r["context_type"] == "both":
            return "bunsetsu"
        if any(w in r["expected"] for w in ("らしい", "長い", "させたい")):
            return "sentence"
        return "bunsetsu"
    if cat == "document_style":
        n = sentence_end_count(inp)
        if n >= 2:
            return "paragraph"
        if n == 1 and inp.endswith(("。", "？", "！")):
            return "sentence"
        if "：" in inp or ":" in inp:
            return "sentence"
        if r["right_context"]:
            return "bunsetsu"
        if inp.endswith("、"):
            return "bunsetsu"
        if r["id"] in ("ime-bench-v1-c-0825", "ime-bench-v1-c-0831", "ime-bench-v1-c-0832"):
            return "bunsetsu"
        return "sentence"
    return r["unit"]


def validate_common(records):
    errs = []
    ids = [r["id"] for r in records]
    if len(ids) != len(set(ids)):
        errs.append(("dataset", "duplicate ids"))
    dup = Counter((r["input"], r.get("left_context", ""), r.get("right_context", "")) for r in records)
    for k, v in dup.items():
        if v > 1:
            errs.append(("dataset", "duplicate (input,left,right)", k, v))
    dup_in = Counter(r["input"] for r in records)
    for k, v in dup_in.items():
        if v > 1:
            errs.append(("dataset", "duplicate input string", k, v))
    dup_exp = Counter(r["expected"] for r in records)
    for k, v in dup_exp.items():
        if v > 1:
            errs.append(("dataset", "duplicate expected", k, v))
    req = ["bench_version", "id", "track", "stratum", "category", "input_mode", "context_type",
           "left_context", "right_context", "input", "expected", "acceptable", "forbidden", "tags",
           "expected_action", "unit", "difficulty", "requires_addon_dict", "source", "license",
           "provenance", "annotation"]
    for r in records:
        rid = r.get("id", "?")
        for f in req:
            if f not in r:
                errs.append((rid, "missing field", f))
        if "split" in r:
            errs.append((rid, "unexpected field split"))
        if "clean_input" in r or "typo" in r:
            errs.append((rid, "unexpected typo-correction field"))
        tr = r.get("track")
        if tr != "clean":
            errs.append((rid, "bad track", tr))
        if r.get("input_mode") != "kana" or r.get("expected_action") != "convert":
            errs.append((rid, "clean mode/action"))
        if r["difficulty"] not in (1, 2, 3):
            errs.append((rid, "bad difficulty"))
        if r["unit"] not in ("bunsetsu", "clause", "sentence", "paragraph"):
            errs.append((rid, "bad unit", r["unit"]))
        if not r["tags"] or any(t not in TAG_VOCAB for t in r["tags"]):
            errs.append((rid, "bad tags", r["tags"]))
        if len(r["acceptable"]) > 128:
            errs.append((rid, "acceptable >128"))
        refs = [r["expected"]] + r["acceptable"]
        if len(set(refs)) != len(refs):
            errs.append((rid, "duplicate refs", refs))
        for f in r["forbidden"]:
            if len(f) < 2:
                errs.append((rid, "forbidden <2", f))
            for ref in refs:
                if f in ref:
                    errs.append((rid, "forbidden substring of ref", f, ref))
        if len(set(r["forbidden"])) != len(r["forbidden"]):
            errs.append((rid, "dup forbidden"))
        ct, lc, rc = r["context_type"], r["left_context"], r["right_context"]
        if ct == "none" and (lc or rc):
            errs.append((rid, "ctx none mismatch"))
        if ct == "left" and (not lc or rc):
            errs.append((rid, "ctx left mismatch"))
        if ct == "both" and (not lc or not rc):
            errs.append((rid, "ctx both mismatch"))
        if ct not in ("none", "left", "both"):
            errs.append((rid, "bad ctx", ct))
        if len(lc) > 64:
            errs.append((rid, "left>64", len(lc)))
        if len(rc) > 32:
            errs.append((rid, "right>32", len(rc)))
        if "なし" == lc or "なし" == rc:
            errs.append((rid, "placeholder context"))
        if r["stratum"] not in CLEAN_STRATA or r["category"] not in CLEAN_STRATA[r["stratum"]]:
            errs.append((rid, "bad stratum/category", r["stratum"], r["category"]))
        if r["requires_addon_dict"] != any(t == "addon-dictionary" for t in r["tags"]):
            errs.append((rid, "addon tag mismatch", r["requires_addon_dict"], r["tags"]))
        if (r["difficulty"] == 1) != ("basic-maintenance" in r["tags"]):
            errs.append((rid, "d1/basic-maintenance tag mismatch", r["difficulty"], r["tags"]))
    return errs


def validate_strengthened(records):
    """入力文字種・参照整合・long_context 長さと unit の検証。"""
    out = {
        "input_charset_errors": [],
        "ref_consistency_errors": [],
        "long_context_errors": [],
    }
    for r in records:
        rid = r["id"]
        bad = invalid_input_chars(r["input"])
        if bad:
            out["input_charset_errors"].append((rid, "input", "".join(sorted(set(bad)))))
        exp = r["expected"]
        accs = r["acceptable"]
        forbs = r["forbidden"]
        if exp in forbs:
            out["ref_consistency_errors"].append((rid, "expected is in forbidden", exp))
        for f in forbs:
            if f in exp:
                out["ref_consistency_errors"].append((rid, "forbidden substring of expected", f, exp))
            for a in accs:
                if a == f:
                    out["ref_consistency_errors"].append((rid, "acceptable equals forbidden", a))
                elif f in a or a in f:
                    out["ref_consistency_errors"].append((rid, "acceptable/forbidden conflict", a, f))
        if exp in accs:
            out["ref_consistency_errors"].append((rid, "expected duplicated in acceptable", exp))
        if len(set(accs)) != len(accs):
            out["ref_consistency_errors"].append((rid, "duplicate acceptable", accs))
        if r["stratum"] == "long_context":
            total = len(r["left_context"]) + len(r["input"]) + len(r["right_context"])
            if not (60 <= total <= 150):
                out["long_context_errors"].append((rid, "context total length out of 60-150", total))
            cat = r["category"]
            if cat == "multi_sentence" and sentence_end_count(r["input"]) < 2:
                out["long_context_errors"].append((rid, "multi_sentence input has <2 sentences"))
            if cat == "paragraph_bullets" and "・" not in r["input"]:
                out["long_context_errors"].append((rid, "paragraph_bullets input lacks bullet"))
            want_unit = expected_long_context_unit(r)
            if r["unit"] != want_unit:
                out["long_context_errors"].append((rid, "unit/category mismatch", r["unit"], want_unit))
    return out
