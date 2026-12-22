---
language:
  - ja
license: cc-by-4.0
pretty_name: 日本語かな漢字変換ベンチマーク v1.0
tags:
  - japanese
  - ime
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
---

# 日本語かな漢字変換ベンチマーク v1.0

リポジトリ: `so-5699/japanese-kanakanji-benchmark`

スマートフォン向けの軽量な日本語かな漢字変換モデルを対象とした、自己採点用のベンチマークです。全角カタカナで入力した読みを、文脈を含めて正しい日本語（漢字かな交じり）に変換できるかを評価します。通常入力の1,000問を収録しています。

## 問題セットの構成

- 通常入力（`track: clean`）の1,000問で構成されています。
- 入力（`input`）はすべて全角カタカナの読みで、左文脈（`left_context`）と右文脈（`right_context`）の情報を持ちます。
- 問題IDは `ime-bench-v1-c-0001`〜`c-1000` です（既存850問 `c-0001`〜`c-0850` ＋ 新規150問 `c-0851`〜`c-1000`）。
- 例文・読み・正解・許容表記・禁止表記・タグ・難易度・文脈は、すべてこのプロジェクトで書き下ろしたものです（詳細は[「ライセンスと出典」](#ライセンスと出典)を参照）。

### 評価指標と採点ルール

- かな漢字変換の正解率を評価します。主な指標は、1回の出力で正解に一致した割合（Acc@1）と、文字単位の誤り率（MinCER：正解との文字のずれを正解の文字数で割った値で、小さいほど良い）です。
- Acc@1 は、出力の前後の空白と改行だけを整えたうえで、正解（`expected`）または許容表記（`acceptable`）と完全に一致したかを判定します（この厳しめの判定を strict Acc@1 と呼びます）。
- 全角数字と半角数字の違いだけを吸収して判定する width Acc@1 も併記しています。
- 禁止表記（`forbidden`）に1つでも当てはまった出力は不正解と判定します。

## 実測結果のまとめ（2026-12-22 時点）

スマートフォン向けの軽量モデルを中心に、30モデル（30評価行）を実測しました。2026-12-22 に軽量〜中量7モデル（`genmai-90M`、`Hoshiyomi-zenz-v3.2-small_v6`、`mio-zenz-v1-small`、`zenzai-plus-base`、`daifuku-prototype-v1 (ctx256 IQ4_XS)`、`jinen-v2-small-karukan (r18)`、`jinen-v1-small`）を追加しています。推論は各モデルの推奨構成で行い、基本は貪欲法（greedy decoding）、`genmai-90M` のみ推奨のビーム探索（beam=5）です。同日、同じ語・同じ意味の標準的なひらがな/漢字・送り仮名の表記揺れ（たぶん/多分、おいしい/美味しい、けっこう/結構、きれい/綺麗 など）を許容回答に追加し、矛盾する禁止表記を外して全30評価行を再採点しました（モデルの再推論は行わず、予測ログは変更していません）。同音異義語・異字同訓・誤変換・誤った送り仮名・全角半角数字・英字の大小文字は引き続き厳格に判定します。詳細は [`docs/ime-bench-v1-eval-report.md`](docs/ime-bench-v1-eval-report.md) と [`docs/ime-bench-v1-eval-results.csv`](docs/ime-bench-v1-eval-results.csv) を参照してください。

![全30評価行の比較グラフ](docs/ime-bench-v1-1000-comparison.png)

- 通常入力1,000問の正解率（strict Acc@1）：30行の平均 85.78%、範囲 77.80〜90.30%
  - 1位は `zenz-v3.2-small` 90.30%、続いて `ZeroCon Standard v4.2b Q8` 89.60%、`Hoshiyomi-zenz-v3.2-small_v6` 89.60% です。
  - `zenz-v3.5-xsmall` は 87.20%（872/1,000、30行中13位）で、`zenz-v3.2-small` 90.30% と 3.10pt の差があり、`zenz-v3.2-xsmall` 85.00%（19位）を +2.20pt 上回ります。
- 2026-12-22 に追加した7モデル：`Hoshiyomi-zenz-v3.2-small_v6` 89.60%（3位）、`zenzai-plus-base` 87.80%（12位）、`daifuku-prototype-v1 (ctx256 IQ4_XS)` 86.60%（16位）、`genmai-90M` 85.40%（17位）、`jinen-v2-small-karukan (r18)` 85.30%（18位）、`jinen-v1-small` 80.80%（28位）、`mio-zenz-v1-small` 77.80%（30位）。`zenzai-plus-base` はベース版のため、予測が `zenz-v2.5-small` と全1,000問で一致しました。`genmai-90M` はビーム探索（beam=5、40文字超の読みは分割）、`Hoshiyomi-zenz-v3.2-small_v6` は zenz-v3.2形式（右文脈タグ付き）、`mio-zenz-v1-small` は zenz-v3.1形式（文末の `<|endoftext|>` で停止）、`daifuku-prototype-v1 (ctx256 IQ4_XS)` は n_ctx=256、`jinen-v2-small-karukan (r18)` と `jinen-v1-small` は jinen形式（NFKC）で推論しました。
- 既存850問と新規150問の比較（30行平均）
  - 既存850問：86.06%
  - 新規150問：84.18%（既存850問より 1.88pt 低い）
  - 新規150問は、同音異義語（文脈依存）・1文内の同音異義語・長文脈・複数文・複合名詞・誤変換しやすいビジネス／口語／固有表現を中心に、やや難しめ（d1 7 / d2 60 / d3 83）で作問しています。
- 難易度調整：当時の全23モデルが正解していた222問（d2・d3）を、日常・実務で差がつく実用難問（同音異義語の書き分け・ひらがなで書く語・表記ゆれ・長文脈・固有表現など）に入れ替えました。層とカテゴリの構成、総数1,000問は変えずに、難易度調整時点の上位モデルの正解率を 80%前後に調整しました。表記揺れ許容回答の追加・再採点後は、30行平均 85.78%、最上位 `zenz-v3.2-small` 90.30% です。
- 層別の傾向：`long_context` の30行平均が 82.30% で最も低く、続いて `tech_web` 82.97%、`smartphone_short` 84.52% でした。`long_context` の中では複数文の `multi_sentence` が 74.89% です。表記の規範を扱う `orthography` 層は 90.17%（`hiragana_open` 98.93%、`okurigana` 96.51%、`compound_kana` 97.25%）になり、同音異義語・異字同訓を扱う `ijidokun` は 70.83% のまま厳格に残っています。全30行が正解した問題は 485問（48.50%）です。
- 端数処理：パーセンテージと pt の差は、正解数から計算した割合を小数第3位で四捨五入し、小数第2位まで表示しています。

同梱の `scripts/build_results_v1_1000.py` を実行すると、`predictions/` の30ファイルから [`docs/ime-bench-v1-eval-results.csv`](docs/ime-bench-v1-eval-results.csv) と [`docs/ime-bench-v1-eval-breakdowns.csv`](docs/ime-bench-v1-eval-breakdowns.csv) と同一内容の CSV を再生成できます（出力先の既定は `results/`、集計 JSON は `docs/ime-bench-v1-eval-summary.json` と同一内容です）。

## ファイル構成

```text
.
├── README.md                              このファイル（Hugging Face の Dataset Card と共用）
├── LICENSE                                データのライセンス（CC BY 4.0 全文）
├── LICENSE-CODE                           スクリプトのライセンス（MIT）
├── data/
│   ├── ime-bench-v1-1000.jsonl            全1,000問（本体・凍結）
│   └── ime-bench-v1-manifest.json         件数・ハッシュ・検査結果のまとめ
├── docs/
│   ├── ime-bench-v1-spec.md               仕様書（項目の意味・作問ルール・採点ルール・ライセンス）
│   ├── ime-bench-v1-validation-report.md  検証レポート（自動検証・重複チェックの詳細）
│   ├── ime-bench-v1-eval-report.md        30評価行の実測レポート
│   ├── ime-bench-v1-1000-comparison.png   30評価行の比較グラフ
│   ├── ime-bench-v1-eval-results.csv      30評価行の主な指標
│   ├── ime-bench-v1-eval-breakdowns.csv   30評価行の層別の内訳（1,560行）
│   ├── ime-bench-v1-eval-summary.json     評価結果の集計 JSON
│   └── ime-bench-v1-overlap-report.json   外部データとの重複チェックの全量
├── predictions/                           30評価行ぶんの予測ログ（JSON 30ファイル）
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

`ime-bench-v1-1000.jsonl` は凍結済みの本体です（939,224 bytes / SHA-256 `e92df5da0ab6ad6b40f10c9c0c10129ce715813ee8300341685394e54a441e4c`）。改訂履歴は [`docs/ime-bench-v1-spec.md`](docs/ime-bench-v1-spec.md) §11 にあります。2026-12-21 に通常入力1,000問の構成へ整理し、名称を「日本語かな漢字変換ベンチマーク」に統一しました。同日、全1,000問の表記揺れ許容（`acceptable`）を見直し、文脈の自然化修正を20問に施して、該当20問を全23評価行で再推論しました。続いて、c-0857 の文脈・入力・正解を自然な文脈へ修正し、c-0717 の重複表現も修正して、該当2問を全23評価行で再推論しました。さらに、全23モデルが正解していた222問（d2・d3）を実用難問へ入れ替え、該当222問を全23評価行で再推論しました。2026-12-22 には軽量〜中量7モデルを追加して全30評価行としました。続いて同日、表記揺れ許容回答（`acceptable`）の追加（391問・1,279件）と、それに矛盾する禁止表記（`forbidden`）の削除（147問・162件）を行い、予測ログは変えずに全30評価行を再採点しました。

| ファイル | 行数 | バイト数 | SHA-256 |
|---|---:|---:|---|
| `data/ime-bench-v1-1000.jsonl` | 1,000 | 939,224 | `e92df5da0ab6ad6b40f10c9c0c10129ce715813ee8300341685394e54a441e4c` |

- 問題セットは分割せず、全1,000問を1本にまとめています。
- 先頭850問（c-0001〜c-0850）に当たる先頭850行は 776,730 bytes / SHA-256 `384b62db75c651d4ce1bd3e461a6da06866d545da310e41c1de7393d64b4d1e9` です（2026-12-22 の表記揺れ許容回答追加を反映）。

### 各レコードの項目

1行に1問を記録した JSONL 形式です。項目の詳細は [`docs/ime-bench-v1-spec.md`](docs/ime-bench-v1-spec.md) を参照してください。

- `id`：問題ID
- `track`：問題の種類（全問 `clean` = 通常入力）
- `stratum`：場面や問題の層 / `category`：細かい分類
- `input`：入力する読み（全角カタカナ）
- `expected`：正解 / `acceptable`：許容する表記の配列（最大128件） / `forbidden`：含まれると不正解となる禁止表記の配列（部分一致で判定）
- `left_context` / `right_context`：左右の文脈 / `context_type`：文脈の種類（`none` なし / `left` 左のみ / `both` 左右）
- `tags`：難所のタグ / `difficulty`：難易度（1〜3、1がやさしい） / `unit`：文の単位 / `requires_addon_dict`：追加辞書がないと解けない語を含むか
- `expected_action`：その問で求める動作（全問 `convert` = 変換）
- `license`（全1,000問 `CC BY 4.0`） / `source`（全1,000問 `original`） / `provenance` / `annotation`

## 学習データとの重複チェック

テスト問題がモデルの学習データに含まれていると、実力以上に高いスコアが出てしまいます。本ベンチマークは「学習データとの重複はゼロ」とまでは言い切れません。

全1,000問が書き下ろしであることを確認するため、2026-12-21 に手元の外部データ 33ファイル（延べ 285,333件）と照合し、2026-12-22 の表記揺れ許容回答の追加後に再照合しました。比較したのは、正規化したうえでの完全一致（文全体・正解や許容表記・入力の読み）と、12文字の連続一致（12-gram）の有無です。

- 新規150問（c-0851〜c-1000）の完全一致・12-gram 一致は 0件です。
- 全1,000問でも、文全体の流用は 0件です。完全一致・12-gram 一致は、定型の挨拶やビジネス表現、よくある言い回しの重なりに限られ、ID範囲は既存850問（c-0001〜c-0850）のものだけです。最長の共通部分は表記で17文字、読みで15文字でした。該当する ID や内容は [`docs/ime-bench-v1-validation-report.md`](docs/ime-bench-v1-validation-report.md) の §5 と [`docs/ime-bench-v1-overlap-report.json`](docs/ime-bench-v1-overlap-report.json) を参照してください。
- 照合した33ファイルの内訳（延べ件数）：AJIMEE-Bench (JWTD_v2) 5ファイル・1,456件／ZeroConvert-IME 13ファイル・2,599件／`so-5699/japanese-flick-typo-correction-benchmark` 1ファイル・1,847件（照合時点の1,847問版）／so-5699 の既存公開データセット群 13ファイル・30,417件／Tatoeba 日本語文 1ファイル・249,014件。
- 未照合の外部データ（重要）：以下のデータは手元になく、照合できていません。
  - 日本語 Wikipedia ダンプ
  - `zenz-v2.5-dataset`（train_wikipedia / train_llm-jp-corpus-v3）
  - `llm-jp-corpus`
- そのため、本データセットがこれらのデータと重複しないことは保証できず、「学習データとの重複はゼロ」とは言えません。学習データとの重複を厳密に避けたい場合は、利用者がこれらのデータとも追加で照合してください。

## ライセンスと出典

- データセット（本番1,000問）：[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)（SPDX: `CC-BY-4.0`、全文は [`LICENSE`](LICENSE)）。出典とライセンスを示し、変更の有無を明記すれば、再利用・改変・再配布できます。全レコードの `license` フィールドと `manifest.json` の `license` も `CC BY 4.0` です。
- 同梱スクリプト（`scripts/`・`tests/`）：MIT（[`LICENSE-CODE`](LICENSE-CODE)）。データ本体の CC BY 4.0 とは別のライセンスです。

### 書き下ろした部分

全1,000問の例文、読み（`input`）、`expected`、`acceptable`、`forbidden`、タグ付け、`difficulty`、`unit`、左右の文脈、許容解の決め方、検証手順は、すべてこのプロジェクトで書き下ろしたものです。第三者の文章や既存ベンチマークの問題文を抜き出したり、改変・翻訳したりしたものではありません。

### 参考にした先行ベンチマークと取り入れ方

| 参考にしたもの | ライセンス | 参考・継承したこと | 本データセットに入れたか |
|---|---|---|---|
| AJIMEE-Bench（`JWTD_v2` v1=200問／v2=628問） | JWTD 由来データ: CC BY-SA 3.0 ／ 独自ドメイン項目: CC0 1.0 ／ 評価コード・スクリプト: CC0 1.0 | タグ語彙の一部（`homophone` / `context-dependent` / `orthographic-variant` / `functional-word` / `proper-noun` / `unpredictable-name` / `colloquial-form` / `number-notation`）、評価の観点（MinCER・accuracy@1 など）、許容解を並べるという設計 | 問題文・データは使っていない（ライセンス継承なし）。指標の定義は互換 |
| ZeroConvert-IME（`g0083/ZeroConvert-IME`） | 独自部分: All Rights Reserved（個人利用のみ、再配布不許諾）／ベンチマークデータの再配布ライセンスは不明記 | ベンチのカテゴリ構成・実 IME を想定した評価の観点、比較対象の参考値 | データは使っていない（重複チェックのみ実施） |
| 日本語 Wikipedia ダンプ／`zenz-v2.5-dataset`／`llm-jp-corpus` など | 各出典のライセンス | 重複チェックの照合対象 | 不使用。手元にないものは照合できていない（前述） |

- その他：Tatoeba 日本語文（CC BY 2.0 FR）と so-5699 の既存公開データセット群（異字同訓・同音異義語・同形異音語・熟字訓・助数詞・話し言葉・関西弁・地名など）は、重複チェックの照合にだけ使っており、本データセットの例文には使っていません。
- 詳しい対応表・出典 URL・適用ライセンスは [`docs/ime-bench-v1-spec.md`](docs/ime-bench-v1-spec.md) §7 と `data/ime-bench-v1-manifest.json` の `license_scope` を参照してください。

## 採点スクリプトの使い方

必要な環境：Python 3.10 以上。`scripts/build_results_v1_1000.py` だけ `numpy` を使います（`pip install numpy`）。単体テストと `scripts/validate_dataset.py` は標準ライブラリだけで動作します。

リポジトリのルートで実行します。

```bash
# 1. データの検証（ハッシュ・件数・項目の整合・文字種・読みの整合など）
python3 scripts/validate_dataset.py

# 2. 単体テスト（採点ロジックの境界値、データ検証、再採点と評価 CSV の一致）
python3 -m unittest discover -s tests -v

# 3. 予測ログ30ファイルの再採点（results/ に CSV と集計 JSON を出力）
python3 scripts/build_results_v1_1000.py
```

`scripts/build_results_v1_1000.py` は既定で `data/ime-bench-v1-1000.jsonl` と `predictions/*.json` を読み込み、`results/` に次のファイルを書き出します。

- `results/ime-bench-v1-eval-results.csv`（同梱の `docs/ime-bench-v1-eval-results.csv` と同じ内容）
- `results/ime-bench-v1-eval-breakdowns.csv`（同梱の `docs/ime-bench-v1-eval-breakdowns.csv` と同じ内容）
- `results/summary_v1_1000.json`（同梱の `docs/ime-bench-v1-eval-summary.json` と同じ内容）

入出力のパスは環境変数 `IME_BENCH_DATA` / `IME_BENCH_PRED_DIR` / `IME_BENCH_OUT_DIR` で変更できます。

### 採点の決まりごと（`scripts/score.py`）

仕様書の第6章に準拠しています。

- clean 正規化：`\r`・`\n` を除き、前後の空白（全角スペースを含む）を取り除く
- width 正規化：clean 正規化のあと、全角の英数字・記号（U+FF01〜U+FF5E）を半角に変換する（NFKC は使わない）
- 判定順：`forbidden` の部分一致を最優先（一致した場合は不正解）→ `expected` と完全一致 → `acceptable` と完全一致 → いずれにも一致しなければ不正解
- 主な指標：strict Acc@1（clean 正規化）。width 正規化の Acc@1、MinCER、corpus CER、forbidden に該当した割合も算出する

自分で用意した予測（`{問題ID: 変換結果}` の辞書）を採点する最小の例：

```python
import json, sys
sys.path.insert(0, "scripts")
from score import judge, aggregate

items = [json.loads(line) for line in open("data/ime-bench-v1-1000.jsonl", encoding="utf-8")]
hyps = {it["id"]: "テスト用の予測文字列" for it in items}  # 自分の予測に差し替え
results = [judge(it, hyps[it["id"]], mode="clean") for it in items]
print(aggregate(results))  # {"n": 1000, "acc@1": ..., "mincer": ..., ...}
```

層別・カテゴリ別の集計方法は `scripts/build_results_v1_1000.py` と `docs/ime-bench-v1-eval-report.md` を参照してください。

## ドキュメント

- [`docs/ime-bench-v1-spec.md`](docs/ime-bench-v1-spec.md) — 仕様書（目的・カテゴリ配分・作問ルール・JSONL の項目・採点ルール・ライセンス・acceptable の決め方）
- [`docs/ime-bench-v1-validation-report.md`](docs/ime-bench-v1-validation-report.md) — 検証レポート（件数・自動検証・読み対応・重複チェック）
- [`docs/ime-bench-v1-eval-report.md`](docs/ime-bench-v1-eval-report.md) — 30評価行の実測レポート（手法・全行の結果・層別・AJIMEE との比較）
- [`docs/ime-bench-v1-1000-comparison.png`](docs/ime-bench-v1-1000-comparison.png) — 全30評価行の正解率（strict Acc@1）の比較グラフ
- [`docs/ime-bench-v1-eval-results.csv`](docs/ime-bench-v1-eval-results.csv) / [`docs/ime-bench-v1-eval-breakdowns.csv`](docs/ime-bench-v1-eval-breakdowns.csv) — 実測結果の CSV
- [`docs/ime-bench-v1-eval-summary.json`](docs/ime-bench-v1-eval-summary.json) — 実測結果の集計 JSON
- [`docs/ime-bench-v1-overlap-report.json`](docs/ime-bench-v1-overlap-report.json) — 重複チェックの全量

> ドキュメント本文中の `work/...` は、執筆時の作業ディレクトリからの相対パス表記です。本リポジトリでは `work/` を除いた `docs/...`・`data/...`・`scripts/...` の構成としています。

## 公開先

- GitHub: https://github.com/so-5699/japanese-kanakanji-benchmark
- Hugging Face Dataset: https://huggingface.co/datasets/so-5699/japanese-kanakanji-benchmark
