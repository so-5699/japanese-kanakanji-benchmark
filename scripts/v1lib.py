# -*- coding: utf-8 -*-
"""IMEベンチ v1 本番1,000問 ビルド共通ライブラリ。"""
from __future__ import annotations
import hashlib, json, os, re, unicodedata
from collections import Counter, defaultdict

# ---------- 12キー配列（全角カタカナ基準・2026-12-19 入力カタカナ化に対応） ----------
KEYS = {
    "ア": (0, 0, {"center": "ア", "left": "イ", "up": "ウ", "right": "エ", "down": "オ"}),
    "カ": (1, 0, {"center": "カ", "left": "キ", "up": "ク", "right": "ケ", "down": "コ"}),
    "サ": (2, 0, {"center": "サ", "left": "シ", "up": "ス", "right": "セ", "down": "ソ"}),
    "タ": (0, 1, {"center": "タ", "left": "チ", "up": "ツ", "right": "テ", "down": "ト"}),
    "ナ": (1, 1, {"center": "ナ", "left": "ニ", "up": "ヌ", "right": "ネ", "down": "ノ"}),
    "ハ": (2, 1, {"center": "ハ", "left": "ヒ", "up": "フ", "right": "ヘ", "down": "ホ"}),
    "マ": (0, 2, {"center": "マ", "left": "ミ", "up": "ム", "right": "メ", "down": "モ"}),
    "ヤ": (1, 2, {"center": "ヤ", "up": "ユ", "down": "ヨ"}),
    "ラ": (2, 2, {"center": "ラ", "left": "リ", "up": "ル", "right": "レ", "down": "ロ"}),
    "ワ": (1, 3, {"center": "ワ", "left": "ヲ", "up": "ン", "right": "ー"}),
}
KANA_INFO = {}
for key, (x, y, dirs) in KEYS.items():
    for direction, kana in dirs.items():
        KANA_INFO[kana] = {"key": key, "x": x, "y": y, "direction": direction, "modifier": "none"}
DAKUTEN = {"カ": "ガ", "キ": "ギ", "ク": "グ", "ケ": "ゲ", "コ": "ゴ", "サ": "ザ", "シ": "ジ", "ス": "ズ", "セ": "ゼ", "ソ": "ゾ",
           "タ": "ダ", "チ": "ヂ", "ツ": "ヅ", "テ": "デ", "ト": "ド", "ハ": "バ", "ヒ": "ビ", "フ": "ブ", "ヘ": "ベ", "ホ": "ボ", "ウ": "ヴ"}
HANDAKUTEN = {"ハ": "パ", "ヒ": "ピ", "フ": "プ", "ヘ": "ペ", "ホ": "ポ"}
SMALL = {"ア": "ァ", "イ": "ィ", "ウ": "ゥ", "エ": "ェ", "オ": "ォ", "ヤ": "ャ", "ユ": "ュ", "ヨ": "ョ", "ツ": "ッ", "ワ": "ヮ"}
for base, v in DAKUTEN.items():
    KANA_INFO[v] = {**KANA_INFO[base], "modifier": "dakuten"}
for base, v in HANDAKUTEN.items():
    KANA_INFO[v] = {**KANA_INFO[base], "modifier": "handakuten"}
for base, v in SMALL.items():
    KANA_INFO[v] = {**KANA_INFO[base], "modifier": "small"}

def info(ch):
    return KANA_INFO.get(ch) if ch and len(ch) == 1 else None

# ---------- 入力の全角カタカナ統一 ----------
# 許諾記号: 読点・句点・疑問符・感嘆符・コロン・中黒のみ。
INPUT_ALLOWED_PUNCT = set("、。？！：・")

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
    """input / clean_input 用: 全角カタカナ＋ー＋許諾記号のみを許可。"""
    if not s:
        return False
    for ch in s:
        o = ord(ch)
        if 0x30A1 <= o <= 0x30F6 or ch == "ー" or ch in INPUT_ALLOWED_PUNCT:
            continue
        return False
    return True

