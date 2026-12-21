# 日本語フリック入力 かな漢字変換ベンチマーク v1 本番1,000問 検証レポート

- 名称: **日本語フリック入力 かな漢字変換ベンチマーク**（英語名・リポジトリ名: `japanese-flick-kanakanji-benchmark`、公開予定: `so-5699/japanese-flick-kanakanji-benchmark`）
- ID 体系: 問題ID・ファイル名は凍結時の ID 体系 `ime-bench-v1-*` を維持する（問題ID: `ime-bench-v1-c-0001`〜`c-0850` / `ime-bench-v1-f-0001`〜`f-0150`、ファイル名: `ime-bench-v1-*.jsonl`）。名称の変更ではデータ本体・ID・SHA-256 を変更していない。2026-12-19 の最終公開監査指摘 A 対応でレコード内 `license` フィールドのみ `CC BY 4.0` に統一し、SHA-256 を再発行した（ID・件数・split・採点対象は不変）。2026-12-19 の最終監査フォローで3問（`ime-bench-v1-c-0392`・`c-0395`・`c-0475`）の `input`／`expected` を修正し、3ファイルの SHA-256 を再発行した（ID・件数・split は不変、`input`／`expected`／`acceptable` は上記3問のみ変更）。さらに同日の最終監査フォローで `ime-bench-v1-c-0502` を差し替え（`input`／`expected`／`acceptable`）、表記ゆれ辞書から読み違い2ペアを削除して3ファイルの SHA-256 を再発行した（ID・件数・split は不変、変更は `c-0502` のみ）。
- 作成日: 2026-12-19（JST）
- 対象: `work/ime-bench-v1-1000.jsonl`（Clean 850 ＋ Flick Typo 150）
- 構成ファイル: `work/ime-bench-v1-clean-850.jsonl`（850行）／`work/ime-bench-v1-flick-150.jsonl`（150行）
- 仕様: `work/ime-bench-v1-spec.md`（Clean 850 / Flick 150 配分に更新済み）
- 生成・検証スクリプト一式: `work/ime-bench-v1-build/`（`build_partial.py`, `audit_fixes.py`, `reading_check.py`, `v1lib.py`, `data_*.py`, `make_manifest_report.py`, `overlap_check.py`）
- 監査対応: 2026-12-19 監査レポート全指摘を `audit_fixes.py` に集約して一括適用。さらに同日の再監査レポートの残存指摘（Critical・Major・Minor）と「ください／下さい」両方許容・GA4（c-0353=`ジーエーフォー`）を反映。最終再監査の残存 Minor（f-0040）・任意3件（c-0726/0718/0739）を反映し、c-0359 は GA4 差し替え前の元問題（QRコード）へ戻して最終確定（全自動検証エラー0件、split は凍結維持）
- 最終確認指摘 2〜5 対応（2026-12-19）: 公開位置づけ（全1,000問を正解ラベル付きでオープン公開・自己採点用）を §0 に明記し、ライセンスを **CC BY 4.0** に統一して出典・継承境界を整理した。外部コーパス・先行ベンチとの重複検査を実施して §5 に追記。数値・モデル表記は「23評価行」に統一。
- 追記（2026-12-21 zenz-v3.5-xsmall 追加・24評価行化）: `Miwa-Keita/zenz-v3.5-xsmall` を24評価行目として実測し、評価レポート・CSV・`summary_v1_1000.json` を24行で再集計した（詳細は仕様書 §11.7）。データ本体・件数・split・SHA-256 は変更していない。
- 名称統一（2026-12-19）: 公開用の正式名称を **日本語フリック入力 かな漢字変換ベンチマーク**（英語名・リポジトリ名 `japanese-flick-kanakanji-benchmark`、公開予定 `so-5699/japanese-flick-kanakanji-benchmark`）に統一（旧称「IMEベンチマーク」）。データ本体・問題ID（`ime-bench-v1-*`）・SHA-256 は変更していない。
- 最終公開監査指摘 A〜D 対応（2026-12-19）: 全1,000問のレコード内 `license` フィールドを **`CC BY 4.0`** に統一（生成スクリプトの旧 `CC0-1.0` 出力も修正）し、3ファイルの bytes・SHA-256・MD5 を再発行して manifest・仕様書・検証レポート・評価レポートの旧ハッシュを差し替えた（`input` / `expected` / `acceptable` / `forbidden` / `split` 等は不変、23評価行の再推論不要）。評価レポートのパーセンテージ（%）・`pt` 差分を、生の正解件数に基づく比率から小数第3位を四捨五入（ROUND_HALF_UP）した小数第2位に統一（評価レポート冒頭・仕様書§6.5）。`acceptable` 件数表現を「`expected` 含め8通り（`acceptable` 7件）」に統一。継承元 `so-5699/japanese-flick-typo-correction-benchmark` の件数表記を「重複検査時点で参照した 1,847問版〔2026-12-17 凍結〕、現行公開版は仕様修正後の 1,800問」と明確化した。
- 最終監査フォロー c-0502差し替え・読み違い2ペア削除（2026-12-19）: 最終監査の残り1件。`ime-bench-v1-c-0502` を `input`=`タキレンタロウノコウジョウノツキヲレンシュウスル`、`expected`=`滝廉太郎の荒城の月を練習する`、`acceptable`=[] に差し替え（`split: dev`、`stratum: proper_noun`、`category: unpredictable_name`、`context_type: left`、`left_context: 音楽の授業で、`、`tags: ["unpredictable-name", "proper-noun", "addon-dictionary"]`、`difficulty: 3`、`requires_addon_dict: true`、`license: CC BY 4.0` は維持）。あわせて仕様書 §3.3 の表記ゆれ辞書から読み違いの2ペア（`ベートーベン`／`ベートーヴェン`、`ジェネレーティブ`／`ジェネレイティブ`）を削除した。生成元 `data_proper.py`・`audit_fixes.py` を同期し、`build_partial.py --save` で3つの JSONL を再生成（変更は c-0502 のみ、`split` 600/400 不変）。全自動検証・重複検査はエラー0件・流用0件。該当1問のみ全23評価行で再推論し、全1,000問を再採点して評価レポート・CSV・`summary_v1_1000.json` を更新した。`acceptable` 付与は 247問（空 753問）→ **246問（空 754問）**。
- 最終監査フォロー 3問修正（2026-12-19）: 最終監査で指摘された3問を修正した。`ime-bench-v1-c-0392` は `input` を `コベツニテストヲサイシッコウスル`→`コベツニテストヲサイジッコウスル`、`ime-bench-v1-c-0395` は `input` を `カエリチノタイプヲメイカクニスル`→`カエリチノカタヲメイカクニスル`、`ime-bench-v1-c-0475` は `input`/`expected` を `セイセイエーアイヲベンキョウスル`/`生成AIを勉強する` に差し替え（`acceptable` は空、その他属性・`split` 維持）。生成元 `data_tech.py`・`data_proper.py`・`audit_fixes.py`・`reading_check.py` を同期し、`build_partial.py --save` で3つの JSONL を再生成。`v1lib.validate_common`・`validate_strengthened`・`reading_check` の全自動検証と `overlap_check.py` はエラー0件・流用0件。該当3問のみ全23評価行で再推論し、全1,000問を再採点して評価レポート・CSV・`summary_v1_1000.json` を更新した（`split` 600/400 不変）。

## この文書で使う用語

