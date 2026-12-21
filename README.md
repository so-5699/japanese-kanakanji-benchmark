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

リポジトリ: `so-5699/japanese-flick-kanakanji-benchmark`

スマートフォンの日本語12キーフリック入力で打った読みを、文脈込みで正しい日本語（漢字かな交じり）に変換できるかを測る、個人開発のIME向けベンチマークです。全1,000問を収録しています。

## 最初に知っておいてほしいこと

- **答え付きで全問公開しています。** 開発用の `dev` 600問も評価用の `test` 400問も、正解ラベル付きで公開しています。隠したテストセットで実力を測るものではなく、手元でモデルを採点するための自己採点用ベンチマークです。
- `dev` 600問は開発・調整用、`test` 400問は最終比較用です。`test` 400問でパラメータやプロンプトを調整せず、最後の比較に使ってください。隠した評価が必要な場合は、v2 用に別途非公開のセットを用意する想定です。
- 学習データとの重複がゼロだとは言い切れません。手元にある外部データとの照合では文全体の流用は0件でしたが、Wikipedia ダンプなど一部の大きなコーパスとはまだ照合できていません（[後述](#学習データとの重複チェック)）。

## 収録している問題

1,000問は、次の2種類に分かれています。

| 種類 | 問数 | 見ていること |
|---|---:|---|
| 通常入力の850問（`track: clean`、Clean Track） | 850 | 誤タップのない正しい読みを、正しい漢字かな表記に変換できるか |
| 誤タップありの150問（`track: flick_typo`、Flick Typo Track） | 150 | フリック入力の誤タップが混じった読みを扱う。内訳は下の2つ |

誤タップありの150問は、さらに2つに分かれます。

| 区分 | 問数 | 見ていること |
|---|---:|---|
| 誤タップを直す問題（`flick_repair`） | 112 | 誤って入力された読み（`input`）から、元の正しい読み（`clean_input`）に戻し、正しく変換できるか |
| 誤補正チェック（正しい入力を書き換えない問題、`flick_preserve`） | 38 | 誤タップのない正しい入力を、余計に別の語へ書き換えずにそのまま変換できるか |

- 問題は開発用の `dev` 600問と評価用の `test` 400問に分かれています。内訳は `dev` が通常入力510問・誤タップあり90問、`test` が通常入力340問・誤タップあり60問です。
- 入力（`input`）は全問、全角カタカナの読みです。誤タップありの `clean_input` も全角カタカナです。
- 問題IDは、通常入力が `ime-bench-v1-c-0001`〜`c-0850`、誤タップありが `ime-bench-v1-f-0001`〜`f-0150` です。
- 例文・読み・正解・許容表記・タグ・誤タップの設計は、すべてこのプロジェクトで書き下ろしたものです（出典の境目は[後述](#ライセンスと出典)）。

### 測れること

- **通常入力850問**: かな漢字変換の正解率を測ります。主な指標は「1回の出力で正解に当たった割合（Acc@1）」と、文字単位の誤り率（MinCER。正解との文字のずれを正解の文字数で割った値で、小さいほど良い）です。Acc@1 は、出力の前後の空白と改行だけを整えてから、正解（`expected`）または許容表記（`acceptable`）と完全に一致したかを数えます（この厳しめの数え方を strict Acc@1 と呼んでいます）。全角数字と半角数字の違いだけを吸収して数える width Acc@1 も併記しています。
- **誤タップあり150問**: 次の3つを測れます。
  - タイポ補正とかな漢字変換をまとめて1回で行う方式（End-to-End）の正解率
  - タイポ補正をかけず、変換器だけを通す方式（Converter-only）の正解率
  - 誤タップを直した正しい読み（`clean_input`）から変換した正解率（補正そのものは別に評価するときの基準）

## 実測結果のまとめ（2026-12-19／2026-12-21 追記）

スマホに載るサイズの軽量モデルを中心に **24評価行**を実測しました。24評価行は、8ファミリー・21モデルに、参考2行と、同じモデル `shuntelligence-M5` の End-to-End 構成1行を加えたものです（24個の別々のモデルがあるわけではありません）。2026-12-21 に `Miwa-Keita/zenz-v3.5-xsmall`（31.2M パラメータ）を24行目として追加しました。同じ環境・プロンプト・決まった手順（毎回いちばん確率の高い文字を選ぶ貪欲法）で測っています。詳しくは [`docs/ime-bench-v1-eval-report.md`](docs/ime-bench-v1-eval-report.md) と [`docs/ime-bench-v1-eval-results.csv`](docs/ime-bench-v1-eval-results.csv) を見てください。

- **通常入力850問の正解率（strict Acc@1）**: 24行の平均 **79.53%**、範囲 **73.76〜83.06%**
  - 80%以上は13行。最上位は参考行の `ZeroCon Standard v4.5 Q8 (参考)` 83.06%、参考行を除く主対象（22行）では `sweet-zenz-v1.2-small` 82.71%
  - 新しく加えた `zenz-v3.5-xsmall` は **80.24%**（682/850、24行中13位）で、`zenz-v3.2-xsmall` 78.82% を +1.41pt 上回り、`zenz-v3.2-small` 82.24% に 2.00pt 差まで迫りました
  - `zenz-v3.2-small` 82.24% / `zenz-v3.2-xsmall` 78.82%
  - `dev` の24行平均 79.75% / `test` の24行平均 79.20%
- **誤タップあり150問**
  - 誤タップを直す問題（112問）に、直したあとの正しい読み（`clean_input`）を渡した場合: 24行平均 **92.22%**（範囲 85.71〜94.64%）
  - 同じ112問に、誤った読み（`input`）をそのまま渡した場合（End-to-End）: 補正レイヤーを持たない23行は 0.89〜4.46%、補正レイヤーを入れた `shuntelligence-M5 (End-to-End)` だけ **48.21%**
  - 正しい入力を書き換えない問題（38問）: 24行平均 **81.03%**
- **難しかったところ**: 長めの文脈を扱う `long_context` の24行平均が **70.61%** で最も低く、中でも複数文の `multi_sentence` は 47.87% でした。通常入力850問のうち、24行すべてが正解した問題は 418問（49.18%）です。
- **数字の丸め方**: パーセンテージと pt の差は、正解数から計算した割合を小数第3位で四捨五入し、小数第2位まで表示しています。

同梱の `scripts/build_results_v1_1000.py` を動かすと、`predictions/` の24ファイルから [`docs/ime-bench-v1-eval-results.csv`](docs/ime-bench-v1-eval-results.csv) と [`docs/ime-bench-v1-eval-breakdowns.csv`](docs/ime-bench-v1-eval-breakdowns.csv) と同じ内容の CSV を作り直せます（出力は既定で `results/`、集計 JSON は `docs/ime-bench-v1-eval-summary.json` と同じ内容です）。

## ファイル構成

```text
.
├── README.md                              このファイル（Hugging Face の Dataset Card と共用）
├── LICENSE                                データのライセンス（CC BY 4.0 全文）
├── LICENSE-CODE                           スクリプトのライセンス（MIT）
├── data/
│   ├── ime-bench-v1-1000.jsonl            全1,000問（本体・凍結）
│   ├── ime-bench-v1-dev.jsonl             開発用 dev 600問（本体の行を分けたもの）
│   ├── ime-bench-v1-test.jsonl            評価用 test 400問（同上）
│   ├── ime-bench-v1-clean-850.jsonl       通常入力の850問
│   ├── ime-bench-v1-flick-150.jsonl       誤タップありの150問
│   └── ime-bench-v1-manifest.json         件数・ハッシュ・検査結果のまとめ
├── docs/
│   ├── ime-bench-v1-spec.md               仕様書（項目の意味・作問ルール・採点ルール・ライセンス）
│   ├── ime-bench-v1-validation-report.md  検証レポート（自動検証・重複チェックの詳細）
│   ├── ime-bench-v1-eval-report.md        24評価行の実測レポート
│   ├── ime-bench-v1-eval-results.csv      24評価行の主な指標
│   ├── ime-bench-v1-eval-breakdowns.csv   24評価行の層別の内訳（2,640行）
│   ├── ime-bench-v1-eval-summary.json     評価結果の集計 JSON
│   └── ime-bench-v1-overlap-report.json   外部データとの重複チェックの全量
├── predictions/                           24評価行ぶんの予測ログ（JSON 24ファイル）
├── scripts/
│   ├── score.py                           採点スクリプト
│   ├── build_results_v1_1000.py           予測ログの再採点 → CSV・集計 JSON の出力
│   ├── validate_dataset.py                データ検証スクリプト
│   └── v1lib.py                           検証用ライブラリ
└── tests/
    ├── test_score.py                      採点ロジックの単体テスト
    └── test_dataset.py                    データ・予測ログ・再採点一致のテスト
```

### データファイルのサイズとハッシュ

`ime-bench-v1-1000.jsonl` は凍結済みの本体です（829,258 bytes / SHA-256 `28e4e4d6ff1ddde580af08ed8e1eac71d35c8386f1f2ae805c61dc965ab23f41`）。

| ファイル | 行数 | バイト数 | SHA-256 |
|---|---:|---:|---|
| `data/ime-bench-v1-1000.jsonl` | 1,000 | 829,258 | `28e4e4d6ff1ddde580af08ed8e1eac71d35c8386f1f2ae805c61dc965ab23f41` |
| `data/ime-bench-v1-dev.jsonl` | 600 | 496,925 | `d30a8b36d64bdbf32763f1ed82db9df914f56ac762a05ba94310b0212d3bab75` |
| `data/ime-bench-v1-test.jsonl` | 400 | 332,333 | `d749df8c8df4add5ca8a04db7e58e578520b5274ebabfb2632b928b4c8874dd8` |
| `data/ime-bench-v1-clean-850.jsonl` | 850 | 660,536 | `527080b9a60e543b39eb586e29dc5f7725b875a12e0b6124ae4a66327481e9bc` |
| `data/ime-bench-v1-flick-150.jsonl` | 150 | 168,722 | `28aee828ed149f90b673b9a1cc40fccb7b430e35a22358313d728945bcd0618a` |

- `ime-bench-v1-dev.jsonl` と `ime-bench-v1-test.jsonl` は、`ime-bench-v1-1000.jsonl` を `split` の値で行に分けたものです。各行は本体のまま1バイトも変えていません。`dev` 600行＋`test` 400行＝本体1,000行です。
- `ime-bench-v1-clean-850.jsonl` と `ime-bench-v1-flick-150.jsonl` も、本体を `track` で分けたものです。サイズと SHA-256 は `data/ime-bench-v1-manifest.json` の `files` と一致します。

### レコードに何が入っているか

1行に1問を入れた JSONL です。詳しい説明は [`docs/ime-bench-v1-spec.md`](docs/ime-bench-v1-spec.md) にあります。

- `id` 問題ID / `split` 開発用か評価用か（`dev` / `test`）
- `track` 問題の種類（`clean` = 通常入力 / `flick_typo` = 誤タップあり）
- `stratum` 場面や問題の層 / `category` 細かい分類
- `input` 入力する読み（全角カタカナ） / `clean_input` 誤タップを直したあとの正しい読み（誤タップありの `flick_repair` のみ）
- `expected` 正解 / `acceptable` 許容する表記の配列（最大8件） / `forbidden` 出てきたら不正解にする表記の配列（部分一致で判定）
- `left_context` / `right_context` 左右の文脈 / `context_type` 文脈の種類（`none` なし / `left` 左のみ / `both` 左右）
- `tags` 難所のタグ / `difficulty` 難易度（1〜3、1がやさしい） / `unit` 文の単位 / `requires_addon_dict` 追加辞書がないと解けない語を含むか
- `expected_action` その問で求める動作（`convert` 変換 / `repair` 誤タップを直す / `preserve` 書き換えない）
- `typo` 誤タップの詳細（誤り型・位置・キー・向き・修飾など。誤タップありのみ）
- `license`（全1,000問 `CC BY 4.0`） / `source`（全1,000問 `original`） / `provenance` / `annotation`

## 学習データとの重複チェック

テスト問題がモデルの学習データに混ざっていると、実力以上に点数が高く出てしまいます。本ベンチマークは「学習データとの重複はゼロ」とは言い切りません。

全1,000問が書き下ろしであることを確かめるため、2026-12-19 に、手元にあった外部データ **33ファイル（延べ 285,333件）** と照合しました。照合したのは、正規化したうえでの完全一致（文全体・正解や許容表記・入力の読み）と、12文字続きの並び（12-gram）が一致するかどうかです。

- **文全体の流用は 0件です。** 完全一致も12-gram 一致も、定型の挨拶やビジネス表現、よくある言い回しの重なりだけで、いちばん長い共通部分は表記で17文字、読みで16文字でした。詳しい ID や中身の確認は [`docs/ime-bench-v1-validation-report.md`](docs/ime-bench-v1-validation-report.md) の §5 と [`docs/ime-bench-v1-overlap-report.json`](docs/ime-bench-v1-overlap-report.json) にあります。
- 照合した33ファイルの内訳（延べ件数）: AJIMEE-Bench (JWTD_v2) 5ファイル・1,456件／ZeroConvert-IME 13ファイル・2,599件／`so-5699/japanese-flick-typo-correction-benchmark` 1ファイル・1,847件（照合時点の1,847問版）／so-5699 の既存公開データセット群 13ファイル・30,417件／Tatoeba 日本語文 1ファイル・249,014件。
- **まだ照合できていない外部データ（重要）**: 次のデータは手元になく、照合できていません。
  - 日本語 Wikipedia ダンプ
  - `zenz-v2.5-dataset`（train_wikipedia / train_llm-jp-corpus-v3）
  - `llm-jp-corpus`
- そのため、本データセットがこれらのデータと重複しないことは保証できず、「学習データとの重複はゼロ」とは言えません。学習データとの重複を厳密に避けたい場合は、利用者側でこれらのデータとも追加で照合してください。

## ライセンスと出典

- **データセット（本番1,000問）**: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)（SPDX: `CC-BY-4.0`、全文は [`LICENSE`](LICENSE)）。出典とライセンスを示し、変更したかどうかを書けば、再利用・改変・再配布できます。全レコードの `license` フィールドと `manifest.json` の `license` も `CC BY 4.0` です。
- **同梱スクリプト（`scripts/`・`tests/`）**: MIT（[`LICENSE-CODE`](LICENSE-CODE)）。データ本体の CC BY 4.0 とは別です。

### 書き下ろした部分

全1,000問の例文、読み（`input` / `clean_input`）、`expected`、`acceptable`、`forbidden`、タグ付け、`difficulty`、`unit`、左右の文脈、`split`、誤タップの設計（位置・文字・キー・向き・修飾）、許容解の決め方、検証手順は、すべてこのプロジェクトで書き下ろしたものです。第三者の文章や既存ベンチの問題文を抜き出したり、改変・翻訳したりしたものではありません。

### 参考にした先行ベンチと、どこまで取り入れたか

| 参考にしたもの | ライセンス | 参考・継承したこと | 本データセットに入れたか |
|---|---|---|---|
| `so-5699/japanese-flick-typo-correction-benchmark`（Hugging Face: `so-5699/japanese-flick-typo-correction-benchmark`、照合時点で参照したのは 1,847問版〔2026-12-17 凍結〕、現行公開版は仕様修正後の 1,800問） | データ: CC BY 4.0 ／ コード: Apache-2.0 | フリック入力の誤り型の分類 11種類（`same_key_direction`, `adjacent_key_same_direction`, `adjacent_key_tap`, `direction_to_center`, `modifier_omission_dakuten`, `modifier_omission_small`, `deletion_sokuon`, `transposition`, `insertion_double`, `deletion`, `two_errors`）と誤り型の考え方。本ベンチで `modifier_mismatch`・`prolonged`・`nasal` を追加し、`modifier_extra` は使っていない | **分類の名前と枠組みだけを継承**。問題文・例文・読み・正解・許容解は使っていない |
| AJIMEE-Bench（`JWTD_v2` v1=200問／v2=628問） | JWTD 由来データ: CC BY-SA 3.0 ／ 独自ドメイン項目: CC0 1.0 ／ 評価コード・スクリプト: CC0 1.0 | タグ語彙の一部（`homophone` / `context-dependent` / `orthographic-variant` / `functional-word` / `proper-noun` / `unpredictable-name` / `colloquial-form` / `number-notation`）、評価の観点（MinCER・accuracy@1 など）と dev/test の考え方、許容解を並べるという設計 | **問題文・データは使っていない**（ライセンス継承なし）。指標の定義は互換 |
| ZeroConvert-IME（`g0083/ZeroConvert-IME`） | 独自部分: All Rights Reserved（個人利用のみ、再配布不許諾）／ベンチマークデータの再配布ライセンスは不明記 | ベンチのカテゴリ構成・実 IME を想定した評価の観点、比較対象の参考値 | **データは使っていない**（重複チェックのみ実施） |
| 日本語 Wikipedia ダンプ／`zenz-v2.5-dataset`／`llm-jp-corpus` など | 各出典のライセンス | 重複チェックの照合対象 | 不使用。手元にないものは照合できていない（前述） |

- **その他**: Tatoeba 日本語文（CC BY 2.0 FR）と so-5699 の既存公開データセット群（異字同訓・同音異義語・同形異音語・熟字訓・助数詞・話し言葉・関西弁・地名など）は、重複チェックの照合にだけ使っており、本データセットの例文には使っていません。
- 詳しい対応表・出典 URL・適用ライセンスは [`docs/ime-bench-v1-spec.md`](docs/ime-bench-v1-spec.md) §7.1 と `data/ime-bench-v1-manifest.json` の `license_scope` を見てください。

## 採点スクリプトの使い方

必要なもの: Python 3.10 以上。`scripts/build_results_v1_1000.py` だけ `numpy` を使います（`pip install numpy`）。単体テストと `scripts/validate_dataset.py` は標準ライブラリだけで動きます。

リポジトリのルートで実行します。

```bash
# 1. データの検証（ハッシュ・件数・dev/test の分かれ方・項目の整合・キー操作の物理的な整合・文字種など）
python3 scripts/validate_dataset.py

# 2. 単体テスト（採点ロジックの境界値、データ検証、再採点と評価 CSV の一致）
python3 -m unittest discover -s tests -v

# 3. 予測ログ24ファイルの再採点（results/ に CSV と集計 JSON を出力）
python3 scripts/build_results_v1_1000.py
```

`scripts/build_results_v1_1000.py` は既定で `data/ime-bench-v1-1000.jsonl` と `predictions/*.json` を読み、`results/` に次を書き出します。

- `results/ime-bench-v1-eval-results.csv`（同梱の `docs/ime-bench-v1-eval-results.csv` と同じ内容）
- `results/ime-bench-v1-eval-breakdowns.csv`（同梱の `docs/ime-bench-v1-eval-breakdowns.csv` と同じ内容）
- `results/summary_v1_1000.json`（同梱の `docs/ime-bench-v1-eval-summary.json` と同じ内容）

入出力のパスは環境変数 `IME_BENCH_DATA` / `IME_BENCH_PRED_DIR` / `IME_BENCH_OUT_DIR` で変えられます。

### 採点の決まりごと（`scripts/score.py`）

仕様書の第6章に合わせています。

- **clean 正規化**: `\r`・`\n` を消し、前後の空白（全角スペースも含む）を取る
- **width 正規化**: clean 正規化のあと、全角の英数字・記号（U+FF01〜U+FF5E）を半角に直す（NFKC は使わない）
- **判定の順番**: `forbidden` の部分一致を最優先（当てはまったら不正解）→ `expected` と完全一致 → `acceptable` と完全一致 → どれにも当てはまらなければ不正解
- **主な指標**: strict Acc@1（clean 正規化）。width 正規化の Acc@1、MinCER、corpus CER、forbidden に当てはまった割合も付けています

自分で用意した予測（`{問題ID: 変換結果}` の辞書）を採点する最小の例:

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

誤タップありの `flick_repair`（誤タップを直す問題）は、`input` にそのまま変換した結果（End-to-End／Converter-only）と、`clean_input` から変換した結果（補正レイヤーの評価）を分けて採点します。層別・カテゴリ別の集計方法は `scripts/build_results_v1_1000.py` と `docs/ime-bench-v1-eval-report.md` §2 を見てください。

## ドキュメント

- [`docs/ime-bench-v1-spec.md`](docs/ime-bench-v1-spec.md) — 仕様書（目的・カテゴリ配分・作問ルール・12キーフリック誤タップ仕様・JSONL の項目・採点ルール・ライセンス・acceptable の決め方）
- [`docs/ime-bench-v1-validation-report.md`](docs/ime-bench-v1-validation-report.md) — 検証レポート（件数・自動検証・読み対応・重複チェック）
- [`docs/ime-bench-v1-eval-report.md`](docs/ime-bench-v1-eval-report.md) — 24評価行の実測レポート（手法・全行の結果・層別・AJIMEE との比較）
- [`docs/ime-bench-v1-eval-results.csv`](docs/ime-bench-v1-eval-results.csv) / [`docs/ime-bench-v1-eval-breakdowns.csv`](docs/ime-bench-v1-eval-breakdowns.csv) — 実測結果の CSV
- [`docs/ime-bench-v1-eval-summary.json`](docs/ime-bench-v1-eval-summary.json) — 実測結果の集計 JSON
- [`docs/ime-bench-v1-overlap-report.json`](docs/ime-bench-v1-overlap-report.json) — 重複チェックの全量

> ドキュメント本文中の `work/...` は執筆時の作業ディレクトリからの相対パス表記です。このリポジトリでは `work/` を外した `docs/...`・`data/...`・`scripts/...` の構成にしています。

## 公開先

- GitHub: https://github.com/so-5699/japanese-flick-kanakanji-benchmark
- Hugging Face Dataset: https://huggingface.co/datasets/so-5699/japanese-flick-kanakanji-benchmark