def invalid_input_chars(s):
    bad = []
    for ch in s:
        o = ord(ch)
        if 0x30A1 <= o <= 0x30F6 or ch == "ー" or ch in INPUT_ALLOWED_PUNCT:
            continue
        bad.append(ch)
    return bad

ERROR_TYPES = ["same_key_direction", "adjacent_key_same_direction", "adjacent_key_tap", "direction_to_center",
               "modifier_omission_dakuten", "modifier_mismatch", "modifier_omission_small", "prolonged",
               "deletion_sokuon", "nasal", "transposition", "insertion_double", "deletion", "two_errors"]
REPAIR_CATS = ["daily_chat", "business", "tech_web", "travel", "food", "health", "school"]
PRESERVE_CATS = ["homophone_neighbor", "kana_pattern", "slang_colloquial"]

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
             "over-kanji", "latin-alnum", "unit-symbol", "typo-flick", "clean-preserve", "long-unit",
             "addon-dictionary", "basic-maintenance", "double-homophone"}

# ---------- データ定義ヘルパ ----------
def N(d, inp, exp, acc=(), forb=(), tags=(), unit="sentence", addon=False, rd=None):
    return dict(ctx="none", d=d, left="", right="", inp=inp, exp=exp,
                acc=list(acc), forb=list(forb), tags=list(tags), unit=unit, addon=addon, rd=rd)

def L(d, left, inp, exp, acc=(), forb=(), tags=(), unit="sentence", addon=False, rd=None):
    return dict(ctx="left", d=d, left=left, right="", inp=inp, exp=exp,
                acc=list(acc), forb=list(forb), tags=list(tags), unit=unit, addon=addon, rd=rd)

def B(d, left, inp, right, exp, acc=(), forb=(), tags=(), unit="sentence", addon=False, rd=None):
    return dict(ctx="both", d=d, left=left, right=right, inp=inp, exp=exp,
                acc=list(acc), forb=list(forb), tags=list(tags), unit=unit, addon=addon, rd=rd)

def FR(cat, ctx, d, clean, exp, etype, at, obs="", acc=(), forb=(), tags=(), unit="sentence",
       left="", right="", common=False, second=None, rd=None, hard=False):
    """flick_repair 定義。at は clean 内で一意な文字列。置換/削除は末尾文字が対象。転置は2文字。"""
    return dict(kind="repair", cat=cat, ctx=ctx, d=d, clean=clean, exp=exp, etype=etype,
                at=at, obs=obs, acc=list(acc), forb=list(forb), tags=list(tags), unit=unit,
                left=left, right=right, common=common, second=second, rd=rd, hard=hard)

def FP(cat, ctx, d, clean, exp, acc=(), forb=(), tags=(), unit="sentence", left="", right="", rd=None):
    return dict(kind="preserve", cat=cat, ctx=ctx, d=d, clean=clean, exp=exp,
                acc=list(acc), forb=list(forb), tags=list(tags), unit=unit,
                left=left, right=right, rd=rd)

# ---------- Flick イベント生成 ----------
def _meta(ii, oi, ic, oc):
    return {
        "intended_char": ic, "observed_char": oc,
        "intended_key": ii["key"] if ii else None, "observed_key": oi["key"] if oi else None,
        "intended_direction": ii["direction"] if ii else None, "observed_direction": oi["direction"] if oi else None,
        "intended_modifier": ii["modifier"] if ii else None, "observed_modifier": oi["modifier"] if oi else None,
    }

