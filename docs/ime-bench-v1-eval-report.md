# 日本語かな漢字変換ベンチマーク v1 実測評価レポート（通常入力1,000問・30評価行）

- 名称: 日本語かな漢字変換ベンチマーク（英語名・リポジトリ名: `japanese-kanakanji-benchmark`、GitHub: `so-5699/japanese-kanakanji-benchmark`、Hugging Face: `so-5699/japanese-kanakanji-benchmark`）
- 対象データ: `data/ime-bench-v1-1000.jsonl`（通常入力1,000問、939,224 bytes、SHA-256 `e92df5da0ab6ad6b40f10c9c0c10129ce715813ee8300341685394e54a441e4c`）
- 内容: 既存850問（c-0001〜c-0850）＋新規150問（c-0851〜c-1000）の通常入力1,000問。
- 予測ログ: `predictions/*.json`（30評価行×1,000問）
- 集計: `docs/ime-bench-v1-eval-summary.json`／`docs/ime-bench-v1-eval-results.csv`（30行の横長表）／`docs/ime-bench-v1-eval-breakdowns.csv`（1,560行の層別縦長表）
- 数値表記: パーセンテージ（%）および `pt` 差分は、生の正解件数に基づく比率から小数第3位を四捨五入（ROUND_HALF_UP）して小数第2位まで表示する。`pt` 差分は丸め前の生値同士の差を四捨五入している。

## 1. 概要

- 対象: スマートフォン向けの軽量かな漢字変換モデルを中心に 30モデル（30評価行）。同じモデル構成の重複行はない。
- 入力: 全角カタカナの読み（`input`）。文脈は `left_context`（左）と `right_context`（右）をモデルごとのプロンプト形式で与えた。
- 採点: `scripts/score.py` の `judge`（clean 正規化の strict、width 併記、forbidden 部分一致優先）。主指標は strict Acc@1、文字単位の誤り率 MinCER（小さいほど良い）。
- 推論: 各モデルの推奨構成で行った（基本は貪欲法、`genmai-90M` は推奨のビーム探索 beam=5、いずれもCPU）。2026-12-22 に軽量〜中量7モデル（`genmai-90M`、`Hoshiyomi-zenz-v3.2-small_v6`、`mio-zenz-v1-small`、`zenzai-plus-base`、`daifuku-prototype-v1 (ctx256 IQ4_XS)`、`jinen-v2-small-karukan (r18)`、`jinen-v1-small`）を追加し、全1,000問を推論した。既存23評価行の予測は 2026-12-21 の難易度調整（222問入れ替え）後の結果を保持している。
- 表記揺れの扱い: 2026-12-22 に、ユーザー決定「表記揺れを許容回答に追加して再集計する（純粋な変換力で比べ直す）」に基づき、全1,000問で同じ語・同じ意味の標準的なひらがな/漢字・送り仮名の表記揺れ（たぶん/多分、おいしい/美味しい、けっこう/結構、きれい/綺麗、いったん/一旦、申し込み/申込み/申込 など）を acceptable に追加し、矛盾する forbidden を外した。予測ログは変更せず、全30評価行を再採点した（再推論なし）。同音異義語・異字同訓・誤変換・誤った送り仮名・全角半角数字・英字の大小文字は引き続き厳格に判定している。

## 2. 結果一覧（全30行）

`strict Acc@1` 降順。`width` は全角英数字・記号を半角へ写像した正規化での Acc@1、`MinCER` は正解との文字単位誤り率、`forbidden` は禁止表記に該当した率、`CI` は strict Acc@1 の95%ブートストラップ区間。

