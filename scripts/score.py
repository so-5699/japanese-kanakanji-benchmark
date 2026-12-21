#!/usr/bin/env python3
"""IMEベンチマーク v1 採点スクリプト（仕様書 第6章準拠）。

- clean 正規化: \r \n 削除 → 前後空白除去（全角スペース含む）
- width 正規化: clean の後、U+FF01〜U+FF5E を半角へ写像（NFKC は使わない）
- 判定: forbidden 部分文字列一致を最優先 → expected 完全一致 → acceptable 完全一致 → mismatch
- 指標: acc@1(strict/width), MinCER, corpus CER, forbidden 該当率
"""
from __future__ import annotations

import json
import math
import random
from typing import Any

FULLWIDTH_OFFSET = 0xFEE0


def normalize_clean(s: str) -> str:
    s = s.replace("\r", "").replace("\n", "")
    return s.strip()


def normalize_width(s: str) -> str:
    s = normalize_clean(s)
    out = []
    for ch in s:
        o = ord(ch)
        if 0xFF01 <= o <= 0xFF5E:
            out.append(chr(o - FULLWIDTH_OFFSET))
        else:
            out.append(ch)
    return "".join(out)


def levenshtein(a: str, b: str) -> int:
    if a == b:
        return 0
    if not a:
        return len(b)
    if not b:
        return len(a)
    if len(a) < len(b):
        a, b = b, a
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cost = 0 if ca == cb else 1
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + cost))
        prev = cur
    return prev[-1]


def judge(item: dict[str, Any], hyp: str, mode: str = "clean") -> dict[str, Any]:
    """1問を採点。mode = 'clean' | 'width'."""
    norm = normalize_clean if mode == "clean" else normalize_width
    h = norm(hyp)
    expected = norm(item["expected"])
    acceptable = [norm(x) for x in item.get("acceptable", [])]
    forbidden = [norm(x) for x in item.get("forbidden", [])]
    refs = [expected] + acceptable

    hit = None
    for f in forbidden:
        if f and f in h:
            hit = f
            break
    if hit is not None:
        correct = False
        reason = "forbidden"
    elif h == expected:
        correct = True
        reason = "exact"
    elif h in acceptable:
        correct = True
        reason = "acceptable"
    else:
        correct = False
        reason = "mismatch"

    # 参照は clean 正規化後の文字列で統一（MinCER は生に近い比較として clean を使う）
    refs_clean = [normalize_clean(item["expected"])] + [normalize_clean(x) for x in item.get("acceptable", [])]
    h_clean = normalize_clean(hyp)
    best_cer = math.inf
    best_dist = None
    best_ref_len = None
    for r in refs_clean:
        d = levenshtein(h_clean, r)
        cer = (d / len(r)) if r else math.inf
        if cer < best_cer:
            best_cer = cer
            best_dist = d
            best_ref_len = len(r)
    return {
        "id": item["id"],
        "track": item["track"],
        "stratum": item["stratum"],
        "category": item["category"],
        "difficulty": item.get("difficulty"),
        "context_type": item.get("context_type"),
        "hyp": h,
        "expected": item["expected"],
        "correct": correct,
        "reason": reason,
        "forbidden_hit": hit,
        "mincer": best_cer,
        "dist": best_dist,
        "ref_len": best_ref_len,
        "error_type": (item.get("typo") or {}).get("error_type"),
        "requires_addon_dict": item.get("requires_addon_dict", False),
    }


def bootstrap_ci(values: list[float], n_resamples: int = 10000, seed: int = 20261218,
                 alpha: float = 0.05) -> tuple[float, float]:
    """パーセンタイル法ブートストラップ95%CI。"""
    n = len(values)
    if n == 0:
        return (float("nan"), float("nan"))
    rng = random.Random(seed)
    means = []
    for _ in range(n_resamples):
        s = 0.0
        for _ in range(n):
            s += values[rng.randrange(n)]
        means.append(s / n)
    means.sort()
    lo = means[int(math.floor((alpha / 2) * n_resamples))]
    hi = means[min(n_resamples - 1, int(math.ceil((1 - alpha / 2) * n_resamples)) - 1)]
    return (lo, hi)