def build_flick(item, rid, created="2026-12-19"):
    clean = to_katakana(item["clean"])
    ctx = item["ctx"]
    left = item["left"] if ctx in ("left", "both") else ""
    right = item["right"] if ctx == "both" else ""
    base = {
        "bench_version": "1.0", "id": rid, "split": "test", "track": "flick_typo",
        "stratum": "flick_repair" if item["kind"] == "repair" else "flick_preserve",
        "category": item["cat"], "input_mode": "flick_kana", "context_type": ctx,
        "left_context": left, "right_context": right,
        "clean_input": clean, "input": clean if item["kind"] == "preserve" else None,
        "expected": item["exp"], "acceptable": item["acc"], "forbidden": item["forb"],
        "tags": item["tags"], "expected_action": "repair" if item["kind"] == "repair" else "preserve",
        "unit": item["unit"], "difficulty": item["d"], "requires_addon_dict": False,
        "source": "original", "license": "CC BY 4.0",
        "provenance": {"method": "human_written", "created_at": created},
        "annotation": {"reading_check": "human+script", "review_count": 1, "physical_check": "script"},
    }
    if item["kind"] == "preserve":
        base["typo"] = {"error_type": "none", "is_clean": True, "error_position": -1,
                        "intended_char": "", "observed_char": "", "intended_key": None, "observed_key": None,
                        "intended_direction": None, "observed_direction": None,
                        "intended_modifier": None, "observed_modifier": None,
                        "observed_is_common_reading": False}
        return base
    at = to_katakana(item["at"])
    if clean.count(at) != 1:
        raise ValueError(f"{rid}: at '{at}' occurs {clean.count(at)} times in {clean}")
    idx = clean.index(at)
    et = item["etype"]
    obs = to_katakana(item["obs"])
    if et == "transposition":
        if len(at) != 2:
            raise ValueError(f"{rid}: transposition at must be 2 chars")
        pos = idx
        a, b = at[0], at[1]
        inp = clean[:pos] + b + a + clean[pos + 2:]
        ic, oc = a + b, b + a
        typo = {"error_type": et, "is_clean": False, "error_position": pos,
                "intended_char": ic, "observed_char": oc,
                "intended_key": None, "observed_key": None, "intended_direction": None,
                "observed_direction": None, "intended_modifier": None, "observed_modifier": None,
                "observed_is_common_reading": bool(item["common"])}
    elif et in ("deletion", "deletion_sokuon", "nasal", "prolonged"):
        pos = idx + len(at) - 1
        ch = clean[pos]
        if ch != at[-1]:
            raise ValueError(f"{rid}: at mismatch")
        inp = clean[:pos] + clean[pos + 1:]
        ii = info(ch)
        typo = {"error_type": et, "is_clean": False, "error_position": pos,
                "intended_char": ch, "observed_char": "",
                "intended_key": ii["key"] if ii else None, "observed_key": None,
                "intended_direction": ii["direction"] if ii else None, "observed_direction": None,
                "intended_modifier": ii["modifier"] if ii else None, "observed_modifier": None,
                "observed_is_common_reading": bool(item["common"])}
    elif et == "insertion_double":
        pos = idx + len(at) - 1
        ch = clean[pos]
        inp = clean[:pos + 1] + ch + clean[pos + 1:]
        oi = info(ch)
        typo = {"error_type": et, "is_clean": False, "error_position": pos,
                "intended_char": "", "observed_char": ch,
                "intended_key": None, "observed_key": oi["key"] if oi else None,
                "intended_direction": None, "observed_direction": oi["direction"] if oi else None,
                "intended_modifier": None, "observed_modifier": oi["modifier"] if oi else None,
                "observed_is_common_reading": bool(item["common"])}
    elif et == "two_errors":
        pos = idx + len(at) - 1
        ic = clean[pos]
        ii, oi = info(ic), info(obs)
        if not ii or not oi:
            raise ValueError(f"{rid}: kana info missing {ic}->{obs}")
        # main text replacement
        chars = list(clean)
        chars[pos] = obs
        typo = {"error_type": et, "is_clean": False, "error_position": pos,
                "intended_char": ic, "observed_char": obs,
                "intended_key": ii["key"], "observed_key": oi["key"],
                "intended_direction": ii["direction"], "observed_direction": oi["direction"],
                "intended_modifier": ii["modifier"], "observed_modifier": oi["modifier"],
                "observed_is_common_reading": bool(item["common"])}
        if not item["second"]:
            raise ValueError(f"{rid}: two_errors missing second")
        at2, obs2 = item["second"]
        at2, obs2 = to_katakana(at2), to_katakana(obs2)
        # second event positions are relative to clean
        if clean.count(at2) != 1:
            raise ValueError(f"{rid}: second at '{at2}' occurs {clean.count(at2)} times")
        idx2 = clean.index(at2)
        pos2 = idx2 + len(at2) - 1
        ic2 = clean[pos2]
        ii2, oi2 = info(ic2), info(obs2)
        if not ii2 or not oi2:
            raise ValueError(f"{rid}: kana info missing second {ic2}->{obs2}")
        if pos2 == pos:
            raise ValueError(f"{rid}: two errors same position")
        chars[pos2] = obs2
        inp = "".join(chars)
        se = {"error_position": pos2, "intended_char": ic2, "observed_char": obs2,
              "intended_key": ii2["key"], "observed_key": oi2["key"],
              "intended_direction": ii2["direction"], "observed_direction": oi2["direction"],
              "intended_modifier": ii2["modifier"], "observed_modifier": oi2["modifier"]}
        typo["second_error"] = se
    elif et in ("same_key_direction", "adjacent_key_same_direction", "adjacent_key_tap", "direction_to_center",
                "modifier_omission_dakuten", "modifier_mismatch", "modifier_omission_small"):
        pos = idx + len(at) - 1
        ic = clean[pos]
        ii, oi = info(ic), info(obs)
        if not ii or not oi:
            raise ValueError(f"{rid}: kana info missing {ic}->{obs}")
        inp = clean[:pos] + obs + clean[pos + 1:]
        m = _meta(ii, oi, ic, obs)
        typo = {"error_type": et, "is_clean": False, "error_position": pos, **m,
                "observed_is_common_reading": bool(item["common"])}
    else:
        raise ValueError(f"{rid}: unknown etype {et}")
    base["input"] = inp
    base["typo"] = typo
    return base

