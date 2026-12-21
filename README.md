---
language:
  - ja
license: cc-by-4.0
pretty_name: 日本語フリック入力 かな漢字変換ベンチマーク v1.0
tags:
  - japanese
  - ime
  - flick-input
  - kana-kanji-conversion
  - benchmark
  - nlp
size_categories:
  - 1K<n<10K
configs:
  - config_name: default
    default: true
    data_files:
      - split: train
        path: data/ime-bench-v1-1000.jsonl
  - config_name: dev_test
    data_files:
      - split: dev
        path: data/ime-bench-v1-dev.jsonl
      - split: test
        path: data/ime-bench-v1-test.jsonl
---

# 日本語フリック入力 かな漢字変換ベンチマーク v1.0

リポジトリ名: `so-5699/japanese-flick-kanakanji-benchmark`
（英語名: `japanese-flick-kanakanji-benchmark`）

スマートフォンの日本語12キーフリック入力から最終的な漢字変換までの End-to-End を測る、個人開発 IME 向けのベンチマークです。全1,000問（Clean Track 850問 ＋ Flick Typo Track 150問）を、`dev` 600問 / `test` 400問の split 付きで収録しています。

> **位置づけ（重要）: 非ブラインドの自己採点用ベンチマークです。**
> `dev` 600問・`test` 400問の**どちらも正解ラベル（`expected` / `acceptable` / `forbidden`）付きで公開**しており、隠されたテストセットによるブラインド評価や、リーク耐性を備えたベンチマークではありません。全1,000問が公開情報として誰でも利用できます。
> 推奨運用は、`dev` 600問＝開発・調整用、`test` 400問＝最終比較用です。`test` 400問でのパラメータ調整・プロンプト調整は避け、最終ベースラインの報告に使ってください。隠された評価が必要な場合は、v2 用に別途非公開セットを用意する想定です。

## 概要

- **名称**: 日本語フリック入力 かな漢字変換ベンチマーク v1.0
- **収録数**: 1,000問
  - Clean Track 850問（誤タップなしの読み入力）
  - Flick Typo Track 150問（`flick_repair` 112問 ＋ `flick_preserve` 38問）
- **split**: `dev` 600問（Clean 510 / Flick 90）、`test` 400問（Clean 340 / Flick 60）
- **入力**: 全問、`input`（および Flick の `clean_input`）は全角カタカナのみ
- **評価**: Clean 850問は変換精度、Flick Typo 150問は誤タップ補正込み（End-to-End）と変換器単体（Converter-only）の両方を測れます
- **ライセンス**: CC BY 4.0（データセット）

問題 ID は `ime-bench-v1-c-0001`〜`c-0850`（Clean）と `ime-bench-v1-f-0001`〜`f-0150`（Flick Typo）です。問題文・読み・正解・許容解・タグ付け・誤タップ設計はすべて本プロジェクトの書き下ろしです（出典境界は後述）。

## ファイル構成

```
.
├── README.md                              このファイル（Hugging Face Dataset Card 兼用）
├── LICENSE                                データセットのライセンス（CC BY 4.0 全文）
├── LICENSE-CODE                           スクリプトのライセンス（MIT）
├── data/
│   ├── ime-bench-v1-1000.jsonl            全1,000問（本体・凍結）
│   ├── ime-bench-v1-dev.jsonl             dev 600問（上の行分割）
│   ├── ime-bench-v1-test.jsonl            test 400問（上の行分割）
│   ├── ime-bench-v1-clean-850.jsonl       Clean Track 850問
│   ├── ime-bench-v1-flick-150.jsonl       Flick Typo Track 150問
│   └── ime-bench-v1-manifest.json         件数・ハッシュ・検査結果の要約
├── docs/
│   ├── ime-bench-v1-spec.md               仕様書（スキーマ・作問ルール・採点ルール・ライセンス）
│   ├── ime-bench-v1-validation-report.md  検証レポート（自動検証・重複検査の詳細）
│   ├── ime-bench-v1-eval-report.md        23評価行の実測評価レポート
│   ├── ime-bench-v1-eval-results.csv      23評価行の主要指標（横長表）
│   ├── ime-bench-v1-eval-breakdowns.csv   23評価行の層別内訳（縦長表・2,530行）
│   ├── ime-bench-v1-eval-summary.json     評価の集計 JSON（summary_v1_1000.json）
│   └── ime-bench-v1-overlap-report.json   外部コーパス・先行ベンチとの重複検査の全量
├── predictions/                           23評価行ぶんの予測ログ（JSON 23ファイル）
├── scripts/
│   ├── score.py                           採点スクリプト（仕様書 第6章準拠）
│   ├── build_results_v1_1000.py           予測ログの再採点 → CSV・集計 JSON 出力
│   ├── validate_dataset.py                データ検証スクリプト
│   └── v1lib.py                           検証用ライブラリ
└── tests/
    ├── test_score.py                      採点ロジックの単体テスト
    └── test_dataset.py                    データ・予測ログ・再採点一致のテスト
```