- **通常入力850問（Clean Track）**: 誤タップのない正しい読みを変換する問題。`track: clean`。
- **誤タップあり150問（Flick Typo Track）**: フリック入力の誤タップが混じった読みを扱う問題。`track: flick_typo`。
  - **誤タップを直す問題（`flick_repair`）**: 112問。誤った読みを元の正しい読みに戻せるかを見る。
  - **誤補正チェック（正しい入力を書き換えない問題、`flick_preserve`）**: 38問。正しい入力を余計に書き換えずにそのまま変換できるかを見る。
- **dev / test（split）**: 問題の分かれ方。`dev` は開発・調整用の600問、`test` は評価用の400問。
- **End-to-End**: タイポ補正とかな漢字変換をまとめて1回で行う方式。
- **Converter-only**: タイポ補正をかけず、変換器だけを通す方式。
- **strict Acc@1**: 出力の前後の空白と改行だけを整えてから、正解（`expected`）または許容表記（`acceptable`）と完全に一致したかを数えた正解率。
- **MinCER**: 正解との文字単位の編集距離を正解の文字数で割った値（正解候補との最小値）。小さいほど良い。
- **学習データとの重複**: テスト問題がモデルの学習データに混ざり、実力以上に点数が高く出ること。
- **正解付きオープン公開（自己採点用）**: 正解を含めて全問公開しており、隠したテストセットで実力を測るものではないこと。
- **12-gram**: 12文字続きの並び。既存データとの重複を見つけるために使う。

## 0. 公開位置づけ・ライセンス・出典境界（最終確認指摘 2-a・3 対応）

- **公開位置づけ（正解付きオープン公開・自己採点用）**: 本ベンチマーク v1.0 は、`test` 400問を含む**全1,000問を正解ラベル（`expected` / `acceptable` / `forbidden`）付きでオープン公開する自己採点用ベンチマーク**であり、隠したテストセットで実力を測る**ものではない**。全問が公開情報として誰でも利用できる。
- **推奨運用**: `dev` 600問（Clean 510 / Flick 90）＝開発・調整用、`test` 400問（Clean 340 / Flick 60）＝最終比較用。`test` 400問でのパラメータ調整・プロンプト調整は避け、最終ベースラインの報告に使う（開発・調整は `dev` 600問で行う）。隠したテストセットでの評価が必要な場合は v2 用の非公開セットを別途用意する。
- **ライセンス**: 本データセット（本番1,000問＋サンプル100問）の公開ライセンスは **CC BY 4.0**（SPDX: `CC-BY-4.0`、https://creativecommons.org/licenses/by/4.0/ ）。出典表示とライセンス明示の下で再利用・改変・再配布できる。全レコードの `source` は `original`、全1,000問のレコード内 `license` フィールドも `CC BY 4.0` に統一済み、`counts.license_public` は全1,000問が CC BY 4.0。
- **出典・継承境界（要旨）**:
  - **独自作成分**: 全1,000問の例文・読み（`input` / `clean_input`）・`expected`・`acceptable`・`forbidden`・各問のタグ付け・`difficulty`・`unit`・文脈・`split`・フリック誤タップ設計（位置・文字・キー・方向・修飾）・許容解策定ルール・検証スクリプト。すべて本プロジェクトの書き下ろし。
  - **継承した部分**: `typo.error_type` のフリック誤り型分類のうち 11コード（`same_key_direction`, `adjacent_key_same_direction`, `adjacent_key_tap`, `direction_to_center`, `modifier_omission_dakuten`, `modifier_omission_small`, `deletion_sokuon`, `transposition`, `insertion_double`, `deletion`, `two_errors`）は、so-5699 が公開する `so-5699/japanese-flick-typo-correction-benchmark`（データ: **CC BY 4.0** / コード: Apache-2.0。重複検査時点で参照したのは 1,847問版〔2026-12-17 凍結〕、現行公開版は仕様修正後の 1,800問）の分類を継承（分類名・枠組みのみ。問題文・読み・正解・許容解は不使用）。本ベンチ向けに `modifier_mismatch`・`prolonged`・`nasal` を追加し、`modifier_extra` は採用しない。
  - **参照のみ（データ不使用）**: AJIMEE-Bench（JWTD_v2: JWTD 由来データ CC BY-SA 3.0、独自ドメイン項目 CC0 1.0、評価コード CC0 1.0）からタグ語彙の一部・評価観点（MinCER 等）・dev/test 構成の着想。ZeroConvert-IME（独自部分 All Rights Reserved、ベンチデータの再配布ライセンスは不明記）はカテゴリ構成・評価観点の着想と比較参考のみ。Tatoeba 日本語文（CC BY 2.0 FR）とso-5699 の既存公開データセット群は重複検査の照合対象のみ。
  - 詳細な対応表・出典 URL・適用ライセンスは `work/ime-bench-v1-spec.md` §7.1、manifest の `license_scope` を参照。
- **レコード内 `license` フィールド（2026-12-19 最終公開監査指摘 A 対応）**: 凍結 JSONL（`ime-bench-v1-1000.jsonl`・`ime-bench-v1-clean-850.jsonl`・`ime-bench-v1-flick-150.jsonl`）の全1,000問のレコード内 `license` フィールドを **`CC BY 4.0`** に統一した（生成スクリプト `v1lib.py` の旧 `CC0-1.0` 出力も修正済み）。`input` / `expected` / `acceptable` / `forbidden` / `split` 等の採点対象・問題内容は変更しておらず、23評価行の再推論は不要。この変更に伴い3ファイルの bytes・SHA-256・MD5 を再発行し、本レポート§4・manifest・仕様書・評価レポートの記載を新しい値に差し替えた。

## 1. 結論サマリー

| 検証項目 | 結果 |
|---|---|
| 総数・行数 | 1,000問（Clean 850 ＋ Flick 150）— 一致 |
| スキーマ・必須フィールド・enum・文脈長・禁止語・許容解の自動検証 | エラー **0件**（0） |
| 読み対応（`input`/`clean_input` ↔ `expected`・`acceptable`、SudachiPy 全1,000問） | 不一致 **0件**（0） |
| 12キーフリック物理整合（14誤り型・メタデータ・差分） | エラー **0件** |
| 入力文字種（全1,000問の `input`・Flick `clean_input` が全角カタカナのみ／ひらがな・漢字・英字・数字混入） | 違反 **0件**（0） |
| Flick 単一要素変化（`two_errors` 以外でキー・方向・修飾の同時変化なし） | 違反 **0件**（0） |
| `expected`/`acceptable`/`forbidden` の整合（`expected` 自体の禁止・矛盾なし） | 違反 **0件**（0） |
| `long_context` 170問の文脈長 60〜150文字・`unit`/`category` 整合 | 違反 **0件**（0、60文字以上 **170/170問＝100.00%**、最短60・最長89文字） |
| `same_key_direction` の180度真逆（左↔右・上↔下） | **0件**（90度隣接方向のみ） |
| `modifier_extra`（プラス動作） | **0件** |
| Flick Typo Track の固有名詞・追加辞書依存（`requires_addon_dict: true`） | **0件**（全150問 `false`） |
| 1,000問内の重複（入力文字列・正解文字列・入力＋文脈・全文） | **0件** |
| `double-homophone`（同音異義語の書き分け問題） | **20問** |
| `acceptable` 付与（表記ゆれ辞書の機械適用後） | 付与 246問／空 754問 |
| 文脈長 | 左 最大60文字（上限64）／右 最大15文字（上限32） |
| 外部コーパス・先行ベンチとの重複検査（§5） | 完全一致: full **9問**・target **19問**・input **10問**／文字12-gram: surface **41問**・reading **19問**（すべて短い定型句・一般表現。文全体の流用なし。詳細 §5） |