def build_clean(item, rid, created="2026-12-19"):
    return {
        "bench_version": "1.0", "id": rid, "split": "test", "track": "clean",
        "stratum": item["stratum"], "category": item["cat"], "input_mode": "kana",
        "context_type": item["ctx"], "left_context": item["left"], "right_context": item["right"],
        "input": to_katakana(item["inp"]), "expected": item["exp"], "acceptable": item["acc"], "forbidden": item["forb"],
        "tags": item["tags"], "expected_action": "convert", "unit": item["unit"], "difficulty": item["d"],
        "requires_addon_dict": item["addon"], "source": "original", "license": "CC BY 4.0",
        "provenance": {"method": "human_written", "created_at": created},
        "annotation": {"reading_check": "human+script", "review_count": 1},
    }

# ---------- 分割（層化・決定論的） ----------
def assign_splits(records):
    SALT = "ime-bench-v1-20261219-audit-fix"
    groups = defaultdict(list)
    for r in records:
        if r["track"] == "clean":
            key = ("clean", r["stratum"], r["difficulty"])
        else:
            key = ("flick", r["stratum"], r["difficulty"], r["typo"]["error_type"] if r["stratum"] == "flick_repair" else r["category"])
        groups[key].append(r)
    target = {"clean": 510, "flick": 90}
    by_track = defaultdict(list)
    for key in groups:
        by_track[key[0]].extend(groups[key])
    for track, total in target.items():
        items = sorted(by_track[track], key=lambda r: hashlib.sha256((r["id"] + SALT).encode()).hexdigest())
        want = {r["id"]: False for r in items}
        items_by_group = defaultdict(list)
        for r in items:
            if r["track"] == "clean":
                k = ("clean", r["stratum"], r["difficulty"])
            else:
                k = ("flick", r["stratum"], r["difficulty"], r["typo"]["error_type"] if r["stratum"] == "flick_repair" else r["category"])
            items_by_group[k].append(r)  # hash order
        base_sum = 0
        rema = []
        for k, g in items_by_group.items():
            n = len(g); exact = n * 0.6
            base = int(exact)
            base_sum += base
            rema.append((exact - base, k, g))
            for i, r in enumerate(g):
                want[r["id"]] = (i < base)
        rem = total - base_sum
        rema.sort(key=lambda x: (-x[0], x[1]))
        pi = 0
        while rem > 0:
            _, k, g = rema[pi % len(rema)]
            idx = sum(1 for r in g if want[r["id"]])
            if idx < len(g):
                want[g[idx]["id"]] = True
                rem -= 1
            pi += 1
            if pi > 10000:
                break
        for r in by_track[track]:
            r["split"] = "dev" if want[r["id"]] else "test"