def aggregate(results: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(results)
    if n == 0:
        return {"n": 0, "acc@1": 0.0, "exact": 0.0, "acceptable": 0.0, "forbidden_rate": 0.0,
                "mincer": 0.0, "corpus_cer": 0.0}
    acc = sum(1 for r in results if r["correct"]) / n
    exact = sum(1 for r in results if r["reason"] == "exact") / n
    acceptable = sum(1 for r in results if r["reason"] == "acceptable") / n
    forb = sum(1 for r in results if r["reason"] == "forbidden") / n
    mincer = sum(r["mincer"] for r in results) / n
    total_dist = sum(r["dist"] for r in results)
    total_len = sum(r["ref_len"] for r in results)
    corpus_cer = (total_dist / total_len) if total_len else float("nan")
    return {
        "n": n,
        "acc@1": acc,
        "exact": exact,
        "acceptable": acceptable,
        "forbidden_rate": forb,
        "mincer": mincer,
        "corpus_cer": corpus_cer,
    }


def ci_summary(results: list[dict[str, Any]], seed: int = 20261218) -> dict[str, Any]:
    if not results:
        return {}
    accs = [1.0 if r["correct"] else 0.0 for r in results]
    mincers = [min(r["mincer"], 1.0) for r in results]
    a_lo, a_hi = bootstrap_ci(accs, seed=seed)
    m_lo, m_hi = bootstrap_ci(mincers, seed=seed)
    return {"acc_ci95": [a_lo, a_hi], "mincer_ci95": [m_lo, m_hi]}


def evaluate(items: list[dict[str, Any]], hyps: dict[str, str]) -> dict[str, Any]:
    """items と {id: hypothesis} から全指標を計算して返す。"""
    clean_items = [it for it in items if it["track"] == "clean"]
    flick_repair = [it for it in items if it["stratum"] == "flick_repair"]
    flick_preserve = [it for it in items if it["stratum"] == "flick_preserve"]

    def run(subset):
        return [judge(it, hyps.get(it["id"], ""), "clean") for it in subset]

    def run_width(subset):
        return [judge(it, hyps.get(it["id"], ""), "width") for it in subset]

    out: dict[str, Any] = {}
    for name, subset in [("clean", clean_items), ("flick_repair", flick_repair),
                         ("flick_preserve", flick_preserve), ("all", items)]:
        res = run(subset)
        resw = run_width(subset)
        agg = aggregate(res)
        agg_w = aggregate(resw)
        agg["acc@1_width"] = agg_w.get("acc@1", 0.0)
        agg["forbidden_rate_width"] = agg_w.get("forbidden_rate", 0.0)
        agg.update(ci_summary(res))
        out[name] = agg
        out[name]["results"] = res

    # 層別（clean: stratum, category, difficulty, context_type, requires_addon_dict）
    def breakdown(subset, keyfn):
        groups: dict[str, list] = {}
        for it in subset:
            groups.setdefault(str(keyfn(it)), []).append(it)
        res = {}
        for k, g in sorted(groups.items()):
            agg = aggregate(run(g))
            agg_w = aggregate(run_width(g))
            agg["acc@1_width"] = agg_w.get("acc@1", 0.0)
            res[k] = agg
        return res

    out["clean_by_stratum"] = breakdown(clean_items, lambda it: it["stratum"])
    out["clean_by_category"] = breakdown(clean_items, lambda it: it["category"])
    out["clean_by_difficulty"] = breakdown(clean_items, lambda it: it["difficulty"])
    out["clean_by_context"] = breakdown(clean_items, lambda it: it["context_type"])
    out["clean_by_addon"] = breakdown(clean_items, lambda it: it.get("requires_addon_dict", False))
    out["flick_repair_by_error_type"] = breakdown(flick_repair, lambda it: (it.get("typo") or {}).get("error_type"))
    out["flick_repair_by_category"] = breakdown(flick_repair, lambda it: it["category"])
    out["flick_preserve_by_category"] = breakdown(flick_preserve, lambda it: it["category"])
    out["flick_by_context"] = breakdown([it for it in items if it["track"] == "flick_typo"],
                                       lambda it: it["context_type"])
    return out
