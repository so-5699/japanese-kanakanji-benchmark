# 日本語かな漢字変換ベンチマーク v1 実測評価レポート（通常入力1,000問・23評価行）

- 名称: 日本語かな漢字変換ベンチマーク（英語名・リポジトリ名: `japanese-kanakanji-benchmark`、GitHub: `so-5699/japanese-kanakanji-benchmark`、Hugging Face: `so-5699/japanese-kanakanji-benchmark`）
- 対象データ: `data/ime-bench-v1-1000.jsonl`（通常入力1,000問、771,105 bytes、SHA-256 `24c9fb7567ef77831cd4496f9cc3035c4606dacbf5619e41198f8abcec2fdcbc`）
- 内容: 既存850問（c-0001〜c-0850）＋新規150問（c-0851〜c-1000）の通常入力1,000問。タイポ補正要素は含まない。
- 予測ログ: `predictions/*.json`（23評価行×1,000問）
- 集計: `docs/summary_v1_1000.json`／`docs/ime-bench-v1-eval-results.csv`（23行の横長表）／`docs/ime-bench-v1-eval-breakdowns.csv`（1,196行の層別縦長表）
- 数値表記: パーセンテージ（%）および `pt` 差分は、生の正解件数に基づく比率から小数第3位を四捨五入（ROUND_HALF_UP）して小数第2位まで表示する。`pt` 差分は丸め前の生値同士の差を四捨五入している。

## 1. 概要

- 対象: スマホや組み込み用途に載るサイズ感の軽量かな漢字変換モデルを中心に 23評価行（22モデル＋参考2行。`ZeroCon Standard v4.5 Q8 (参考)`・`ZeroCon Nano v4.5 Q8 (参考)` を含む。同じモデル構成の重複行はない）。
- 入力: 全角カタカナの読み（`input`）。文脈は `left_context`（左）と `right_context`（右）をモデルごとのプロンプト形式で与えた。
- 採点: `scripts/score.py` の `judge`（clean 正規化の strict、width 併記、forbidden 部分一致優先）。主指標は strict Acc@1、文字単位の誤り率 MinCER（小さいほど良い）。
- 推論: 各モデルの通常構成で貪欲法（greedy）。新しい150問（c-0851〜c-1000）は全23評価行で新規に推論し、既存850問の予測は従来の結果をそのまま保持した。

## 2. 結果一覧（全23行）

`strict Acc@1` 降順。`width` は全角英数字・記号を半角へ写像した正規化での Acc@1、`MinCER` は正解との文字単位誤り率、`forbidden` は禁止表記に該当した率、`CI` は strict Acc@1 の95%ブートストラップ区間。