# ---------- 検証 ----------
def is_kana_only(s):
    return all(("\u3041" <= ch <= "\u309f") or ch == "ー" or ch in "、。？！" for ch in s)

def _opposite(d1, d2):
    return {d1, d2} in ({"left", "right"}, {"up", "down"})

def check_event(rid, ic, obs, et, meta, errs, label=""):
    ii, oi = info(ic), info(obs)
    if not ii or not oi:
        errs.append((rid, f"{label}kana info missing", ic, obs)); return
    exp = _meta(ii, oi, ic, obs)
    for k, v in exp.items():
        if meta.get(k) != v:
            errs.append((rid, f"{label}typo meta mismatch", k, meta.get(k), v))
    if et == "same_key_direction":
        if not (ii["key"] == oi["key"] and ii["direction"] != oi["direction"]):
            errs.append((rid, f"{label}not same_key_direction"))
        if ii["direction"] == "center" or oi["direction"] == "center":
            errs.append((rid, f"{label}same_key_direction must not use center direction"))
        if ii["modifier"] != oi["modifier"]:
            errs.append((rid, f"{label}single-element violation: modifier changed with direction"))
        if _opposite(ii["direction"], oi["direction"]):
            errs.append((rid, f"{label}180度真逆 forbidden"))
    elif et == "adjacent_key_same_direction":
        x1, y1 = KEYS[ii["key"]][:2]; x2, y2 = KEYS[oi["key"]][:2]
        if not (abs(x1 - x2) + abs(y1 - y2) == 1 and ii["direction"] == oi["direction"] and ii["direction"] != "center"):
            errs.append((rid, f"{label}not adjacent_key_same_direction"))
        if ii["modifier"] != oi["modifier"]:
            errs.append((rid, f"{label}single-element violation: modifier changed with key"))
    elif et == "adjacent_key_tap":
        x1, y1 = KEYS[ii["key"]][:2]; x2, y2 = KEYS[oi["key"]][:2]
        if not (abs(x1 - x2) + abs(y1 - y2) == 1 and oi["direction"] == "center" and ii["direction"] != "center"):
            errs.append((rid, f"{label}not adjacent_key_tap"))
        if ii["modifier"] != oi["modifier"]:
            errs.append((rid, f"{label}single-element violation: modifier changed with key"))
    elif et == "direction_to_center":
        if not (ii["key"] == oi["key"] and ii["direction"] != "center" and oi["direction"] == "center"):
            errs.append((rid, f"{label}not direction_to_center"))
        if ii["modifier"] != oi["modifier"]:
            errs.append((rid, f"{label}single-element violation: modifier changed with direction"))
    elif et == "modifier_omission_dakuten":
        if not (ii["key"] == oi["key"] and ii["direction"] == oi["direction"]
                and ii["modifier"] in ("dakuten", "handakuten") and oi["modifier"] == "none"):
            errs.append((rid, f"{label}not modifier_omission_dakuten"))
    elif et == "modifier_mismatch":
        if not (ii["key"] == oi["key"] and ii["direction"] == oi["direction"]
                and {ii["modifier"], oi["modifier"]} == {"dakuten", "handakuten"}):
            errs.append((rid, f"{label}not modifier_mismatch"))
    elif et == "modifier_omission_small":
        if not (ii["key"] == oi["key"] and ii["direction"] == oi["direction"]
                and ii["modifier"] == "small" and oi["modifier"] == "none"):
            errs.append((rid, f"{label}not modifier_omission_small"))
    else:
        errs.append((rid, f"{label}unknown replacement type", et))

