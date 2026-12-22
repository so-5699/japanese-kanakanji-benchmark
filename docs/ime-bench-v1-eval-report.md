# 日本語かな漢字変換ベンチマーク v1 実測評価レポート（通常入力1,000問・30評価行）

- 名称: 日本語かな漢字変換ベンチマーク（英語名・リポジトリ名: `japanese-kanakanji-benchmark`、GitHub: `so-5699/japanese-kanakanji-benchmark`、Hugging Face: `so-5699/japanese-kanakanji-benchmark`）
- 対象データ: `data/ime-bench-v1-1000.jsonl`（通常入力1,000問、805,618 bytes、SHA-256 `cd632b20e5aadc32a5ba954f5bed28dfaa9a9c0aff504084845cce9c43898fde`）
- 内容: 既存850問（c-0001〜c-0850）＋新規150問（c-0851〜c-1000）の通常入力1,000問。
- 予測ログ: `predictions/*.json`（30評価行×1,000問）
- 集計: `docs/ime-bench-v1-eval-summary.json`／`docs/ime-bench-v1-eval-results.csv`（30行の横長表）／`docs/ime-bench-v1-eval-breakdowns.csv`（1,560行の層別縦長表）
- 数値表記: パーセンテージ（%）および `pt` 差分は、生の正解件数に基づく比率から小数第3位を四捨五入（ROUND_HALF_UP）して小数第2位まで表示する。`pt` 差分は丸め前の生値同士の差を四捨五入している。

## 1. 概要

- 対象: スマートフォン向けの軽量かな漢字変換モデルを中心に 30モデル（30評価行）。同じモデル構成の重複行はない。
- 入力: 全角カタカナの読み（`input`）。文脈は `left_context`（左）と `right_context`（右）をモデルごとのプロンプト形式で与えた。
- 採点: `scripts/score.py` の `judge`（clean 正規化の strict、width 併記、forbidden 部分一致優先）。主指標は strict Acc@1、文字単位の誤り率 MinCER（小さいほど良い）。
- 推論: 各モデルの推奨構成で行った（基本は貪欲法、`genmai-90M` は推奨のビーム探索 beam=5、いずれもCPU）。2026-12-22 に軽量〜中量7モデル（`genmai-90M`、`Hoshiyomi-zenz-v3.2-small_v6`、`mio-zenz-v1-small`、`zenzai-plus-base`、`daifuku-prototype-v1 (ctx256 IQ4_XS)`、`jinen-v2-small-karukan (r18)`、`jinen-v1-small`）を追加し、全1,000問を推論した。既存23評価行の予測は 2026-12-21 の難易度調整（222問入れ替え）後の結果を保持している。

## 2. 結果一覧（全30行）

`strict Acc@1` 降順。`width` は全角英数字・記号を半角へ写像した正規化での Acc@1、`MinCER` は正解との文字単位誤り率、`forbidden` は禁止表記に該当した率、`CI` は strict Acc@1 の95%ブートストラップ区間。

