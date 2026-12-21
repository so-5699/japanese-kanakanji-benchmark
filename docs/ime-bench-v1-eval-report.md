# 日本語かな漢字変換ベンチマーク v1 実測評価レポート（通常入力1,000問・23評価行）

- 名称: 日本語かな漢字変換ベンチマーク（英語名・リポジトリ名: `japanese-kanakanji-benchmark`、GitHub: `so-5699/japanese-kanakanji-benchmark`、Hugging Face: `so-5699/japanese-kanakanji-benchmark`）
- 対象データ: `data/ime-bench-v1-1000.jsonl`（通常入力1,000問、799,297 bytes、SHA-256 `5d5a2506f05e3e78322f2e7e770692c059e9af7d9b0169fe66a518fb241938cf`）
- 内容: 既存850問（c-0001〜c-0850）＋新規150問（c-0851〜c-1000）の通常入力1,000問。
- 予測ログ: `predictions/*.json`（23評価行×1,000問）
- 集計: `docs/summary_v1_1000.json`／`docs/ime-bench-v1-eval-results.csv`（23行の横長表）／`docs/ime-bench-v1-eval-breakdowns.csv`（1,196行の層別縦長表）
- 数値表記: パーセンテージ（%）および `pt` 差分は、生の正解件数に基づく比率から小数第3位を四捨五入（ROUND_HALF_UP）して小数第2位まで表示する。`pt` 差分は丸め前の生値同士の差を四捨五入している。

## 1. 概要

- 対象: スマホや組み込み用途に載るサイズ感の軽量かな漢字変換モデルを中心に 23モデル（23評価行）。同じモデル構成の重複行はない。
- 入力: 全角カタカナの読み（`input`）。文脈は `left_context`（左）と `right_context`（右）をモデルごとのプロンプト形式で与えた。
- 採点: `scripts/score.py` の `judge`（clean 正規化の strict、width 併記、forbidden 部分一致優先）。主指標は strict Acc@1、文字単位の誤り率 MinCER（小さいほど良い）。
- 推論: 各モデルの通常構成で貪欲法（greedy）。新規150問（c-0851〜c-1000）は全23評価行で新規に推論し、既存850問のうち文脈を自然化修正した20問（うち c-0857・c-0717 は追加修正）も全23評価行で再推論して予測ログを更新した。それ以外の既存問の予測は従来の結果を保持した。

## 2. 結果一覧（全23行）

`strict Acc@1` 降順。`width` は全角英数字・記号を半角へ写像した正規化での Acc@1、`MinCER` は正解との文字単位誤り率、`forbidden` は禁止表記に該当した率、`CI` は strict Acc@1 の95%ブートストラップ区間。