| 順位 | モデル | パラメータ / 量子化 | strict Acc@1 | width Acc@1 | MinCER | corpus CER | forbidden | 95% CI |
|---:|---|---|---:|---:|---:|---:|---:|---|
| 1 | zenz-v3.2-small | 90.5M / FP32 safetensors | 90.30 | 90.40 | 1.58 | 1.37 | 0.80 | 88.40–92.10 |
| 2 | ZeroCon Standard v4.2b Q8 | 90.5M / Q8_0 GGUF (99.0MB) | 89.60 | 89.70 | 1.78 | 1.43 | 1.00 | 87.70–91.50 |
| 3 | Hoshiyomi-zenz-v3.2-small_v6 | 95.1M / Q5_K_M GGUF (68.9MB) | 89.60 | 89.70 | 1.55 | 1.38 | 0.70 | 87.70–91.50 |
| 4 | mitsume-v1-small | 47.7M / F16 (safetensors bundle) | 89.10 | 90.00 | 1.75 | 1.57 | 0.60 | 87.10–91.00 |
| 5 | ZeroCon Standard v4.5 Q8 | 90.5M / Q8_0 GGUF (99.0MB) | 89.00 | 89.10 | 1.62 | 1.50 | 1.10 | 87.00–90.90 |
| 6 | mitsume-v1-nano | 9.95M / F16 (safetensors bundle) | 88.80 | 88.80 | 2.07 | 1.65 | 1.00 | 86.80–90.70 |
| 7 | mitsume-v1-xsmall | 27.6M / F16 (safetensors bundle) | 88.80 | 89.70 | 1.94 | 1.65 | 0.80 | 86.80–90.70 |
| 8 | sweet-zenz-v1.2-small | 90.5M / FP32 safetensors | 88.80 | 89.40 | 1.57 | 1.35 | 1.00 | 86.80–90.80 |
| 9 | ZeroCon Standard v4.2b IQ4_emb8 | 90.5M / IQ4_NL/emb8 Q8 GGUF (56.5MB) | 88.70 | 88.80 | 1.74 | 1.50 | 1.00 | 86.70–90.60 |
| 10 | zenz-v3.1-small | 90.5M / FP32 safetensors | 88.40 | 89.50 | 1.76 | 1.51 | 0.90 | 86.40–90.40 |
| 11 | zenz-v2.5-small | 90.5M / FP32 safetensors | 87.80 | 88.90 | 1.85 | 1.47 | 1.10 | 85.70–89.80 |
| 12 | zenzai-plus-base | 90.5M / BF16 safetensors (FP32でCPU推論) | 87.80 | 88.90 | 1.85 | 1.47 | 1.10 | 85.70–89.80 |
| 13 | zenz-v3.5-xsmall | 31.2M / BF16 safetensors (FP32でCPU推論) | 87.20 | 87.20 | 2.30 | 1.75 | 1.00 | 85.10–89.30 |
| 14 | nagamochi-v1 (stage2) | 99.6M / Q5_K_M GGUF | 87.10 | 87.50 | 1.91 | 1.70 | 0.80 | 85.00–89.20 |
| 15 | kanakanji-edge-33m | 33.5M / F16 GGUF | 86.70 | 87.60 | 1.96 | 1.68 | 1.00 | 84.60–88.80 |
| 16 | daifuku-prototype-v1 (ctx256 IQ4_XS) | 80.4M / IQ4_XS GGUF (44.3MB, n_ctx=256) | 86.60 | 86.90 | 1.98 | 1.73 | 1.00 | 84.40–88.70 |
| 17 | genmai-90M | 90.5M / BF16 safetensors (CPU推論) | 85.40 | 85.80 | 3.17 | 2.82 | 0.70 | 83.20–87.60 |
| 18 | jinen-v2-small-karukan (r18) | 109.5M / Q8_0 GGUF (111.0MB) | 85.30 | 88.60 | 1.98 | 1.86 | 0.80 | 83.10–87.50 |
| 19 | zenz-v3.2-xsmall | 22.5M / FP32 safetensors | 85.00 | 85.10 | 3.62 | 2.52 | 1.00 | 82.70–87.20 |
| 20 | sweet-zenz-v1.2-xsmall | 22.5M / FP32 safetensors | 84.30 | 84.50 | 2.45 | 2.14 | 1.00 | 82.00–86.50 |
| 21 | shuntelligence-M5 | 15.8M / M5 19.7MB bin | 84.00 | 85.30 | 2.44 | 2.16 | 0.90 | 81.60–86.30 |
| 22 | zenz-v2.5-xsmall | 22.5M / FP32 safetensors | 83.50 | 84.20 | 2.56 | 2.04 | 1.10 | 81.20–85.80 |
| 23 | jinen-v2-small | 109.5M / Q8_0 GGUF | 83.50 | 86.40 | 2.42 | 2.21 | 0.60 | 81.10–85.80 |
| 24 | zenz-v3.1-xsmall | 22.5M / FP32 safetensors | 83.20 | 83.90 | 2.52 | 2.21 | 0.90 | 80.90–85.50 |
| 25 | ZeroCon Nano v4.5 Q8 | 26.7M / Q8_0 GGUF (25.8MB) | 82.70 | 82.70 | 2.86 | 2.56 | 1.20 | 80.30–85.00 |
| 26 | ZeroCon Nano v4.2b Q8 | 26.7M / Q8_0 GGUF (25.8MB) | 82.30 | 82.70 | 2.90 | 2.51 | 1.30 | 79.90–84.60 |
| 27 | ZeroCon Nano v4.2b IQ4_emb8 | 26.7M / IQ4_NL/emb8 Q8 GGUF (16.3MB) | 81.00 | 81.40 | 3.12 | 2.65 | 1.10 | 78.60–83.40 |
| 28 | jinen-v1-small | 110.4M / Q5_K_M GGUF (82.9MB) | 80.80 | 84.00 | 2.77 | 2.50 | 1.20 | 78.30–83.20 |
| 29 | jinen-v2-xsmall | 35.7M / Q8_0 GGUF | 80.20 | 82.50 | 3.01 | 2.71 | 1.00 | 77.70–82.60 |
| 30 | mio-zenz-v1-small | 90.5M / Q5_K_M GGUF (65.9MB) | 77.80 | 78.20 | 4.04 | 4.51 | 0.90 | 75.20–80.30 |