| 順位 | モデル | パラメータ / 量子化 | strict Acc@1 | width Acc@1 | MinCER | corpus CER | forbidden | 95% CI |
|---:|---|---|---:|---:|---:|---:|---:|---|
| 1 | zenz-v3.2-small | 90.5M / FP32 safetensors | 80.30 | 80.40 | 3.51 | 3.16 | 8.70 | 77.80–82.70 |
| 2 | Hoshiyomi-zenz-v3.2-small_v6 | 95.1M / Q5_K_M GGUF (68.9MB) | 79.20 | 79.30 | 3.66 | 3.26 | 9.20 | 76.60–81.70 |
| 3 | ZeroCon Standard v4.2b Q8 | 90.5M / Q8_0 GGUF (99.0MB) | 78.90 | 79.00 | 3.95 | 3.36 | 9.60 | 76.40–81.40 |
| 4 | ZeroCon Standard v4.2b IQ4_emb8 | 90.5M / IQ4_NL/emb8 Q8 GGUF (56.5MB) | 78.40 | 78.50 | 3.88 | 3.37 | 9.30 | 75.80–81.00 |
| 5 | zenz-v2.5-small | 90.5M / FP32 safetensors | 78.30 | 79.30 | 3.71 | 3.23 | 9.00 | 75.70–80.80 |
| 6 | zenzai-plus-base | 90.5M / BF16 safetensors (FP32でCPU推論) | 78.30 | 79.30 | 3.71 | 3.23 | 9.00 | 75.70–80.80 |
| 7 | sweet-zenz-v1.2-small | 90.5M / FP32 safetensors | 78.10 | 78.60 | 3.72 | 3.24 | 9.30 | 75.50–80.60 |
| 8 | mitsume-v1-nano | 9.95M / F16 (safetensors bundle) | 77.90 | 77.90 | 4.28 | 3.56 | 9.80 | 75.30–80.40 |
| 9 | ZeroCon Standard v4.5 Q8 | 90.5M / Q8_0 GGUF (99.0MB) | 77.60 | 77.70 | 4.02 | 3.60 | 10.40 | 75.00–80.10 |
| 10 | mitsume-v1-small | 47.7M / F16 (safetensors bundle) | 77.40 | 78.10 | 4.28 | 3.66 | 9.80 | 74.80–80.00 |
| 11 | zenz-v3.1-small | 90.5M / FP32 safetensors | 77.10 | 78.10 | 3.99 | 3.51 | 9.90 | 74.50–79.70 |
| 12 | kanakanji-edge-33m | 33.5M / F16 GGUF | 76.90 | 77.80 | 3.88 | 3.52 | 9.20 | 74.30–79.50 |
| 13 | mitsume-v1-xsmall | 27.6M / F16 (safetensors bundle) | 76.40 | 77.20 | 4.43 | 3.78 | 10.30 | 73.70–79.00 |
| 14 | genmai-90M | 90.5M / BF16 safetensors (CPU推論) | 76.40 | 76.80 | 5.02 | 4.44 | 7.60 | 73.80–79.00 |
| 15 | daifuku-prototype-v1 (ctx256 IQ4_XS) | 80.4M / IQ4_XS GGUF (44.3MB, n_ctx=256) | 76.40 | 76.70 | 3.98 | 3.57 | 9.30 | 73.70–79.00 |
| 16 | nagamochi-v1 (stage2) | 99.6M / Q5_K_M GGUF | 76.10 | 76.50 | 4.09 | 3.74 | 10.10 | 73.40–78.70 |
| 17 | zenz-v3.5-xsmall | 31.2M / BF16 safetensors (FP32でCPU推論) | 75.50 | 75.50 | 4.67 | 3.95 | 10.60 | 72.80–78.10 |
| 18 | sweet-zenz-v1.2-xsmall | 22.5M / FP32 safetensors | 74.80 | 75.00 | 4.32 | 3.86 | 8.10 | 72.10–77.40 |
| 19 | jinen-v2-small-karukan (r18) | 109.5M / Q8_0 GGUF (111.0MB) | 74.40 | 77.40 | 4.27 | 3.85 | 9.70 | 71.70–77.10 |
| 20 | zenz-v3.2-xsmall | 22.5M / FP32 safetensors | 73.50 | 73.60 | 6.01 | 4.57 | 10.20 | 70.70–76.20 |
| 21 | zenz-v2.5-xsmall | 22.5M / FP32 safetensors | 73.40 | 74.10 | 4.60 | 3.89 | 9.10 | 70.60–76.10 |
| 22 | jinen-v2-small | 109.5M / Q8_0 GGUF | 72.50 | 75.00 | 4.77 | 4.43 | 8.60 | 69.70–75.30 |
| 23 | ZeroCon Nano v4.2b Q8 | 26.7M / Q8_0 GGUF (25.8MB) | 72.30 | 72.70 | 5.15 | 4.50 | 10.10 | 69.50–75.00 |
| 24 | shuntelligence-M5 | 15.8M / M5 19.7MB bin | 72.00 | 73.20 | 4.80 | 4.28 | 10.20 | 69.20–74.70 |
| 25 | zenz-v3.1-xsmall | 22.5M / FP32 safetensors | 71.40 | 72.10 | 4.99 | 4.40 | 10.90 | 68.60–74.10 |
| 26 | ZeroCon Nano v4.5 Q8 | 26.7M / Q8_0 GGUF (25.8MB) | 70.70 | 70.70 | 5.35 | 4.74 | 10.90 | 67.90–73.50 |
| 27 | jinen-v2-xsmall | 35.7M / Q8_0 GGUF | 70.40 | 72.50 | 5.10 | 4.65 | 8.60 | 67.50–73.20 |
| 28 | ZeroCon Nano v4.2b IQ4_emb8 | 26.7M / IQ4_NL/emb8 Q8 GGUF (16.3MB) | 70.00 | 70.40 | 5.58 | 4.81 | 10.40 | 67.20–72.80 |
| 29 | jinen-v1-small | 110.4M / Q5_K_M GGUF (82.9MB) | 68.50 | 71.40 | 5.53 | 4.86 | 11.00 | 65.60–71.40 |
| 30 | mio-zenz-v1-small | 90.5M / Q5_K_M GGUF (65.9MB) | 65.90 | 66.30 | 6.71 | 6.82 | 10.80 | 63.00–68.80 |