### データファイルとハッシュ

`ime-bench-v1-1000.jsonl` は凍結済みの本体です（829,258 bytes / SHA-256 `28e4e4d6ff1ddde580af08ed8e1eac71d35c8386f1f2ae805c61dc965ab23f41`）。

| ファイル | 行数 | バイト数 | SHA-256 |
|---|---:|---:|---|
| `data/ime-bench-v1-1000.jsonl` | 1,000 | 829,258 | `28e4e4d6ff1ddde580af08ed8e1eac71d35c8386f1f2ae805c61dc965ab23f41` |
| `data/ime-bench-v1-dev.jsonl` | 600 | 496,925 | `d30a8b36d64bdbf32763f1ed82db9df914f56ac762a05ba94310b0212d3bab75` |
| `data/ime-bench-v1-test.jsonl` | 400 | 332,333 | `d749df8c8df4add5ca8a04db7e58e578520b5274ebabfb2632b928b4c8874dd8` |
| `data/ime-bench-v1-clean-850.jsonl` | 850 | 660,536 | `527080b9a60e543b39eb586e29dc5f7725b875a12e0b6124ae4a66327481e9bc` |
| `data/ime-bench-v1-flick-150.jsonl` | 150 | 168,722 | `28aee828ed149f90b673b9a1cc40fccb7b430e35a22358313d728945bcd0618a` |

- `ime-bench-v1-dev.jsonl` と `ime-bench-v1-test.jsonl` は、`ime-bench-v1-1000.jsonl` をレコード内の `split` フィールドで行分割したものです。各行は本体の1バイトも変えていません（行の出現順は本体のまま）。`dev` 600行 ＋ `test` 400行 ＝ 本体1,000行です。
- `ime-bench-v1-clean-850.jsonl` と `ime-bench-v1-flick-150.jsonl` も同様に、本体を `track` で分けたものです。サイズ・SHA-256 は `data/ime-bench-v1-manifest.json` の `files` と一致します。

### レコードの主なフィールド

1行1問の JSONL です。詳細なスキーマと作問ルールは [`docs/ime-bench-v1-spec.md`](docs/ime-bench-v1-spec.md) を参照してください。

- `id` / `split` / `track` / `stratum` / `category`
- `input`（全角カタカナの読み） / `expected`（正解） / `acceptable`（許容表記の配列・最大8件） / `forbidden`（部分一致で不正解にする表記の配列）
- `left_context` / `right_context` / `context_type`
- `tags` / `difficulty`（1〜3） / `unit` / `requires_addon_dict` / `expected_action`
- Flick Typo Track には `clean_input`（誤タップ前の読み）と `typo`（誤り型・位置・文字・キー・方向・修飾などのメタデータ）
- `license`（全1,000問 `CC BY 4.0`） / `source`（全1,000問 `original`） / `provenance` / `annotation`

## 23評価行の実測サマリー（2026-12-19）

スマホ搭載クラスの軽量モデルを中心とした **23評価行**（8ファミリー・20モデル ＋ 参考2行 ＋ 同一モデル `shuntelligence-M5` の End-to-End 構成1行）を、同じ環境・プロンプト・貪欲法（greedy）で実測しました。詳細と全行の結果は [`docs/ime-bench-v1-eval-report.md`](docs/ime-bench-v1-eval-report.md) と [`docs/ime-bench-v1-eval-results.csv`](docs/ime-bench-v1-eval-results.csv) を参照してください。