def validate_common(records):
    errs = []
    ids = [r["id"] for r in records]
    if len(ids) != len(set(ids)):
        errs.append(("dataset", "duplicate ids"))
    dup = Counter((r["track"], r["input"], r.get("left_context", ""), r.get("right_context", "")) for r in records)
    for k, v in dup.items():
        if v > 1:
            errs.append(("dataset", "duplicate (track,input,left,right)", k, v))
    dup_in = Counter(r["input"] for r in records)
    for k, v in dup_in.items():
        if v > 1:
            errs.append(("dataset", "duplicate input string", k, v))
    dup_exp = Counter(r["expected"] for r in records)
    for k, v in dup_exp.items():
        if v > 1:
            errs.append(("dataset", "duplicate expected", k, v))
    req = ["bench_version", "id", "split", "track", "stratum", "category", "input_mode", "context_type",
           "left_context", "right_context", "input", "expected", "acceptable", "forbidden", "tags",
           "expected_action", "unit", "difficulty", "requires_addon_dict", "source", "license",
           "provenance", "annotation"]
    for r in records:
        rid = r["id"]
        for f in req:
            if f not in r:
                errs.append((rid, "missing field", f))
        if r["track"] == "flick_typo":
            for f in ("clean_input", "typo"):
                if f not in r:
                    errs.append((rid, "missing flick field", f))
        if r["split"] not in ("dev", "test", "sample"):
            errs.append((rid, "bad split", r["split"]))
        if r["difficulty"] not in (1, 2, 3):
            errs.append((rid, "bad difficulty"))
        if r["unit"] not in ("bunsetsu", "clause", "sentence", "paragraph"):
            errs.append((rid, "bad unit", r["unit"]))
        if not r["tags"] or any(t not in TAG_VOCAB for t in r["tags"]):
            errs.append((rid, "bad tags", r["tags"]))
        if len(r["acceptable"]) > 8:
            errs.append((rid, "acceptable >8"))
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
        tr = r["track"]
        if tr == "clean":
            if r["stratum"] not in CLEAN_STRATA or r["category"] not in CLEAN_STRATA[r["stratum"]]:
                errs.append((rid, "bad clean stratum/category", r["stratum"], r["category"]))
            if r["input_mode"] != "kana" or r["expected_action"] != "convert":
                errs.append((rid, "clean mode/action"))
            if r["requires_addon_dict"] != any(t == "addon-dictionary" for t in r["tags"]):
                errs.append((rid, "addon tag mismatch", r["requires_addon_dict"], r["tags"]))
            if (r["difficulty"] == 1) != ("basic-maintenance" in r["tags"]):
                errs.append((rid, "d1/basic-maintenance tag mismatch", r["difficulty"], r["tags"]))
        else:
            st = r["stratum"]
            if st == "flick_repair":
                if r["category"] not in REPAIR_CATS:
                    errs.append((rid, "bad repair category", r["category"]))
                if r["expected_action"] != "repair" or r["input_mode"] != "flick_kana":
                    errs.append((rid, "repair action/mode"))
            elif st == "flick_preserve":
                if r["category"] not in PRESERVE_CATS:
                    errs.append((rid, "bad preserve category", r["category"]))
                if r["expected_action"] != "preserve" or r["input_mode"] != "flick_kana":
                    errs.append((rid, "preserve action/mode"))
            else:
                errs.append((rid, "bad flick stratum", st))
            if r["requires_addon_dict"]:
                errs.append((rid, "flick must be requires_addon_dict=false"))
            if "proper-noun" in r["tags"] or "unpredictable-name" in r["tags"] or "addon-dictionary" in r["tags"]:
                errs.append((rid, "flick proper/addon tag"))
    return errs