- 30行平均 74.97%、中央値 76.25%、SD 3.51pt、範囲 65.90〜80.30%。
- 最上位は `zenz-v3.2-small` 80.30%、最下位は `mio-zenz-v1-small` 65.90%。
- `zenz-v3.5-xsmall` は 75.50%（17位）。`zenz-v3.2-small` は 80.30%（1位）、`zenz-v3.2-xsmall` は 73.50%（20位）。
- AJIMEE-Bench の公開値との相関（20モデル）: Pearson 0.713 / Spearman 0.659。

2026-12-22 に追加した7モデルは、`Hoshiyomi-zenz-v3.2-small_v6` が 79.20%（2位）、`zenzai-plus-base` が 78.30%（6位）、`genmai-90M` と `daifuku-prototype-v1 (ctx256 IQ4_XS)` が 76.40%（14位・15位）、`jinen-v2-small-karukan (r18)` が 74.40%（19位）、`jinen-v1-small` が 68.50%（29位）、`mio-zenz-v1-small` が 65.90%（30位）だった。`genmai-90M` は推奨のビーム探索（beam=5, length_penalty=0.0、40文字超の読みは約物で分割して前の出力を左文脈に連結）、`zenzai-plus-base` は zenz-v2.5形式（ベース版のため予測は `zenz-v2.5-small` と全1,000問で一致）、`daifuku-prototype-v1 (ctx256 IQ4_XS)` は n_ctx=256、`Hoshiyomi-zenz-v3.2-small_v6` は zenz-v3.2形式（右文脈タグ付き）、`mio-zenz-v1-small` は zenz-v3.1形式（文末の `<|endoftext|>` で停止）、`jinen-v2-small-karukan (r18)` と `jinen-v1-small` は jinen形式（NFKC）で推論した。詳細は各 `predictions/*.json` の `notes` に記録した。

## 3. 新規150問と既存850問の難しさの比較

新規150問（c-0851〜c-1000）は、同音異義語（文脈依存）・1文内の同音異義語・長文脈・複数文・複合名詞・誤変換しやすいビジネス／口語／固有表現を中心に、難しめ（d1 7 / d2 60 / d3 83、2026-12-21 難易度調整後）で作問した。実測での既存850問との比較は次のとおり。