| 順位 | モデル | パラメータ / 量子化 | strict Acc@1 | width Acc@1 | MinCER | corpus CER | forbidden | 95% CI |
|---:|---|---|---:|---:|---:|---:|---:|---|
| 1 | zenz-v3.2-small | 90.5M / FP32 safetensors | 91.80 | 91.90 | 1.37 | 1.28 | 2.40 | 90.00–93.40 |
| 2 | mitsume-v1-small | 47.7M / F16 (safetensors bundle) | 91.40 | 91.90 | 1.40 | 1.37 | 2.50 | 89.70–93.10 |
| 3 | ZeroCon Standard v4.2b Q8 | 90.5M / Q8_0 GGUF (99.0MB) | 91.40 | 91.50 | 1.56 | 1.31 | 2.50 | 89.60–93.10 |
| 4 | mitsume-v1-nano | 9.95M / F16 (safetensors bundle) | 91.20 | 91.20 | 1.66 | 1.39 | 2.60 | 89.50–92.90 |
| 5 | sweet-zenz-v1.2-small | 90.5M / FP32 safetensors | 91.00 | 91.40 | 1.39 | 1.32 | 2.60 | 89.20–92.70 |
| 6 | ZeroCon Standard v4.2b IQ4_emb8 | 90.5M / IQ4_NL/emb8 Q8 GGUF (56.5MB) | 90.90 | 91.00 | 1.53 | 1.36 | 2.40 | 89.10–92.70 |
| 7 | ZeroCon Standard v4.5 Q8 | 90.5M / Q8_0 GGUF (99.0MB) | 90.90 | 91.00 | 1.44 | 1.41 | 2.60 | 89.10–92.70 |
| 8 | mitsume-v1-xsmall | 27.6M / F16 (safetensors bundle) | 90.80 | 91.30 | 1.55 | 1.39 | 2.60 | 89.00–92.50 |
| 9 | zenz-v3.1-small | 90.5M / FP32 safetensors | 90.70 | 91.50 | 1.41 | 1.33 | 2.70 | 88.90–92.50 |
| 10 | zenz-v2.5-small | 90.5M / FP32 safetensors | 90.10 | 91.10 | 1.61 | 1.35 | 2.60 | 88.20–91.90 |
| 11 | nagamochi-v1 (stage2) | 99.6M / Q5_K_M GGUF | 89.70 | 90.10 | 1.62 | 1.48 | 2.40 | 87.80–91.60 |
| 12 | kanakanji-edge-33m | 33.5M / F16 GGUF | 89.50 | 90.40 | 1.57 | 1.48 | 2.60 | 87.60–91.40 |
| 13 | zenz-v3.5-xsmall | 31.2M / BF16 safetensors (FP32でCPU推論) | 89.20 | 89.20 | 2.00 | 1.63 | 2.70 | 87.20–91.10 |
| 14 | sweet-zenz-v1.2-xsmall | 22.5M / FP32 safetensors | 88.40 | 88.60 | 1.88 | 1.73 | 2.40 | 86.30–90.30 |
| 15 | zenz-v3.2-xsmall | 22.5M / FP32 safetensors | 88.40 | 88.50 | 3.07 | 2.08 | 2.70 | 86.30–90.30 |
| 16 | ZeroCon Nano v4.2b Q8 | 26.7M / Q8_0 GGUF (25.8MB) | 86.80 | 87.10 | 2.25 | 2.03 | 2.70 | 84.70–88.80 |
| 17 | zenz-v3.1-xsmall | 22.5M / FP32 safetensors | 86.40 | 87.10 | 2.11 | 1.92 | 2.70 | 84.20–88.50 |
| 18 | zenz-v2.5-xsmall | 22.5M / FP32 safetensors | 86.30 | 86.90 | 2.22 | 1.90 | 2.70 | 84.10–88.40 |
| 19 | shuntelligence-M5 | 15.8M / M5 19.7MB bin | 86.30 | 87.30 | 2.05 | 1.86 | 2.60 | 84.20–88.40 |
| 20 | ZeroCon Nano v4.5 Q8 | 26.7M / Q8_0 GGUF (25.8MB) | 86.00 | 86.00 | 2.36 | 2.17 | 3.00 | 83.80–88.10 |
| 21 | ZeroCon Nano v4.2b IQ4_emb8 | 26.7M / IQ4_NL/emb8 Q8 GGUF (16.3MB) | 85.70 | 86.00 | 2.40 | 2.11 | 2.80 | 83.50–87.80 |
| 22 | jinen-v2-small | 109.5M / Q8_0 GGUF | 85.60 | 87.60 | 2.41 | 2.27 | 2.20 | 83.40–87.70 |
| 23 | jinen-v2-xsmall | 35.7M / Q8_0 GGUF | 82.60 | 84.50 | 2.82 | 2.58 | 2.80 | 80.20–84.90 |

- 23行平均 88.74%、中央値 89.50%、SD 2.48pt、範囲 82.60〜91.80%。
- 最上位は `zenz-v3.2-small` 91.80%、最下位は `jinen-v2-xsmall` 82.60%。
- `zenz-v3.5-xsmall` は 89.20%（13位）。`zenz-v3.2-small` は 91.80%（1位）、`zenz-v3.2-xsmall` は 88.40%（15位）。
- AJIMEE-Bench の公開値との相関（15モデル）: Pearson 0.749 / Spearman 0.802。

## 3. 新規150問と既存850問の難しさの比較

新規150問（c-0851〜c-1000）は、同音異義語（文脈依存）・1文内の同音異義語・長文脈・複数文・複合名詞・誤変換しやすいビジネス／口語／固有表現を中心に、難しめ（d1 7 / d2 58 / d3 85）で作問した。実測での既存850問との比較は次のとおり。