## 2. 件数一致

### 2.1 トラック・層

| track | stratum | 問数 |
|---|---|---:|
| clean | `smartphone_short` | 170 |
| clean | `spoken` | 85 |
| clean | `business` | 85 |
| clean | `tech_web` | 85 |
| clean | `proper_noun` | 85 |
| clean | `numeric_units` | 85 |
| clean | `orthography` | 85 |
| clean | `long_context` | 170 |
| flick_typo | `flick_repair` | 112 |
| flick_typo | `flick_preserve` | 38 |
| **合計** | | **1000** |

### 2.2 Clean Track 850問 — 場面×細分類

| stratum | 細分類（問数） | 計 |
|---|---|---:|
| `smartphone_short` | `daily_chat` 49 ／ `sns_memo` 43 ／ `over_kanji_hiragana_open` 36 ／ `cold_start_short` 42 | 170 |
| `spoken` | `conversational` 30 ／ `voice_transcription` 30 ／ `contraction` 25 | 85 |
| `business` | `email_greeting` 24 ／ `internal_chat` 24 ／ `honorific_auxiliary` 18 ／ `meeting_schedule` 19 | 85 |
| `tech_web` | `latin_abbrev` 30 ／ `dev_terms` 30 ／ `web_ui_terms` 25 | 85 |
| `proper_noun` | `place_station_facility` 24 ／ `person_work_brand` 24 ／ `latest_terms` 18 ／ `unpredictable_name` 19 | 85 |
| `numeric_units` | `counters` 24 ／ `kanji_vs_arabic` 18 ／ `time_date_price` 24 ／ `unit_symbol` 19 | 85 |
| `orthography` | `hiragana_open` 24 ／ `ijidokun` 24 ／ `okurigana` 18 ／ `compound_kana` 19 | 85 |
| `long_context` | `multi_sentence` 49 ／ `paragraph_bullets` 36 ／ `right_context_boundary` 49 ／ `document_style` 36 | 170 |
| **合計** | | **850** |

### 2.3 Clean Track — 難易度・文脈・split（層別）

| stratum | 問数 | d1 | d2 | d3 | none | left | both | dev | test |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `smartphone_short` | 170 | 36 | 95 | 39 | 79 | 67 | 24 | 102 | 68 |
| `spoken` | 85 | 12 | 52 | 21 | 36 | 37 | 12 | 51 | 34 |
| `business` | 85 | 12 | 52 | 21 | 36 | 37 | 12 | 51 | 34 |
| `tech_web` | 85 | 10 | 54 | 21 | 36 | 37 | 12 | 51 | 34 |
| `proper_noun` | 85 | 10 | 49 | 26 | 40 | 38 | 7 | 51 | 34 |
| `numeric_units` | 85 | 12 | 52 | 21 | 40 | 39 | 6 | 51 | 34 |
| `orthography` | 85 | 17 | 49 | 19 | 39 | 37 | 9 | 51 | 34 |
| `long_context` | 170 | 19 | 129 | 22 | 34 | 48 | 88 | 102 | 68 |
| **合計** | **850** | **128** | **532** | **190** | **340** | **340** | **170** | **510** | **340** |

### 2.4 Flick Typo Track 150問

| 層 | 問数 |
|---|---:|
| `flick_repair` | 112 |
| `flick_preserve` | 38 |

**誤り型（`flick_repair` 112問）**

| error_type | 問数 |
|---|---:|
| `same_key_direction` | 23 |
| `adjacent_key_same_direction` | 15 |
| `adjacent_key_tap` | 13 |
| `direction_to_center` | 5 |
| `modifier_omission_dakuten` | 17 |
| `modifier_mismatch` | 8 |
| `modifier_omission_small` | 9 |
| `prolonged` | 7 |
| `deletion_sokuon` | 3 |
| `nasal` | 3 |
| `transposition` | 4 |
| `insertion_double` | 1 |
| `deletion` | 1 |
| `two_errors` | 3 |
| **合計** | **112** |

**`flick_preserve` 38問の細分類**

| category | 問数 |
|---|---:|
| `homophone_neighbor` | 15 |
| `kana_pattern` | 13 |
| `slang_colloquial` | 10 |

**Flick の場面（`flick_repair`）**

| category | 問数 |
|---|---:|
| `daily_chat` | 31 |
| `business` | 31 |
| `tech_web` | 15 |
| `travel` | 10 |
| `food` | 10 |
| `health` | 10 |
| `school` | 5 |

**Flick の文脈・難易度・split**

| 層 | none | left | both | d1 | d2 | d3 | dev | test |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `flick_repair` | 45 | 56 | 11 | 0 | 80 | 32 | 67 | 45 |
| `flick_preserve` | 15 | 19 | 4 | 13 | 25 | 0 | 23 | 15 |

- `observed_is_common_reading: true` は **22問**（`flick_repair` の19.64%）。
- 変換難所タグ付き（`typo-flick` 以外のタグを持つ）`flick_repair` は **54問**（約半数〜）。
- Flick Typo Track は固有名詞なし・`requires_addon_dict: false` 全問。

### 2.5 タグ件数（延べ）

| tag | 件数 |
|---|---:|
| `homophone` | 355 |
| `right-context-dependent` | 163 |
| `number-notation` | 135 |
| `basic-maintenance` | 128 |
| `typo-flick` | 112 |
| `long-unit` | 107 |
| `context-dependent` | 91 |
| `addon-dictionary` | 90 |
| `proper-noun` | 88 |
| `functional-word` | 76 |
| `orthographic-variant` | 61 |
| `over-kanji` | 55 |
| `latin-alnum` | 52 |
| `colloquial-form` | 42 |
| `clean-preserve` | 38 |
| `unit-symbol` | 31 |
| `double-homophone` | 20 |
| `unpredictable-name` | 19 |
| `slang-abbreviation` | 11 |

### 2.6 その他

- `requires_addon_dict: true` = 90問（すべて Clean）／`false` = 910問。
- `license`: 公開ライセンスは **CC BY 4.0**（全1,000問＋サンプル。§0・仕様書§7.1）。全1,000問のレコード内 `license` フィールドも `CC BY 4.0`（spec §5.1・manifest と統一）。`source`: 全件 `original`。
- `unit`: {'sentence': 812, 'clause': 9, 'bunsetsu': 84, 'paragraph': 95}。
- split: 合計 {'dev': 600, 'test': 400}、Clean {'dev': 510, 'test': 340}、Flick {'test': 60, 'dev': 90}。

## 3. 同音異義語の書き分け問題（`double-homophone`・20問）

同一文・近接文脈内に同じ読みの同音異義語が複数回登場し、前の漢字に引っ張られずに書き分ける必要がある問題。
言葉遊び的な早口言葉は使わず、実際にスマホで打つ自然な文にしている。