- 30行平均 85.78%、中央値 86.65%、SD 3.24pt、範囲 77.80〜90.30%。
- 最上位は `zenz-v3.2-small` 90.30%、最下位は `mio-zenz-v1-small` 77.80%。
- `zenz-v3.5-xsmall` は 87.20%（13位）。`zenz-v3.2-small` は 90.30%（1位）、`zenz-v3.2-xsmall` は 85.00%（19位）。
- AJIMEE-Bench の公開値との相関（20モデル）: Pearson 0.744 / Spearman 0.744。

2026-12-22 に追加した7モデルは、`Hoshiyomi-zenz-v3.2-small_v6` が 89.60%（3位）、`zenzai-plus-base` が 87.80%（12位）、`daifuku-prototype-v1 (ctx256 IQ4_XS)` が 86.60%（16位）、`genmai-90M` が 85.40%（17位）、`jinen-v2-small-karukan (r18)` が 85.30%（18位）、`jinen-v1-small` が 80.80%（28位）、`mio-zenz-v1-small` が 77.80%（30位）だった。`genmai-90M` は推奨のビーム探索（beam=5, length_penalty=0.0、40文字超の読みは約物で分割して前の出力を左文脈に連結）、`zenzai-plus-base` は zenz-v2.5形式（ベース版のため予測は `zenz-v2.5-small` と全1,000問で一致）、`daifuku-prototype-v1 (ctx256 IQ4_XS)` は n_ctx=256、`Hoshiyomi-zenz-v3.2-small_v6` は zenz-v3.2形式（右文脈タグ付き）、`mio-zenz-v1-small` は zenz-v3.1形式（文末の `<|endoftext|>` で停止）、`jinen-v2-small-karukan (r18)` と `jinen-v1-small` は jinen形式（NFKC）で推論した。詳細は各 `predictions/*.json` の `notes` に記録した。

## 3. 新規150問と既存850問の難しさの比較

新規150問（c-0851〜c-1000）は、同音異義語（文脈依存）・1文内の同音異義語・長文脈・複数文・複合名詞・誤変換しやすいビジネス／口語／固有表現を中心に、難しめ（d1 7 / d2 60 / d3 83、2026-12-21 難易度調整後）で作問した。実測での既存850問との比較は次のとおり。