| モデル | 既存850問 Acc@1 | 新規150問 Acc@1 | 差（新規−既存） |
|---|---:|---:|---:|
| mitsume-v1-small | 92.24 | 86.67 | -5.57 |
| ZeroCon Standard v4.2b Q8 | 92.24 | 86.67 | -5.57 |
| mitsume-v1-nano | 92.00 | 86.67 | -5.33 |
| mitsume-v1-xsmall | 91.53 | 86.67 | -4.86 |
| zenz-v3.2-small | 92.82 | 86.00 | -6.82 |
| ZeroCon Standard v4.2b IQ4_emb8 | 91.88 | 85.33 | -6.55 |
| ZeroCon Standard v4.5 Q8 | 91.88 | 85.33 | -6.55 |
| nagamochi-v1 (stage2) | 90.47 | 85.33 | -5.14 |
| zenz-v3.5-xsmall | 89.88 | 85.33 | -4.55 |
| sweet-zenz-v1.2-small | 92.12 | 84.67 | -7.45 |
| zenz-v2.5-small | 91.06 | 84.67 | -6.39 |
| sweet-zenz-v1.2-xsmall | 89.18 | 84.00 | -5.18 |
| zenz-v3.1-small | 92.00 | 83.33 | -8.67 |
| kanakanji-edge-33m | 90.59 | 83.33 | -7.25 |
| zenz-v3.2-xsmall | 89.29 | 83.33 | -5.96 |
| ZeroCon Nano v4.2b IQ4_emb8 | 86.12 | 83.33 | -2.78 |
| ZeroCon Nano v4.2b Q8 | 87.53 | 82.67 | -4.86 |
| zenz-v2.5-xsmall | 87.18 | 81.33 | -5.84 |
| shuntelligence-M5 | 87.18 | 81.33 | -5.84 |
| ZeroCon Nano v4.5 Q8 | 86.82 | 81.33 | -5.49 |
| zenz-v3.1-xsmall | 87.53 | 80.00 | -7.53 |
| jinen-v2-small | 86.94 | 78.00 | -8.94 |
| jinen-v2-xsmall | 83.53 | 77.33 | -6.20 |
| 23行平均 | 89.65 | 83.59 | -6.06 |

- 新規150問の23行平均は 83.59% で、既存850問の 89.65% より 6.06pt 低い（新規150問の23行の範囲は 77.33〜86.67%）。
- 新規150問の中でも、1文内の同音異義語の書き分け（`double-homophone`）や複数文・長文脈（`multi_sentence`）が難所になっている。

## 4. 層別・カテゴリ別の内訳（23行平均）

### 4.1 場面（stratum）

| stratum | n | 23行平均 | 最小 | 最大 | 最上位モデル |
|---|---:|---:|---:|---:|---|
| `smartphone_short` | 200 | 84.50 | 81.00 | 87.50 | zenz-v3.1-small |
| `spoken` | 100 | 92.43 | 78.00 | 96.00 | nagamochi-v1 (stage2) |
| `business` | 100 | 95.70 | 88.00 | 98.00 | mitsume-v1-nano |
| `tech_web` | 100 | 93.26 | 91.00 | 96.00 | ZeroCon Standard v4.5 Q8 |
| `proper_noun` | 100 | 90.91 | 79.00 | 96.00 | mitsume-v1-nano |
| `numeric_units` | 100 | 91.65 | 79.00 | 98.00 | mitsume-v1-small |
| `orthography` | 100 | 82.96 | 78.00 | 86.00 | mitsume-v1-small |
| `long_context` | 200 | 85.76 | 74.50 | 93.00 | zenz-v3.2-small |

### 4.2 細分類（category）