| id | stratum | context | input | expected |
|---|---|---|---|---|
| `ime-bench-v1-c-0010` | `smartphone_short` | `none` | アメノヒハアメヲナメナガラアルク | 雨の日は飴をなめながら歩く |
| `ime-bench-v1-c-0035` | `smartphone_short` | `left` | ムシガナクヨルニコドモガナク | 虫が鳴く夜に子どもが泣く |
| `ime-bench-v1-c-0057` | `smartphone_short` | `none` | カゼガツヨイヒハカゼヲヒキヤスイ | 風が強い日は風邪をひきやすい |
| `ime-bench-v1-c-0083` | `smartphone_short` | `left` | ハシノウエデハシヲオトシソウニナッタ | 橋の上で箸を落としそうになった |
| `ime-bench-v1-c-0138` | `smartphone_short` | `none` | センパイニアッテ、ハナシガアウ | 先輩に会って、話が合う |
| `ime-bench-v1-c-0148` | `smartphone_short` | `left` | ドアヲシメテカラ、ネクタイヲシメル | ドアを閉めてから、ネクタイを締める |
| `ime-bench-v1-c-0633` | `orthography` | `left` | カミヲトイテ、エノグヲトク | 髪を解いて、絵の具を溶く |
| `ime-bench-v1-c-0666` | `orthography` | `none` | フクヲキテカラ、カミヲキル | 服を着てから、髪を切る |
| `ime-bench-v1-c-0683` | `long_context` | `none` | キョウハゴゴカラビョウインデミテモラウ。オワッタラ、エイガヲミニイクコトニスル。ソノアトデユックリゴハンヲタベルツモリダ。タノシミダ。 | 今日は午後から病院で診てもらう。終わったら、映画を見に行くことにする。そのあとでゆっくりごはんを食べるつもりだ。楽しみだ。 |
| `ime-bench-v1-c-0684` | `long_context` | `none` | ユウショクニ、サケノツマミニヤイタサケヲタベタ。アブリカタガチョウドヨクテ、トテモオイシカッタ。マタツクリタイトオモッタ。 | 夕食に、酒のつまみに焼いた鮭を食べた。あぶり方がちょうどよくて、とてもおいしかった。また作りたいと思った。 |
| `ime-bench-v1-c-0696` | `long_context` | `left` | クスリガキクトキイテ、ハヤメニネタ。アサハスッキリオキタ。 | 薬が効くと聞いて、早めに寝た。朝はすっきり起きた。 |
| `ime-bench-v1-c-0697` | `long_context` | `left` | リョコウサキデシャシンヲトッテカラ、ソノバデメモヲトルヨウニシテイル。ツギモコノヤリカタニスル。 | 旅行先で写真を撮ってから、その場でメモを取るようにしている。次もこのやり方にする。 |
| `ime-bench-v1-c-0698` | `long_context` | `left` | ニカイノヘヤデ、ニカイメノセツメイヲキク。ヤットリカイデキタ。 | 二階の部屋で、二回目の説明を聞く。やっと理解できた。 |
| `ime-bench-v1-c-0699` | `long_context` | `left` | ハナノニオイデハナガムズムズスル。ハヤクカゼヲナオシタイ。 | 花のにおいで鼻がむずむずする。早く風邪を治したい。 |
| `ime-bench-v1-c-0700` | `long_context` | `left` | ハシノウエデオトシタハシヲヒロウ。ツギハオトサナイヨウニシタイ。 | 橋の上で落とした箸を拾う。次は落とさないようにしたい。 |
| `ime-bench-v1-c-0715` | `long_context` | `both` | アサハハヤクオキテ、エキマデハシルノハハヤイホウダ。キョウモイソイデデカケル。 | 朝は早く起きて、駅まで走るのは速いほうだ。今日も急いで出かける。 |
| `ime-bench-v1-c-0716` | `long_context` | `both` | デンシャガトマッタノデ、エキマエノホテルニトマルコトニシタ。アシタノアサニハカエル。 | 電車が止まったので、駅前のホテルに泊まることにした。明日の朝には帰る。 |
| `ime-bench-v1-c-0717` | `long_context` | `both` | カワノチカクノハタケデ、クダモノノカワヲムイタ。ヒルゴハンノアトダッタ。 | 川の近くの畑で、果物の皮をむいた。昼ごはんのあとだった。 |
| `ime-bench-v1-c-0718` | `long_context` | `both` | クモガハレタラ、クモノスヲハラオウ。ミンナデソウダンシタ。 | 雲が晴れたら、蜘蛛の巣を払おう。みんなで相談した。 |
| `ime-bench-v1-c-0719` | `long_context` | `both` | カベニエヲカケテ、ハガカケタトハナシタ。ケガハタイシタコトナカッタ。 | 壁に絵を掛けて、歯が欠けたと話した。けがは大したことなかった。 |

## 4. 検証方法と根拠

1. **スキーマ・制約検証（`v1lib.validate_common` / `validate_flick_physical`）**
   - 必須フィールド・型・enum（track/stratum/category/context_type/unit/difficulty/tags/split）、ID一意性、入力・正解の重複、文脈条件と左右文脈の整合、左右文脈長（64/32文字）、`acceptable` ≤8（独立な揺れの組み合わせ閉包を登録、2026-12-19 再監査で4→8に拡張）・重複なし、`forbidden` 2文字以上・正解/許容解の部分文字列でないこと、`addon-dictionary` タグと `requires_addon_dict` の一致、d1 と `basic-maintenance` タグの一致。
   - Flick は12キー配列（`v1lib.KEYS`/`KANA_INFO`）から `typo` のキー・方向・修飾・位置を全件再計算し、`input` が `clean_input` に誤りイベントを適用した文字列と完全一致することを確認。`two_errors` は `second_error` と2箇所の物理整合を確認。
   - `same_key_direction` は同一キー内で方向が異なり、`{left,right}`・`{up,down}` の180度真逆を含まないことを明示的に検査。
2. **読み対応検証（`reading_check.check_reading`、SudachiPy Tokenizer SplitMode.C）**
   - 全角カタカナ入力（`input`/`clean_input`）をひらがなへ写してから、`expected`（および `acceptable` 各要素）を SudachiPy で形態素解析した読みと完全一致することを全1,000問で確認。助数詞の連濁・音便（6本→ろっぽん、3階→さんがい、10%→じゅっぱーせんと 等）、小数・時刻・年月日、英字略語は明示的な読みテーブルで補完。
3. **強化検証（2026-12-19 監査対応・`v1lib.validate_strengthened`）**
   - 入力文字種: 全1,000問の `input`（Flick は `clean_input` も）が全角カタカナ（U+30A1〜U+30F6）・長音符「ー」・許諾記号（、。？！：・）のみ。ひらがな・漢字・英数字の混入0件。
   - Flick 単一要素変化: `two_errors` 以外で、キー/方向系の誤り型は修飾が変わらず、修飾系の誤り型はキー・方向が変わらないことを検査（複合誤り0件）。`two_errors` の副イベントも同じ基準で検査。
   - `expected`/`acceptable`/`forbidden` の整合: `expected` が `forbidden` に含まれない・`forbidden` が `expected`/`acceptable` の部分文字列でない・`acceptable` と `forbidden` が矛盾しない・重複がないことを検査。
   - `long_context`: 全170問で `left_context + input + right_context` が60〜150文字。`unit` は `multi_sentence`/`paragraph_bullets` = `paragraph`、`right_context_boundary` は原則 `bunsetsu`（右文脈のない完結文3問は `sentence`）、`document_style` は実体規則（複数文=`paragraph`・断片/件名/名詞句=`bunsetsu`・単文/見出し=`sentence`）で検査。
4. **ハード制約の目視・スクリプト再確認**
   - `modifier_extra` は14誤り型に含まれず、修飾なし→修飾ありの遷移は `two_errors` を含め不変（0件）。
   - Flick 150問の `expected` に固有名詞・追加辞書依存語なし（`proper-noun`/`unpredictable-name`/`addon-dictionary` タグ 0件、`requires_addon_dict: false`）。
   - 1,000問内で入力文字列・正解文字列・（track, input, 左右文脈）・全文の完全重複は 0件。
   - 右文脈はすべて文末・句読点で終わる形（「。」「？」等）に統一。左文脈は文頭・句読点直後から開始。