| 順位 | モデル | パラメータ / 量子化 | strict Acc@1 | width Acc@1 | MinCER | corpus CER | forbidden | 95% CI |
|---:|---|---|---:|---:|---:|---:|---:|---|
| 1 | sweet-zenz-v1.2-small | 90.5M / FP32 safetensors | 81.60 | 81.90 | 2.88 | 2.99 | 2.60 | 79.20–84.00 |
| 2 | ZeroCon Standard v4.5 Q8 (参考) | 90.5M / Q8_0 GGUF (99.0MB) | 81.40 | 81.40 | 2.96 | 3.17 | 2.60 | 79.00–83.80 |
| 3 | zenz-v3.2-small | 90.5M / FP32 safetensors | 81.20 | 81.20 | 3.02 | 3.12 | 2.40 | 78.70–83.60 |
| 4 | ZeroCon Standard v4.2b Q8 | 90.5M / Q8_0 GGUF (99.0MB) | 81.10 | 81.10 | 3.20 | 3.16 | 2.50 | 78.60–83.50 |
| 5 | zenz-v3.1-small | 90.5M / FP32 safetensors | 80.80 | 81.60 | 3.09 | 3.16 | 2.70 | 78.40–83.20 |
| 6 | zenz-v2.5-small | 90.5M / FP32 safetensors | 80.60 | 81.60 | 3.09 | 2.97 | 2.60 | 78.20–83.00 |
| 7 | ZeroCon Standard v4.2b IQ4_emb8 | 90.5M / IQ4_NL/emb8 Q8 GGUF (56.5MB) | 80.30 | 80.30 | 3.24 | 3.23 | 2.40 | 77.80–82.80 |
| 8 | mitsume-v1-xsmall | 27.6M / F16 (safetensors bundle) | 80.10 | 80.40 | 3.18 | 3.28 | 2.60 | 77.60–82.50 |
| 9 | nagamochi-v1 (stage2) | 99.6M / Q5_K_M GGUF | 79.80 | 80.20 | 3.13 | 3.21 | 2.40 | 77.30–82.30 |
| 10 | mitsume-v1-nano | 9.95M / F16 (safetensors bundle) | 79.70 | 79.70 | 3.54 | 3.52 | 2.60 | 77.20–82.20 |
| 11 | mitsume-v1-small | 47.7M / F16 (safetensors bundle) | 79.40 | 79.80 | 3.19 | 3.45 | 2.50 | 76.90–81.90 |
| 12 | kanakanji-edge-33m | 33.5M / F16 GGUF | 79.20 | 80.10 | 3.17 | 3.30 | 2.60 | 76.70–81.70 |
| 13 | zenz-v3.5-xsmall | 31.2M / BF16 safetensors (FP32でCPU推論) | 78.70 | 78.70 | 3.58 | 3.49 | 2.70 | 76.10–81.20 |
| 14 | sweet-zenz-v1.2-xsmall | 22.5M / FP32 safetensors | 78.60 | 78.70 | 3.39 | 3.45 | 2.40 | 76.10–81.10 |
| 15 | zenz-v3.2-xsmall | 22.5M / FP32 safetensors | 77.50 | 77.50 | 4.71 | 3.95 | 2.70 | 74.80–80.10 |
| 16 | ZeroCon Nano v4.2b Q8 | 26.7M / Q8_0 GGUF (25.8MB) | 76.90 | 77.10 | 3.84 | 3.82 | 2.70 | 74.30–79.50 |
| 17 | zenz-v3.1-xsmall | 22.5M / FP32 safetensors | 76.60 | 77.10 | 3.71 | 3.68 | 2.70 | 74.00–79.20 |
| 18 | ZeroCon Nano v4.5 Q8 (参考) | 26.7M / Q8_0 GGUF (25.8MB) | 75.80 | 75.80 | 3.90 | 3.99 | 3.00 | 73.00–78.40 |
| 19 | zenz-v2.5-xsmall | 22.5M / FP32 safetensors | 75.70 | 76.30 | 4.10 | 3.78 | 2.70 | 73.00–78.30 |
| 20 | shuntelligence-M5 | 15.8M / M5 19.7MB bin | 74.30 | 75.30 | 3.71 | 3.75 | 2.60 | 71.60–77.00 |
| 21 | ZeroCon Nano v4.2b IQ4_emb8 | 26.7M / IQ4_NL/emb8 Q8 GGUF (16.3MB) | 74.20 | 74.40 | 4.29 | 4.12 | 2.80 | 71.40–76.90 |
| 22 | jinen-v2-small | 109.5M / Q8_0 GGUF | 73.00 | 74.90 | 4.39 | 4.43 | 2.20 | 70.20–75.80 |
| 23 | jinen-v2-xsmall | 35.7M / Q8_0 GGUF | 72.40 | 74.20 | 4.45 | 4.46 | 2.80 | 69.70–75.20 |

- 23行平均 78.21%、中央値 79.20%、SD 2.77pt、範囲 72.40〜81.60%。
- 最上位は `sweet-zenz-v1.2-small` 81.60%、最下位は `jinen-v2-xsmall` 72.40%。
- `zenz-v3.5-xsmall` は 78.70%（13位）。`zenz-v3.2-small` は 81.20%（3位）、`zenz-v3.2-xsmall` は 77.50%（15位）。
- 参考2行を除く主対象21行の平均は 78.18%。
- AJIMEE-Bench の公開値との相関（15モデル）: Pearson 0.630 / Spearman 0.660。

## 3. 新規150問と既存850問の難しさの比較

新規150問（c-0851〜c-1000）は、同音異義語（文脈依存）・1文内の同音異義語・長文脈・複数文・複合名詞・誤変換しやすいビジネス／口語／固有表現を中心に、難しめ（d1 7 / d2 58 / d3 85）で作問した。実測での既存850問との比較は次のとおり。