- **Clean 850問 strict Acc@1**: 23行平均 **79.50%**、範囲 **73.76〜83.06%**
  - 上位12行が 80.82〜83.06%（最上位は参考行の ZeroCon Standard v4.5 Q8 (参考) 83.06%、主対象21行では sweet-zenz-v1.2-small 82.71%）
  - `zenz-v3.2-small` 82.24% / `zenz-v3.2-xsmall` 78.82%
  - `dev` 23行平均 79.74% / `test` 23行平均 79.14%
- **Flick Typo Track 150問**
  - `flick_repair` 112問の `clean_input` 基準（誤タップを直した読みでの変換）: 23行平均 **92.20%**（範囲 85.71〜94.64%）
  - `flick_repair` 112問の input（End-to-End・補正なしの22行）: 0.89〜4.46%、`shuntelligence-M5 (End-to-End)` のみ **48.21%**
  - `flick_preserve` 38問（正常入力の保持）: 23行平均 80.89%
- **難所**: `long_context` 層の23行平均は 70.61%（`multi_sentence` 47.91%）で最も低い。Clean 850問のうち23行すべてが正解の問題は 422問（49.65%）。
- **表記**: パーセンテージは生の正解件数に基づく比率から、小数第3位を四捨五入（ROUND_HALF_UP）して小数第2位まで表示しています。

同梱の `scripts/build_results_v1_1000.py` を実行すると、`predictions/` の23ファイルから `docs/ime-bench-v1-eval-results.csv`・`docs/ime-bench-v1-eval-breakdowns.csv` と完全に同一の CSV が再生成できることを確認済みです（出力は既定で `results/` 配下、`docs/ime-bench-v1-eval-summary.json` が集計 JSON にあたります）。

## 重複検査・汚染対策（「汚染ゼロ」とは主張しません）

全1,000問が書き下ろしであることを確かめるため、2026-12-19 に、この作業環境で入手できた外部コーパス・先行ベンチ **33ファイル（延べ 285,333件）** に対して、正規化後の完全一致（文全体・正解/許容表記・入力読み）と文字 12-gram の重複検査を行いました。

- **文全体の流用は 0件**。完全一致・12-gram 一致はいずれも定型の挨拶・ビジネス表現・一般的な言い回しの重なりに限られ、最長共通部分文字列は surface 17文字 / reading 16文字でした。詳細・該当 ID・内容確認は [`docs/ime-bench-v1-validation-report.md`](docs/ime-bench-v1-validation-report.md) §5 と [`docs/ime-bench-v1-overlap-report.json`](docs/ime-bench-v1-overlap-report.json) を参照してください。
- 検査対象33ファイルの内訳（延べ件数）: AJIMEE-Bench (JWTD_v2) 5ファイル・1,456件／ZeroConvert-IME 13ファイル・2,599件／`so-5699/japanese-flick-typo-correction-benchmark` 1ファイル・1,847件（重複検査時点の1,847問版）／しんさんの既存公開データセット群 13ファイル・30,417件／Tatoeba 日本語文 1ファイル・249,014件。
- **未取得コーパスとの未照合（重要）**: 次の外部コーパスはこの作業環境に実体がなく、**照合できていません**。
  - 日本語 Wikipedia ダンプ
  - `zenz-v2.5-dataset`（train_wikipedia / train_llm-jp-corpus-v3）
  - `llm-jp-corpus`
- したがって、本データセットはこれら未取得コーパスとの重複が無いことを保証するものではなく、**「汚染ゼロ」と主張するものではありません**。学習データへの混入を厳密に避けたい用途では、利用者側で上記コーパスとの追加照合を行ってください。

## ライセンス・出典・継承境界

- **データセット（本番1,000問）**: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)（SPDX: `CC-BY-4.0`、全文は [`LICENSE`](LICENSE)）。全レコードの `license` フィールドおよび `manifest.json` の `license` も `CC BY 4.0` で統一しています。出典（クレジット）とライセンスの明示、変更の有無の表示を行えば、再利用・改変・再配布できます。
- **同梱スクリプト（`scripts/`・`tests/`）**: MIT（[`LICENSE-CODE`](LICENSE-CODE)）。データ本体の CC BY 4.0 とは別に扱います。