5. **成果物ハッシュ（`work/ime-bench-v1-manifest.json` にも記録）**

| file | lines | bytes | SHA-256 | MD5 |
|---|---:|---:|---|---|
| `ime-bench-v1-clean-850.jsonl` | 850 | 660536 | `527080b9a60e543b39eb586e29dc5f7725b875a12e0b6124ae4a66327481e9bc` | `3862d1dee1d4b37d72b5929aaf8c6b0b` |
| `ime-bench-v1-flick-150.jsonl` | 150 | 168722 | `28aee828ed149f90b673b9a1cc40fccb7b430e35a22358313d728945bcd0618a` | `42a8e8dda93ed94732cb7f734133592e` |
| `ime-bench-v1-1000.jsonl` | 1000 | 829258 | `28e4e4d6ff1ddde580af08ed8e1eac71d35c8386f1f2ae805c61dc965ab23f41` | `52be9c1eb674247f5d81a2cb37c80b0e` |

## 5. 外部コーパス・先行ベンチとの重複検査（2026-12-19 実施・最終確認指摘 2-b 対応）

- 対象: `work/ime-bench-v1-1000.jsonl` 全1,000問。照合した文字列は `full` = `left_context + expected + right_context`、`target` = `expected` / `acceptable`、`input` = `input` / `clean_input`（読み）。
- スクリプト: `work/ime-bench-v1-build/overlap_check.py`（再実行可能）。全量の結果は `work/ime-bench-v1-overlap-report.json`、要約は `work/ime-bench-v1-manifest.json` の `overlap_check` に記録。
- 正規化: 表記 = **NFKC + 空白（全角スペース含む）除去**、読み = 上記に加えて**ひらがな→全角カタカナ統一**。この正規化後の**完全一致**と**文字 12-gram**（仕様§7.2 の 12-gram／15文字窓のうち厳しい方）の重複を検査した。

### 5.1 検査対象ファイル・件数

| グループ | ファイル | 件数 |
|---|---|---:|
| AJIMEE-Bench (JWTD_v2) | `ime-bench-src/AJIMEE-Bench/JWTD_v2/v2/evaluation_items.json` | 628 |
| AJIMEE-Bench (JWTD_v2) | `ime-bench-src/AJIMEE-Bench/JWTD_v2/v1/evaluation_items.json` | 200 |
| AJIMEE-Bench (JWTD_v2) | `ime-bench-src/AJIMEE-Bench/JWTD_v2/v2/dev.json` | 298 |
| AJIMEE-Bench (JWTD_v2) | `ime-bench-src/AJIMEE-Bench/JWTD_v2/v2/test.json` | 130 |
| AJIMEE-Bench (JWTD_v2) | `ime-bench-src/AJIMEE-Bench/JWTD_v2/v2/legacy_v1.json` | 200 |
| ZeroConvert-IME | `ime-bench-src/ZeroConvert-IME/benchmarks/common/conversion.jsonl` | 840 |
| ZeroConvert-IME | `ime-bench-src/ZeroConvert-IME/benchmarks/common/typo.jsonl` | 450 |
| ZeroConvert-IME | `ime-bench-src/ZeroConvert-IME/benchmarks/common/predictive.jsonl` | 30 |
| ZeroConvert-IME | `ime-bench-src/ZeroConvert-IME/benchmarks/common/parity_cases.jsonl` | 20 |
| ZeroConvert-IME | `ime-bench-src/ZeroConvert-IME/benchmarks/research/predictive_testset.jsonl` | 30 |
| ZeroConvert-IME | `ime-bench-src/ZeroConvert-IME/benchmarks/research/typo_testset.jsonl` | 35 |
| ZeroConvert-IME | `ime-bench-src/ZeroConvert-IME/benchmarks/keyboard-correction/flick_12key_cases.jsonl` | 54 |
| ZeroConvert-IME | `ime-bench-src/ZeroConvert-IME/data/kana_kanji_hard_context_testset.jsonl` | 250 |
| ZeroConvert-IME | `ime-bench-src/ZeroConvert-IME/data/kana_kanji_llm_testset_5x.jsonl` | 230 |
| ZeroConvert-IME | `ime-bench-src/ZeroConvert-IME/data/kana_kanji_additional_dict_testset.jsonl` | 100 |
| ZeroConvert-IME | `ime-bench-src/ZeroConvert-IME/data/kana_kanji_colloquial_chat_testset.jsonl` | 100 |
| ZeroConvert-IME | `ime-bench-src/ZeroConvert-IME/data/kana_kanji_ime_realistic_testset.jsonl` | 160 |
| ZeroConvert-IME | `ime-bench-src/ZeroConvert-IME/data/typo_benchmark_300.jsonl` | 300 |
| so-5699/japanese-flick-typo-correction-benchmark | `flick-benchmark/benchmark/data.jsonl` | 1847 |
| so-5699 の既存公開データセット群 | `hf-crosslink8/data/dokeiiongo.jsonl` | 1641 |
| so-5699 の既存公開データセット群 | `hf-crosslink8/data/doonigigo.jsonl` | 1671 |
| so-5699 の既存公開データセット群 | `hf-crosslink8/data/hirakiwake.jsonl` | 528 |
| so-5699 の既存公開データセット群 | `hf-crosslink8/data/ijidokun.jsonl` | 1522 |
| so-5699 の既存公開データセット群 | `hf-crosslink8/data/josushi.jsonl` | 3726 |
| so-5699 の既存公開データセット群 | `hf-crosslink8/data/jukujikun.jsonl` | 735 |
| so-5699 の既存公開データセット群 | `hf-crosslink8/data/kc_ita.jsonl` | 879 |
| so-5699 の既存公開データセット群 | `hf-crosslink8/data/kc_jmd.jsonl` | 1298 |
| so-5699 の既存公開データセット群 | `hf-crosslink8/data/kc_kansaiben.jsonl` | 1290 |
| so-5699 の既存公開データセット群 | `hf-crosslink8/data/kc_kvj_train.jsonl` | 14055 |
| so-5699 の既存公開データセット群 | `hf-crosslink8/data/kc_kvj_valid.jsonl` | 1224 |
| so-5699 の既存公開データセット群 | `hf-crosslink8/data/kougo.jsonl` | 648 |
| so-5699 の既存公開データセット群 | `hf-chimei/upload/chimei_zenz_format.jsonl` | 1200 |
| Tatoeba 日本語文（一般文コーパス） | `zenz_ds/jpn_sentences.tsv.bz2` | 249014 |
| **合計（延べ）** | | **285,333** |

**グループ別サマリー**