| モデル | 既存850問 Acc@1 | 新規150問 Acc@1 | 差（新規−既存） |
|---|---:|---:|---:|
| sweet-zenz-v1.2-small | 82.71 | 75.33 | -7.37 |
| zenz-v3.2-small | 82.24 | 75.33 | -6.90 |
| ZeroCon Standard v4.2b Q8 | 82.35 | 74.00 | -8.35 |
| mitsume-v1-xsmall | 81.29 | 73.33 | -7.96 |
| sweet-zenz-v1.2-xsmall | 79.65 | 72.67 | -6.98 |
| ZeroCon Standard v4.5 Q8 (参考) | 83.06 | 72.00 | -11.06 |
| zenz-v3.1-small | 82.35 | 72.00 | -10.35 |
| zenz-v2.5-small | 82.12 | 72.00 | -10.12 |
| ZeroCon Standard v4.2b IQ4_emb8 | 81.76 | 72.00 | -9.76 |
| nagamochi-v1 (stage2) | 81.18 | 72.00 | -9.18 |
| mitsume-v1-nano | 81.41 | 70.00 | -11.41 |
| mitsume-v1-small | 81.06 | 70.00 | -11.06 |
| kanakanji-edge-33m | 80.82 | 70.00 | -10.82 |
| zenz-v3.5-xsmall | 80.24 | 70.00 | -10.24 |
| zenz-v3.2-xsmall | 78.82 | 70.00 | -8.82 |
| ZeroCon Nano v4.2b Q8 | 78.47 | 68.00 | -10.47 |
| ZeroCon Nano v4.5 Q8 (参考) | 77.18 | 68.00 | -9.18 |
| ZeroCon Nano v4.2b IQ4_emb8 | 75.29 | 68.00 | -7.29 |
| zenz-v2.5-xsmall | 77.18 | 67.33 | -9.84 |
| zenz-v3.1-xsmall | 78.47 | 66.00 | -12.47 |
| jinen-v2-xsmall | 73.76 | 64.67 | -9.10 |
| shuntelligence-M5 | 76.12 | 64.00 | -12.12 |
| jinen-v2-small | 75.29 | 60.00 | -15.29 |
| 23行平均 | 79.69 | 69.86 | -9.83 |

- 新規150問の23行平均は 69.86% で、既存850問の 79.69% より 9.83pt 低く、上位モデルでも 60〜75%台にとどまる。
- 新規150問の中でも、1文内の同音異義語の書き分け（`double-homophone`）や複数文・長文脈（`multi_sentence`）が難所になっている。

## 4. 層別・カテゴリ別の内訳（23行平均）

### 4.1 場面（stratum）

| stratum | n | 23行平均 | 最小 | 最大 | 最上位モデル |
|---|---:|---:|---:|---:|---|
| `smartphone_short` | 200 | 75.98 | 69.50 | 79.50 | zenz-v3.1-small |
| `spoken` | 100 | 79.48 | 64.00 | 85.00 | ZeroCon Standard v4.5 Q8 (参考) |
| `business` | 100 | 83.39 | 74.00 | 89.00 | ZeroCon Standard v4.2b Q8 |
| `tech_web` | 100 | 89.35 | 86.00 | 94.00 | ZeroCon Standard v4.5 Q8 (参考) |
| `proper_noun` | 100 | 82.30 | 69.00 | 88.00 | mitsume-v1-xsmall |
| `numeric_units` | 100 | 79.65 | 72.00 | 86.00 | ZeroCon Standard v4.2b IQ4_emb8 |
| `orthography` | 100 | 76.70 | 73.00 | 82.00 | ZeroCon Standard v4.5 Q8 (参考) |
| `long_context` | 200 | 69.65 | 59.00 | 76.00 | sweet-zenz-v1.2-small |

### 4.2 細分類（category）

