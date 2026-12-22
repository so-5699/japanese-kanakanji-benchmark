#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""本番1,000問（通常入力）の予測（predictions/*.json）を採点し、
CSV群と summary JSON を出力する。

採点は score.judge（仕様書第6章準拠）を項目ごとに1回だけ実行してキャッシュし、
群別集計はキャッシュから行う。

既定の入出力（リポジトリのルートからの相対構成）:
  入力データ: data/ime-bench-v1-1000.jsonl
  予測ログ  : predictions/*.json（23評価行ぶん）
  出力先    : results/summary_v1_1000.json
              results/ime-bench-v1-eval-results.csv     （23モデル×主要指標の横長表）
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
    ("zerocon-nano-v4.5-Q8", "ZeroCon Nano v4.5 Q8", "zerocon(ZeroConvert-IME)", "26.7M", "Q8_0 GGUF (25.8MB)", "llama.cpp (llama-cpp-python 0.3.38)"),
    ("zerocon-standard-v4.5-Q8", "ZeroCon Standard v4.5 Q8", "zerocon(ZeroConvert-IME)", "90.5M", "Q8_0 GGUF (99.0MB)", "llama.cpp (llama-cpp-python 0.3.38)"),
    ("nagamochi-v1-stage2", "nagamochi-v1 (stage2)", "nagamochi-v1", "99.6M", "Q5_K_M GGUF", "llama.cpp (llama-cpp-python 0.3.38)"),
    ("kanakanji-edge-33m", "kanakanji-edge-33m", "kanakanji-edge", "33.5M", "F16 GGUF", "llama.cpp (llama-cpp-python 0.3.38)"),
    ("jinen-v2-small", "jinen-v2-small", "jinen-v2", "109.5M", "Q8_0 GGUF", "llama.cpp (llama-cpp-python 0.3.38)"),
    ("jinen-v2-xsmall", "jinen-v2-xsmall", "jinen-v2", "35.7M", "Q8_0 GGUF", "llama.cpp (llama-cpp-python 0.3.38)"),
    ("shuntelligence-M5", "shuntelligence-M5", "shuntelligence", "15.8M", "M5 19.7MB bin", "shuntelligence-open-engine-v2 (C++17)"),
    ("genmai-90M", "genmai-90M", "genmai", "90.5M", "BF16 safetensors (CPU推論)", "transformers 5.27 (PyTorch CPU, beam search)"),
    ("Hoshiyomi-zenz-v3.2-small_v6", "Hoshiyomi-zenz-v3.2-small_v6", "Hoshiyomi", "95.1M", "Q5_K_M GGUF (68.9MB)", "llama.cpp (llama-cpp-python 0.3.38)"),
    ("mio-zenz-v1-small", "mio-zenz-v1-small", "mio-zenz", "90.5M", "Q5_K_M GGUF (65.9MB)", "llama.cpp (llama-cpp-python 0.3.38)"),
    ("zenzai-plus-base", "zenzai-plus-base", "zenzai-plus", "90.5M", "BF16 safetensors (FP32でCPU推論)", "transformers 5.27 (PyTorch CPU)"),
    ("daifuku-prototype-v1-ctx256", "daifuku-prototype-v1 (ctx256 IQ4_XS)", "daifuku", "80.4M", "IQ4_XS GGUF (44.3MB, n_ctx=256)", "llama.cpp (llama-cpp-python 0.3.38)"),
    ("jinen-v2-small-karukan-r18", "jinen-v2-small-karukan (r18)", "jinen-v2", "109.5M", "Q8_0 GGUF (111.0MB)", "llama.cpp (llama-cpp-python 0.3.38)"),
    ("jinen-v1-small", "jinen-v1-small", "jinen-v1", "110.4M", "Q5_K_M GGUF (82.9MB)", "llama.cpp (llama-cpp-python 0.3.38)"),
]

AJIMEE = {
    "mitsume-v1-small": 91.0, "mitsume-v1-nano": 90.0, "mitsume-v1-xsmall": 90.0,
    "sweet-zenz-v1.2-small": 89.0, "zenz-v3.1-small": 87.0, "nagamochi-v1 (stage2)": 86.5,
    "zenz-v3.2-small": 85.0, "zenz-v2.5-small": 84.5, "kanakanji-edge-33m": 80.5,
    "jinen-v2-small": 80.5, "shuntelligence-M5": 77.5,
    "jinen-v2-xsmall": 73.5, "sweet-zenz-v1.2-xsmall": 72.5, "zenz-v3.2-xsmall": 71.5,
    "zenz-v3.1-xsmall": 69.5,
    "genmai-90M": 91.0, "Hoshiyomi-zenz-v3.2-small_v6": 86.5,
    "daifuku-prototype-v1 (ctx256 IQ4_XS)": 86.5,
    "jinen-v2-small-karukan (r18)": 84.0, "jinen-v1-small": 77.5,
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
    "genmai": "genmai zenzlc: <s> \\uEE02左(最大500) \\uEE00カタカナ入力 \\uEE01（40文字超は約物で分割し前出力を左文脈に連結）",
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
    if len(items) != 1000:
        raise SystemExit(f"expected 1000 items, got {len(items)}")
    old_ids = [it["id"] for it in items if it["id"] <= "ime-bench-v1-c-0850"]
    new_ids = [it["id"] for it in items if it["id"] > "ime-bench-v1-c-0850"]
    all_ids = [it["id"] for it in items]

    summary = {
        "dataset": {"path": os.path.relpath(DATA, ROOT), "items": len(items)},
        "models": {},
    }
    rows = []
    bd_rows = []
    new150_comp = {}

    for stem, name, family, params, quant, backend in MODEL_META:
        d = json.load(open(os.path.join(PRED_DIR, stem + ".json"), encoding="utf-8"))
        preds = d.get("predictions", {})
        cache = judge_all(items, preds)

        overall = agg_ids(all_ids, cache)
        ci = ci_dict([cache[i][0] for i in all_ids])
        by_stratum = breakdown(items, cache, lambda it: it["stratum"])
        by_category = breakdown(items, cache, lambda it: it["category"])
        by_difficulty = breakdown(items, cache, lambda it: it["difficulty"])
        by_context = breakdown(items, cache, lambda it: it["context_type"])
        by_ctxlen = breakdown(items, cache, ctx_bucket)
        by_addon = breakdown(items, cache, lambda it: it.get("requires_addon_dict", False))

        old_agg = agg_ids(old_ids, cache)
        new_agg = agg_ids(new_ids, cache)
        new150_comp[name] = {"old_850_acc@1": old_agg["acc@1"], "new_150_acc@1": new_agg["acc@1"],
                             "diff": new_agg["acc@1"] - old_agg["acc@1"]}

        m = {
            "family": family, "params": params, "quant": quant, "backend": backend,
            "prompt_format": PROMPT_DESC.get(d.get("prompt_family", family), PROMPT_DESC.get(family, "")),
            "decode": d.get("decode", ""),
            "clean": {
                "n": overall["n"], "acc@1": overall["acc@1"], "acc@1_width": overall["acc@1_width"],
                "acc_ci95": ci["acc_ci95"],
                "mincer": overall["mincer"], "mincer_ci95": ci["mincer_ci95"],
                "corpus_cer": overall["corpus_cer"], "forbidden_rate": overall["forbidden_rate"],
                "exact": overall["exact"], "acceptable": overall["acceptable"],
            },
            "clean_by_stratum": by_stratum,
            "clean_by_category": by_category,
            "clean_by_difficulty": by_difficulty,
            "clean_by_context": by_context,
            "clean_by_context_length": by_ctxlen,
            "clean_by_addon": by_addon,
        }
        summary["models"][name] = m

        std = by_addon.get("False", {})
        add = by_addon.get("True", {})
        rows.append({
            "model": name, "family": family, "params": params, "quant": quant, "backend": backend,
            "prompt_format": m["prompt_format"], "decode": m["decode"],
            "clean_n": overall["n"],
            "clean_acc_strict": fmt(overall["acc@1"]), "clean_acc_width": fmt(overall["acc@1_width"]),
            "clean_mincer": fmt(overall["mincer"]), "clean_corpus_cer": fmt(overall["corpus_cer"]),
            "clean_forbidden_rate": fmt(overall["forbidden_rate"]),
            "clean_exact_rate": fmt(overall["exact"]), "clean_acceptable_rate": fmt(overall["acceptable"]),
            "clean_acc_ci95_low": fmt(ci["acc_ci95"][0]), "clean_acc_ci95_high": fmt(ci["acc_ci95"][1]),
            "clean_mincer_ci95_low": fmt(ci["mincer_ci95"][0]), "clean_mincer_ci95_high": fmt(ci["mincer_ci95"][1]),
            "clean_no_addon_n": std.get("n", 0), "clean_no_addon_acc": fmt(std.get("acc@1")),
            "clean_addon_n": add.get("n", 0), "clean_addon_acc": fmt(add.get("acc@1")),
        })

        def add_bd(group, cat, a):
            bd_rows.append({"model": name, "family": family, "group": group, "category": cat,
                            "n": a.get("n", 0), "acc_at_1_strict": fmt(a.get("acc@1")),
                            "acc_at_1_width": fmt(a.get("acc@1_width")),
                            "mincer": fmt(a.get("mincer")), "corpus_cer": fmt(a.get("corpus_cer")),
                            "forbidden_rate": fmt(a.get("forbidden_rate"))})

        add_bd("clean_overall", "all", overall)
        for k, a in by_stratum.items(): add_bd("clean_stratum", k, a)
        for k, a in by_category.items(): add_bd("clean_category", k, a)
        for k, a in by_difficulty.items(): add_bd("clean_difficulty", k, a)
        for k, a in by_context.items(): add_bd("clean_context", k, a)
        for k, a in by_ctxlen.items(): add_bd("clean_context_length", k, a)
        for k, a in by_addon.items(): add_bd("clean_addon", k, a)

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
    summary["new150_comparison"] = new150_comp

    with open(OUT_SUM, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)

    fields = ["model", "family", "params", "quant", "backend", "prompt_format", "decode",
              "clean_rank", "clean_n", "clean_acc_strict", "clean_acc_width", "clean_mincer", "clean_corpus_cer",
              "clean_forbidden_rate", "clean_exact_rate", "clean_acceptable_rate",
              "clean_acc_ci95_low", "clean_acc_ci95_high", "clean_mincer_ci95_low", "clean_mincer_ci95_high",
              "clean_no_addon_n", "clean_no_addon_acc", "clean_addon_n", "clean_addon_acc"]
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
    print("\nmodel | clean acc | MinCER")
    for r in sorted(rows, key=lambda x: x["clean_rank"]):
        print(f"{r['model'][:34]:34s} {float(r['clean_acc_strict'])*100:5.1f}% {float(r['clean_mincer'])*100:5.2f}%")
    print("AJIMEE corr n=", ajimee_corr["n_models"], "pearson", round(ajimee_corr["pearson"], 3), "spearman", round(ajimee_corr["spearman"], 3))


if __name__ == "__main__":
    main()