| モデル | 既存850問 Acc@1 | 新規150問 Acc@1 | 差（新規−既存） |
|---|---:|---:|---:|
| mitsume-v1-small | 89.06 | 89.33 | +0.27 |
| mitsume-v1-xsmall | 88.82 | 88.67 | -0.16 |
| zenz-v3.5-xsmall | 86.94 | 88.67 | +1.73 |
| mitsume-v1-nano | 88.94 | 88.00 | -0.94 |
| ZeroCon Standard v4.2b Q8 | 90.00 | 87.33 | -2.67 |
| nagamochi-v1 (stage2) | 87.06 | 87.33 | +0.27 |
| zenz-v3.2-small | 90.94 | 86.67 | -4.27 |
| sweet-zenz-v1.2-small | 89.18 | 86.67 | -2.51 |
| ZeroCon Standard v4.5 Q8 | 89.53 | 86.00 | -3.53 |
| ZeroCon Standard v4.2b IQ4_emb8 | 89.18 | 86.00 | -3.18 |
| zenz-v2.5-small | 88.12 | 86.00 | -2.12 |
| zenzai-plus-base | 88.12 | 86.00 | -2.12 |
| sweet-zenz-v1.2-xsmall | 84.12 | 85.33 | +1.22 |
| Hoshiyomi-zenz-v3.2-small_v6 | 90.47 | 84.67 | -5.80 |
| kanakanji-edge-33m | 87.06 | 84.67 | -2.39 |
| zenz-v3.1-small | 89.18 | 84.00 | -5.18 |
| daifuku-prototype-v1 (ctx256 IQ4_XS) | 87.06 | 84.00 | -3.06 |
| zenz-v3.2-xsmall | 85.18 | 84.00 | -1.18 |
| ZeroCon Nano v4.2b Q8 | 82.12 | 83.33 | +1.22 |
| jinen-v2-small-karukan (r18) | 85.76 | 82.67 | -3.10 |
| shuntelligence-M5 | 84.24 | 82.67 | -1.57 |
| ZeroCon Nano v4.2b IQ4_emb8 | 80.71 | 82.67 | +1.96 |
| zenz-v2.5-xsmall | 83.76 | 82.00 | -1.76 |
| ZeroCon Nano v4.5 Q8 | 82.82 | 82.00 | -0.82 |
| jinen-v2-small | 83.88 | 81.33 | -2.55 |
| zenz-v3.1-xsmall | 83.53 | 81.33 | -2.20 |
| genmai-90M | 86.24 | 80.67 | -5.57 |
| jinen-v1-small | 81.06 | 79.33 | -1.73 |
| jinen-v2-xsmall | 80.35 | 79.33 | -1.02 |
| mio-zenz-v1-small | 78.35 | 74.67 | -3.69 |
| 30行平均 | 86.06 | 84.18 | -1.88 |

- 新規150問の30行平均は 84.18% で、既存850問の 86.06% より 1.88pt 低い（新規150問の30行の範囲は 74.67〜89.33%）。
- 新規150問の中でも、1文内の同音異義語の書き分け（`double-homophone`）や複数文・長文脈（`multi_sentence`）が難所になっている。

## 4. 層別・カテゴリ別の内訳（30行平均）

### 4.1 場面（stratum）

| stratum | n | 30行平均 | 最小 | 最大 | 最上位モデル |
|---|---:|---:|---:|---:|---|
| `smartphone_short` | 200 | 84.52 | 78.00 | 89.50 | zenz-v3.1-small |
| `spoken` | 100 | 91.97 | 79.00 | 97.00 | sweet-zenz-v1.2-small |
| `business` | 100 | 85.23 | 78.00 | 90.00 | mitsume-v1-xsmall |
| `tech_web` | 100 | 82.97 | 62.00 | 88.00 | Hoshiyomi-zenz-v3.2-small_v6 |
| `proper_noun` | 100 | 86.23 | 73.00 | 94.00 | jinen-v2-small-karukan (r18) |
| `numeric_units` | 100 | 87.57 | 75.00 | 97.00 | ZeroCon Standard v4.2b Q8 |
| `orthography` | 100 | 90.17 | 84.00 | 94.00 | Hoshiyomi-zenz-v3.2-small_v6 |
| `long_context` | 200 | 82.30 | 66.50 | 91.50 | zenz-v3.2-small |

### 4.2 細分類（category）