| モデル | 既存850問 Acc@1 | 新規150問 Acc@1 | 差（新規−既存） |
|---|---:|---:|---:|
| zenz-v3.2-small | 80.35 | 80.00 | -0.35 |
| ZeroCon Standard v4.2b Q8 | 78.82 | 79.33 | +0.51 |
| mitsume-v1-nano | 77.65 | 79.33 | +1.69 |
| mitsume-v1-small | 77.18 | 78.67 | +1.49 |
| mitsume-v1-xsmall | 76.00 | 78.67 | +2.67 |
| ZeroCon Standard v4.2b IQ4_emb8 | 78.47 | 78.00 | -0.47 |
| zenz-v3.5-xsmall | 75.06 | 78.00 | +2.94 |
| Hoshiyomi-zenz-v3.2-small_v6 | 79.53 | 77.33 | -2.20 |
| zenz-v2.5-small | 78.47 | 77.33 | -1.14 |
| zenzai-plus-base | 78.47 | 77.33 | -1.14 |
| sweet-zenz-v1.2-small | 78.24 | 77.33 | -0.90 |
| nagamochi-v1 (stage2) | 75.88 | 77.33 | +1.45 |
| ZeroCon Standard v4.5 Q8 | 77.76 | 76.67 | -1.10 |
| kanakanji-edge-33m | 77.06 | 76.00 | -1.06 |
| daifuku-prototype-v1 (ctx256 IQ4_XS) | 76.47 | 76.00 | -0.47 |
| sweet-zenz-v1.2-xsmall | 74.59 | 76.00 | +1.41 |
| zenz-v3.1-small | 77.41 | 75.33 | -2.08 |
| ZeroCon Nano v4.2b Q8 | 71.76 | 75.33 | +3.57 |
| zenz-v3.2-xsmall | 73.29 | 74.67 | +1.37 |
| genmai-90M | 76.82 | 74.00 | -2.82 |
| jinen-v2-small-karukan (r18) | 74.47 | 74.00 | -0.47 |
| zenz-v2.5-xsmall | 73.29 | 74.00 | +0.71 |
| ZeroCon Nano v4.2b IQ4_emb8 | 69.41 | 73.33 | +3.92 |
| shuntelligence-M5 | 72.00 | 72.00 | +0.00 |
| zenz-v3.1-xsmall | 71.29 | 72.00 | +0.71 |
| ZeroCon Nano v4.5 Q8 | 70.59 | 71.33 | +0.75 |
| jinen-v2-small | 72.94 | 70.00 | -2.94 |
| jinen-v2-xsmall | 70.59 | 69.33 | -1.25 |
| jinen-v1-small | 68.71 | 67.33 | -1.37 |
| mio-zenz-v1-small | 66.24 | 64.00 | -2.24 |
| 30行平均 | 74.96 | 75.00 | +0.04 |

- 新規150問の30行平均は 75.00% で、既存850問の 74.96% より 0.04pt 高い（新規150問の30行の範囲は 64.00〜80.00%）。
- 新規150問の中でも、1文内の同音異義語の書き分け（`double-homophone`）や複数文・長文脈（`multi_sentence`）が難所になっている。

## 4. 層別・カテゴリ別の内訳（30行平均）

### 4.1 場面（stratum）

| stratum | n | 30行平均 | 最小 | 最大 | 最上位モデル |
|---|---:|---:|---:|---:|---|
| `smartphone_short` | 200 | 69.77 | 62.00 | 73.50 | zenz-v3.2-small |
| `spoken` | 100 | 77.83 | 63.00 | 83.00 | mitsume-v1-nano |
| `business` | 100 | 79.80 | 71.00 | 87.00 | genmai-90M |
| `tech_web` | 100 | 77.00 | 56.00 | 83.00 | Hoshiyomi-zenz-v3.2-small_v6 |
| `proper_noun` | 100 | 76.27 | 61.00 | 85.00 | jinen-v2-xsmall |
| `numeric_units` | 100 | 78.90 | 67.00 | 88.00 | zenz-v3.2-small |
| `orthography` | 100 | 70.03 | 61.00 | 76.00 | kanakanji-edge-33m |
| `long_context` | 200 | 75.15 | 58.50 | 85.00 | zenz-v3.2-small |

### 4.2 細分類（category）