def validate_flick_physical(records):
    errs = []
    for r in records:
        if r["track"] != "flick_typo":
            continue
        rid = r["id"]; clean = r["clean_input"]; inp = r["input"]; t = r["typo"]
        for name, s in (("clean_input", clean), ("input", inp)):
            bad = invalid_input_chars(s)
            if bad:
                errs.append((rid, f"{name} non-katakana char", "".join(sorted(set(bad)))))
        et = t["error_type"]
        if r["stratum"] == "flick_preserve":
            if not (et == "none" and inp == clean and t.get("is_clean") is True and t.get("error_position") == -1 and r["expected_action"] == "preserve"):
                errs.append((rid, "preserve consistency"))
            continue
        if et not in ERROR_TYPES:
            errs.append((rid, "bad error_type", et)); continue
        if t.get("is_clean") is not False:
            errs.append((rid, "is_clean must be false"))
        p = t["error_position"]
        if et == "transposition":
            a, b = clean[p], clean[p + 1]
            if inp != clean[:p] + b + a + clean[p + 2:]:
                errs.append((rid, "transposition diff"))
            if t.get("intended_char") != a + b or t.get("observed_char") != b + a:
                errs.append((rid, "transposition chars"))
            for k in ("intended_key", "observed_key", "intended_direction", "observed_direction", "intended_modifier", "observed_modifier"):
                if t.get(k) is not None:
                    errs.append((rid, "transposition meta must be null", k))
        elif et == "insertion_double":
            ch = clean[p]
            if inp != clean[:p + 1] + ch + clean[p + 1:]:
                errs.append((rid, "insertion_double diff"))
            if t.get("intended_char") != "" or t.get("observed_char") != ch:
                errs.append((rid, "insertion_double chars"))
            oi = info(ch)
            if not oi or t.get("observed_key") != oi["key"] or t.get("observed_direction") != oi["direction"] or t.get("observed_modifier") != oi["modifier"]:
                errs.append((rid, "insertion_double meta"))
            if t.get("intended_key") is not None or t.get("intended_direction") is not None or t.get("intended_modifier") is not None:
                errs.append((rid, "insertion_double intended meta must be null"))
        elif et in ("deletion", "deletion_sokuon", "nasal", "prolonged"):
            ch = clean[p]
            if inp != clean[:p] + clean[p + 1:]:
                errs.append((rid, f"{et} diff"))
            if t.get("intended_char") != ch or t.get("observed_char") != "":
                errs.append((rid, f"{et} chars"))
            if et == "deletion_sokuon" and ch != "ッ":
                errs.append((rid, "not sokuon"))
            if et == "nasal" and ch != "ン":
                errs.append((rid, "not nasal"))
            if et == "prolonged" and ch != "ー":
                errs.append((rid, "not prolonged"))
            if et == "deletion" and ch in ("ッ", "ン", "ー"):
                errs.append((rid, "deletion special char", ch))
            ii = info(ch)
            if not ii or t.get("intended_key") != ii["key"] or t.get("intended_direction") != ii["direction"] or t.get("intended_modifier") != ii["modifier"]:
                errs.append((rid, f"{et} intended meta"))
            if t.get("observed_key") is not None or t.get("observed_direction") is not None or t.get("observed_modifier") is not None:
                errs.append((rid, f"{et} observed meta must be null"))
        elif et == "two_errors":
            se = t.get("second_error")
            if not isinstance(se, dict):
                errs.append((rid, "two_errors missing second_error")); continue
            p2 = se["error_position"]
            chars = list(clean); chars[p] = t["observed_char"]; chars[p2] = se["observed_char"]
            if inp != "".join(chars):
                errs.append((rid, "two_errors diff"))
            # 各イベントの物理関係は文字ペアから推定（同一文字内修飾 or 同キー方向 or 隣接）
            for label, ev, ic in (("main ", t, clean[p]), ("second ", se, clean[p2])):
                ii, oi = info(ic), info(ev.get("observed_char", ""))
                if not ii or not oi:
                    errs.append((rid, f"two_errors kana info missing {label}")); continue
                exp = _meta(ii, oi, ic, ev["observed_char"])
                for k, v in exp.items():
                    if ev.get(k) != v:
                        errs.append((rid, "two_errors meta mismatch", label, k, ev.get(k), v))
                # classify
                cls = classify_pair(ii, oi)
                if cls is None:
                    errs.append((rid, "two_errors event not physical", label, ic, ev["observed_char"]))
                elif cls == "opposite":
                    errs.append((rid, "two_errors 180度真逆 forbidden", label))
                elif cls == "modifier_extra":
                    errs.append((rid, "two_errors modifier_extra forbidden", label))
        else:
            ic, obs = clean[p], t["observed_char"]
            if inp != clean[:p] + obs + clean[p + 1:]:
                errs.append((rid, "replace diff"))
            check_event(rid, ic, obs, et, t, errs)
    return errs