| グループ | ファイル数 | 延べ件数 | 重複除きの固有項目数 | 備考 |
|---|---:|---:|---:|---|
| AJIMEE-Bench (JWTD_v2) | 5 | 1,456 | 628 | v2 evaluation_items（628問）が v1 200問＋v2-add 428問を包含。dev 298＋test 130＝v2-add 428、legacy_v1／v1 evaluation_items は v1 200問と同一内容。 |
| ZeroConvert-IME | 13 | 2,599 | 1,259 | common の各ベンチと data/* の原型テストセットが重なるため固有項目数は延べより少ない。 |
| so-5699/japanese-flick-typo-correction-benchmark | 1 | 1,847 | 1,847 | 1,847問（重複検査時点で参照したローカル版〔2026-12-17 凍結〕。現行公開版は仕様修正後の 1,800問。データ CC BY 4.0）。 |
| so-5699 の既存公開データセット群 | 13 | 30,417 | 30,417 | hf-crosslink8/data の12ファイル＋hf-chimei の計13ファイル（異字同訓・同音異義語・同形異音語・熟字訓・助数詞・話し言葉・関西弁・地名など）。 |
| Tatoeba 日本語文（一般文コーパス） | 1 | 249,014 | 249,014 | work/zenz_ds/jpn_sentences.tsv.bz2（249,014文、一般文コーパス）。 |

- 複製の扱い（重複計上を避けるため照合対象に1系統のみ使用）: `kkc_survey/src/nya3/*.json（ime-bench-src/AJIMEE-Bench/JWTD_v2 と同一の複製）`、`kkc_survey/src/zero/*（ime-bench-src/ZeroConvert-IME 由来の複製）`、`hf-dokeiiongo / hf-doonigigo / hf-hirakiwake / hf-jukujikun / hf-kougo / hf-josushi / hf-ijidokun の各 *_zenz_format.jsonl（hf-crosslink8/data と同系統の複製）`、`clean-eval-for-athena/ood_clean_set.jsonl（so-5699 の既存公開データセット群からの派生評価セット。原典データで照合済み）`。
- 未取得のため照合できなかった外部コーパス: 日本語 Wikipedia ダンプ（ローカルに実体なし（未取得））、zenz-v2.5-dataset（train_wikipedia / train_llm-jp-corpus-v3）（ローカルに実体なし（未取得））、llm-jp-corpus（ローカルに実体なし（未取得））。

### 5.2 完全一致（正規化後）

| 観点 | 一致した問題（ID数） | 一致元グループ別（ID数） | 一致元フィールドの種類 |
|---|---:|---|---|
| `full`（文脈＋正解） | **9** | ZeroConvert-IME 5、so-5699/japanese-flick-typo-correction-benchmark 5 | full 4、surface 6 |
| `target`（expected / acceptable） | **19** | ZeroConvert-IME 10、so-5699/japanese-flick-typo-correction-benchmark 11 | full 6、surface 11、left 4 |
| `input`（input / clean_input 読み） | **10** | ZeroConvert-IME 9、so-5699/japanese-flick-typo-correction-benchmark 1 | reading 10 |

（一致元グループ別・フィールド種類別の数は延べ。1問が複数グループ・複数フィールドに一致する場合があるため、合計は「一致した問題（ID数）」と一致しないことがある。）

**該当IDと内容（完全一致・全件）**

- **full（left_context + expected + right_context）**: 9問（該当 9 件）
  - `ime-bench-v1-c-0104`: 「よろしくお願いします」 ← ZeroConvert-IME・so-5699/japanese-flick-typo-correction-benchmark：ZeroConvert-IME `conversion.jsonl#458`（surface）、ZeroConvert-IME `kana_kanji_hard_context_testset.jsonl#228`（surface） ほか9件
  - `ime-bench-v1-c-0258`: 「よろしくお願いいたします」 ← ZeroConvert-IME：ZeroConvert-IME `conversion.jsonl#458`（surface）、ZeroConvert-IME `typo_testset.jsonl#3`（surface） ほか1件
  - `ime-bench-v1-c-0307`: 「お願いします」 ← so-5699/japanese-flick-typo-correction-benchmark：so-5699/japanese-flick-typo-correction-benchmark `data.jsonl#flick-00016`（surface）、so-5699/japanese-flick-typo-correction-benchmark `data.jsonl#flick-00411`（surface） ほか7件
  - `ime-bench-v1-c-0379`: 「ファイルを保存する」 ← so-5699/japanese-flick-typo-correction-benchmark：so-5699/japanese-flick-typo-correction-benchmark `data.jsonl#flick-00294`（full）、so-5699/japanese-flick-typo-correction-benchmark `data.jsonl#flick-00329`（full） ほか7件
  - `ime-bench-v1-c-0662`: 「今日は天気がいい」 ← ZeroConvert-IME：ZeroConvert-IME `conversion.jsonl#101`（surface）、ZeroConvert-IME `parity_cases.jsonl#3`（surface） ほか3件
  - `ime-bench-v1-f-0067`: 「ログインができない」 ← so-5699/japanese-flick-typo-correction-benchmark：so-5699/japanese-flick-typo-correction-benchmark `data.jsonl#flick-00729`（full）、so-5699/japanese-flick-typo-correction-benchmark `data.jsonl#flick-01244`（full） ほか3件
  - `ime-bench-v1-f-0082`: 「ちょっと待ってて」 ← ZeroConvert-IME：ZeroConvert-IME `conversion.jsonl#582`（surface）、ZeroConvert-IME `typo.jsonl#413`（surface） ほか1件
  - `ime-bench-v1-f-0104`: 「傘を持っていく」 ← so-5699/japanese-flick-typo-correction-benchmark：so-5699/japanese-flick-typo-correction-benchmark `data.jsonl#flick-00006`（full）、so-5699/japanese-flick-typo-correction-benchmark `data.jsonl#flick-00367`（full） ほか8件
  - `ime-bench-v1-f-0109`: 「明日の予定を確認する」 ← ZeroConvert-IME：ZeroConvert-IME `conversion.jsonl#501`（surface）、ZeroConvert-IME `typo.jsonl#406`（surface） ほか1件
- **target（expected / acceptable）**: 19問（該当 19 件）
  - `ime-bench-v1-c-0104`: 「よろしくお願いします」 ← ZeroConvert-IME・so-5699/japanese-flick-typo-correction-benchmark：ZeroConvert-IME `conversion.jsonl#458`（surface）、ZeroConvert-IME `kana_kanji_hard_context_testset.jsonl#228`（surface） ほか9件
  - `ime-bench-v1-c-0258`: 「よろしくお願いいたします」 ← ZeroConvert-IME：ZeroConvert-IME `conversion.jsonl#458`（surface）、ZeroConvert-IME `typo_testset.jsonl#3`（surface） ほか1件
  - `ime-bench-v1-c-0307`: 「お願いします」 ← so-5699/japanese-flick-typo-correction-benchmark：so-5699/japanese-flick-typo-correction-benchmark `data.jsonl#flick-00016`（surface）、so-5699/japanese-flick-typo-correction-benchmark `data.jsonl#flick-00411`（surface） ほか7件
  - `ime-bench-v1-c-0379`: 「ファイルを保存する」 ← so-5699/japanese-flick-typo-correction-benchmark：so-5699/japanese-flick-typo-correction-benchmark `data.jsonl#flick-00294`（full）、so-5699/japanese-flick-typo-correction-benchmark `data.jsonl#flick-00329`（full） ほか7件
  - `ime-bench-v1-c-0662`: 「今日は天気がいい」 ← ZeroConvert-IME：ZeroConvert-IME `conversion.jsonl#101`（surface）、ZeroConvert-IME `parity_cases.jsonl#3`（surface） ほか3件
  - `ime-bench-v1-c-0776`: 「傘を」 ← so-5699/japanese-flick-typo-correction-benchmark：so-5699/japanese-flick-typo-correction-benchmark `data.jsonl#flick-00006`（left）、so-5699/japanese-flick-typo-correction-benchmark `data.jsonl#flick-00367`（left） ほか8件
  - `ime-bench-v1-c-0779`: 「風が」 ← so-5699/japanese-flick-typo-correction-benchmark：so-5699/japanese-flick-typo-correction-benchmark `data.jsonl#flick-01006`（left）、so-5699/japanese-flick-typo-correction-benchmark `data.jsonl#flick-01490`（left）
  - `ime-bench-v1-c-0803`: 「景色が」 ← so-5699/japanese-flick-typo-correction-benchmark：so-5699/japanese-flick-typo-correction-benchmark `data.jsonl#flick-00490`（left）、so-5699/japanese-flick-typo-correction-benchmark `data.jsonl#flick-00594`（left） ほか3件
  - `ime-bench-v1-c-0812`: 「交差点を」 ← so-5699/japanese-flick-typo-correction-benchmark：so-5699/japanese-flick-typo-correction-benchmark `data.jsonl#flick-00384`（left）、so-5699/japanese-flick-typo-correction-benchmark `data.jsonl#flick-01300`（left）
  - `ime-bench-v1-f-0067`: 「ログインができない」 ← so-5699/japanese-flick-typo-correction-benchmark：so-5699/japanese-flick-typo-correction-benchmark `data.jsonl#flick-00729`（full）、so-5699/japanese-flick-typo-correction-benchmark `data.jsonl#flick-01244`（full） ほか3件
  - `ime-bench-v1-f-0082`: 「ちょっと待ってて」 ← ZeroConvert-IME：ZeroConvert-IME `conversion.jsonl#582`（surface）、ZeroConvert-IME `typo.jsonl#413`（surface） ほか1件
  - `ime-bench-v1-f-0104`: 「傘を持っていく」 ← so-5699/japanese-flick-typo-correction-benchmark：so-5699/japanese-flick-typo-correction-benchmark `data.jsonl#flick-00006`（full）、so-5699/japanese-flick-typo-correction-benchmark `data.jsonl#flick-00367`（full） ほか8件
  - `ime-bench-v1-f-0108`: 「来週の予定を確認する」 ← ZeroConvert-IME：ZeroConvert-IME `conversion.jsonl#107`（surface）、ZeroConvert-IME `kana_kanji_llm_testset_5x.jsonl#107`（surface）
  - `ime-bench-v1-f-0109`: 「明日の予定を確認する」 ← ZeroConvert-IME：ZeroConvert-IME `conversion.jsonl#501`（surface）、ZeroConvert-IME `typo.jsonl#406`（surface） ほか1件
  - `ime-bench-v1-f-0123`: 「雨が降る」 ← ZeroConvert-IME：ZeroConvert-IME `conversion.jsonl#9`（surface）、ZeroConvert-IME `kana_kanji_llm_testset_5x.jsonl#9`（surface）
  - `ime-bench-v1-f-0124`: 「橋を渡る」 ← ZeroConvert-IME：ZeroConvert-IME `conversion.jsonl#5`（surface）、ZeroConvert-IME `kana_kanji_llm_testset_5x.jsonl#5`（surface）
  - `ime-bench-v1-f-0126`: 「風が強い」 ← so-5699/japanese-flick-typo-correction-benchmark：so-5699/japanese-flick-typo-correction-benchmark `data.jsonl#flick-01006`（full）、so-5699/japanese-flick-typo-correction-benchmark `data.jsonl#flick-01490`（full）
  - `ime-bench-v1-c-0606`: 「お疲れ様でした」 ← ZeroConvert-IME・so-5699/japanese-flick-typo-correction-benchmark：ZeroConvert-IME `conversion.jsonl#457`（surface）、ZeroConvert-IME `kana_kanji_hard_context_testset.jsonl#227`（surface） ほか5件
  - `ime-bench-v1-f-0107`: 「身長を測る」 ← ZeroConvert-IME：ZeroConvert-IME `conversion.jsonl#528`（surface）、ZeroConvert-IME `kana_kanji_ime_realistic_testset.jsonl#48`（surface）
- **input（input / clean_input 読み）**: 10問（該当 12 件）
  - `ime-bench-v1-c-0104`: 「ヨロシクオネガイシマス」 ← ZeroConvert-IME：ZeroConvert-IME `conversion.jsonl#458`（reading）、ZeroConvert-IME `kana_kanji_hard_context_testset.jsonl#228`（reading）
  - `ime-bench-v1-c-0307`: 「オネガイシマス」 ← so-5699/japanese-flick-typo-correction-benchmark：so-5699/japanese-flick-typo-correction-benchmark `data.jsonl#flick-00016`（reading）、so-5699/japanese-flick-typo-correction-benchmark `data.jsonl#flick-00411`（reading） ほか7件
  - `ime-bench-v1-c-0606`: 「オツカレサマデシタ」 ← ZeroConvert-IME：ZeroConvert-IME `conversion.jsonl#457`（reading）、ZeroConvert-IME `kana_kanji_hard_context_testset.jsonl#227`（reading）
  - `ime-bench-v1-c-0662`: 「キョウハテンキガイイ」 ← ZeroConvert-IME：ZeroConvert-IME `conversion.jsonl#101`（reading）、ZeroConvert-IME `kana_kanji_llm_testset_5x.jsonl#101`（reading）
  - `ime-bench-v1-f-0123`: 「アメガフル」 ← ZeroConvert-IME：ZeroConvert-IME `conversion.jsonl#9`（reading）、ZeroConvert-IME `kana_kanji_llm_testset_5x.jsonl#9`（reading）
  - `ime-bench-v1-f-0124`: 「ハシヲワタル」 ← ZeroConvert-IME：ZeroConvert-IME `conversion.jsonl#5`（reading）、ZeroConvert-IME `kana_kanji_llm_testset_5x.jsonl#5`（reading）
  - `ime-bench-v1-f-0082`: 「チョットマッテテ」 ← ZeroConvert-IME：ZeroConvert-IME `conversion.jsonl#582`（reading）、ZeroConvert-IME `typo.jsonl#413`（reading） ほか1件
  - `ime-bench-v1-f-0107`: 「シンチョウヲハカル」 ← ZeroConvert-IME：ZeroConvert-IME `conversion.jsonl#528`（reading）、ZeroConvert-IME `kana_kanji_ime_realistic_testset.jsonl#48`（reading）
  - `ime-bench-v1-f-0108`: 「ライシュウノヨテイヲカクニンスル」 ← ZeroConvert-IME：ZeroConvert-IME `conversion.jsonl#107`（reading）、ZeroConvert-IME `kana_kanji_llm_testset_5x.jsonl#107`（reading）
  - `ime-bench-v1-f-0109`: 「アシタノヨテイヲカクニンスル」 ← ZeroConvert-IME：ZeroConvert-IME `conversion.jsonl#501`（reading）、ZeroConvert-IME `typo.jsonl#406`（reading） ほか1件
  - `ime-bench-v1-f-0123`: 「アメガフル」 ← ZeroConvert-IME：ZeroConvert-IME `conversion.jsonl#9`（reading）、ZeroConvert-IME `kana_kanji_llm_testset_5x.jsonl#9`（reading）
  - `ime-bench-v1-f-0124`: 「ハシヲワタル」 ← ZeroConvert-IME：ZeroConvert-IME `conversion.jsonl#5`（reading）、ZeroConvert-IME `kana_kanji_llm_testset_5x.jsonl#5`（reading）

**内容確認（完全一致）**

- 一致したのは、いずれも短い定型句・基本表現だけ（最長は「よろしくお願いいたします」の13文字）。例: 「よろしくお願いします」「お願いします」「お疲れさまでした／お疲れ様でした」「今日は天気がいい」「ファイルを保存する」「ログインができない」「傘を持っていく」「雨が降る」「橋を渡る」「身長をはかる／身長を測る」「来週の予定を確認する」「明日の予定を確認する」「ちょっと待ってて」「風が強い」。
- 外部側の出題文と本データの文脈付き文が同一という例はない。`full` 一致の4問（c-0104・c-0379・f-0067・f-0104）は、本データでは文脈を持たない短句（「ファイルを保存する」等）が、flick-benchmark の短い左文脈＋語（「ファイルを」＋「保存する」等）の連結と等しくなったもの。c-0776「傘を」・c-0779「風が」・c-0803「景色が」・c-0812「交差点を」は flick-benchmark の左文脈に現れる2〜4文字の断片との一致で、本データでは長い左右文脈の中の文の一部。
- 一致元は ZeroConvert-IME と so-5699 フリック訂正ベンチのみ（内訳は上の表）。**AJIMEE-Bench (JWTD_v2)・so-5699 の既存公開データセット群・Tatoeba 日本語文との完全一致は 0問**。

### 5.3 文字 12-gram の重複

| 観点 | 一致した問題（ID数） | グループ別内訳（1問が複数グループに一致する場合は重複計上） |
|---|---:|---|
| surface（full / target / acceptable） | **41** | ZeroConvert-IME 13問／so-5699 の既存公開データセット群 11問／Tatoeba 日本語文（一般文コーパス） 38問 |
| reading（input / clean_input） | **19** | AJIMEE-Bench (JWTD_v2) 3問／ZeroConvert-IME 4問／so-5699 の既存公開データセット群 13問 |

**グループ別の該当ID**

- **surface 12-gram**（41問）
  - ZeroConvert-IME（13問）: `ime-bench-v1-c-0256`、`ime-bench-v1-c-0258`、`ime-bench-v1-c-0259`、`ime-bench-v1-c-0267`、`ime-bench-v1-c-0271`、`ime-bench-v1-c-0277`、`ime-bench-v1-c-0278`、`ime-bench-v1-c-0304`、`ime-bench-v1-c-0305`、`ime-bench-v1-c-0315`、`ime-bench-v1-c-0316`、`ime-bench-v1-c-0320`、`ime-bench-v1-f-0118`
  - so-5699 の既存公開データセット群（11問）: `ime-bench-v1-c-0110`、`ime-bench-v1-c-0256`、`ime-bench-v1-c-0258`、`ime-bench-v1-c-0267`、`ime-bench-v1-c-0269`、`ime-bench-v1-c-0304`、`ime-bench-v1-c-0315`、`ime-bench-v1-c-0320`、`ime-bench-v1-c-0816`、`ime-bench-v1-c-0836`、`ime-bench-v1-f-0066`
  - Tatoeba 日本語文（一般文コーパス）（38問）: `ime-bench-v1-c-0111`、`ime-bench-v1-c-0112`、`ime-bench-v1-c-0204`、`ime-bench-v1-c-0218`、`ime-bench-v1-c-0256`、`ime-bench-v1-c-0258`、`ime-bench-v1-c-0259`、`ime-bench-v1-c-0261`、`ime-bench-v1-c-0262`、`ime-bench-v1-c-0264`、`ime-bench-v1-c-0266`、`ime-bench-v1-c-0267`、`ime-bench-v1-c-0269`、`ime-bench-v1-c-0271`、`ime-bench-v1-c-0272`、`ime-bench-v1-c-0275`、`ime-bench-v1-c-0277`、`ime-bench-v1-c-0279`、`ime-bench-v1-c-0304`、`ime-bench-v1-c-0305`、`ime-bench-v1-c-0314`、`ime-bench-v1-c-0315`、`ime-bench-v1-c-0316`、`ime-bench-v1-c-0317`、`ime-bench-v1-c-0320`、`ime-bench-v1-c-0321`、`ime-bench-v1-c-0611`、`ime-bench-v1-c-0681`、`ime-bench-v1-c-0714`、`ime-bench-v1-c-0737`、`ime-bench-v1-c-0753`、`ime-bench-v1-c-0815`、`ime-bench-v1-c-0816`、`ime-bench-v1-c-0836`、`ime-bench-v1-f-0041`、`ime-bench-v1-f-0062`、`ime-bench-v1-f-0066`、`ime-bench-v1-f-0139`
- **reading 12-gram**（19問）
  - AJIMEE-Bench (JWTD_v2)（3問）: `ime-bench-v1-c-0268`、`ime-bench-v1-c-0271`、`ime-bench-v1-c-0290`
  - ZeroConvert-IME（4問）: `ime-bench-v1-c-0201`、`ime-bench-v1-f-0042`、`ime-bench-v1-f-0108`、`ime-bench-v1-f-0109`
  - so-5699 の既存公開データセット群（13問）: `ime-bench-v1-c-0256`、`ime-bench-v1-c-0258`、`ime-bench-v1-c-0267`、`ime-bench-v1-c-0269`、`ime-bench-v1-c-0290`、`ime-bench-v1-c-0304`、`ime-bench-v1-c-0315`、`ime-bench-v1-c-0320`、`ime-bench-v1-c-0431`、`ime-bench-v1-c-0476`、`ime-bench-v1-c-0816`、`ime-bench-v1-f-0062`、`ime-bench-v1-f-0086`

**内容確認（12-gram）**

- 実際の最長共通部分文字列は surface **17文字**（例: 「すみません、もう一度ゆっくり言って」「はじめまして、どうぞよろしくお願い」「で、いつもお世話になっております。」「のほど、よろしくお願いいたします。」）、reading **16文字**（例: 「ライシュウノヨテイヲカクニンスル」）。文全体の一致ではない。
- 一致の内容は、ビジネス定型句（「いつもお世話になっております」「よろしくお願いいたします」「お忙しいところ恐れ入りますが、」「ご確認のうえ、ご回答」「改めてご連絡いたします」等）、一般的な依頼・挨拶表現（「すみません、もう一度ゆっくり言って」「はじめまして、どうぞよろしくお願い」「お返事ありがとうございます」等）、短い語句・言い回しに限られる。
- 先行ベンチとの関係: AJIMEE-Bench は surface 12-gram 0問（読みで3問: c-0268・c-0271・c-0290。定型句の一部で、文脈・文面は別）、so-5699 フリック訂正ベンチは surface・reading とも 0問、ZeroConvert-IME は surface 13問・reading 4問（すべて定型句・基本表現）。so-5699 の既存公開データセット群・Tatoeba 日本語文との一致も一般表現の重なりに限られる。
- 結論: 既存ベンチ・外部コーパスの文を写した・改変したとみなせる箇所はない。12-gram 一致は定型表現・一般表現の偶然の重なりで、本ベンチの独自作成分（全1,000問の例文・読み・正解・許容解・フリック誤タップ設計）を侵すものではない。

## 6. 注記

- サンプル100問（`work/ime-bench-v1-samples-100.jsonl`、`split: "sample"`）は本番1,000問に含めていない。
- タグ件数の一部（`context-dependent` 等）は初期設計時の目安と実件数が異なる。実件数は `work/ime-bench-v1-manifest.json` を正本とする。
- 難度の実測校正: 本番1,000問の **24評価行での実測評価は完了済み**（`work/ime-bench-v1-eval-report.md`。`zenz-v3.5-xsmall` 追加後の2026-12-21時点で Clean 850問平均 79.53%、範囲 73.76〜83.06%、上位13行が80%以上）。一方で **全24評価行が正解した問題が 418問（49.18%）**、**全行不正解が 56問（6.59%）** あり、天井問題の多さが識別力の面での課題だが、それだけで v1.0 を不適格とするものではない（評価レポート§5.5）。v1.0 では実測後に問題を差し替えず、この結果のまま公開する。難度再調整・差し替えは次版（v2 以降）の検討事項とする。