| category | n | 30行平均 | 最小 | 最大 |
|---|---:|---:|---:|---:|
| `compound_kana` | 23 | 47.10 | 34.78 | 60.87 |
| `over_kanji_hiragana_open` | 42 | 60.48 | 47.62 | 66.67 |
| `latin_abbrev` | 35 | 64.29 | 8.57 | 82.86 |
| `unpredictable_name` | 22 | 64.39 | 45.45 | 86.36 |
| `multi_sentence` | 58 | 68.22 | 44.83 | 81.03 |
| `contraction` | 30 | 69.00 | 50.00 | 83.33 |
| `sns_memo` | 51 | 69.41 | 62.75 | 76.47 |
| `ijidokun` | 28 | 70.00 | 53.57 | 82.14 |
| `daily_chat` | 58 | 70.80 | 63.79 | 77.59 |
| `internal_chat` | 28 | 73.57 | 60.71 | 82.14 |
| `document_style` | 42 | 73.65 | 38.10 | 88.10 |
| `counters` | 28 | 74.05 | 57.14 | 85.71 |
| `person_work_brand` | 28 | 76.79 | 60.71 | 85.71 |
| `cold_start_short` | 49 | 76.87 | 63.27 | 85.71 |
| `paragraph_bullets` | 42 | 76.90 | 54.76 | 90.48 |
| `meeting_schedule` | 22 | 77.42 | 63.64 | 86.36 |
| `hiragana_open` | 28 | 77.50 | 67.86 | 89.29 |
| `conversational` | 35 | 77.52 | 62.86 | 82.86 |
| `web_ui_terms` | 30 | 78.89 | 73.33 | 83.33 |
| `latest_terms` | 22 | 79.55 | 63.64 | 86.36 |
| `unit_symbol` | 23 | 79.86 | 52.17 | 95.65 |
| `time_date_price` | 28 | 80.48 | 67.86 | 85.71 |
| `right_context_boundary` | 58 | 81.90 | 74.14 | 89.66 |
| `kanji_vs_arabic` | 21 | 82.22 | 61.90 | 95.24 |
| `place_station_facility` | 28 | 82.50 | 57.14 | 92.86 |
| `email_greeting` | 28 | 84.05 | 75.00 | 92.86 |
| `honorific_auxiliary` | 22 | 84.70 | 68.18 | 95.45 |
| `okurigana` | 21 | 85.24 | 71.43 | 90.48 |
| `voice_transcription` | 35 | 85.71 | 74.29 | 94.29 |
| `dev_terms` | 35 | 88.10 | 80.00 | 97.14 |

### 4.3 難易度・文脈・文脈長・追加辞書

| 区分 | 値 | n | 30行平均 | 最小 | 最大 |
|---|---|---:|---:|---:|---|
| 難易度 | d1 | 135 | 94.96 | 85.93 | 98.52 |
| 難易度 | d2 | 598 | 70.91 | 61.37 | 77.26 |
| 難易度 | d3 | 267 | 73.95 | 65.92 | 79.78 |
| 文脈 | none | 417 | 63.41 | 53.00 | 70.02 |
| 文脈 | left | 385 | 82.09 | 72.99 | 86.49 |
| 文脈 | both | 198 | 85.47 | 78.28 | 89.90 |
| 文脈長 | 0 (none) | 417 | 63.41 | 53.00 | 70.02 |
| 文脈長 | 1-19 | 415 | 83.45 | 76.14 | 87.23 |
| 文脈長 | 20-39 | 65 | 82.82 | 67.69 | 90.77 |
| 文脈長 | 40-59 | 76 | 83.73 | 72.37 | 90.79 |
| 文脈長 | 60+ | 27 | 79.51 | 66.67 | 85.19 |
| 追加辞書 | False | 887 | 75.97 | 66.97 | 81.29 |
| 追加辞書 | True | 113 | 67.08 | 53.10 | 76.11 |

## 5. 天井・床と検討事項

- 全30行が正解した問題: 379問（37.90%）。全30行が不正解の問題: 63問（6.30%）。21行以上が正解: 728問、12行未満のみ正解: 199問。
- 全30行が正解した問題は 379問（37.90%）で、23評価行時点の 432問（43.20%）・難易度調整前の 627問（62.70%）から減った。残る全員正解は主に d1（基本・維持枠）と、一部の易しめの d2 である。2026-12-21 の全1,000問監査で表記揺れ許容（acceptable）の見直しも反映済み。
- 難易度ラベルは作問時の主観的な見積もりであり、実測の難度と完全には一致しない問題がある。層別の実測は `docs/ime-bench-v1-eval-breakdowns.csv` を参照。

## 6. 再現方法

```bash
python3 scripts/validate_dataset.py
python3 -m unittest discover -s tests -v
python3 scripts/build_results_v1_1000.py  # results/ に CSV と summary JSON を出力
```

入出力パスは環境変数 `IME_BENCH_DATA` / `IME_BENCH_PRED_DIR` / `IME_BENCH_OUT_DIR` で変更できる。

