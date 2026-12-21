#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""本番1,000問の予測（predictions/*.json）を採点し、CSV群と summary JSON を出力する。

採点は score.judge（仕様書第6章準拠）を項目ごとに1回だけ実行してキャッシュし、
群別集計はキャッシュから行う。

既定の入出力（リポジトリのルートからの相対構成）:
  入力データ: data/ime-bench-v1-1000.jsonl
  予測ログ  : predictions/*.json（24評価行ぶん）
  出力先    : results/summary_v1_1000.json
              results/ime-bench-v1-eval-results.csv     （24モデル×主要指標の横長表）
              results/ime-bench-v1-eval-breakdowns.csv  （モデル×群×カテゴリの縦長表）

環境変数 IME_BENCH_DATA / IME_BENCH_PRED_DIR / IME_BENCH_OUT_DIR で各パスを上書きできる。
"""
from __future__ import annotations

import csv
import json
import os
import sys

import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
sys.path.insert(0, BASE)
from score import judge, aggregate  # noqa: E402

DATA = os.environ.get("IME_BENCH_DATA", os.path.join(ROOT, "data", "ime-bench-v1-1000.jsonl"))
PRED_DIR = os.environ.get("IME_BENCH_PRED_DIR", os.path.join(ROOT, "predictions"))
OUT_DIR = os.environ.get("IME_BENCH_OUT_DIR", os.path.join(ROOT, "results"))
OUT_SUM = os.path.join(OUT_DIR, "summary_v1_1000.json")
OUT_CSV = os.path.join(OUT_DIR, "ime-bench-v1-eval-results.csv")
OUT_BD = os.path.join(OUT_DIR, "ime-bench-v1-eval-breakdowns.csv")

# (stem, display_name, family, params, quant, backend)
MODEL_META = [
    ("mitsume-v1-nano", "mitsume-v1-nano", "mitsume-v1", "9.95M", "F16 (safetensors bundle)", "mitsume-ggml-eval (Rust/C++/ggml, CPU)"),
    ("mitsume-v1-xsmall", "mitsume-v1-xsmall", "mitsume-v1", "27.6M", "F16 (safetensors bundle)", "mitsume-ggml-eval (Rust/C++/ggml, CPU)"),
    ("mitsume-v1-small", "mitsume-v1-small", "mitsume-v1", "47.7M", "F16 (safetensors bundle)", "mitsume-ggml-eval (Rust/C++/ggml, CPU)"),
    ("sweet-zenz-v1.2-xsmall", "sweet-zenz-v1.2-xsmall", "sweet-zenz", "22.5M", "FP32 safetensors", "transformers 5.27 (PyTorch CPU)"),
    ("sweet-zenz-v1.2-small", "sweet-zenz-v1.2-small", "sweet-zenz", "90.5M", "FP32 safetensors", "transformers 5.27 (PyTorch CPU)"),
    ("zenz-v3.2-xsmall", "zenz-v3.2-xsmall", "zenz", "22.5M", "FP32 safetensors", "transformers 5.27 (PyTorch CPU)"),
    ("zenz-v3.2-small", "zenz-v3.2-small", "zenz", "90.5M", "FP32 safetensors", "transformers 5.27 (PyTorch CPU)"),
    ("zenz-v3.5-xsmall", "zenz-v3.5-xsmall", "zenz", "31.2M", "BF16 safetensors (FP32でCPU推論)", "transformers 5.27 (PyTorch CPU)"),
    ("zenz-v3.1-xsmall", "zenz-v3.1-xsmall", "zenz", "22.5M", "FP32 safetensors", "transformers 5.27 (PyTorch CPU)"),
    ("zenz-v3.1-small", "zenz-v3.1-small", "zenz", "90.5M", "FP32 safetensors", "transformers 5.27 (PyTorch CPU)"),
    ("zenz-v2.5-xsmall", "zenz-v2.5-xsmall", "zenz", "22.5M", "FP32 safetensors", "transformers 5.27 (PyTorch CPU)"),
    ("zenz-v2.5-small", "zenz-v2.5-small", "zenz", "90.5M", "FP32 safetensors", "transformers 5.27 (PyTorch CPU)"),
    ("zerocon-nano-v4.2b-IQ4", "ZeroCon Nano v4.2b IQ4_emb8", "zerocon(ZeroConvert-IME)", "26.7M", "IQ4_NL/emb8 Q8 GGUF (16.3MB)", "llama.cpp (llama-cpp-python 0.3.38)"),
    ("zerocon-nano-v4.2b-Q8", "ZeroCon Nano v4.2b Q8", "zerocon(ZeroConvert-IME)", "26.7M", "Q8_0 GGUF (25.8MB)", "llama.cpp (llama-cpp-python 0.3.38)"),
    ("zerocon-standard-v4.2b-IQ4", "ZeroCon Standard v4.2b IQ4_emb8", "zerocon(ZeroConvert-IME)", "90.5M", "IQ4_NL/emb8 Q8 GGUF (56.5MB)", "llama.cpp (llama-cpp-python 0.3.38)"),
    ("zerocon-standard-v4.2b-Q8", "ZeroCon Standard v4.2b Q8", "zerocon(ZeroConvert-IME)", "90.5M", "Q8_0 GGUF (99.0MB)", "llama.cpp (llama-cpp-python 0.3.38)"),
    ("zerocon-nano-v4.5-Q8", "ZeroCon Nano v4.5 Q8 (参考)", "zerocon(ZeroConvert-IME)", "26.7M", "Q8_0 GGUF (25.8MB)", "llama.cpp (llama-cpp-python 0.3.38)"),
    ("zerocon-standard-v4.5-Q8", "ZeroCon Standard v4.5 Q8 (参考)", "zerocon(ZeroConvert-IME)", "90.5M", "Q8_0 GGUF (99.0MB)", "llama.cpp (llama-cpp-python 0.3.38)"),
    ("nagamochi-v1-stage2", "nagamochi-v1 (stage2)", "nagamochi-v1", "99.6M", "Q5_K_M GGUF", "llama.cpp (llama-cpp-python 0.3.38)"),
    ("kanakanji-edge-33m", "kanakanji-edge-33m", "kanakanji-edge", "33.5M", "F16 GGUF", "llama.cpp (llama-cpp-python 0.3.38)"),
    ("jinen-v2-small", "jinen-v2-small", "jinen-v2", "109.5M", "Q8_0 GGUF", "llama.cpp (llama-cpp-python 0.3.38)"),
    ("jinen-v2-xsmall", "jinen-v2-xsmall", "jinen-v2", "35.7M", "Q8_0 GGUF", "llama.cpp (llama-cpp-python 0.3.38)"),
    ("shuntelligence-M5", "shuntelligence-M5 (Converter-only)", "shuntelligence", "15.8M", "M5 19.7MB bin", "shuntelligence-open-engine-v2 (C++17)"),
    ("shuntelligence-M5-e2e", "shuntelligence-M5 (End-to-End)", "shuntelligence", "15.8M", "M5 19.7MB bin", "shuntelligence-open-engine-v2 (C++17)"),
]

AJIMEE = {
    "mitsume-v1-small": 91.0, "mitsume-v1-nano": 90.0, "mitsume-v1-xsmall": 90.0,
    "sweet-zenz-v1.2-small": 89.0, "zenz-v3.1-small": 87.0, "nagamochi-v1 (stage2)": 86.5,
    "zenz-v3.2-small": 85.0, "zenz-v2.5-small": 84.5, "kanakanji-edge-33m": 80.5,
    "jinen-v2-small": 80.5, "shuntelligence-M5 (Converter-only)": 77.5,
    "jinen-v2-xsmall": 73.5, "sweet-zenz-v1.2-xsmall": 72.5, "zenz-v3.2-xsmall": 71.5,
    "zenz-v3.1-xsmall": 69.5,
}

PROMPT_DESC = {
    "mitsume-v1": "AJIMEE形式: input(ひらがな) + context_text(左文脈)。右文脈なし",
    "sweet-zenz": "zenz-v3: \\uEE02左(40) \\uEE00カタカナ入力 \\uEE01",
    "zenz-v3.2": "zenz-v3.2: \\uEE02左(40) \\uEE07右(40) \\uEE00カタカナ入力 \\uEE01",
    "zenz-v3.5": "zenz-v3.5: \\uEE02左(40) \\uEE00カタカナ入力 \\uEE01（右文脈なし）",
    "zenz-v3.1": "zenz-v3: \\uEE02左(40) \\uEE00カタカナ入力 \\uEE01",
    "zenz-v2.5": "zenz-v2: \\uEE00カタカナ入力 \\uEE02左(40) \\uEE01",
    "nagamochi-v1": "zenz-v3: \\uEE02左(40) \\uEE00カタカナ入力 \\uEE01",
    "kanakanji-edge": "\\uEE02左(全長) \\uEE00カタカナ入力 \\uEE01",
    "jinen-v2": "\\uEE02左(64) \\uEE00カタカナ入力 \\uEE01 (全体NFKC)",
    "zerocon": "ZeroCon公式: \\uEE02左(全長) \\uEE00カタカナ入力(数字→namマスク) \\uEE01",
    "shuntelligence": "公式エンジン: ひらがな読み + kkc_set_right_ctx(右文脈) + 左文脈",
}


def ctx_bucket(it):
    tot = len(it.get("left_context", "")) + len(it.get("right_context", ""))
    if tot == 0:
        return "0 (none)"
    if tot <= 19:
        return "1-19"
    if tot <= 39:
        return "20-39"
    if tot <= 59:
        return "40-59"
    return "60+"


def judge_all(items, hyps):
    """全項目を judge（clean / width）して id -> (clean_result, width_result) を返す。"""
    out = {}
    for it in items:
        h = hyps.get(it["id"], "")
        out[it["id"]] = (judge(it, h, "clean"), judge(it, h, "width"))
    return out


def agg_ids(ids, cache):
    res = [cache[i][0] for i in ids]
    resw = [cache[i][1] for i in ids]
    a = aggregate(res)
    a["acc@1_width"] = aggregate(resw)["acc@1"]
    return a


def breakdown(items, cache, keyfn):
    groups = {}
    for it in items:
        groups.setdefault(str(keyfn(it)), []).append(it["id"])
    return {k: agg_ids(ids, cache) for k, ids in sorted(groups.items())}


def np_bootstrap_ci(vals, n_resamples=10000, seed=20261218):
    arr = np.asarray(vals, dtype=np.float64)
    n = len(arr)
    if n == 0:
        return (float("nan"), float("nan"))
    rng = np.random.default_rng(seed)
    means = np.empty(n_resamples, dtype=np.float64)
    chunk = 1000
    for s in range(0, n_resamples, chunk):
        k = min(chunk, n_resamples - s)
        idx = rng.integers(0, n, size=(k, n))
        means[s:s + k] = arr[idx].mean(axis=1)
    means.sort()
    lo = means[int(np.floor(0.025 * n_resamples))]
    hi = means[min(n_resamples - 1, int(np.ceil(0.975 * n_resamples)) - 1)]
    return (float(lo), float(hi))


def ci_dict(results):
    acc = [1.0 if r["correct"] else 0.0 for r in results]
    mc = [min(r["mincer"], 1.0) for r in results]
    a = np_bootstrap_ci(acc)
    m = np_bootstrap_ci(mc)
    return {"acc_ci95": [a[0], a[1]], "mincer_ci95": [m[0], m[1]]}


def side_effects(items, preds_cache, base_cache, base_preds):
    pres = [it for it in items if it["stratum"] == "flick_preserve"]
    flick_all = [it for it in items if it["track"] == "flick_typo"]
    changed = 0
    false_corr = 0
    for it in pres:
        c, _ = preds_cache[it["id"]]
        b, _ = base_cache[it["id"]]
        if c["hyp"] != b["hyp"]:
            changed += 1
            if not c["correct"]:
                false_corr += 1
    harmful = 0
    for it in flick_all:
        c, _ = preds_cache[it["id"]]
        if not c["correct"]:
            b, _ = base_cache[it["id"]]
            if c["dist"] > b["dist"]:
                harmful += 1
    n_p, n_all = len(pres), len(flick_all)
    return {
        "preserve_n": n_p,
        "preserve_changed": changed,
        "preserve_changed_rate": changed / n_p if n_p else 0.0,
        "preserve_false_correction": false_corr,
        "preserve_false_correction_rate": false_corr / n_p if n_p else 0.0,
        "harmful_n": n_all,
        "harmful_count": harmful,
        "harmful_rate": harmful / n_all if n_all else 0.0,
    }


def fmt(x, nd=4):
    if x is None:
        return ""
    if isinstance(x, float):
        if x != x:
            return ""
        return f"{x:.{nd}f}"
    return str(x)


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    items = [json.loads(l) for l in open(DATA, encoding="utf-8")]
    clean_items = [it for it in items if it["track"] == "clean"]
    repair_items = [it for it in items if it["stratum"] == "flick_repair"]
    preserve_items = [it for it in items if it["stratum"] == "flick_preserve"]
    flick_items = [it for it in items if it["track"] == "flick_typo"]

    shunt_conv = json.load(open(os.path.join(PRED_DIR, "shuntelligence-M5.json"), encoding="utf-8"))["predictions"]
    shunt_conv_cache = judge_all(items, shunt_conv)

    summary = {
        "dataset": {"path": os.path.relpath(DATA, ROOT), "items": len(items), "clean": len(clean_items),
                    "flick_repair": len(repair_items), "flick_preserve": len(preserve_items)},
        "models": {},
    }
    rows = []
    bd_rows = []

    clean_ids = [it["id"] for it in clean_items]
    repair_ids = [it["id"] for it in repair_items]
    preserve_ids = [it["id"] for it in preserve_items]
    flick_ids = [it["id"] for it in flick_items]
    all_ids = [it["id"] for it in items]

    for stem, name, family, params, quant, backend in MODEL_META:
        d = json.load(open(os.path.join(PRED_DIR, stem + ".json"), encoding="utf-8"))
        preds = d.get("predictions", {})
        clean_preds = d.get("clean_input_predictions", {})

        cache = judge_all(items, preds)
        ci_cache = judge_all(repair_items, clean_preds)

        clean = agg_ids(clean_ids, cache)
        ci = ci_dict([cache[i][0] for i in clean_ids])

        clean_by_split = breakdown(clean_items, cache, lambda it: it["split"])
        clean_by_stratum = breakdown(clean_items, cache, lambda it: it["stratum"])
        clean_by_category = breakdown(clean_items, cache, lambda it: it["category"])
        clean_by_difficulty = breakdown(clean_items, cache, lambda it: it["difficulty"])
        clean_by_context = breakdown(clean_items, cache, lambda it: it["context_type"])
        clean_by_ctxlen = breakdown(clean_items, cache, ctx_bucket)
        clean_by_addon = breakdown(clean_items, cache, lambda it: it.get("requires_addon_dict", False))

        repair_input = agg_ids(repair_ids, cache)
        repair_ci = agg_ids(repair_ids, ci_cache)
        repair_by_split = breakdown(repair_items, cache, lambda it: it["split"])
        repair_ci_by_split = breakdown(repair_items, ci_cache, lambda it: it["split"])
        repair_by_et = breakdown(repair_items, cache, lambda it: it["typo"]["error_type"])
        repair_ci_by_et = breakdown(repair_items, ci_cache, lambda it: it["typo"]["error_type"])
        repair_by_cat = breakdown(repair_items, cache, lambda it: it["category"])
        repair_by_common = breakdown(repair_items, cache, lambda it: it["typo"].get("observed_is_common_reading"))
        repair_ci_by_common = breakdown(repair_items, ci_cache, lambda it: it["typo"].get("observed_is_common_reading"))

        preserve = agg_ids(preserve_ids, cache)
        preserve_by_cat = breakdown(preserve_items, cache, lambda it: it["category"])
        preserve_by_split = breakdown(preserve_items, cache, lambda it: it["split"])
        flick_by_ctx = breakdown(flick_items, cache, lambda it: it["context_type"])
        flick_by_split = breakdown(flick_items, cache, lambda it: it["split"])

        base_cache = shunt_conv_cache if stem == "shuntelligence-M5-e2e" else cache
        se = side_effects(items, cache, base_cache, shunt_conv)

        m = {
            "family": family, "params": params, "quant": quant, "backend": backend,
            "prompt_format": PROMPT_DESC.get(d.get("prompt_family", family), PROMPT_DESC.get(family, "")),
            "decode": d.get("decode", ""),
            "typo_correction": d.get("typo_correction", False),
            "clean": {
                "n": clean["n"], "acc@1": clean["acc@1"], "acc@1_width": clean["acc@1_width"],
                "acc_ci95": ci["acc_ci95"],
                "mincer": clean["mincer"], "mincer_ci95": ci["mincer_ci95"],
                "corpus_cer": clean["corpus_cer"], "forbidden_rate": clean["forbidden_rate"],
                "exact": clean["exact"], "acceptable": clean["acceptable"],
            },
            "clean_by_split": clean_by_split,
            "clean_by_stratum": clean_by_stratum,
            "clean_by_category": clean_by_category,
            "clean_by_difficulty": clean_by_difficulty,
            "clean_by_context": clean_by_context,
            "clean_by_context_length": clean_by_ctxlen,
            "clean_by_addon": clean_by_addon,
            "flick_repair_input": {
                "n": repair_input["n"], "acc@1": repair_input["acc@1"],
                "acc@1_width": repair_input["acc@1_width"],
                "mincer": repair_input["mincer"], "corpus_cer": repair_input["corpus_cer"],
                "forbidden_rate": repair_input["forbidden_rate"],
            },
            "flick_repair_clean_input": {
                "n": repair_ci["n"], "acc@1": repair_ci["acc@1"],
                "acc@1_width": repair_ci["acc@1_width"],
                "mincer": repair_ci["mincer"], "corpus_cer": repair_ci["corpus_cer"],
                "forbidden_rate": repair_ci["forbidden_rate"],
            },
            "robustness_drop": repair_ci["acc@1"] - repair_input["acc@1"],
            "flick_repair_by_error_type": repair_by_et,
            "flick_repair_by_error_type_clean_input": repair_ci_by_et,
            "flick_repair_by_category": repair_by_cat,
            "flick_repair_by_split": repair_by_split,
            "flick_repair_clean_input_by_split": repair_ci_by_split,
            "flick_repair_by_common_reading": repair_by_common,
            "flick_repair_clean_input_by_common_reading": repair_ci_by_common,
            "flick_preserve": {
                "n": preserve["n"], "acc@1": preserve["acc@1"],
                "mincer": preserve["mincer"], "forbidden_rate": preserve["forbidden_rate"],
            },
            "flick_preserve_by_category": preserve_by_cat,
            "flick_preserve_by_split": preserve_by_split,
            "flick_by_context": flick_by_ctx,
            "flick_by_split": flick_by_split,
            "side_effects": se,
        }
        summary["models"][name] = m

        sr = clean_by_split
        std = clean_by_addon.get("False", {})
        add = clean_by_addon.get("True", {})
        rows.append({
            "model": name, "family": family, "params": params, "quant": quant, "backend": backend,
            "prompt_format": m["prompt_format"], "decode": m["decode"],
            "typo_correction": str(bool(d.get("typo_correction", False))).lower(),
            "clean_n": clean["n"],
            "clean_acc_strict": fmt(clean["acc@1"]), "clean_acc_width": fmt(clean["acc@1_width"]),
            "clean_mincer": fmt(clean["mincer"]), "clean_corpus_cer": fmt(clean["corpus_cer"]),
            "clean_forbidden_rate": fmt(clean["forbidden_rate"]),
            "clean_exact_rate": fmt(clean["exact"]), "clean_acceptable_rate": fmt(clean["acceptable"]),
            "clean_acc_ci95_low": fmt(ci["acc_ci95"][0]), "clean_acc_ci95_high": fmt(ci["acc_ci95"][1]),
            "clean_mincer_ci95_low": fmt(ci["mincer_ci95"][0]), "clean_mincer_ci95_high": fmt(ci["mincer_ci95"][1]),
            "clean_dev_n": sr.get("dev", {}).get("n", 0),
            "clean_dev_acc": fmt(sr.get("dev", {}).get("acc@1")),
            "clean_dev_mincer": fmt(sr.get("dev", {}).get("mincer")),
            "clean_test_n": sr.get("test", {}).get("n", 0),
            "clean_test_acc": fmt(sr.get("test", {}).get("acc@1")),
            "clean_test_mincer": fmt(sr.get("test", {}).get("mincer")),
            "clean_no_addon_n": std.get("n", 0), "clean_no_addon_acc": fmt(std.get("acc@1")),
            "clean_addon_n": add.get("n", 0), "clean_addon_acc": fmt(add.get("acc@1")),
            "flick_repair_n": repair_input["n"],
            "flick_repair_input_acc": fmt(repair_input["acc@1"]),
            "flick_repair_input_width": fmt(repair_input["acc@1_width"]),
            "flick_repair_clean_input_acc": fmt(repair_ci["acc@1"]),
            "flick_repair_clean_input_width": fmt(repair_ci["acc@1_width"]),
            "flick_repair_mincer_input": fmt(repair_input["mincer"]),
            "flick_repair_mincer_clean_input": fmt(repair_ci["mincer"]),
            "robustness_drop": fmt(repair_ci["acc@1"] - repair_input["acc@1"]),
            "flick_repair_dev_acc": fmt(repair_by_split.get("dev", {}).get("acc@1")),
            "flick_repair_test_acc": fmt(repair_by_split.get("test", {}).get("acc@1")),
            "flick_repair_clean_input_dev_acc": fmt(repair_ci_by_split.get("dev", {}).get("acc@1")),
            "flick_repair_clean_input_test_acc": fmt(repair_ci_by_split.get("test", {}).get("acc@1")),
            "flick_preserve_n": preserve["n"],
            "flick_preserve_acc": fmt(preserve["acc@1"]),
            "flick_preserve_mincer": fmt(preserve["mincer"]),
            "preserve_changed_n": se["preserve_changed"],
            "preserve_changed_rate": fmt(se["preserve_changed_rate"]),
            "preserve_false_correction_n": se["preserve_false_correction"],
            "preserve_false_correction_rate": fmt(se["preserve_false_correction_rate"]),
            "harmful_n": se["harmful_count"], "harmful_rate": fmt(se["harmful_rate"]),
        })

        def add_bd(group, cat, a):
            bd_rows.append({"model": name, "family": family, "group": group, "category": cat,
                            "n": a.get("n", 0), "acc_at_1_strict": fmt(a.get("acc@1")),
                            "acc_at_1_width": fmt(a.get("acc@1_width")),
                            "mincer": fmt(a.get("mincer")), "corpus_cer": fmt(a.get("corpus_cer")),
                            "forbidden_rate": fmt(a.get("forbidden_rate"))})

        add_bd("clean_overall", "all", clean)
        for k, a in clean_by_split.items(): add_bd("clean_split", k, a)
        for k, a in clean_by_stratum.items(): add_bd("clean_stratum", k, a)
        for k, a in clean_by_category.items(): add_bd("clean_category", k, a)
        for k, a in clean_by_difficulty.items(): add_bd("clean_difficulty", k, a)
        for k, a in clean_by_context.items(): add_bd("clean_context", k, a)
        for k, a in clean_by_ctxlen.items(): add_bd("clean_context_length", k, a)
        for k, a in clean_by_addon.items(): add_bd("clean_addon", k, a)
        add_bd("flick_repair_overall_input", "all", repair_input)
        for k, a in repair_by_split.items(): add_bd("flick_repair_split_input", k, a)
        for k, a in repair_by_et.items(): add_bd("flick_repair_error_type_input", k, a)
        for k, a in repair_by_cat.items(): add_bd("flick_repair_category_input", k, a)
        for k, a in repair_by_common.items(): add_bd("flick_repair_common_reading_input", k, a)
        add_bd("flick_repair_overall_clean_input", "all", repair_ci)
        for k, a in repair_ci_by_split.items(): add_bd("flick_repair_split_clean_input", k, a)
        for k, a in repair_ci_by_et.items(): add_bd("flick_repair_error_type_clean_input", k, a)
        for k, a in repair_ci_by_common.items(): add_bd("flick_repair_common_reading_clean_input", k, a)
        add_bd("flick_preserve_overall", "all", preserve)
        for k, a in preserve_by_cat.items(): add_bd("flick_preserve_category", k, a)
        for k, a in preserve_by_split.items(): add_bd("flick_preserve_split", k, a)
        for k, a in flick_by_ctx.items(): add_bd("flick_context", k, a)
        for k, a in flick_by_split.items(): add_bd("flick_split", k, a)

    ranked = sorted(rows, key=lambda r: -float(r["clean_acc_strict"]))
    for i, r in enumerate(ranked, 1):
        r["clean_rank"] = i

    xs, ys = [], []
    for r in rows:
        if r["model"] in AJIMEE:
            xs.append(float(r["clean_acc_strict"]) * 100)
            ys.append(AJIMEE[r["model"]])

    def rankvec(v):
        order = sorted(range(len(v)), key=lambda i: -v[i])
        out = [0.0] * len(v); i = 0
        while i < len(order):
            j = i
            while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
                j += 1
            avg = (i + 1 + j + 1) / 2
            for k in range(i, j + 1):
                out[order[k]] = avg
            i = j + 1
        return out

    def pearson(a, b):
        n = len(a); ma, mb = sum(a) / n, sum(b) / n
        num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
        den = (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** 0.5
        return num / den if den else float("nan")

    ajimee_corr = {
        "n_models": len(xs),
        "pearson": pearson(xs, ys),
        "spearman": pearson(rankvec(xs), rankvec(ys)),
        "pairs": [{"model": r["model"], "v1_1000_clean": float(r["clean_acc_strict"]) * 100,
                   "ajimee": AJIMEE[r["model"]]} for r in rows if r["model"] in AJIMEE],
    }
    summary["ajimee_correlation"] = ajimee_corr
    summary["ranking"] = [{"rank": r["clean_rank"], "model": r["model"], "clean_acc_strict": r["clean_acc_strict"]} for r in ranked]

    with open(OUT_SUM, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)

    fields = ["model", "family", "params", "quant", "backend", "prompt_format", "decode", "typo_correction",
              "clean_rank", "clean_n", "clean_acc_strict", "clean_acc_width", "clean_mincer", "clean_corpus_cer",
              "clean_forbidden_rate", "clean_exact_rate", "clean_acceptable_rate",
              "clean_acc_ci95_low", "clean_acc_ci95_high", "clean_mincer_ci95_low", "clean_mincer_ci95_high",
              "clean_dev_n", "clean_dev_acc", "clean_dev_mincer", "clean_test_n", "clean_test_acc", "clean_test_mincer",
              "clean_no_addon_n", "clean_no_addon_acc", "clean_addon_n", "clean_addon_acc",
              "flick_repair_n", "flick_repair_input_acc", "flick_repair_input_width",
              "flick_repair_clean_input_acc", "flick_repair_clean_input_width",
              "flick_repair_mincer_input", "flick_repair_mincer_clean_input", "robustness_drop",
              "flick_repair_dev_acc", "flick_repair_test_acc",
              "flick_repair_clean_input_dev_acc", "flick_repair_clean_input_test_acc",
              "flick_preserve_n", "flick_preserve_acc", "flick_preserve_mincer",
              "preserve_changed_n", "preserve_changed_rate", "preserve_false_correction_n",
              "preserve_false_correction_rate", "harmful_n", "harmful_rate"]
    with open(OUT_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in sorted(rows, key=lambda x: x["clean_rank"]):
            w.writerow({k: r.get(k, "") for k in fields})

    with open(OUT_BD, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["model", "family", "group", "category", "n", "acc_at_1_strict",
                                           "acc_at_1_width", "mincer", "corpus_cer", "forbidden_rate"])
        w.writeheader()
        for r in bd_rows:
            w.writerow(r)

    print("WROTE", OUT_SUM)
    print("WROTE", OUT_CSV, len(rows), "rows")
    print("WROTE", OUT_BD, len(bd_rows), "rows")
    print("\nmodel | clean acc | MinCER | dev | test | rep input | rep clean_in | preserve | changed | false_corr | harmful")
    for r in sorted(rows, key=lambda x: x["clean_rank"]):
        print(f"{r['model'][:34]:34s} {float(r['clean_acc_strict'])*100:5.1f}% {float(r['clean_mincer'])*100:5.2f}% "
              f"{float(r['clean_dev_acc'])*100:5.1f} {float(r['clean_test_acc'])*100:5.1f} "
              f"{float(r['flick_repair_input_acc'])*100:5.1f} {float(r['flick_repair_clean_input_acc'])*100:5.1f} "
              f"{float(r['flick_preserve_acc'])*100:5.1f} "
              f"{int(r['preserve_changed_n']):2d} {int(r['preserve_false_correction_n']):2d} {int(r['harmful_n']):2d}")
    print("AJIMEE corr n=", ajimee_corr["n_models"], "pearson", round(ajimee_corr["pearson"], 3), "spearman", round(ajimee_corr["spearman"], 3))


if __name__ == "__main__":
    main()