| category | n | 23行平均 | 最小 | 最大 |
|---|---:|---:|---:|---:|
| `multi_sentence` | 58 | 45.80 | 37.93 | 56.90 |
| `compound_kana` | 23 | 51.04 | 43.48 | 56.52 |
| `paragraph_bullets` | 42 | 64.80 | 45.24 | 80.95 |
| `unit_symbol` | 23 | 66.35 | 47.83 | 78.26 |
| `over_kanji_hiragana_open` | 42 | 68.43 | 61.90 | 76.19 |
| `sns_memo` | 51 | 68.71 | 56.86 | 80.39 |
| `person_work_brand` | 28 | 71.27 | 60.71 | 85.71 |
| `unpredictable_name` | 22 | 73.72 | 45.45 | 86.36 |
| `daily_chat` | 58 | 75.49 | 63.79 | 79.31 |
| `ijidokun` | 28 | 75.78 | 67.86 | 85.71 |
| `kanji_vs_arabic` | 21 | 75.98 | 57.14 | 90.48 |
| `email_greeting` | 28 | 77.64 | 71.43 | 82.14 |
| `conversational` | 35 | 78.01 | 62.86 | 91.43 |
| `document_style` | 42 | 79.09 | 54.76 | 88.10 |
| `contraction` | 30 | 79.71 | 60.00 | 86.67 |
| `voice_transcription` | 35 | 80.75 | 68.57 | 88.57 |
| `counters` | 28 | 81.68 | 60.71 | 89.29 |
| `meeting_schedule` | 22 | 82.81 | 68.18 | 90.91 |
| `latin_abbrev` | 35 | 84.22 | 71.43 | 94.29 |
| `honorific_auxiliary` | 22 | 84.98 | 77.27 | 95.45 |
| `hiragana_open` | 28 | 86.65 | 82.14 | 92.86 |
| `internal_chat` | 28 | 88.35 | 75.00 | 96.43 |
| `dev_terms` | 35 | 90.06 | 85.71 | 97.14 |
| `right_context_boundary` | 58 | 90.18 | 84.48 | 94.83 |
| `cold_start_short` | 49 | 90.59 | 79.59 | 93.88 |
| `place_station_facility` | 28 | 91.30 | 75.00 | 100.00 |
| `time_date_price` | 28 | 91.30 | 78.57 | 96.43 |
| `okurigana` | 21 | 92.75 | 80.95 | 100.00 |
| `latest_terms` | 22 | 93.48 | 86.36 | 100.00 |
| `web_ui_terms` | 30 | 94.49 | 90.00 | 96.67 |

### 4.3 難易度・文脈・文脈長・追加辞書

| 区分 | 値 | n | 23行平均 | 最小 | 最大 |
|---|---|---:|---:|---:|---|
| 難易度 | d1 | 135 | 86.54 | 79.26 | 91.11 |
| 難易度 | d2 | 590 | 79.34 | 72.37 | 82.88 |
| 難易度 | d3 | 275 | 71.72 | 63.27 | 76.36 |
| 文脈 | none | 399 | 78.38 | 70.93 | 83.21 |
| 文脈 | left | 401 | 76.23 | 71.82 | 79.80 |
| 文脈 | both | 200 | 81.85 | 74.50 | 86.50 |
| 文脈長 | 0 (none) | 399 | 78.38 | 70.93 | 83.21 |
| 文脈長 | 1-19 | 423 | 78.00 | 73.76 | 81.32 |
| 文脈長 | 20-39 | 65 | 67.69 | 53.85 | 75.38 |
| 文脈長 | 40-59 | 90 | 81.88 | 72.22 | 87.78 |
| 文脈長 | 60+ | 23 | 94.52 | 86.96 | 100.00 |
| 追加辞書 | False | 894 | 78.33 | 71.81 | 81.66 |
| 追加辞書 | True | 106 | 77.24 | 64.15 | 82.08 |

## 5. 天井・床と検討事項

- 全23行が正解した問題: 472問（47.20%）。全23行が不正解の問題: 78問（7.80%）。21行以上が正解: 642問、12行未満のみ正解: 191問。
- 既存850問には全行が正解する易しめの問題が残る（約半数）。今回追加した150問は難しめに寄せており、全体での識別力は高まっているが、易しめの既存問題の置き換えは行っていない（既存850問は不変のまま維持）。
- 難易度ラベルは作問時の主観的な見積もりであり、実測の難度と完全には一致しない問題がある。層別の実測は `docs/ime-bench-v1-eval-breakdowns.csv` を参照。

## 6. 再現方法

```bash
python3 scripts/validate_dataset.py
python3 -m unittest discover -s tests -v
python3 scripts/build_results_v1_1000.py  # results/ に CSV と summary JSON を出力
```

入出力パスは環境変数 `IME_BENCH_DATA` / `IME_BENCH_PRED_DIR` / `IME_BENCH_OUT_DIR` で変更できる。