| category | n | 30行平均 | 最小 | 最大 |
|---|---:|---:|---:|---:|
| `latin_abbrev` | 35 | 64.29 | 8.57 | 82.86 |
| `ijidokun` | 28 | 70.83 | 57.14 | 82.14 |
| `unpredictable_name` | 22 | 71.06 | 50.00 | 90.91 |
| `internal_chat` | 28 | 74.88 | 60.71 | 85.71 |
| `multi_sentence` | 58 | 74.89 | 46.55 | 86.21 |
| `counters` | 28 | 76.19 | 57.14 | 89.29 |
| `sns_memo` | 51 | 76.73 | 70.59 | 82.35 |
| `daily_chat` | 58 | 78.45 | 72.41 | 84.48 |
| `document_style` | 42 | 79.13 | 38.10 | 95.24 |
| `meeting_schedule` | 22 | 81.97 | 68.18 | 90.91 |
| `paragraph_bullets` | 42 | 85.24 | 59.52 | 97.62 |
| `voice_transcription` | 35 | 87.24 | 80.00 | 94.29 |
| `dev_terms` | 35 | 88.10 | 80.00 | 97.14 |
| `unit_symbol` | 23 | 88.41 | 60.87 | 100.00 |
| `person_work_brand` | 28 | 88.45 | 75.00 | 96.43 |
| `cold_start_short` | 49 | 89.25 | 77.55 | 95.92 |
| `right_context_boundary` | 58 | 89.89 | 82.76 | 96.55 |
| `place_station_facility` | 28 | 90.00 | 64.29 | 100.00 |
| `email_greeting` | 28 | 90.12 | 82.14 | 92.86 |
| `contraction` | 30 | 92.44 | 70.00 | 100.00 |
| `kanji_vs_arabic` | 21 | 93.65 | 71.43 | 100.00 |
| `time_date_price` | 28 | 93.69 | 78.57 | 100.00 |
| `latest_terms` | 22 | 93.79 | 77.27 | 100.00 |
| `honorific_auxiliary` | 22 | 95.45 | 86.36 | 100.00 |
| `conversational` | 35 | 96.29 | 82.86 | 100.00 |
| `okurigana` | 21 | 96.51 | 90.48 | 100.00 |
| `over_kanji_hiragana_open` | 42 | 96.83 | 88.10 | 100.00 |
| `compound_kana` | 23 | 97.25 | 91.30 | 100.00 |
| `web_ui_terms` | 30 | 98.78 | 93.33 | 100.00 |
| `hiragana_open` | 28 | 98.93 | 96.43 | 100.00 |

### 4.3 難易度・文脈・文脈長・追加辞書

| 区分 | 値 | n | 30行平均 | 最小 | 最大 |
|---|---|---:|---:|---:|---|
| 難易度 | d1 | 135 | 96.02 | 86.67 | 99.26 |
| 難易度 | d2 | 598 | 85.70 | 78.60 | 91.14 |
| 難易度 | d3 | 267 | 80.77 | 71.54 | 86.89 |
| 文脈 | none | 417 | 79.98 | 70.74 | 85.13 |
| 文脈 | left | 385 | 89.80 | 81.04 | 93.51 |
| 文脈 | both | 198 | 90.17 | 82.83 | 94.95 |
| 文脈長 | 0 (none) | 417 | 79.98 | 70.74 | 85.13 |
| 文脈長 | 1-19 | 415 | 90.76 | 84.58 | 93.73 |
| 文脈長 | 20-39 | 65 | 89.08 | 73.85 | 98.46 |
| 文脈長 | 40-59 | 76 | 86.23 | 75.00 | 93.42 |
| 文脈長 | 60+ | 27 | 89.63 | 85.19 | 92.59 |
| 追加辞書 | False | 887 | 87.03 | 79.26 | 91.66 |
| 追加辞書 | True | 113 | 75.90 | 63.72 | 84.07 |

## 5. 天井・床と検討事項

- 全30行が正解した問題: 485問（48.50%）。全30行が不正解の問題: 26問（2.60%）。21行以上が正解: 854問、12行未満のみ正解: 88問。
- 全30行が正解した問題は 485問（48.50%）で、表記揺れ許容の追加前の 379問（37.90%）から増えた（23評価行時点の 432問（43.20%）・難易度調整前の 627問（62.70%））。残る全員正解は主に d1（基本・維持枠）と、一部の易しめの d2 である。2026-12-21 の全1,000問監査で表記揺れ許容（acceptable）の見直しも反映済み。
- 難易度ラベルは作問時の主観的な見積もりであり、実測の難度と完全には一致しない問題がある。層別の実測は `docs/ime-bench-v1-eval-breakdowns.csv` を参照。

## 6. 再現方法

```bash
python3 scripts/validate_dataset.py
python3 -m unittest discover -s tests -v
python3 scripts/build_results_v1_1000.py  # results/ に CSV と summary JSON を出力
```

入出力パスは環境変数 `IME_BENCH_DATA` / `IME_BENCH_PRED_DIR` / `IME_BENCH_OUT_DIR` で変更できる。