| category | n | 23行平均 | 最小 | 最大 |
|---|---:|---:|---:|---:|
| `compound_kana` | 23 | 55.20 | 47.83 | 60.87 |
| `over_kanji_hiragana_open` | 42 | 68.43 | 61.90 | 76.19 |
| `multi_sentence` | 58 | 79.16 | 65.52 | 89.66 |
| `unpredictable_name` | 22 | 80.24 | 63.64 | 95.45 |
| `sns_memo` | 51 | 83.89 | 80.39 | 88.24 |
| `document_style` | 42 | 83.95 | 54.76 | 92.86 |
| `paragraph_bullets` | 42 | 84.68 | 61.90 | 97.62 |
| `ijidokun` | 28 | 85.71 | 78.57 | 92.86 |
| `counters` | 28 | 86.49 | 67.86 | 96.43 |
| `daily_chat` | 58 | 88.23 | 81.03 | 93.10 |
| `latin_abbrev` | 35 | 88.82 | 80.00 | 94.29 |
| `person_work_brand` | 28 | 89.44 | 78.57 | 96.43 |
| `unit_symbol` | 23 | 89.60 | 65.22 | 100.00 |
| `contraction` | 30 | 89.86 | 70.00 | 93.33 |
| `voice_transcription` | 35 | 90.19 | 80.00 | 100.00 |
| `meeting_schedule` | 22 | 90.51 | 77.27 | 95.45 |
| `hiragana_open` | 28 | 92.24 | 89.29 | 96.43 |
| `dev_terms` | 35 | 93.42 | 88.57 | 100.00 |
| `kanji_vs_arabic` | 21 | 94.41 | 80.95 | 100.00 |
| `right_context_boundary` | 58 | 94.45 | 89.66 | 98.28 |
| `cold_start_short` | 49 | 94.50 | 87.76 | 97.96 |
| `honorific_auxiliary` | 22 | 95.45 | 86.36 | 100.00 |
| `internal_chat` | 28 | 96.43 | 82.14 | 100.00 |
| `place_station_facility` | 28 | 96.43 | 75.00 | 100.00 |
| `time_date_price` | 28 | 96.43 | 85.71 | 100.00 |
| `latest_terms` | 22 | 96.44 | 90.91 | 100.00 |
| `conversational` | 35 | 96.89 | 82.86 | 100.00 |
| `okurigana` | 21 | 97.31 | 90.48 | 100.00 |
| `web_ui_terms` | 30 | 98.26 | 93.33 | 100.00 |
| `email_greeting` | 28 | 99.22 | 96.43 | 100.00 |

### 4.3 難易度・文脈・文脈長・追加辞書

| 区分 | 値 | n | 23行平均 | 最小 | 最大 |
|---|---|---:|---:|---:|---|
| 難易度 | d1 | 135 | 95.68 | 90.37 | 98.52 |
| 難易度 | d2 | 590 | 89.66 | 82.37 | 92.88 |
| 難易度 | d3 | 275 | 83.37 | 78.18 | 88.36 |
| 文脈 | none | 399 | 87.89 | 80.45 | 91.48 |
| 文脈 | left | 400 | 88.49 | 84.25 | 91.50 |
| 文脈 | both | 201 | 90.94 | 83.58 | 96.02 |
| 文脈長 | 0 (none) | 399 | 87.89 | 80.45 | 91.48 |
| 文脈長 | 1-19 | 422 | 88.84 | 84.60 | 91.23 |
| 文脈長 | 20-39 | 67 | 88.32 | 76.12 | 95.52 |
| 文脈長 | 40-59 | 90 | 90.24 | 83.33 | 95.56 |
| 文脈長 | 60+ | 22 | 97.43 | 90.91 | 100.00 |
| 追加辞書 | False | 894 | 89.02 | 81.66 | 92.17 |
| 追加辞書 | True | 106 | 86.38 | 75.47 | 91.51 |

## 5. 天井・床と検討事項

- 全23行が正解した問題: 627問（62.70%）。全23行が不正解の問題: 26問（2.60%）。21行以上が正解: 786問、12行未満のみ正解: 87問。
- 既存850問には全行が正解する易しめの問題が残る。2026-12-21 の全1,000問監査で、表記揺れ許容（acceptable）の見直しと一部文脈の自然化修正を既存850問にも反映したため、以前より点数は上がっている。
- 難易度ラベルは作問時の主観的な見積もりであり、実測の難度と完全には一致しない問題がある。層別の実測は `docs/ime-bench-v1-eval-breakdowns.csv` を参照。

## 6. 再現方法

```bash
python3 scripts/validate_dataset.py
python3 -m unittest discover -s tests -v
python3 scripts/build_results_v1_1000.py  # results/ に CSV と summary JSON を出力
```

入出力パスは環境変数 `IME_BENCH_DATA` / `IME_BENCH_PRED_DIR` / `IME_BENCH_OUT_DIR` で変更できる。