### 独自作成分

全1,000問の例文・読み（`input` / `clean_input`）・`expected`・`acceptable`・`forbidden`・各問のタグ付け・`difficulty`・`unit`・文脈（`left_context` / `right_context`）・`split`・フリック誤タップ設計（位置・文字・キー・方向・修飾）・新規作成問題・許容解策定ルール・検証手順は、すべて本プロジェクトの書き下ろしです。第三者の文章・既存ベンチの問題文・データを抜き出し・改変・翻訳したものではありません。

### 参照・継承した先行ベンチと境界

| 参照先 | ライセンス | 参照・継承した内容 | 本データセットへの取り込み |
|---|---|---|---|
| `so-5699/japanese-flick-typo-correction-benchmark`（Hugging Face: `so-5699/japanese-flick-typo-correction-benchmark`、重複検査時点で参照したのは 1,847問版〔2026-12-17 凍結〕、現行公開版は仕様修正後の 1,800問） | データ: CC BY 4.0 ／ コード: Apache-2.0 | フリック入力の誤り型分類 11コード（`same_key_direction`, `adjacent_key_same_direction`, `adjacent_key_tap`, `direction_to_center`, `modifier_omission_dakuten`, `modifier_omission_small`, `deletion_sokuon`, `transposition`, `insertion_double`, `deletion`, `two_errors`）と誤り型の考え方。本ベンチで `modifier_mismatch`・`prolonged`・`nasal` を追加し、`modifier_extra` は不採用 | **分類名・枠組みのみ継承**。問題文・例文・読み・正解・許容解は不使用 |
| AJIMEE-Bench（`JWTD_v2` v1=200問／v2=628問） | JWTD 由来データ: CC BY-SA 3.0 ／ 独自ドメイン項目: CC0 1.0 ／ 評価コード・スクリプト: CC0 1.0 | タグ語彙の一部（`homophone` / `context-dependent` / `orthographic-variant` / `functional-word` / `proper-noun` / `unpredictable-name` / `colloquial-form` / `number-notation`）、評価観点（MinCER・accuracy@1 等）と dev/test の考え方、許容解の列挙という設計の着想 | **問題文・データは不使用**（ライセンス継承なし）。指標定義は互換 |
| ZeroConvert-IME（`g0083/ZeroConvert-IME`） | 独自部分: All Rights Reserved（個人利用のみ、再配布不許諾）／ベンチマークデータの再配布ライセンスは不明記 | ベンチのカテゴリ構成・実 IME 想定の評価観点の着想、比較対象の参考値 | **データは不使用・流用なし**（重複検査のみ実施） |
| 日本語 Wikipedia ダンプ／`zenz-v2.5-dataset`／`llm-jp-corpus` 等 | 各出典のライセンス | 汚染チェックの照合対象 | 不使用。ローカル未取得のものは照合できていない（前述） |

- **その他の参考**: Tatoeba 日本語文（CC BY 2.0 FR）と、しんさんの既存公開データセット群（異字同訓・同音異義語・同形異音語・熟字訓・助数詞・話し言葉・関西弁・地名など）は、重複検査の照合対象としてのみ参照し、本データセットの例文には使用していません。
- 詳細な対応表・出典 URL・適用ライセンスは [`docs/ime-bench-v1-spec.md`](docs/ime-bench-v1-spec.md) §7.1、`data/ime-bench-v1-manifest.json` の `license_scope` を参照してください。

## 採点スクリプトの実行方法

必要なもの: Python 3.10 以上。`scripts/build_results_v1_1000.py` のみ `numpy` を使います（`pip install numpy`）。単体テストと `scripts/validate_dataset.py` は標準ライブラリだけで動きます。

リポジトリのルートで実行します。

```bash
# 1. データ検証（ハッシュ・件数・split 分割・スキーマ・12キー物理整合・文字種など）
python3 scripts/validate_dataset.py

# 2. 単体テスト（採点ロジックの境界値、データ検証、再採点と評価 CSV の一致）
python3 -m unittest discover -s tests -v

# 3. 予測ログ23ファイルの再採点（results/ に CSV と集計 JSON を出力）
python3 scripts/build_results_v1_1000.py
```