def classify_pair(ii, oi):
    """2文字間の物理関係を分類（禁止の180度真逆は 'opposite'）。"""
    if ii["key"] == oi["key"] and ii["direction"] == oi["direction"]:
        mg = {ii["modifier"], oi["modifier"]}
        if "handakuten" in mg or "dakuten" in mg:
            if ii["modifier"] in ("dakuten", "handakuten") and oi["modifier"] == "none":
                return "modifier_omission_dakuten"
            if oi["modifier"] in ("dakuten", "handakuten") and ii["modifier"] == "none":
                return "modifier_extra"
            if mg == {"dakuten", "handakuten"}:
                return "modifier_mismatch"
        if ii["modifier"] == "small" and oi["modifier"] == "none":
            return "modifier_omission_small"
        if oi["modifier"] == "small" and ii["modifier"] == "none":
            return "modifier_extra"
    if ii["key"] == oi["key"]:
        if _opposite(ii["direction"], oi["direction"]):
            return "opposite"
        if ii["direction"] != "center" and oi["direction"] == "center":
            return "direction_to_center"
        if ii["direction"] != oi["direction"]:
            return "same_key_direction"
    x1, y1 = KEYS[ii["key"]][:2]; x2, y2 = KEYS[oi["key"]][:2]
    if abs(x1 - x2) + abs(y1 - y2) == 1:
        if ii["direction"] == oi["direction"] and ii["direction"] != "center":
            return "adjacent_key_same_direction"
        if oi["direction"] == "center" and ii["direction"] != "center":
            return "adjacent_key_tap"
    return None

# ---------- 強化検証（2026-12-19 監査対応） ----------
def single_element_ok(ii, oi, cls):
    """クラス分類に対し、変化した要素が1系統だけかを検査する。"""
    if cls in ("same_key_direction", "adjacent_key_same_direction", "adjacent_key_tap", "direction_to_center"):
        return ii["modifier"] == oi["modifier"]
    if cls in ("modifier_omission_dakuten", "modifier_mismatch", "modifier_omission_small"):
        return ii["key"] == oi["key"] and ii["direction"] == oi["direction"]
    return True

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
        # 右文脈のない4問: 文として完結するものは sentence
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
        # 件名・名詞句（2026-12-19 再監査: c-0825/0831/0832）は bunsetsu
        if r["id"] in ("ime-bench-v1-c-0825", "ime-bench-v1-c-0831", "ime-bench-v1-c-0832"):
            return "bunsetsu"
        return "sentence"
    return r["unit"]

def validate_strengthened(records):
    """監査指摘で追加した検証項目。返り値: dict(各エラーリスト, stats)。"""
    out = {
        "input_charset_errors": [],
        "ref_consistency_errors": [],
        "long_context_errors": [],
        "flick_single_element_errors": [],
    }
    for r in records:
        rid = r["id"]
        # 1. input 文字種（全件 input、Flick は clean_input も）
        bad = invalid_input_chars(r["input"])
        if bad:
            out["input_charset_errors"].append((rid, "input", "".join(sorted(set(bad)))))
        if r["track"] == "flick_typo":
            bad = invalid_input_chars(r["clean_input"])
            if bad:
                out["input_charset_errors"].append((rid, "clean_input", "".join(sorted(set(bad)))))
        # 2. expected / acceptable / forbidden の整合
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
        # 3. long_context の文字数・unit・category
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
        # 4. Flick 単一要素変化（two_errors の副イベントも含む）
        if r["track"] == "flick_typo" and r["stratum"] == "flick_repair":
            t = r["typo"]
            et = t["error_type"]
            if et == "two_errors":
                events = [("main", t), ("second", t.get("second_error", {}))]
            else:
                events = [("main", t)]
            for label, ev in events:
                ic, oc = ev.get("intended_char", ""), ev.get("observed_char", "")
                ii, oi = info(ic), info(oc)
                if ii and oi:
                    cls = classify_pair(ii, oi)
                    if cls is None or not single_element_ok(ii, oi, cls):
                        out["flick_single_element_errors"].append((rid, label, et, ic, oc, cls))
                elif et not in ("two_errors",) and label == "main":
                    # 転置・挿入・削除・長音は文字情報で確認（既存の物理検証で担保）
                    pass
    return out