`scripts/build_results_v1_1000.py` は既定で `data/ime-bench-v1-1000.jsonl` と `predictions/*.json` を読み、`results/` に次を書き出します。

- `results/ime-bench-v1-eval-results.csv`（同梱の `docs/ime-bench-v1-eval-results.csv` と同一内容）
- `results/ime-bench-v1-eval-breakdowns.csv`（同梱の `docs/ime-bench-v1-eval-breakdowns.csv` と同一内容）
- `results/summary_v1_1000.json`（同梱の `docs/ime-bench-v1-eval-summary.json` と同一内容。データパスは相対表記）

入出力パスは環境変数 `IME_BENCH_DATA` / `IME_BENCH_PRED_DIR` / `IME_BENCH_OUT_DIR` で上書きできます。

### 採点の定義（`scripts/score.py`）

仕様書 第6章に準拠しています。

- **clean 正規化**: `\r`・`\n` を削除し、前後の空白（全角スペースを含む）を除去
- **width 正規化**: clean 正規化のあと、U+FF01〜U+FF5E の全角 ASCII を半角へ写像（NFKC は使わない）
- **判定順**: `forbidden` の部分文字列一致を最優先（該当なら不正解）→ `expected` 完全一致 → `acceptable` 完全一致 → 不一致
- **主指標**: strict Acc@1（clean 正規化）。width 正規化の Acc@1、MinCER、corpus CER、forbidden 該当率も付随指標として報告

自分で用意した予測（`{問題ID: 変換結果}` の辞書）を採点する最小例:

```python
import json, sys
sys.path.insert(0, "scripts")
from score import judge, aggregate

items = [json.loads(line) for line in open("data/ime-bench-v1-1000.jsonl", encoding="utf-8")]
clean = [it for it in items if it["track"] == "clean"]
hyps = {it["id"]: "テスト用の予測文字列" for it in clean}  # 自分の予測に差し替え
results = [judge(it, hyps[it["id"]], mode="clean") for it in clean]
print(aggregate(results))  # {"n": 850, "acc@1": ..., "mincer": ..., ...}
```

Flick Typo Track の `flick_repair` は、`input` に対する変換結果（End-to-End／Converter-only）と `clean_input` に対する変換結果（補正レイヤー評価）を別々に採点します。層別・カテゴリ別の集計方法は `scripts/build_results_v1_1000.py` と `docs/ime-bench-v1-eval-report.md` §2 を参照してください。

## ドキュメント

- [`docs/ime-bench-v1-spec.md`](docs/ime-bench-v1-spec.md) — 仕様書（目的・カテゴリ配分・作問ルール・12キーフリック誤タップ仕様・JSONL スキーマ・採点ルール・ライセンス・acceptable 策定ルール）
- [`docs/ime-bench-v1-validation-report.md`](docs/ime-bench-v1-validation-report.md) — 検証レポート（件数・自動検証・読み対応・重複検査）
- [`docs/ime-bench-v1-eval-report.md`](docs/ime-bench-v1-eval-report.md) — 23評価行の実測評価レポート（手法・全行の結果・層別・AJIMEE との比較）
- [`docs/ime-bench-v1-eval-results.csv`](docs/ime-bench-v1-eval-results.csv) / [`docs/ime-bench-v1-eval-breakdowns.csv`](docs/ime-bench-v1-eval-breakdowns.csv) — 実測結果の CSV
- [`docs/ime-bench-v1-eval-summary.json`](docs/ime-bench-v1-eval-summary.json) — 実測結果の集計 JSON
- [`docs/ime-bench-v1-overlap-report.json`](docs/ime-bench-v1-overlap-report.json) — 重複検査の全量

> ドキュメント本文中の `work/...` は執筆時の作業ディレクトリからの相対パス表記です。本リポジトリでは `work/` を外した `docs/...`・`data/...`・`scripts/...` の構成に整理しています。

## 公開先

- GitHub: https://github.com/so-5699/japanese-flick-kanakanji-benchmark
- Hugging Face Dataset: https://huggingface.co/datasets/so-5699/japanese-flick-kanakanji-benchmark
