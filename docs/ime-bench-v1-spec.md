# 日本語フリック入力 かな漢字変換ベンチマーク v1 設計仕様書

- 正式名称: 日本語フリック入力 かな漢字変換ベンチマーク（英語名・リポジトリ名: `japanese-flick-kanakanji-benchmark`、公開予定: `so-5699/japanese-flick-kanakanji-benchmark`）
- 作成日: 2026-12-18（JST）
- 状態: v1.0 本番仕様（2026-12-19 本番配分確定：通常入力850問（Clean Track） ／ 誤タップあり150問（Flick Typo Track）＝計1,000問。サンプル100問・許容表記ルール・v2 難度調整ルールは従来どおり併記）
- 改訂（2026-12-19 監査対応）: 監査レポート全指摘を反映。`input` と Flick の `clean_input` をすべて全角カタカナに統一（「インプットはカタカナにしてすべて」）・acceptable 表記ゆれ辞書の全1,000問への機械適用・long_context 170問の60〜150文字化と `unit`/`category` 整合・検証スクリプトの強化（文字種／Flick単一要素変化／`expected`と`forbidden`の整合／long_context整合）・split の層化再割当。
- 改訂（2026-12-19 再監査対応）: 再監査レポートの残存指摘（Critical・Major・Minor）を反映。both群（c-0715〜c-0729）の右文脈の継ぎ目修復、c-0687/c-0681/c-0430、acceptable 辞書から「収めた／納めた」除外・「ください／下さい」「後で／あとで」追加、仕様上の許容上限（`acceptable` 配列の最大件数）を4→8件に拡張、GA4 の読みを `ジーエーフォー`（c-0353）に変更、`observed_is_common_reading` を再判定。split は salt を変えず凍結維持。
- 改訂（2026-12-19 最終整理）: 最終再監査の残存 Minor 1件（f-0040 の `observed_is_common_reading` を true→false。`ハナジ` は助詞「は」をまたぐため）と任意3件（c-0726「今はもう閉まってしまった」・c-0718「ベランダに出てみたら」・c-0739「包丁を研ぐ」）を反映。ユーザー判断により c-0359 は GA4 差し替え前の元問題（QRコード・tech_web / latin_abbrev / left / d2）へ戻し、GA4 問題は c-0353 の1問のみ。`observed_is_common_reading` は 22/112問＝19.64%。split 凍結維持（変更0件）、全自動検証エラー0件。
- 改訂（2026-12-19 最終確認指摘 2〜5 対応）: 正解付きオープン公開（自己採点用）であることを明記（§0-8・§5.5・§7.3）。外部コーパス・先行ベンチとの重複検査を実施し、検証レポート§5 に追記（§7.2）。ライセンスを CC BY 4.0 に統一し、参照先との境界・出典を明記（§7.1）。
- 改訂（2026-12-19 名称統一）: 公開用の正式名称を 日本語フリック入力 かな漢字変換ベンチマーク（英語名・リポジトリ名: `japanese-flick-kanakanji-benchmark`、公開予定: `so-5699/japanese-flick-kanakanji-benchmark`）に統一（旧称「IMEベンチマーク」）。仕様書・manifest・検証レポート・評価レポートの表記を揃えた。名称変更の時点では凍結済みデータ本体・問題ID（`ime-bench-v1-*`）・SHA-256 は変更していない（その後、下記の最終公開監査指摘 A 対応で `license` フィールドを統一し SHA-256 を再発行）。
- 改訂（2026-12-19 最終公開監査指摘 A〜D 対応）: 全1,000問のレコード内 `license` フィールドを `CC BY 4.0` に統一（§5.1・§7.1。生成スクリプト `v1lib.py` の旧 `CC0-1.0` 出力も修正）し、3ファイルの bytes・SHA-256・MD5 を再発行（§11.4）。評価レポートの全パーセンテージ表記・`pt` 差分を生の正解件数から 小数第3位を四捨五入（ROUND_HALF_UP）した小数第2位 に統一（§6.5・§11.4）。`acceptable` 件数の表現を「仕様上の許容上限は最大8件、実データの最大登録数は7件（`c-0180`・`c-0271` は `expected` 含め8通りのため `acceptable` 7件）」の趣旨で統一（§3.3・§5.1・§8・§10.1・§11.2・§11.4）。継承元 `so-5699/japanese-flick-typo-correction-benchmark` の件数表記を「重複検査時点で参照した 1,847問版〔2026-12-17 凍結〕、現行公開版は仕様修正後の 1,800問」に明確化（§7.1・§7.2）。
- 改訂（2026-12-19 最終監査フォロー 3問修正）: 最終監査で指摘された3問を修正した。`ime-bench-v1-c-0392` は `input` を `コベツニテストヲサイシッコウスル`→`コベツニテストヲサイジッコウスル`、`ime-bench-v1-c-0395` は `input` を `カエリチノタイプヲメイカクニスル`→`カエリチノカタヲメイカクニスル`、`ime-bench-v1-c-0475` は `input`/`expected` を `セイセイエーアイヲベンキョウスル`/`生成AIを勉強する` に差し替え（`acceptable` は空、その他の属性・`split` は維持）。生成元スクリプト（`data_tech.py`・`data_proper.py`・`audit_fixes.py`・`reading_check.py`）を同期して3つの JSONL を再生成し、全自動検証・重複検査はエラー0件。該当3問のみ全23評価行で再推論し、全1,000問を再採点して評価レポート・CSV・`summary_v1_1000.json` を更新した（§11.5）。
- 追記（2026-12-21 zenz-v3.5-xsmall 追加）: 実測評価に `Miwa-Keita/zenz-v3.5-xsmall`（31,195,520 パラメータ、BF16 safetensors、CC BY-SA 4.0）を加え、24評価行（8ファミリー・21モデル＋参考2行＋End-to-End 1行）として再集計した（§11.7）。モデルカードに右文脈の記述がないため、プロンプトは zenz-v3 と同じ左文脈40字・右文脈なしで評価した（`\uEE07` を付けた対照でも右文脈の効果は確認できなかった）。データ本体・問題ID・SHA-256・split は変更していない。
- 改訂（2026-12-21 旧・正常入力保持区分の38問→flick_repair 38問差し替え）: Flick Typo Track のうち、フリック入力の正しい入力を書き換えない問題（旧・正常入力保持区分）38問（`ime-bench-v1-f-0113`〜`f-0150`）を、12キーフリックの物理ルールを満たす実際の誤タップ問題（`flick_repair`）38問に差し替え、Flick Typo Track 150問をすべて `flick_repair` にした（通常入力850問＋フリック誤り150問＝1,000問）。旧・正常入力保持区分は廃止。Clean 850問・`flick_repair` 112問は不変。差し替えた38問のみ全24評価行で再推論し、全1,000問を再採点・再集計した（§11.8）。
- 改訂（2026-12-21 dev / test 分割の廃止・分割なしの1,000問一本）: ユーザー決定「分割なしにしよう」に基づき、dev / test の分割を廃止した。`ime-bench-v1-1000.jsonl`・`ime-bench-v1-clean-850.jsonl`・`ime-bench-v1-flick-150.jsonl` の全レコードから `split` フィールドを削除し、`ime-bench-v1-dev.jsonl`・`ime-bench-v1-test.jsonl` を削除した（通常入力850問＋フリック誤り150問＝1,000問の分割なし1本）。問題文・入力・正解・許容表記・タグ・予測結果は一切変えていないため再推論は不要で、既存の予測ログ24ファイルをそのまま使い、集計から dev / test 別の列・内訳を外して再集計した。3ファイルの bytes・SHA-256・MD5 を再発行した（§11.9）。
- 対象: スマホに載る個人開発の軽量日本語IME・かな漢字変換モデル（xsmall / small / nano / 33M / M5 クラス）を、日本語フリック入力（短文・チャット・メモ・音声書き起こし風）で評価する。PC前提の大規模モデル（medium クラス以上）は参考扱いとし、主比較からは外す。
- 関連ファイル
  - 本番1,000問: `work/ime-bench-v1-clean-850.jsonl`（Clean 850）／`work/ime-bench-v1-flick-150.jsonl`（Flick 150）／`work/ime-bench-v1-1000.jsonl`（統合1,000）／`work/ime-bench-v1-manifest.json`／`work/ime-bench-v1-validation-report.md`
  - サンプル100問: `work/ime-bench-v1-samples-100.jsonl`（同内容のミラー: `work/ime-bench-v1-samples.jsonl`）— 2026-12-19 v2 難度調整済み（本番とは別枠）
  - サンプル日本語プレビュー: `work/ime-bench-v1-samples-preview.md`（v1校正時点のもの。v2 の変更点は評価レポート§3を参照）
  - 設計の根拠（先行2ベンチの解剖）: `work/ime-bench-reference-analysis.md`
  - 許容表記校正レポート（100問評価24行（モデル行23＋shuntelligence-M5 End-to-End行1）の実測ログからの許容漏れ・文脈精査）: `work/ime-bench-100-calibration-report.md`
  - 評価レポート（v1校正後・飽和状態の実測）: `work/ime-bench-100-eval-report.md`
  - v2 難度調整・再計測レポート: `work/ime-bench-100-v2-eval-report.md`／比較CSV `work/ime-bench-100-v2-eval-results.csv`／サマリー `work/ime-eval/summary_v2_comparison.json`
  - v1校正後データの写し: `work/ime-eval/samples-100-v1-calibrated.jsonl`、v2変更定義スクリプト: `work/ime-eval/v2_work/final_changes.py`
  - 外部コーパス・先行ベンチとの重複検査: `work/ime-bench-v1-overlap-report.json`（実行スクリプト `work/ime-bench-v1-build/overlap_check.py`、要約は検証レポート§5・manifest `overlap_check`）

---

## この文書で使う用語

- 通常入力850問（Clean Track）: 誤タップのない正しい読みを、正しく漢字かな表記に変換できるかを見る問題。`track: clean`。
- 誤タップあり150問（Flick Typo Track）: フリック入力の誤タップが混じった読みを扱う問題。`track: flick_typo`。
  - 誤タップを直す問題（`flick_repair`）: 150問。誤った読み（`input`）を元の正しい読み（`clean_input`）に戻し、変換できるかを見る。
- End-to-End: タイポ補正とかな漢字変換をまとめて1回で行う方式。
- Converter-only: タイポ補正をかけず、変換器だけを通す方式。
- strict Acc@1: 出力の前後の空白と改行だけを整えてから、正解（`expected`）または許容表記（`acceptable`）と完全に一致したかを数えた正解率。主指標。
- width Acc@1: 全角の英数字・記号を半角に直してから数えた正解率。
- 貪欲法（greedy）: 各ステップでいちばん確率の高い文字だけを選んで、文の最後まで同じ手順を繰り返す作り方（beam は複数の候補を並べて比べるビーム探索）。
- MinCER: 正解との文字単位の編集距離を正解の文字数で割った値（正解候補との最小値）。小さいほど良い。
- 学習データとの重複: テスト問題がモデルの学習データに混ざり、実力以上に点数が高く出ること。
- 正解付きオープン公開（自己採点用）: 正解を含めて全問公開しており、隠したテストセットで実力を測るものではないこと。
- 12-gram: 12文字続きの並び。既存データとの重複を見つけるために使う。

## 0. 目的と基本方針

- 名称・公開先（2026-12-19 確定）: 本ベンチマークの正式名称は 日本語フリック入力 かな漢字変換ベンチマーク、英語名・リポジトリ名は `japanese-flick-kanakanji-benchmark`（公開予定: `so-5699/japanese-flick-kanakanji-benchmark`）。問題ID・ファイル名は凍結時の ID 体系 `ime-bench-v1-*`（`ime-bench-v1-c-0001`〜`c-0850`、`ime-bench-v1-f-0001`〜`f-0150`）を維持する。

0. 主対象は「スマホに載る軽量モデル × 日本語フリック入力」。このベンチは、スマホの12キーフリックで打った短い読みを、文脈込みで正しい日本語に変換できるかを測る。主指標の比較表・順位・相関は xsmall / small / nano / 33M / M5 クラス（スマホ搭載可能なモデル）で行い、`medium` 以上の PC 前提モデルは参考欄に置く。
1. 日本語かな漢字変換を、スマホの実使用に寄せて測る。長文ビジネス文書やWikipedia調の文章より、スマホの短文・チャット・検索・メモ、文節〜1文の変換、直前の会話文脈を評価の中心に置く。
2. 総数 1,000問（1問 = 0.1%）。内訳は 通常入力850問（Clean Track） ＋ 誤タップあり150問（Flick Typo Track）（すべて誤タップを直す問題 `flick_repair` 150問）。通常入力850問は旧700問の8層比率（20/10/10/10/10/10/10/20%）を比例維持した配分。
3. 難易度は「難しい寄り」に振り、実測で識別力のある難度帯に収める。従来の辞書ベース IME や軽量 LLM が実際に落としやすい難所（diff 2・3）を 85%（722問）、過剰補正を防ぐ基本・維持枠（diff 1）を 15%（128問） にする。簡単な文ばかりで 98% が出るテストにはしない。さらに v2 難度調整ルール（§2.2・§2.5・§10.7）: 実測で上位モデルが全問正解してしまう d2 は、文脈依存の同音異義語・数詞/助数詞・表記規範・複合動詞/サ変動詞・固有名詞/IT語などの難所へ差し替える。目安として 上位モデル（sweet-zenz-v1.2-small / shuntelligence-M5 等）でも Clean 80〜85% 前後、zenz-v3.2 small/xsmall クラスが 70% 前後に収まり、力の差が順位・スコアに表れる難度分布とする。
4. 完全新規の書き下ろし（外部テキスト流用なし）。Wikipedia・青空文庫・既存コーパス・既存ベンチからの抜き出し・改変は禁止。すべて実生活・スマホ入力に即した書き下ろし文とする。
5. 許容表記と禁止表記を分離する。表記ゆれで不当に減点されないよう `acceptable`（許容解の配列）を明確に定義し、同音異義語ミスや明らかな誤変換は `forbidden`（出力に含まれたら不正解）で落とせるようにする。
6. モデル力と辞書力を分ける。追加辞書が無いと解けない語を含む問題は `requires_addon_dict: true` で分離し、標準辞書のみ／追加辞書ありの両方を報告する。
7. 両トラック共通の採点ルールを使う。Flick Typo Track は End-to-End（補正込み）を主評価としつつ、Converter-only（補正なし）と `clean_input` 基準も併記し、補正レイヤーと変換器単体の寄与を分ける。v2 追加ルール: `flick_repair` の約半数（サンプル22問中10問、本番150問中目安）は、誤タップを直したあとの `clean_input` 変換自体も d2/d3 の難所（同音異義・表記規範・数詞/単位・固有名詞/IT語）となる文で構成し、`clean_input` 基準の天井化（全モデル100%）を防ぐ（§2.5）。
8. 全1,000問（通常入力850問＋フリック誤り150問）を正解ラベル付きでオープン公開する自己採点用ベンチマーク（正解付きオープン公開）。全1,000問の正解ラベル（`expected` / `acceptable` / `forbidden`）を公開し、隠したテストセットで実力を測る評価ではない。問題セットの分割は行わず、全1,000問を1本の評価セットとして使う。隠したテストセットでの評価が必要な場合は、別途 v2 用の非公開セットを用意する。
9. 外部コーパス・先行ベンチとの重複検査を実施済み（2026-12-19）。入手済みの外部コーパス・先行ベンチに対する正規化完全一致・文字12-gram の実測結果と該当内容の確認は、検証レポート§5 と `work/ime-bench-v1-overlap-report.json` を正本とする（§7.2）。

---

## 1. 全体構成

| トラック | 問題数 | ファイル（本番） | 入力 → 出力 | 主な評価 |
|---|---:|---|---|---|
| 通常入力（Clean Track） | 850 | `ime-bench-v1-clean-850.jsonl` | 正しい読み → 正解表記 | かな漢字変換の精度（acc@1 / MinCER） |
| 誤タップあり（Flick Typo Track） | 150 | `ime-bench-v1-flick-150.jsonl` | 誤タップ混じりの読み → 正解表記 | タイポ補正＋変換をまとめて行う方式（End-to-End、主）／変換器だけの方式（Converter-only、耐性） |
| └ 誤タップを直す問題（`flick_repair`） | 150 | 同上 | `input`（誤りあり）→ 正解表記（`clean_input` を保持） | 補正＋変換の正解率、劣化幅 |
| 合計 | 1,000 | `ime-bench-v1-1000.jsonl` | | |

- 1行1問の UTF-8 JSONL。フィールド仕様は第5章。
- 本番ファイルとは別に、設計確認用の サンプル100問（旧700/300 構成の1/10縮尺：Clean 70 ＋ Flick 30）を `ime-bench-v1-samples-100.jsonl` に置く（同じ内容を `ime-bench-v1-samples.jsonl` にも置く）。1,000問には含めない。
- 本番ID: Clean は `ime-bench-v1-c-0001` 〜 `c-0850`、Flick Typo は `ime-bench-v1-f-0001` 〜 `f-0150`。
- 本番は分割なしの1,000問一本（通常入力850問＋フリック誤り150問）とし、`split` フィールドを持たない。
- 本番の `provenance.created_at` は `2026-12-19`、全問 `source: "original"`。公開ライセンスは CC BY 4.0（§7.1）。全1,000問のレコード内 `license` フィールドも `CC BY 4.0` に統一済み（§5.1・§7.1）。
- 公開方針: 全1,000問を正解ラベル付きでオープン公開する自己採点用ベンチマークであり、隠したテストセットで実力を測る評価ではない（§0-8）。

## 2. カテゴリ配分

### 2.1 Clean Track 850問 — 場面（stratum）× 細分類（category）

| stratum | 問数 | category（問数） |
|---|---:|---|
| `smartphone_short`（スマホ短文・チャット・SNS・メモ） | 170 | `daily_chat` 49 ／ `sns_memo` 43 ／ `over_kanji_hiragana_open` 36 ／ `cold_start_short` 42 |
| `spoken`（口語・話し言葉・音声書き起こし風） | 85 | `conversational` 30 ／ `voice_transcription` 30 ／ `contraction` 25 |
| `business`（メール・社内チャット） | 85 | `email_greeting` 24 ／ `internal_chat` 24 ／ `honorific_auxiliary` 18 ／ `meeting_schedule` 19 |
| `tech_web`（技術・Web・IT） | 85 | `latin_abbrev` 30 ／ `dev_terms` 30 ／ `web_ui_terms` 25 |
| `proper_noun`（固有名詞・専門語・最新語） | 85 | `place_station_facility` 24 ／ `person_work_brand` 24 ／ `latest_terms` 18 ／ `unpredictable_name` 19 |
| `numeric_units`（数字・単位・記号混在） | 85 | `counters` 24 ／ `kanji_vs_arabic` 18 ／ `time_date_price` 24 ／ `unit_symbol` 19 |
| `orthography`（表記規範・異字同訓・送り仮名） | 85 | `hiragana_open` 24 ／ `ijidokun` 24 ／ `okurigana` 18 ／ `compound_kana` 19 |
| `long_context`（長文・複合文節・文書構造） | 170 | `multi_sentence` 49 ／ `paragraph_bullets` 36 ／ `right_context_boundary` 49 ／ `document_style` 36 |
| 合計 | 850 | |

- 一つの問題に主たる場面（stratum）を1つ、細分類（category）を1つ付ける。難所タグ（`tags`）は別に複数付与する（2.4）。
- 長さの目安: `smartphone_short` は4〜40文字の短文中心、`long_context` は `left_context` + `input` + `right_context` の合計が60〜150文字（全170問が充足。2026-12-19 監査対応で、左文脈の延長・文脈なし34問は input 自体の複文化で全問を60文字以上にした）。
- `unit` の定義と実体一致（全1,000問で検証）: `sentence`=単文1文／`clause`=節・従属句／`bunsetsu`=文節・文の断片／`paragraph`=2文以上の複数文または箇条書きブロック。`long_context` では `multi_sentence`・`paragraph_bullets` は `paragraph`、`right_context_boundary` は右文脈で完結する断片=`bunsetsu`（右文脈のない完結文3問は `sentence`）、`document_style` は複数文=`paragraph`／見出し・単文=`sentence`／文の断片・件名・名詞句=`bunsetsu` とする。
- `category` の実体: `multi_sentence` は input が必ず2文以上、`paragraph_bullets` は input に箇条書き記号 `・` を含む、`right_context_boundary` は右文脈があって初めて文が完成する断片、`document_style` は見出し（`〜：`）や案内文・注意書きの文書表現。
- 850問への比例調整（×850/700＝1.214）で端数を丸めた。8層の比率は旧仕様と同じ 20 / 10 / 10 / 10 / 10 / 10 / 10 / 20%。

### 2.2 Clean Track 850問 — 難易度配分

難易度の定義

| 難易度 | ラベル | 定義 |
|---|---|---|
| `1` | 基本・維持 | 1つの単純な変換。日常語彙。文脈なしでも一意に決まり、従来IMEもほぼ正解する水準。「過剰補正しないか」「基本をちゃんと変換できるか」の維持枠。 |
| `2` | 難所 | 文脈依存の同音異義語、助数詞の読み変化（ろっぽん／さんぼん等）、表記ゆれ、口語表現、英字・数字混在など、辞書ベースIMEや軽量LLMが落としやすい水準。 |
| `3` | 高難度・複合 | 複数の難所の組み合わせ（左右文脈＋同音異義＋表記ゆれ等）、長文・段落、未知語・固有名詞の読みなど、d2よりさらに落としやすい水準。 |

難易度配分（本番850問・v2 難度調整ルール準拠）

| stratum | d1 基本・維持 | d2 難所 | d3 高難度 | 計 |
|---|---:|---:|---:|---:|
| `smartphone_short` | 36 | 95 | 39 | 170 |
| `spoken` | 12 | 52 | 21 | 85 |
| `business` | 12 | 52 | 21 | 85 |
| `tech_web` | 10 | 54 | 21 | 85 |
| `proper_noun` | 10 | 49 | 26 | 85 |
| `numeric_units` | 12 | 52 | 21 | 85 |
| `orthography` | 17 | 49 | 19 | 85 |
| `long_context` | 19 | 129 | 22 | 170 |
| 合計（％） | 128（15.1%） | 532（62.6%） | 190（22.4%） | 850 |

- 難所（d2＋d3）＝722問（84.9%）／基本・維持（d1）＝128問（15.1%）。方針の「難所8〜9割＋基本・維持1〜2割」に収める。
- v2 難度調整の実測ルール（2026-12-19、100問サンプルv2の再計測に基づく）:
  - 作問・校正後、スマホ搭載クラスの上位モデル（sweet-zenz-v1.2-small / shuntelligence-M5 Converter-only 等）で 全モデルが 100% 正解する d2 問題を洗い出し、15〜20問/100問（本番では 150〜200問/1,000問）を目安に差し替える。d1 の基本・維持枠は 7〜10問/100問（サンプルでは 11問中 9問が全モデル正解）を残す（過剰補正の検出用）。
  - 差し替え先は、スマホのフリック入力で実際に迷いやすい d2/d3 の難所: 文脈依存の同音異義語（橋/箸、柿/牡蠣、見当/検討、先方/戦法、感想/乾燥・完走、鑑賞/感傷・干渉 等）、数詞・助数詞・単位（6本目・3つ目、1.5時間、1.5リットル、3ヘクタール 等）、表記規範（綺麗→きれい、美味しそう→おいしそう、形式名詞・副詞のひらがな、異字同訓 髪を解く 等）、複合動詞・サ変動詞（寄って、読み返す、承ります 等）、固有名詞・IT語（Figma / JSON / Kubernetes / Docker Compose / 三島由紀夫 / 村上春樹 / なんばパークス / ホワイティうめだ 等）。
  - 差し替えた問題も §10 の `acceptable` 策定ルールに従い、表記ゆれの許容漏れで落とさないよう事前に許容解を整える。判別対象語は `forbidden` に明示する（例: 綺麗、美味しそう、乾燥/完走、鑑賞/感傷/干渉、検討がつかなくて、船舶）。
  - 難度の目標帯（100問サンプル v2 実測）: `sweet-zenz-v1.2-small`・`shuntelligence-M5 (Converter-only)` 等の上位でも Clean 80〜85%、`zenz-v3.2-small/xsmall` は 70%前後。d1 は 15% 前後を維持し、d2 の一部を d3 へ再格付けして d3 を 20〜23% 程度にする（本番の 532/190 はその配分）。
  - 本番作問後も同様に、変更問題のみ再推論して難度帯を確認し、上位モデルが 90% を超える場合は d2 を中心に差し替える（詳細は §10.7）。

### 2.3 Clean Track 850問 — 文脈条件の配分

| stratum | 文脈なし (`none`) | 左のみ (`left`) | 左右 (`both`) | 計 |
|---|---:|---:|---:|---:|
| `smartphone_short` | 79 | 67 | 24 | 170 |
| `spoken` | 36 | 37 | 12 | 85 |
| `business` | 36 | 37 | 12 | 85 |
| `tech_web` | 36 | 37 | 12 | 85 |
| `proper_noun` | 40 | 38 | 7 | 85 |
| `numeric_units` | 40 | 39 | 6 | 85 |
| `orthography` | 39 | 37 | 9 | 85 |
| `long_context` | 34 | 48 | 88 | 170 |
| 合計（％） | 340（40%） | 340（40%） | 170（20%） | 850 |

- 文脈条件は `context_type` で明示する（`none` / `left` / `both`）。文脈なしのときは `left_context`・`right_context` とも空文字にする（`"なし"` のような文字列は入れない）。
- 左文脈は文の先頭または句読点の直後から始め、最大64文字。右文脈は文末または句読点の直前で終え、最大32文字。文の途中から機械的に切り出さない。
- 右文脈あり（`both` 170問）は、右文脈対応モデルでは右文脈あり／なしの両条件で同じ170問を評価できる。使えないモデルは右文脈なし条件のみを報告する。

### 2.4 難所タグ語彙と件数（本番1,000問の実績）

1問に複数タグを付けてよい（平均1.8〜2.5個）。

| tag | 定義 | Clean 目安 | Flick 目安 |
|---|---|---:|---:|
| `homophone` | 同音異義語の選択が難所 | 298 | 44 |
| `context-dependent` | 文脈がないと正解が一意に決まらない | 91 | 0 |
| `right-context-dependent` | 右文脈が正解を決める | 163 | 0 |
| `number-notation` | 数字表記（漢数字／算用数字）・読み下しが論点 | 130 | 3 |
| `orthographic-variant` | 送り仮名・表記ゆれ・異字同訓が論点 | 59 | 2 |
| `functional-word` | 機能語・補助用言の漢字／ひらがな選択が難所 | 68 | 8 |
| `proper-noun` | 固有名詞（一般的な変換ルールで対応できるもの） | 88 | 0 |
| `unpredictable-name` | 文脈から一意に決まらない固有名詞（知識が要る） | 19 | 0 |
| `colloquial-form` | 口語特有の表現（縮約・言いさし等） | 42 | 0 |
| `slang-abbreviation` | 略語・ネットスラング・カタカナ口語 | 1 | 10 |
| `over-kanji` | 過剰漢字・当て字の抑止が論点 | 54 | 1 |
| `latin-alnum` | 英字・英数字・記号が混在 | 52 | 0 |
| `unit-symbol` | 単位・記号（%、時刻、価格、住所等） | 31 | 0 |
| `typo-flick` | フリック誤タップあり（`flick_repair`） | 0 | 150 |
| `long-unit` | 長単位・複数文・段落 | 107 | 0 |
| `addon-dictionary` | 追加辞書依存（`requires_addon_dict: true` と対応） | 90 | 0 |
| `basic-maintenance` | 基本・維持枠（d1） | 128 | 0 |
| `double-homophone` | 同一文・近接文脈内に同じ読みの同音異義語が複数回登場し、書き分けが必要（Clean のみ・2026-12-19 追加要件） | 20 | 0 |

- 件数は延べ数（1問に複数タグがあるため合計は問題数を超える）。上表は本番1,000問の実績で、正本は `manifest.json` の `counts.tags`。
- 同音異義語の書き分け（`double-homophone`）: Clean Track 内に 20問（`smartphone_short` 6問・`long_context` 12問・`orthography` 2問）を自然な文で組み込む。例:「橋の上で箸を落としそうになった」「雨の日は飴をなめながら歩く」「体重を量ってから、時間を計る」。言葉遊びの早口言葉は使わない。
- 追加辞書依存: Clean 90問 ＋ Flick 0問（全問 `requires_addon_dict: false`）。`proper_noun` の一部（`addon-dictionary`）、`tech_web` の一部、`latest_terms`、`unit-symbol` の固有名詞などに置く。Flick Typo Track では固有名詞（地名・人名・作品名・専門ブランド・IT固有名）・追加辞書が必要な語を出題しない（辞書不足ノイズを混ぜず、一般語彙で純粋にタイポ補正と変換力を測る）。
- タグは「その問題の難所」を表す。単にジャンルを示すためだけに付けない（ジャンルは `stratum` / `category`）。
- タグ語彙の設計は AJIMEE-Bench（JWTD_v2）の語彙・評価観点を参照している（出典・ライセンス境界は §7.1）。

### 2.5 Flick Typo Track 150問 — 層と誤り型

層の内訳

| stratum | 問数 | 内容 |
|---|---:|---|
| `flick_repair` | 150 | 誤タップあり（`input` ≠ `clean_input`）。誤った読み → 正解表記 |
| 合計 | 150 | |

`flick_repair` 150問の誤り型（14コード・合計150問）

| error_type | 問数 | 定義・例 |
|---|---:|---|
| `same_key_direction` | 29 | 同じキー内で90度隣り合うフリック方向へズレる（例: かキー左「き」→ 上「く」・下「こ」、主軸。左↔右・上↔下の180度真逆は0件（禁止）） |
| `adjacent_key_same_direction` | 19 | 隣接キーを同じ方向でフリック（例: あキー上「う」→ かキー上「く」） |
| `adjacent_key_tap` | 17 | 隣接キーを中心タップ（例: あキー上「う」→ かキー中央「か」） |
| `direction_to_center` | 8 | 方向フリックすべきところを中心タップ（例: わキー上「ん」→「わ」、控えめに配置） |
| `modifier_omission_dakuten` | 21 | 濁点・半濁点キーの押し忘れ（例: 「ぎ」→「き」、「ぱ」→「は」） |
| `modifier_mismatch` | 11 | 濁点・半濁点のタップ回数ズレ（例: 「ぷ」→「ぶ」） |
| `modifier_omission_small` | 12 | 小文字キーの押し忘れ（例: 「っ」→「つ」、「ゃ」→「や」） |
| `prolonged` | 9 | 長音「ー」の抜け（例: 「こーひー」→「こひー」） |
| `deletion_sokuon` | 5 | 促音「っ」の脱落（例: 「きって」→「きて」） |
| `nasal` | 4 | 撥音「ん」の脱落（例: 「ほんやく」→「ほやく」） |
| `transposition` | 6 | 隣接文字の入れ替わり（例: 「きこ」→「こき」） |
| `insertion_double` | 2 | 同じ文字の重複（重複打鍵） |
| `deletion` | 2 | 1文字脱落（`deletion_sokuon` / `nasal` 以外） |
| `two_errors` | 5 | 1つの入力に2箇所の誤り（主イベント ＋ `typo.second_error`） |
| 合計 | 150 | |

- `modifier_extra`（プラス動作：清音→濁音のように、押すはずのない「゛゜小」キーを足す誤り）は 0件。`modifier_mismatch` は濁点↔半濁点の同一文字内のズレのみ。
- `same_key_direction` は 90度隣接方向へのズレのみとし、左↔右・上↔下の180度真逆は 0件。
- 誤り型の分類は、so-5699 が公開する `so-5699/japanese-flick-typo-correction-benchmark`（データ: CC BY 4.0／コード: Apache-2.0、v1 凍結 2026-12-17）の誤り型分類を参照・継承している。同ベンチの非 `none` 12コードのうち 11コード（`same_key_direction`, `adjacent_key_same_direction`, `adjacent_key_tap`, `direction_to_center`, `modifier_omission_dakuten`, `modifier_omission_small`, `deletion_sokuon`, `transposition`, `insertion_double`, `deletion`, `two_errors`）を本ベンチでも使う。本ベンチ向けに `modifier_mismatch`・`prolonged`・`nasal` の3コードを追加し、`modifier_extra` は採用しない（0件）。
- 1問につき誤りは1箇所（`two_errors` は2箇所、うち1つを主イベントとして `typo` のフラットフィールドに、もう1つを `typo.second_error` に記録）。1入力あたりの誤りは最大2箇所。

Flick Typo Track の文脈・難易度配分

| 層 | none | left | both | 計 | d1 | d2 | d3 | 計 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `flick_repair` | 64 | 71 | 15 | 150 | 0 | 105 | 45 | 150 |
| 合計 | 64（42.7%） | 71（47.3%） | 15（10.0%） | 150 | 0 | 105 | 45 | 150 |

- 場面（`flick_repair` 150問）: `daily_chat` 41 / `business` 40 / `tech_web` 20 / `travel` 14 / `food` 14 / `health` 14 / `school` 7。
- Flick Typo Track は固有名詞なし（地名・人名・作品名・専門ブランド・IT固有名詞を出題しない。`requires_addon_dict: false` を全150問に固定）。`tech_web` 場面も一般語彙のIT・Web用語（例: けしゴム的な語ではなく「ファイル」「ログイン」「バックアップ」等の一般化した語）に限る。
- 文脈は短いもの限定（左文脈は最大20文字目安）。左右文脈は10%にとどめる。
- `observed_is_common_reading: true`（観測された誤入力が、別の実在する語の読みと同じ）の問を `flick_repair` に置く（本番 27/150問＝18.00%、2026-12-21 差し替え後）。判定単位は「誤りを含む文節を読み下し、その中の内容語（名詞・動詞・形容詞・副詞など）が、別の実在する語・一般的な表現として成立するか」とする（2026-12-19 再監査で明記）。固有名詞・専門用語だけの一致、語の一部だけの一致、文脈適合性では判定しない。例: `かんどうする`=感動する、`ホンデ`=本で（内容語「本」）、`マタ`=また、`コハン`=湖畔 は true、`かいじしつ`・`かいなは`・`ていきゅつ`・`てもり`・`ぶろていん`・`けこう`・`とうろ`・`ナンキ`（南紀は固有名詞のみ）・`ネンケン`（年券は専門語）・`ヌクマン` は false。誤補正・有害な補正の分析用。
- `flick_repair` への「変換難所」組み込み（v2 追加・2026-12-19）:
  - `flick_repair` の 約半数（150問中目安） は、`clean_input`（誤タップを直した正しい読み）から `expected` への変換自体が d2/d3 の難所になる文で構成する。誤タップ補正だけできても変換で落ちる問題を混ぜ、`clean_input` 基準 acc@1 の飽和（全モデル100%）を防ぐ。
  - 難所の内訳目安: 文脈依存の同音異義語（見当/検討、先方/戦法、感想/乾燥・完走、鑑賞/感傷 等）、表記規範（綺麗→きれい、美味しそう→おいしそう、形式名詞・副詞のひらがな）、数詞・単位、複合動詞・サ変動詞など。Flick Typo Track では固有名詞（地名・人名・作品名・専門ブランド/IT固有名）は出題しない（辞書未登録による減点ノイズを避けるため）。残り約半数は基本・補正確認枠（従来どおりの易しめの文）とする。
  - 12キー配列の物理制約（修飾キー＋フリック方向のみ、プラス動作なし・180度真逆なし）と読み一致は従来どおり厳守する（`clean_input`・`expected` の読み対応、`typo` メタデータの物理整合性を自動検証）。

## 3. 作問ルール

### 3.1 出典・書き下ろし

- 全1,000問を完全新規の書き下ろしにする。Wikipedia、青空文庫、既存コーパス、既存ベンチ（AJIMEE v1/v2、ZeroConvert-IME、so-5699フリック訂正ベンチ等）からの抜き出し・改変・言い換えは禁止。
- 実在の私人の名前・連絡先・住所・勤務先など個人情報を入れない。固有名詞は公共性の高い駅名・施設名・作品名などに限る。
- 1文は実生活でスマホに入力する自然な日本語にする。不自然なテスト用文（「今日は学校に行きます」の羅列）にしない。
- 1問につき 難所を1つ以上（d2/d3）。d1 は基本・維持枠として難所を入れない。

### 3.2 入力（`input`）と読みの決め方

- `input`（および Flick の `clean_input`）はすべて全角カタカナで書く（2026-12-19 仕様変更「インプットはカタカナにしてすべて」）。ひらがな・漢字・半角カナ・ASCII の英数字は混入させない。
- 使える文字は全角カタカナ（U+30A1〜U+30F6）・長音符 `ー`・許諾記号（`、` `。` `？` `！` `：` `・`）のみ。例: `きょうはあめ` → `キョウハアメ`、`こーひー` → `コーヒー`。
- 英字略語・URL・数字も読み下しを全角カタカナで書く（例: `API`→`エーピーアイ`、`URL`→`ユーアールエル`、`10%`→`ジュッパーセント`、`3`→`サン`）。「打ったままの英数字」は採用せず、latin_abbrev 30問も全問カタカナ読み下しで統一する。読みが割れる語は代表的な読みで収録する（例: `GA4` は `ジーエーフォー`、`スプラトゥーン3` は `スプラトゥーンスリー`）。
- 長音は発音どおりに書く（カタカナ語は「ー」、和語は「オウ」「エイ」など。例: `コーヒー`, `コウニュウ`）。
- 数詞＋単位・助数詞は自然な音便・促音読み（例：10%＝`ジュッパーセント`、1分＝`イップン`、6本＝`ロッポン`、30分＝`サンジュップン`）を用いる。非音便表記は使わない。
- 助詞・送り仮名を含め、読みをそのまま全角カタカナにしたものを入力する（例: `依存`→`イゾン`）。句読点は `、` `。` を使い、入力に対応する句読点を `expected` にも持つ。
- `input`（Flick は `clean_input`）をひらがなに写した読みは、`expected` および各 `acceptable` の読みと完全一致しなければならない（第8章の検算・`reading_check.py`）。
- `expected` は正規解1件（原文どおりの表記）。`expected` の読みを1文字（形態素）単位で `input` に戻したとき、完全に一致しなければならない（第8章の検算を実施）。

### 3.3 `acceptable`（許容解）のルール

- 正規解と同じ読みで、一般に妥当な異表記だけを最大8件入れる（仕様上の許容上限は `acceptable` 配列で最大8件。独立な表記揺れの組み合わせを閉包登録するため。2026-12-19 再監査で4→8件に拡張）。判定は「語」単位・問題の観点単位で行い、その問題が何を問うているか（`stratum` / `category` / `tags` / `forbidden`）で許容を決める。
- 表記ゆれ辞書（2026-12-19 再監査版・`audit_fixes.py` の `apply_acceptable_rules()` で全1,000問に機械適用）: 次の規則を expected と既存 acceptable に閉包適用し、独立な揺れの組み合わせも最大8件まで登録する（`c-0180`・`c-0271` は `expected` を含め8通りになるため `acceptable` は7件で、これが実データの最大登録数。全8通りを登録済み）。
  - すこし／少し: standard は「少し」。expected「少し」→ acceptable「すこし」を追加し、「少し」を forbidden に入れない。
  - 分かる／わかる: expected の「分か」→ acceptable の「わか」、expected「わかり」→ acceptable「分かり」。
  - 私／わたし: expected「私」→ acceptable「わたし」（「私服」は対象外）。逆方向も可。
  - 様子／ようす: 相互に acceptable。
  - いたします／致します、いただけます／頂けます、いただければ／頂ければ: 相互に acceptable。
  - ください／下さい: 相互に acceptable（2026-12-19 ユーザー選択により追加。補助動詞「ください」の漢字表記「下さい」も許容し、全該当問へ機械適用）。
  - 後で／あとで: 相互に acceptable（2026-12-19 再監査で辞書に明記。expected「後で」→ acceptable「あとで」、expected「あとで」→ acceptable「後で」）。
  - お疲れさま／お疲れ様、かわりに／代わりに、お互いに／おたがいに、無くさ／なくさ: 相互に acceptable。
  - 収めた／納めたは表記ゆれ辞書に入れない: 異字同訓の書き分け対象として扱う（`c-0645` は expected「写真に収めた」・forbidden「納めた」）。
  - あとは／後は: 「あとは」開きを正とし、「後は」は acceptable に追加しない（over-kanji 問題では forbidden として維持してよい）。
  - 数詞漢数字⇔算用数字: expected の算用数字＋単位・助数詞（分・秒・時・日・月・年・円・人・本・個・枚・回・歳・冊・台・階・匹・杯・つ・店目・番・号・度・点・キロメートル・リットル・メートル・ヘクタール・グラム・% など）を漢数字表記に一括変換した全文形を追加（例: `30分`→`三十分`、`2.5時間`→`二点五時間`、`150店目`→`百五十店目`、`10%`→`十パーセント`）。逆に漢数字 expected の代表例には算用数字形を明示追加する（例: `九時だよ`→`9時だよ`）。
- 入れないもの: 別の読みの語、単なる言い換え・当て字（「済みません」等の非標準表記は acceptable に入れない）、誤変換、標準から外れる古い表記、及び `forbidden` と矛盾する表記。
- `acceptable` の各要素も `expected` と同じ読みに対応する。全角/半角の差は `width` 指標で扱い、acceptable には追加しない。
- 表記が一つに定まらない語を `expected` に選ばない。`expected` は最も標準的な1件にする。
- 入力が全角カタカナになったため、入力文字列そのままの表記が acceptable になることはない。

### 3.4 `forbidden`（禁止表記）のルール

- `forbidden` は部分文字列一致（contains）で判定する。出力（正規化後）に含まれたら即不正解（理由 `forbidden`）。
- 1要素は2文字以上。1文字の禁止語は誤爆するため禁止（ZeroConvert の `石`・`件` 問題の回避）。
- `forbidden` の文字列は `expected` または `acceptable` の部分文字列になってはいけない。`expected` が forbidden に入る状態・acceptable と forbidden が矛盾する状態は検証でエラーにする。
- 入れるもの: 同音異義語ミス（例: `規格書`, `無用`, `政権`, `階数`, `県`, `変える`, `速い`）、過剰漢字・当て字ミス（例: `取り敢えず`, `連絡だけして置いて`, `調べて見て`）、明らかな誤変換（例: `確認仕様`, `待ち合わせ様`, `一つに搾る`）。
- 表記選択の運用方針（2026-12-19 明記）: over-kanji / hiragana_open 等でその語自体が判別対象の場合は禁止語（`美味しい`, `後は` 等）を forbidden に残して採点根拠を明示する。一方、別の観点を問う問題で標準的な異表記にすぎない語（例: 料理手順の冒頭の `初めに`、`少し`）は forbidden にせず acceptable に回す。文脈に合わない無関係な forbidden は置かない。
- 無理に埋めない。妥当な禁止例が無い問題は `[]` でよい。

### 3.5 文脈（`left_context` / `right_context`）

- `left_context`: 会話の相手の直前の発言、自分の確定済み文、文書の前文・見出しなど。文頭・句読点の直後から始め、最大64文字。
- `right_context`: 文の続き・確定前の後半。文末・句読点の直前まで、最大32文字。
- 文脈がない問題は空文字 `""`。`"なし"` 等のプレースホルダは使わない。
- `context_type` と文脈の有無を一致させる（`none` なら両方空、`left` なら左のみ、`both` なら両方非空）。
- 左右文脈の問題は、右文脈を削ると正解が一意でなくなるように設計する（`right-context-dependent` タグを付ける）。

### 3.6 1問ごとのメタデータ

- `tags` は第2.4節の語彙から1つ以上。`difficulty` は1〜3。`unit` は `bunsetsu` / `clause` / `sentence` / `paragraph`。
- `requires_addon_dict`: 標準辞書（追加辞書なしのベースライン）では正解に届かない語を含むなら `true`。迷うものは、標準辞書のみのベースライン（mozc等）で正解できるか確認してから決める。
- `annotation`: 読み検算・人手レビュー回数を記録する。

---

## 4. 12キーフリック誤タップ仕様

### 4.1 12キー配列とキー座標・方向

標準的な日本語12キーフリック（iOS/Androidの10かなキー＋小文字キー＋濁点キー）を前提とする。座標は (x, y)（x: 0=左列,1=中列,2=右列／y: 0〜3行）。キー間の隣接はマンハッタン距離1（上下左右）。

```
         x=0        x=1        x=2
y=0      ア         カ         サ
y=1      タ         ナ         ハ
y=2      マ         ヤ         ラ
y=3    小文字       ワ        濁点
```

各キーのフリック方向 → 全角カタカナ（`input`/`clean_input` が全角カタカナのため、キー・方向・修飾の定義もカタカナ基準で統一）

| キー | center | left | up | right | down |
|---|---|---|---|---|---|
| ア | ア | イ | ウ | エ | オ |
| カ | カ | キ | ク | ケ | コ |
| サ | サ | シ | ス | セ | ソ |
| タ | タ | チ | ツ | テ | ト |
| ナ | ナ | ニ | ヌ | ネ | ノ |
| ハ | ハ | ヒ | フ | ヘ | ホ |
| マ | マ | ミ | ム | メ | モ |
| ヤ | ヤ | — | ユ | — | ヨ |
| ラ | ラ | リ | ル | レ | ロ |
| ワ | ワ | ヲ | ン | ー | — |

修飾キー

| 修飾キー | 役割 | `modifier` 値 |
|---|---|---|
| 小文字キー | 次の文字を小文字化（ァィゥェォャュョッヮ） | `small` |
| 濁点キー | 濁音（ガギグゲゴ、ザジズゼゾ、ダヂヅデド、バビブベボ、ヴ）、半濁音（パピプペポ）を付ける | `dakuten` / `handakuten` |
| なし | 修飾なし | `none` |

- `ー` は「ワ」キーの右フリック。
- 方向の値は `center` / `left` / `up` / `right` / `down` の5種。位置のない方向（「ヤ」の左右、「ワ」の下）は生成しない。
- 「キー名」はかなキーの中心文字（例: 「ギ」のキーは「カ」、方向は `left`、修飾は `dakuten`）。`typo` の `intended_char` / `observed_char` も全角カタカナで記録する。

### 4.2 誤り型の定義（14コード）

| error_type | 物理的な定義 | メタデータの関係 |
|---|---|---|
| `same_key_direction` | 同じキーで別方向フリック | `intended_key == observed_key`、方向が異なる |
| `adjacent_key_same_direction` | 隣接キー（距離1）で同じ方向 | キーが隣接、方向が同じ |
| `adjacent_key_tap` | 隣接キーを中心タップ | キーが隣接、`observed_direction == center` |
| `direction_to_center` | 非中心の方向フリックを中心タップ | 同じキー、`intended_direction != center`、`observed_direction == center` |
| `modifier_omission_dakuten` | 濁点・半濁点キーの押し忘れ | かなのベース・キー・方向は同じ、修飾が付く→なし |
| `modifier_mismatch` | 濁点・半濁点のタップ回数ズレ | 同一文字内（半濁点↔濁点） |
| `modifier_omission_small` | 小文字キーの押し忘れ | 小文字→大文字（例: ッ→ツ、ャ→ヤ）。キー・方向は同じ |
| `prolonged` | 「ー」の抜け・余分・位置ずれ | `intended_char`/`observed_char` のどちらかが `ー`、または脱落・挿入 |
| `deletion_sokuon` | 促音「ッ」の脱落 | `intended_char == "ッ"`, `observed_char == ""` |
| `nasal` | 撥音「ン」の脱落・過剰 | `intended_char` か `observed_char` が `ン`、または片方が空 |
| `transposition` | 隣接2文字の入れ替わり | `intended_char`/`observed_char` は2文字の文字列 |
| `insertion_double` | 同じ文字の重複（重複打鍵） | `intended_char == ""`、`observed_char` が重複した文字 |
| `deletion` | 1文字脱落（ッ・ン以外） | `intended_char` が落とした文字、`observed_char == ""` |
| `two_errors` | 1入力に2箇所の誤り | 主イベントをフラットに、2つ目を `typo.second_error` に |

### 4.3 誤りメタデータの持ち方

`typo` オブジェクト（Flick Typo Track のみ）:

| フィールド | 型 | 内容 |
|---|---|---|
| `error_type` | string | 4.2の14値 |
| `is_clean` | bool | `false`（Flick Typo Track は全問が誤りを含む） |
| `error_position` | int | `clean_input` の0始まりインデックス（最初の誤りの位置） |
| `intended_char` | string | 正しい文字（1文字、転置は2文字、`insertion_double` は空文字、`two_errors` は主イベント） |
| `observed_char` | string | 実際に入力された文字（1文字、転置は2文字、脱落は空文字） |
| `intended_key` | string \| null | 正しい文字のベースかなキー（例: 「ギ」なら `"カ"`）。転置・挿入・削除など該当しない場合は `null` |
| `observed_key` | string \| null | 観測された文字のベースかなキー（全角カタカナの中心文字） |
| `intended_direction` | string \| null | `center` / `left` / `up` / `right` / `down` |
| `observed_direction` | string \| null | 同上 |
| `intended_modifier` | string \| null | `none` / `dakuten` / `handakuten` / `small` |
| `observed_modifier` | string \| null | 同上 |
| `observed_is_common_reading` | bool | 観測された入力が、別の実在する語の読みとして成り立つか。判定単位は「誤りを含む語（文節内の内容語）をそのまま読んだときに実在の語・一般的な表現として成立するか」で、語の一部一致は false（例: `カンドウスル` = 感動する → true、`カイジシツ`・`カイナハ` → false） |
| `second_error` | object \| omitted | `two_errors` のみ。`error_position` / `intended_char` / `observed_char` / `intended_key` / `observed_key` / `intended_direction` / `observed_direction` / `intended_modifier` / `observed_modifier` を持つ |

インデックスと文字列の規則

- `error_position` は `clean_input` に対する0始まりの位置。
  - 置換（方向ミス・濁点等）: 置き換えた文字の位置。
  - `deletion` / `deletion_sokuon` / `nasal`（脱落）: 落とした文字の位置。
  - `insertion_double`: 重複元の文字の位置（重複文字はその直後に挿入）。
  - `transposition`: 入れ替わった2文字の先頭の位置。
  - `prolonged` の挿入: 余分な「ー」の直前の位置。脱落: 「ー」の位置。
- 例: `clean_input = "カイギシツ…"`、`error_position = 2`、`intended_char = "ギ"`、`observed_char = "キ"`。
  このとき `input` は `clean_input` の位置2を `observed_char` に置き換えたものと一致しなければならない（`deletion` は位置を削除、`insertion_double` は直後に挿入）。
- `two_errors` の `error_position` は主イベントと `second_error` のうち小さい位置を主イベントとし、`second_error.error_position` は主より大きい（例: 位置2の濁点方向ミスを主、位置6の小文字忘れを副）。

### 4.4 物理的整合性の検証（自動チェック）

作問後にスクリプトで全問を検査し、1つでも不整合があれば不合格にする。

1. `input` が `clean_input` から `typo` のイベントを適用した文字列に一致する。
2. `intended_char` / `observed_char` から引いたキー・方向・修飾が、4.1の配列と一致する。
3. `error_type` の関係（4.2の表）を満たす（同じキー／隣接／方向／修飾など）。
4. `two_errors` は主イベントと `second_error` の両方が独立に整合する。
6. `input`・`clean_input` は全角カタカナ（U+30A1〜U+30F6）・長音符 `ー`・許諾記号（`、` `。` `？` `！` `：` `・`）のみ。ひらがな・漢字・半角カナ・ASCII の英数字を含まない。
7. 単一要素変化（2026-12-19 追加）: `two_errors` 以外の置換系 error_type は、キー・方向・修飾のうち1系統だけが変化する。キー／方向系（`same_key_direction`・`adjacent_key_same_direction`・`adjacent_key_tap`・`direction_to_center`）は修飾が不変、修飾系（`modifier_omission_dakuten`・`modifier_mismatch`・`modifier_omission_small`）はキー・方向が不変であること（例: キー移動と濁点脱落の同時発生は不合格）。`two_errors` は主・副の各イベントがこの基準を満たす。
8. `expected`・`acceptable`・`forbidden` の整合（2026-12-19 追加）: `expected` が forbidden に含まれない、forbidden が `expected`/`acceptable` の部分文字列でない、`acceptable` と forbidden が同一・包含関係で矛盾しない、重複がない。
9. `long_context` の整合（2026-12-19 追加）: 全170問で `left_context + input + right_context` が60〜150文字、`unit` が 2.1 の実体規則と一致（`multi_sentence` は input に文末記号 `。？！` が2つ以上、`paragraph_bullets` は `・` を含む、`document_style` の件名・名詞句（c-0825/0831/0832）は `bunsetsu`）。

### 4.5 入力表記の注意

- `input_mode` は Flick Typo Track では `flick_kana`（フリック由来のカタカナ読み。入力文字は全角カタカナ）。Clean Track は `kana`（同じく全角カタカナ入力）。
- `input` は誤りを含む読み、`clean_input` は誤りを除いた元の正しい読み。
- 1文字の誤りは「読み」の上でのみ表現する（画面上の位置やキーボードのフォントには依存しない）。

---

## 5. JSONL スキーマ定義

- 形式: UTF-8、1行1問、JSONオブジェクト（JSON Lines）。
- フィールドは2トラックで共通。Flick Typo Track のみ `clean_input` と `typo` を追加する。
- サンプル（`ime-bench-v1-samples-100.jsonl`）は本番1,000問とは別枠で、本番ファイルには含めない。

### 5.1 共通フィールド

| フィールド | 型 | 必須 | 説明 |
|---|---|---|---|
| `bench_version` | string | ○ | `"1.0"`（データセット版） |
| `id` | string | ○ | 一意ID（例: `ime-bench-v1-c-0001`, `ime-bench-v1-f-0001`）。全1,000問の中で一意 |
| `track` | string | ○ | `clean` / `flick_typo` |
| `stratum` | string | ○ | Clean: 8場面（2.1）。Flick: `flick_repair` |
| `category` | string | ○ | 細分類（2.1のcategory）。Flick は場面カテゴリ（`daily_chat` / `business` / `tech_web` / `travel` / `food` / `health` / `school`） |
| `input_mode` | string | ○ | `kana`（Clean）／`flick_kana`（Flick） |
| `context_type` | string | ○ | `none` / `left` / `both` |
| `left_context` | string | ○ | 左文脈。なしは空文字。最大64文字 |
| `right_context` | string | ○ | 右文脈。なしは空文字。最大32文字 |
| `input` | string | ○ | 入力する読み（全角カタカナのみ＋長音符・許諾記号）。Cleanは正しい読み、Flickは誤り混じりの読み |
| `clean_input` | string | Flickのみ | 誤りを除いた正しい読み（全角カタカナのみ）。`input` とは異なる |
| `expected` | string | ○ | 正規解1件 |
| `acceptable` | string[] | ○ | 許容解（仕様上の許容上限は最大8件、無ければ `[]`。実データの最大登録数は `c-0180`・`c-0271` の7件〔§8〕） |
| `forbidden` | string[] | ○ | 禁止部分文字列（2文字以上、無ければ `[]`）。出力に含まれたら不正解 |
| `tags` | string[] | ○ | 難所タグ（2.4の語彙、1つ以上） |
| `expected_action` | string | ○ | `convert`（Clean）／`repair`（flick_repair） |
| `unit` | string | ○ | `bunsetsu` / `clause` / `sentence` / `paragraph` |
| `difficulty` | int | ○ | `1` / `2` / `3`（2.2） |
| `requires_addon_dict` | bool | ○ | 標準辞書外の追加辞書が無いと正解できない語を含むか |
| `source` | string | ○ | `original`（全件。v1は全問書き下ろし） |
| `license` | string | ○ | `CC BY 4.0`（公開ライセンス。全レコードこの値で統一。§7.1） |
| `provenance` | object | ○ | `{ "method": "human_written", "created_at": "YYYY-MM-DD" }` |
| `annotation` | object | ○ | `{ "reading_check": "human+script", "review_count": 1, "physical_check": "script"（Flickのみ） }` |

### 5.2 Flick Typo Track 追加フィールド

| フィールド | 型 | 説明 |
|---|---|---|
| `clean_input` | string | 誤りを除いた正しい読み（上表のとおり） |
| `typo` | object | 4.3の誤りメタデータ（`error_type` / `is_clean` / `error_position` / `intended_char` / `observed_char` / `intended_key` / `observed_key` / `intended_direction` / `observed_direction` / `intended_modifier` / `observed_modifier` / `observed_is_common_reading` / 任意で `second_error`） |

### 5.3 レコード例

Clean Track

```json
{"bench_version": "1.0", "id": "ime-bench-v1-c-s04", "track": "clean", "stratum": "smartphone_short", "category": "daily_chat", "input_mode": "kana", "context_type": "both", "left_context": "コピー機が紙切れで困ってたら、", "right_context": "。おかげで資料が間に合った", "input": "カミヲワケテクレタ", "expected": "紙を分けてくれた", "acceptable": [], "forbidden": ["髪を分けてくれた", "神を分けてくれた"], "tags": ["homophone", "context-dependent", "right-context-dependent"], "expected_action": "convert", "unit": "clause", "difficulty": 2, "requires_addon_dict": false, "source": "original", "license": "CC BY 4.0", "provenance": {"method": "human_written", "created_at": "2026-12-18"}, "annotation": {"reading_check": "human+script", "review_count": 1}}
```

Flick Typo Track（repair）

```json
{"bench_version": "1.0", "id": "ime-bench-v1-f-s04", "track": "flick_typo", "stratum": "flick_repair", "category": "business", "input_mode": "flick_kana", "context_type": "left", "left_context": "明日の打ち合わせ、", "right_context": "", "input": "カイキシツヲヨヤクシテオイテ", "clean_input": "カイギシツヲヨヤクシテオイテ", "expected": "会議室を予約しておいて", "acceptable": [], "forbidden": ["予約して置いて"], "tags": ["typo-flick"], "expected_action": "repair", "unit": "sentence", "difficulty": 2, "requires_addon_dict": false, "source": "original", "license": "CC BY 4.0", "provenance": {"method": "human_written", "created_at": "2026-12-18"}, "annotation": {"reading_check": "human+script", "review_count": 1, "physical_check": "script"}, "typo": {"error_type": "modifier_omission_dakuten", "is_clean": false, "error_position": 2, "intended_char": "ギ", "observed_char": "キ", "intended_key": "カ", "observed_key": "カ", "intended_direction": "left", "observed_direction": "left", "intended_modifier": "dakuten", "observed_modifier": "none", "observed_is_common_reading": false}}
```

### 5.4 バリデーションルール（出荷前チェック）

- 必須フィールドの有無、型、enum値。
- `id` 一意、`input` の重複（同一 `(track, input, left_context, right_context)`）なし。
- `acceptable` は最大8件（仕様上の許容上限。実データの最大登録数は7件〔§8〕）、`expected` と正規化後に重複しない、同じ読みに対応する。
- `forbidden` は各要素2文字以上、`expected`・`acceptable` の部分文字列でない、重複なし。
- `context_type` と左右文脈の有無の整合、文脈長（64/32文字以内）。
- Flick: 4.4の物理整合性チェック、`clean_input` の存在、`expected_action` の整合。
- 読み検算: 全問、`input`（Flickは `clean_input`）と `expected` の読み対応を1文字（形態素）単位で照合した記録を残す。
- 入力文字種（2026-12-19 追加）: 全1,000問の `input`・Flick `clean_input` が全角カタカナ（U+30A1〜U+30F6）・`ー`・許諾記号のみで、ひらがな・漢字・英字・数字の混入0件。
- Flick 単一要素変化（同）: `two_errors` 以外でキー・方向・修飾の複数要素が同時に変わっていない。
- `expected`・`acceptable`・`forbidden` の整合（同）: `expected` が forbidden に含まれない、acceptable と forbidden が矛盾しない。
- `long_context`（同）: 全170問で `left_context + input + right_context` が60〜150文字、`unit` と `category` が実体規則に一致。

### 5.5 マニフェスト

- 問題セットは分割しない（全1,000問＝通常入力850問＋フリック誤り150問を1本の評価セットとする）。本番レコードは `split` フィールドを持たない。
- `manifest.json` を件数の正本とする（version、総数、track/stratum/category/error_type/difficulty/context の件数、`requires_addon_dict` 件数、ライセンス、ファイルの SHA-256 / MD5）。README の数値は manifest から自動生成する。
- v1.0 で全1,000問を凍結し、`EVALUATION_LEDGER.md` に評価日・構成・スコアを記録する。本ベンチマークは全1,000問を正解ラベル付きでオープン公開する自己採点用ベンチマークであり、隠された未見のテストではない（§0-8）。

## 6. 採点ルールと指標

### 6.1 正規化

採点前に、予測出力と参照（`expected`＋`acceptable`）・`forbidden` に同じ正規化を適用する。

1. `clean`（デフォルト）:
   - 改行 `\r`・`\n` を削除する。
   - 前後の空白（半角・全角スペースを含む）を除去する。
   - それ以外は何もしない。句読点・送り仮名・ひらがな／漢字・カタカナ／ひらがなの相互変換はしない。
2. `width`（オプション指標）:
   - `clean` の後、全角英数字・記号 U+FF01〜U+FF5E を半角（−0xFEE0）へ写像する。
   - NFKC は使わない。全角スペース・半角カナ・カナ／かな・漢数字／算用数字は変換しない（AJIMEE v2 の `normalize_width` と同じ方針）。
3. 正式値は `clean`（strict）とし、`width` 版は併記する。

### 6.2 判定手順（1問）

予測文字列を `h`、参照を `expected`＋`acceptable` とする（すべて正規化後の文字列で比較）。

1. `forbidden` のいずれかが `h` の部分文字列として含まれる → 不正解（`forbidden`）。他の判定より優先。
2. `h == expected` → 正解（`exact`）。
3. `h` がいずれかの `acceptable` と完全一致 → 正解（`acceptable`）。
4. それ以外 → 不正解（`mismatch`）。

- `width` 指標では、手順1〜3の比較を `width` 正規化後の文字列で行う。
- 部分一致・空白除去・カナ同一視などの追加の緩和は行わない（`acceptable` で明示的に許容したものだけ正解）。

### 6.3 Clean Track の指標

| 指標 | 定義 | 役割 |
|---|---|---|
| `acc@1 (strict)` | 6.2の正解率（`clean` 正規化）。主指標 | 直感的で互換性が高い |
| `acc@1 (width)` | 幅正規化後の正解率。副指標 | 全角/半角の差を除いた比較 |
| `MinCER` | 各参照（`expected`＋`acceptable`）への CER の最小値。CER = Levenshtein距離 / 参照長（参照が空なら inf） | 連続値の主指標。AJIMEE v2 と比較可能 |
| `corpus CER` | 各問の最近傍参照への Levenshtein 距離の総和 ÷ 参照長の総和 | 長さに左右されにくい連続値 |
| `macro acc@1` | 8場面の acc@1 の単純平均 | 場面構成の偏りを除いた比較 |
| 文脈条件別 acc@1 | `none` / `left` / `both` ごと。`context gain = both − none`、`left gain = left − none` | 文脈の効きを測る |
| 右文脈あり条件 | `both` 170問のうち、右文脈あり／なしの両条件の acc@1 | 右文脈対応モデルの評価 |
| 層別 | stratum / tag / difficulty / `requires_addon_dict`（標準辞書のみ／追加辞書あり）ごとの n・acc@1・MinCER | 苦手分野と辞書依存の可視化 |

- 主指標: `acc@1 (strict)` と `MinCER`。モデル比較の表はこの2つを先頭に並べる。
- `requires_addon_dict=true` の問題は「標準辞書のみ」と「追加辞書あり」の2行を必ず出す。見出しスコアは標準辞書のみで比較できるようにする。

### 6.4 Flick Typo Track の評価モードと指標

2つの評価モード

1. End-to-End モード（主）: タイポ補正レイヤー＋変換器の最終出力を、6.2の手順で採点する。
2. Converter-only モード（補助・耐性評価）: 補正をかけず、`input` をそのまま変換器に入れた結果を採点する。同じ問題の `clean_input` を変換器に入れた結果（`clean_input` 基準・天井）と比べる。

指標

| 指標 | 対象 | 定義 |
|---|---|---|
| End-to-End acc@1 | `flick_repair` 150 | 補正＋変換の最終出力が正解（6.2） |
| Converter-only acc@1 | `flick_repair` 150 | 補正なしで `input` を直接変換した結果が正解 |
| `clean_input` 基準 acc@1 | `flick_repair` 150 | `clean_input` を変換器に入れた結果が正解（天井） |
| 劣化幅（robustness drop） | `flick_repair` 150 | `clean_input` 基準 acc@1 − Converter-only acc@1（項目単位のペア差） |
| 有害な補正（harmful correction） | 全150 | End-to-End 出力が正解でなく、かつ最近傍参照への Levenshtein 距離が「補正なし変換の出力」への距離より大きい割合（改善どころか遠ざかった） |
| 誤り型別 | `flick_repair` 150 | `typo.error_type`（14コード）ごとの End-to-End と Converter-only の acc@1 |
| 方向・位置別（任意） | `flick_repair` 150 | 語頭／語中／語尾、フリック方向、キー別の acc@1 |

- 表には必ず Clean Track（変換器単体）／Flick Typo: Converter-only／Flick Typo: End-to-End／Flick Typo: clean_input 基準 を並べて報告する。

### 6.5 統計

- 全指標（全体・層別）に ブートストラップ95%信頼区間（再標本 10,000回、seed 固定＝`20261218`、パーセンタイル法）。n < 30 の層は「参考値」と注記する。
- モデルA vs モデルB は 項目単位のペア差ブートストラップ（同じ再標本で A−B を計算した差の95%CI）を推奨。`acc@1` の差は McNemar 検定も併記できる。
- 劣化幅（robustness drop）も項目単位のペア差として CI を付ける。
- 数値の丸め（2026-12-19 最終公開監査指摘 B 追加仕様）: 評価レポート等に記載する評価指標のパーセンテージ（%）および `pt` 差分は、CSV の4桁丸め値や表示値を流用せず、生の正解件数に基づく比率（例: 正解数 ÷ n。`work/ime-eval/summary_v1_1000.json` と予測ログから再採点した値）から計算し、小数第3位を四捨五入（ROUND_HALF_UP）して小数第2位まで表示する（例: 666/850 = 78.3529…% → 78.35%）。`pt` 差分も丸め前の生値同士の差を同じ規則で小数第2位に揃える（表示値同士の引き算とは 0.01pt ずれる場合がある）。AJIMEE 200問側の参考値など外部公表値、元ソースが小数第1位までの数値は元ソースの精度に従う。

### 6.6 レポーティング必須項目

- モデル名・パラメータ数・量子化（FP16/Q8/Q4等）・プロンプト形式・デコード設定（貪欲法 greedy／ビーム探索 beam）。
- 文脈の使い方（左のみ／左右）、文脈なし条件の有無。
- 候補統合モード（モデル単体か、N-best辞書候補足しか）。
- 使用辞書（標準のみ／追加辞書あり・語数）。
- Flick Typo Track の評価モード（End-to-End か Converter-only か、または両方）。
- 実行日、データセット版（`bench_version`）、採点正規化（`clean`／`width`）。

---

## 7. ライセンス・学習データとの重複対策・バージョン管理

### 7.1 ライセンス・出典・継承境界

- 本データセット（本番1,000問＋サンプル100問）の公開ライセンス: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)（SPDX: `CC-BY-4.0`）。出典表示（クレジット）とライセンスの明示、変更の表示を行えば、再利用・改変・再配布できる。
- 採点スクリプト・生成・検証スクリプト: リポジトリ側で MIT または CC0 1.0 を明記する（データ本体の CC BY 4.0 とは別）。
- 独自作成分（本プロジェクトの書き下ろし）: 全1,000問（＋サンプル100問）の例文・読み（`input` / `clean_input`）・`expected`・`acceptable`・`forbidden`・各問のタグ付け・`difficulty`・`unit`・文脈（`left_context` / `right_context`）・フリック誤タップ設計（位置・文字・キー・方向・修飾）・新規作成問題・許容解策定ルール・検証手順。第三者の文章・既存ベンチの問題文・データを抜き出し・改変・翻訳したものではない（重複検査の実測結果は §7.2・検証レポート§5）。
- 参照・継承した先行ベンチと境界:

| 参照先 | ライセンス | 参照・継承した内容（着想を含む） | 本データセットへの取り込み |
|---|---|---|---|
| `so-5699/japanese-flick-typo-correction-benchmark`（Hugging Face: `so-5699/japanese-flick-typo-correction-benchmark`。重複検査時点で参照したのは 1,847問版〔2026-12-17 凍結〕、現行公開版は仕様修正後の 1,800問） | データ: CC BY 4.0／コード: Apache-2.0 | フリック入力の誤り型分類のうち 11コード（`same_key_direction`, `adjacent_key_same_direction`, `adjacent_key_tap`, `direction_to_center`, `modifier_omission_dakuten`, `modifier_omission_small`, `deletion_sokuon`, `transposition`, `insertion_double`, `deletion`, `two_errors`）と誤り型の考え方（本ベンチで `modifier_mismatch`・`prolonged`・`nasal` を追加、`modifier_extra` は不採用） | 分類名・枠組みのみ継承。問題文・例文・読み・正解・許容解は不使用（重複検査の結果は検証レポート§5） |
| AJIMEE-Bench（`JWTD_v2` v1=200問／v2=628問、`@nya3_neko2` フォーク版） | JWTD 由来データ: CC BY-SA 3.0／独自ドメイン項目: CC0 1.0／評価コード・スクリプト: CC0 1.0 | タグ語彙の一部（`homophone` / `context-dependent` / `orthographic-variant` / `functional-word` / `proper-noun` / `unpredictable-name` / `colloquial-form` / `number-notation`）、評価観点（MinCER・accuracy@1 等）、許容解の列挙という設計の着想 | 問題文・データは不使用（ライセンス継承なし）。指標定義は互換。重複検査の結果は検証レポート§5 |
| ZeroConvert-IME（`g0083/ZeroConvert-IME`、conversion 840 / typo 450 / predictive 30 ほか） | 独自部分: All Rights Reserved（個人利用のみ、再配布不許諾）／ベンチマークデータの再配布ライセンスは不明記 | ベンチのカテゴリ構成・実IME想定の評価観点の着想、比較対象の参考値 | データは不使用・流用なし（重複検査のみ実施）。ライセンス上の制約があるため、文章・データの取り込みは行っていない |
| 日本語 Wikipedia ダンプ／zenz-v2.5-dataset／llm-jp-corpus 等 | 各出典のライセンス | 重複チェックの照合対象（§7.2） | 不使用。ローカル未取得のものは照合できていない（検証レポート§5） |

- その他の参考: Tatoeba 日本語文（CC BY 2.0 FR）と、so-5699 の既存公開データセット群（異字同訓・同音異義語・同形異音語・熟字訓・助数詞・話し言葉・関西弁・地名など）は、重複検査の照合対象としてのみ参照し、本データセットの例文には使用していない。
- レコード内 `license` フィールド（2026-12-19 最終公開監査指摘 A 対応）: 凍結 JSONL（`ime-bench-v1-1000.jsonl`・`ime-bench-v1-clean-850.jsonl`・`ime-bench-v1-flick-150.jsonl`）の全1,000問の `license` フィールドは `CC BY 4.0` に統一済み（本節・§5.1・`manifest.json` の `license` と一致）。この統一に伴い3ファイルの bytes・SHA-256・MD5 を再発行し、manifest・本仕様書・検証レポート・評価レポートの記載を新しい値に差し替えた。`input` / `expected` / `acceptable` / `forbidden` 等の採点対象・問題内容は変更しておらず、23評価行の再推論は不要。
- プロジェクトの README・データカード・manifest の `license` は CC BY 4.0 で統一し、出典表示文は README／`ATTRIBUTION.md` 等に記載する。外部データ（Wikipedia、青空文庫、既存ベンチ、公開コーパス等）の問題文・文章は v1 のデータには含めない。

### 7.2 学習データとの重複対策

1. 完全書き下ろし: 作問時に既存の文章を参照・コピーしない。テンプレートや定番例文（「きしゃがしゅざいする」等、既存ベンチに載っている文）をそのまま流用しない。
2. オーバーラップ検査: 完成後に全1,000問について、文字 12-gram（または15文字窓） の重複を以下と機械的に照合し、結果（0件または件数と該当ID）を公開する。
   - 日本語 Wikipedia ダンプ
   - JWTD v2 / AJIMEE-Bench v1・v2
   - ZeroConvert-IME のベンチ（conversion 840 / typo 450 / predictive 30）
   - `so-5699/japanese-flick-typo-correction-benchmark`（重複検査時点で参照したローカル版 1,847問〔2026-12-17 凍結〕。現行公開版は仕様修正後の 1,800問）
   - zenz 系の学習コーパス（zenz-v2.5-dataset / llm-jp-corpus 等、参照可能なもの）
   - so-5699 の既存公開データセット群
3. 重複が見つかった問題は書き直す。意図せず既存文に近くなった場合はフレーズを変える。
4. 作問記録（誰が・いつ・どう作ったか、`provenance` の `created_at`）を全件に残す。LLM を補助に使う場合は、最終文が新規であることと人手レビューを受けたことを `annotation` に明記する。
- 重複検査の実施結果（2026-12-19）: 作業ディレクトリに入手済みの外部コーパス・先行ベンチ（AJIMEE-Bench JWTD_v2、ZeroConvert-IME、`so-5699/japanese-flick-typo-correction-benchmark`、so-5699 の既存公開データセット群、Tatoeba 日本語文）に対して、全1,000問の `left_context + expected + right_context`・`expected`/`acceptable`・`input`/`clean_input` を、正規化完全一致と文字 12-gram で照合した。検査対象ファイル・件数・方法・一致件数と内容確認は `work/ime-bench-v1-validation-report.md` §5 と `work/ime-bench-v1-manifest.json` の `overlap_check`（全量: `work/ime-bench-v1-overlap-report.json`）を正本とする。日本語 Wikipedia ダンプ・zenz-v2.5-dataset・llm-jp-corpus はローカルに実体がないため未照合である旨を明記する。
- 照合結果の判定: 完全一致・12-gram 一致とも、定型の挨拶・ビジネス表現や一般的な言い回しの重なりに限られ、文全体の流用・改変は認められなかった（最長共通部分文字列は surface 17文字・reading 16文字）。そのため v1.0 では問題文の書き直しは行わず、この実測結果をそのまま公開する。詳細・該当ID・内容確認は検証レポート§5。

### 7.3 凍結・台帳・再現性

- v1.0 公開時に `manifest.json` の件数・ハッシュ（ファイルSHA-256）を固定し、テストセットを凍結する。以降の変更は新バージョン（v1.1 等）として扱う。
- 公開方針（2026-12-19 確定）: 全1,000問（通常入力850問＋フリック誤り150問）を正解ラベル付きでオープン公開する自己採点用ベンチマークであり、隠したテストセットで実力を測る評価ではない（§0-8）。問題セットの分割は行わず、全1,000問を1本の評価セットとして使う。README にも同じ位置づけを明記する。
- `EVALUATION_LEDGER.md` に、評価日・モデル・構成・スコアを記録する。
- 公開先（2026-12-19 確定）: リポジトリ名 `japanese-flick-kanakanji-benchmark`（公開予定: `so-5699/japanese-flick-kanakanji-benchmark`）。
- 公開 README の数値（件数・内訳）は manifest から自動生成し、手書きしない。
- 参考値として、従来型エンジン（mozc 等）と小〜中モデル（zenz 系等）を同じプロンプト・文脈設定で測ったベースラインを載せる。追加辞書あり／なし、文脈条件別の列を並べる。

---

## 8. 本番1,000問とサンプル100問

- 本番1,000問（2026-12-19 作成、同日監査対応・再監査対応で改訂）: `work/ime-bench-v1-clean-850.jsonl`（Clean 850行）／`work/ime-bench-v1-flick-150.jsonl`（Flick 150行）／`work/ime-bench-v1-1000.jsonl`（統合1,000行）。件数・内訳・ハッシュは `work/ime-bench-v1-manifest.json`、検証結果は `work/ime-bench-v1-validation-report.md` を正本とする。
  - 入力は全1,000問すべて全角カタカナ（`input`／Flick `clean_input`）。ひらがな・漢字・英数字の混入0件。
  - Clean 850: 場面 170/85/85/85/85/85/85/170、難易度 d1 128・d2 532・d3 190、文脈 none 340・left 340・both 170。`long_context` 170問はすべて `left_context + input + right_context` が60〜150文字（最短60・最長89）、unit は paragraph 95（long_context 内85＋その他）・bunsetsu 84・sentence 812・clause 9。
  - Flick 150: `flick_repair` 150（誤り型14コードを上表のとおり配分。旧・正常入力保持区分の38問は 2026-12-21 に `flick_repair` 38問へ差し替え済み）。文脈 none 64・left 71・both 15、難易度 d1 0・d2 105・d3 45。固有名詞0件・`requires_addon_dict: false` 全件・`modifier_extra` 0件・180度真逆0件。`observed_is_common_reading: true` は27問（18.00%）。
  - 分割なしの計1,000問（通常入力850問＋フリック誤り150問）で、各レコードは `split` フィールドを持たない。
  - `acceptable` は表記ゆれ辞書の機械適用後 243問に付与（空 757問）。実データの最大登録数は c-0180・c-0271 の7件（この2問は `expected` を含め8通りになるため `acceptable` は7件。仕様上の許容上限は最大8件）。
- サンプル100問（設計確認用・本番とは別枠）: `work/ime-bench-v1-samples-100.jsonl`（100行）、`work/ime-bench-v1-samples.jsonl`（同内容のミラー）、`work/ime-bench-v1-samples-preview.md`（v1校正時点の日本語プレビュー）。IDは `ime-bench-v1-c-s01` 〜 `c-s70`、`ime-bench-v1-f-s01` 〜 `f-s30`。2026-12-19 v2 難度調整済み（詳細は `work/ime-bench-100-v2-eval-report.md`）。本番1,000問には含めない。
- サンプル v2 実測（24行）: Clean 70問は平均 77.44%、上位 84.29〜85.71%、`zenz-v3.2-small/xsmall` 75.71%。Flick repair の `clean_input` 基準は平均 75.19%。

## 9. 今後の作業（v1.0 本番1,000問に向けて）

（第10章「acceptable 策定ルール」を本番作問の規範とする。）

1. 本番1,000問（Clean 850 ＋ Flick 150）の作問・検証（2026-12-19 完了：`work/ime-bench-v1-validation-report.md`）。
2. 読みのクロスチェック（形態素解析＋人手）と、12キー物理整合性の自動検証。
3. 12-gram オーバーラップ検査（7.2）と、重複の書き直し（2026-12-19 実施済み: 検証レポート§5・`work/ime-bench-v1-overlap-report.json`）。
4. `manifest.json` の生成、`EVALUATION_LEDGER.md` の開始。
5. ベースライン計測（mozc、zenz-v3.x 系の small/xsmall 等、追加辞書あり／なし、文脈条件別）と参考値の公開。
6. 採点スクリプトの単体テスト（正規化・forbidden・acceptable・幅正規化・空文字・漢数字の境界）と、ペア比較コマンドの整備。
7. 未決事項の確定: 追加辞書の定義（SudachiDict等の版）。公開リポジトリ名は 2026-12-19 に `so-5699/japanese-flick-kanakanji-benchmark`（正式名称: 日本語フリック入力 かな漢字変換ベンチマーク）で確定（ライセンス表記は 2026-12-19 に CC BY 4.0 で確定・§7.1。隠したテストセットは v1.0 では設けず、全1,000問を正解ラベル付きでオープン公開する・§0-8。必要なら v2 用に別途用意）。
8. v2 難度校正の実施（§10.7・本番1,000問の作問後に実施）: 本番1,000問の作問・acceptable 校正後、スマホ搭載クラスの上位モデル・zenz-v3.2 クラスで実測し、(1) 上位モデルが Clean 80〜85%・zenz-v3.2 が 70%前後に収まるか、(2) Flick repair の `clean_input` 基準が飽和しないか、を確認する。外れている場合は変更問題のみ再推論して d2（および一部 Flick repair）を差し替える。→ 2026-12-19 に本番1,000問・23評価行での実測評価を完了し、2026-12-21 に `zenz-v3.5-xsmall` を加えた 24評価行で再集計した（`work/ime-bench-v1-eval-report.md`。Clean 850問平均 79.53%、範囲 73.76〜83.06%）。同日、Flick の旧・正常入力保持区分38問を実際の誤タップ問題38問へ差し替えて再推論・再集計した（Clean 850問の結果は不変）。難度再調整は次版の検討事項とする。

---

## 10. `acceptable` 策定ルール（モデル出力からの校正版・2026-12-19 追記）

本番1,000問の作問・校正で守る規範。100問評価の24行（モデル行23＋shuntelligence-M5 End-to-End行1。xsmall/small/nano/33M/M5 のスマホ搭載クラス＋参考）の実測ログから見つかった許容漏れ・文脈曖昧性を分類した結果（`work/ime-bench-100-calibration-report.md`）をルール化したもの。

### 10.1 基本原則

1. `acceptable` は `expected` と同じ読み・同じ語・同じ意味の「一般に妥当な異表記」だけを最大8件（仕様上の許容上限。実データの最大登録数は7件〔§8〕）。別の語・誤変換・読みの違う語・古い/標準外の表記は入れない（第3.3節）。
2. 判定は「語」単位、問題の観点単位で行う。ある表記が許容されるかは、その問題が「何を問うているか」（`stratum` / `category` / `tags` / `forbidden` / `acceptable` で明示された判別対象）で決まる。問題全体を一律に厳しくしたり緩くしたりしない。
3. 入力の読みをそのまま残した表記（未変換）は、原則 `acceptable` に入れない。入力コピーだけで正解になってしまい、変換ベンチとしての意味を失うため（例: `はし`→`はし`、`ひとつ`→`ひとつ`、`とれますか`→`とれますか`、`あした`→`あした`、`あらわす`→`あらわす`）。
   - 例外は、第3.3節が揺れの例として明示しているもの（`私` と `わたし` など）と、既に他問の `acceptable` で許容済みの揺れ（例: `c-s11` の `わたしに`）。
4. `acceptable` を追加したら、`forbidden` の部分文字列を含まないこと・`expected` と重複しないこと・8件以内（仕様上の許容上限）であることを自動検証する。`forbidden` と `acceptable` が同じ表記を指す矛盾を作らない。
5. 校正は「許容漏れの検出」であって、判別対象そのものの緩和ではない。追加前後で順位・層別・AJIMEE 相関を必ず比較記録する。

### 10.2 境界ルール：使い分けを問う問題（片方のみ正解）vs 別の観点を問う問題（表記ゆれは両方許容）

（※この節の具体例のIDは v1 校正時点のもの。v2 で差し替えた問題の例は §10.7 と `work/ime-bench-100-v2-eval-report.md` §5 を参照。）

| 判定 | 満たす条件（いずれか） | 扱い |
|---|---|---|
| 使い分けを問う（片方のみ正解） | (a) `stratum == "orthography"`（`hiragana_open` / `ijidokun` / `okurigana` / `compound_kana`）で、その表記が category の判別対象語である<br>(b) `category == "over_kanji_hiragana_open"` または `tags` に `over-kanji` があり、その語が当て字・過剰漢字の対象<br>(c) `forbidden` にその表記（またはその語を含む形）が登録されている<br>(d) `stratum == "numeric_units"` / `tags` に `number-notation` があり、数字表記そのものが判別対象（ただし漢数字/算用数字は第3.3節の許容例に従う） | もう一方の表記を `acceptable` に入れない（`forbidden` なら維持）。両方許容して問題を無意味化しない。<br>例: `c-s16` の `教えて欲しい`・`出来るだけ`（forbidden 維持）、`c-s11` の `分からなかったら`（`hiragana_open` の対象なので追加せず）、`c-s56` の `美味しい…有難う`（`compound_kana`/`over-kanji` の対象なので追加せず）、`c-s55` の `現す`、`c-s10` の `図る`。 |
| 別の観点を問う（表記ゆれは両方許容） | 上記に当たらず、判別対象語が別にある（同音異義語・誤り補正・専門用語など）。その語の表記が一般に妥当な異表記である | 自然な異表記として `acceptable` に追加（仕様上の許容上限は最大8件）。独立な揺れが2つ以上あるときは、組み合わせた表記も追加する（例: `c-s26` の `わたし`×`生かす/活かす`、`c-s30` の `うえ/上`×`いたします/致します`、`c-s64` の `8時/八時`×`持っていく/持って行く`）。 |

「別の観点」として許容する表記の類型（実測ログから確立）:

- 形式名詞のひらがな/漢字: `こと/事`（c-s12）、`とき/時`（c-s07）、`あとで/後で`（c-s24）、`あとは/後は`（c-s27）、`あたり/辺り・辺`（c-s21, c-s67）
- 補助動詞のひらがな/漢字: `〜ていく/〜て行く`（c-s60, c-s62, c-s64）、`いたします/致します`（c-s29, c-s30、c-s06 で既に許容済み）
- 送り仮名・同訓異字の自然な表記: `締め切り/締切`（c-s20）、`見る/観る`（映画を観る、c-s42）
- 数字表記（第3.3節の許容例）: `3時/三時`・`2時間/二時間`（c-s34）、`15日/十五日`・`10時/十時`（c-s49）、`8時/八時`（c-s64）、`500/五百`（c-s51）
- 単位記号・カナ表記: `500グラム/500g`（c-s51）、`10%/10パーセント`（c-s52、既存）
- 広く通用する漢字表記（表外漢字・熟字訓でも、その問題が over-kanji を問うていなければ許容）: `うれしい/嬉しい`（c-s55、判別対象は送り仮名 `表す/表わす`）、`おいしい/美味しい`（f-s12、Flick の誤り補正問題）、`そろえて/揃えて`（f-s08）、`晩ごはん/晩ご飯/晩御飯`（f-s27）
- 挨拶・慣用の漢字表記: `すみません/済みません`（c-s33、判別対象は `いただけます/頂けます`）
- 双方が妥当とされる慣用表記: `確認のうえ/確認の上`（c-s30）。文化庁の公用文では「上」も使われ、NHK は「うえ」、と立場が分かれるため、business 層の本問では表記ゆれとして両方許容した。片方を強く問いたい場合は、orthography 層に置いたうえで `forbidden` に登録して意図を明示する。

orthography 層の問題でも、判別対象語「以外」の語の表記ゆれは許容する（例: `c-s55` は送り仮名 `表す/表わす` が判別対象で、`うれしい/嬉しい` は対象外なので追加。`c-s56` は `おいしい`・`ありがとう` 自体が over-kanji の対象なので追加しない）。この対比が「片方のみ正解」と「両方許容」の分かれ目である。

### 10.3 全角/半角・正規化

- 全角句読点・記号と半角の差（`？/?`、`：/:` など）は `acceptable` ではなく `width` 指標（acc@1_width）で扱う。strict は入力の全角記号保持を求める（第6.1節）。
- NFKC 相当の正規化（半角カナ→カナ、全角記号→半角など）は strict では減点し、width 指標で吸収する（例: `jinen-v2` の `?`、`mitsume` の `:`）。
- したがって、全角/半角だけが異なる出力は `acceptable` に追加しない（strict と width の差を指標として残すため）。

### 10.4 辞書依存・固有名詞

- `requires_addon_dict: true` の問題でのカタカナ表記・誤綴り（`Slack`→`スラック`、`ChatGPT`→`チャットGPT`、`SLACD`）は `acceptable` にしない。追加辞書なしモデルの失敗として分離指標で評価する（第6.3節）。

### 10.5 文脈不足・読み不一致は「問題側の修正案」（B分類）として記録

- 「文脈が足りず一意に決まらない」「入力の読みが `expected` の読みと一致しない」と判断した場合は、`acceptable` の追加で済ませず、問題修正案として記録する（暫定措置として acceptable を足す場合はその旨を明記）。
  - 例: `c-s52` は入力 `ぜんげつ` に対して `expected` が `先月`（せんげつ）で読みが一致しない。本来は入力 `せんげつ` に直すか `expected` を `前月` に統一するのが筋（校正では暫定的に `前月` 表記を acceptable に追加）。
  - 例: `c-s45` は `夏目漱石のこころを読み返す` の `こころ` が作品名（『こころ』）と分かる手がかりが文脈になく、23/24 が `心` と変換。文脈追加か表記設計の再検討を記録（acceptable には追加せず）。
- 文脈を足すときの最小単位は「正解を一意にする語だけ」とし、正解語そのものを文脈に書かない。

### 10.6 追加時の検証チェック（自動）

1. `expected` と重複しない／既存 `acceptable` と重複しない。
2. `forbidden` のいずれの部分文字列も含まない。
3. `acceptable` は8件以内（仕様上の許容上限）。
4. 各要素が `expected` と同じ読みに対応し、入力の読みをそのまま残した未変換表記ではない（10.1-3 の例外を除く）。
5. 合成可能な独立の揺れは組み合わせも登録され、漏れがない。
6. 校正前後でスコア・順位・層別・相関を比較し、レポートに残す。

### 10.7 v2 難度調整（差し替え）ルール（2026-12-19 追記）

`work/ime-bench-100-v2-eval-report.md` の実測（24行）に基づく、作問・校正後の難度調整ルール。`acceptable` 策定ルール（10.1〜10.6）を維持したまま、問題の難度だけを引き上げる。

1. 差し替え対象の選び方: 校正後（acceptable 追加後）の実測で、全モデルが正解した問題のうち、単純すぎる d2/d3（従来 IME・軽量モデルでも当然のように解ける文）を 100問あたり 15〜20問（v2 サンプルでは 20問）見直す。d1 の基本・維持枠は 7〜10問/100問を残す（v2 サンプルでは d1 11問中 9問が全モデル正解のまま）。
2. 差し替え先の難所（スマホフリック入力での実使用に即したもの）:
   - 文脈依存の同音異義語・誤変換誘発（例: 柿/牡蠣、見当/検討、先方/戦法、寄って/依って、感想/乾燥・完走、鑑賞/感傷・干渉）
   - 数詞・助数詞・単位・小数の読みと表記（例: 6本目・3つ目、1.5時間、1.5リットル、3ヘクタール、午後3時・3階の混在表記）
   - 表記規範（例: きれい→綺麗、おいしそう→美味しそう、形式名詞・副詞「ほど・よろしく」のひらがな、異字同訓「髪を解く」）
   - 複合動詞・サ変動詞・かな漢字の境界（例: 寄って、振り返る、承ります、申し上げます）
   - 固有名詞・IT 語（例: Figma、JSON、Kubernetes、Docker Compose、三島由紀夫の金閣寺、村上春樹のねじまき鳥クロニクル、なんばパークスの屋上公園、ホワイティうめだ）
3. `acceptable` の維持: 差し替えた問題も 3.3・10.1〜10.6 に従い、同じ読み・同じ意味の一般に妥当な異表記（例: いたします/致します、梅北の公園/うめきたの公園、1.5L/1.5リットル、いたします/致します、0.5%表記など）を事前の許容解に入れ、表記ゆれノイズではなく純粋な変換・補正の実力で差がつくようにする。
4. 判別対象は `forbidden` で明示: 片方のみ正解としたい表記（判別対象語）は `forbidden` に登録して採点根拠を追えるようにする（例: 綺麗、美味しそう、ご確認の程、宜しく、乾燥、完走、検討がつかなくて、船舶、コンポーズ、クバネテス）。
5. Flick repair 側への変換難所の組み込み: `flick_repair` のうち約半数（本番150問中目安） を、`clean_input` からの変換自体が d2/d3 の難所になる文へ差し替える（§2.5）。誤タップの `error_type` の14コード配分・12キー物理制約・読み一致は維持する。
6. 再推論の範囲: 変更した問題のみ再推論してよい（未変更問題の予測はキャッシュ流用可）。ただし結果をまとめる際は、変更問題の予測が最終データの入力・文脈と一致していることを確認する。
7. 目標帯と検証: 24行で再採点し、(a) 上位モデル（sweet-zenz-v1.2-small / shuntelligence-M5 Converter-only 等）の Clean が 80〜85%、(b) `zenz-v3.2-small/xsmall` が 70%前後、(c) `flick_repair` の `clean_input` 基準が 100% に飽和しない、を確認する。v2 サンプル実測は上位 84.29〜85.71%、zenz-v3.2 75.71%、Flick clean_input 平均 75.19%。変更前後の順位・層別・項目別フリップを必ず記録する。

---

## 11. 監査レポート全指摘の反映（2026-12-19）

監査レポート（`attachments/2026-12-19/監査レポート-615cccaad91c49d6acb2a2d8acdc3726.md`）の Critical・Major・Minor・仕様/検証強化の全項目を `work/ime-bench-v1-build/audit_fixes.py` に集約し、ビルド時に全1,000問へ一括適用した。検証は `v1lib.validate_common` / `validate_flick_physical` / `validate_strengthened` と `reading_check.check_reading` のすべてがエラー0件。

- Critical: 事実・読み誤り（c-0429 新宿駅・都営大江戸線、c-0430 大阪駅の桜橋口、c-0363 索引を貼る、c-0079 氷水で解凍、c-0159 定期代で計算、c-0334 forbidden削除、c-0116 「初めに」をacceptableへ）、コロケーション・不自然文（c-0702、c-0834）、右文脈結合で欠落した5件（c-0841/0842/0843/0846/0850: date・時期・時刻・目的語・期限を追加／c-0850は重複解消のため社員証返却に差し替え）、一意性（c-0666 髪を切るへ、f-0115 展示会の会期へ）、Flick複合誤り4件（f-0035/0036/0045/0051 を清音・単一要素へ差し替え）。
- Major: acceptable 表記ゆれ辞書の明文化と自動一括付与（§3.3。すこし/少し、分かる/わかる、私/わたし、様子/ようす、いたします/致します、いただけます/頂けます、あとは/後は、数詞漢数字⇔算用数字 等）、c-0713 の反転修正、c-0305 の「済みません」削除、c-0560 三日前、数詞漏れ3件（c-0335/0559/0819）、Flick代表4件（f-0040/0072/0107/0095）と f-0027 の整合。入力10件のカタカナ・読み統一（漢字混入0・URLはユーアールエル）。実質重複ペアの片側差し替え（c-0700/0698は別の自然な同音異義語文、c-0442/0446/0427/0469/0472/0739/0745/0823/0838/0759、business定型クラスタ、9時駅前クラスタ）。Flickメタ（f-0111 主副入替、observed_is_common_reading 21件再判定→22問、無関係forbidden削除 f-0020/0098/0030、曖昧性7件解消）。long_context 170問すべてを60〜150文字化し、unit/category を実体規則に一致。
- Minor: 不自然なコロケーション22件の修正、c-0434 大阪難波駅、c-0806 記者、c-0807 担当者様、表記ゆれ候補の追加（c-0475/0502/0606/0645/0725/0756/0793）、Flick誤り型の偏り解消（modifier_omission_small に ッ→ツ・ャ→ヤ、modifier_mismatch の バ→パ逆方向2件、語中・語尾の脱落、かくにん・しらべる・よやく の削減）、旧・正常入力保持区分の曖昧な3件の差し替え。
- 検証強化: 入力文字種（全角カタカナのみ・ひらがな/漢字/英数字混入0）・Flick単一要素変化・`expected`/`acceptable`/`forbidden`の整合・`long_context`の文字数と`unit`/`category`整合を `v1lib.validate_strengthened()` に追加。`split` は salt 更新で層化再割当（dev 600 / test 400）。
- 注記: c-0434 の旧称「近鉄難波駅」は読みが異なる（きんてつなんば ≠ おおさかなんば）ため、同一読み原則（§3.3）を優先して acceptable には加えず、現行名「大阪難波駅」を expected のみとした。

### 11.2 再監査レポート残存指摘の反映（2026-12-19）

再監査レポート（`attachments/2026-12-19/再監査レポート-206292d778a04642b2aa7d35aace3d57.md`）の残存指摘と、ユーザーの選択（「ください／下さい」両方許容、GA4 の `ジーエーフォー` 読み）を `work/ime-bench-v1-build/audit_fixes.py` の `CLEAN_POST_PATCHES`・`FLICK_PATCHES`・`SUB_RULES` 等に反映し、全ファイルを再生成した。検証は `validate_common` / `validate_flick_physical` / `validate_strengthened` / `reading_check.check_reading` のすべてがエラー0件。split は salt を変更せず凍結維持（ID ごとの割当変更0件、dev 600 / test 400）。

- Critical: both群（c-0715〜c-0729）の右文脈を一括見直し（c-0724 の禁煙の矛盾、c-0718/0722/0727 の非文、c-0715/0716/0717/0719/0720/0721/0723/0725/0726/0728/0729 の二重句点・伝聞二重・非文を解消し、いずれも60文字以上を維持）。c-0687「始めのころ」→「初めのころ」＋forbidden「始めのころ」。c-0681 を「朝は晴れていたのに…出かける予定があったので、急いで近くの店で傘を買った。おかげで約束の時間に間に合った。」へ再構成。c-0430 input を `オオサカエキノサクラバシグチデマチアワセ` に修正（読み検算の桜橋口も `さくらばしぐち` に修正）。
- Major: 表記ゆれ辞書から「収めた／納めた」を外し、c-0645 は acceptable 削除・forbidden「納めた」復活。c-0231 の acceptable「後は」削除。c-0302 の acceptable「検討中の件があと2つあるので、」復活。c-0683 に「診てもらう／見に行く」の同音異義ペアを戻し double-homophone 20問を維持。c-0688 の forbidden「かたくなる」削除＋ひらがな版 acceptable 追加。辞書に「ください／下さい」（両方向）を追加し、全1,000問の該当26問（expected に「ください」を含む全問）へ一貫適用、仕様上の許容上限（`acceptable` 配列の最大件数）を4→8件に拡張して c-0180・c-0271 は `expected` 含め8通り（`acceptable` 7件）を全登録。long_context の場面 coherence 7件（c-0697/0698/0700/0719/0737/0786/0809）を修正。
- Minor・ユーザー追加要件: c-0353 の GA4 を `ジーエーフォー` に変更し、別問題 c-0359（latin_abbrev・left）を `GA4` を `ジーエーヨン` で入力する問題（「GA4でページビューが増えたことを知った」）へ差し替えて両読み収録（2026-12-19 最終整理で c-0359 は GA4 差し替え前の元問題 QRコード に戻し、GA4 は c-0353 の1問のみ。§11.3）。c-0456 を `スプラトゥーンスリー` に変更。`observed_is_common_reading` の判定単位を文節内の内容語に統一して全112件を再判定し 23/112問＝20.54%（f-0019/0031/0039 を false、f-0028/0040/0044/0045 を true、f-0037/0055/0058 は内容語・実在語として true を維持。最終整理で f-0040 を false にして 22/112問＝19.64%）。c-0666 に forbidden「紙を切る」を追加（context-dependent タグは context_type=none の同種23問と同じ運用で、文内の同音異義判別を表す。context_type は orthography の文脈配分維持のため none のまま）。long_context Minor 群（c-0682 行きたい、c-0694 消えると困るからだ、c-0703 forbidden削除・重複解消、c-0732 時系列順、c-0733 生活費、c-0734 替えの靴下、c-0736 取る、c-0739 一日の流れ順、c-0742 駅で待つ、c-0758 作業服、c-0806 対象／対照ペアへ差し替え、c-0822/0833 forbidden「乾燥中」削除、c-0825/0831/0832 unit=bunsetsu、c-0836 右文脈漢字化、c-0844「一か月前に」、c-0651 冗長改善＋forbidden「速めに」復活）。辞書に「後で／あとで」（両方向）を追記。
- 検証: 全1,000問で読み一致0件・文字種違反0件・単一要素変化違反0件・`expected`/`acceptable`/`forbidden` 整合違反0件・long_context 170問すべて60〜150文字（最短60・最長89）・unit/category 整合0件。`acceptable` 付与は248問（空752問、最終整理後。最終監査フォローで c-0475 の acceptable を空にして247問・空753問へ、さらに c-0502 差し替え・辞書2ペア削除で246問・空754問へ。§11.5・§11.6）、実データの最大登録数は7件（c-0180・c-0271。`expected` 含め8通りのため。仕様上の許容上限は最大8件）。

### 11.3 最終再監査の残存指摘と最終整理（2026-12-19）

最終再監査の残存 Minor 1件・任意3件と、ユーザー判断（`c-0359` を GA4 差し替え前の元問題へ戻す）を `work/ime-bench-v1-build/audit_fixes.py` に反映し、本番データ一式（`ime-bench-v1-1000.jsonl` ほか）・manifest・検証レポートを再生成した。検証は `validate_common` / `validate_flick_physical` / `validate_strengthened` / `reading_check.check_reading` のすべてがエラー0件、split は凍結維持（ID ごとの割当変更0件、dev 600 / test 400）。

- 残存 Minor（f-0040）: `observed_is_common_reading` を `true` → `false`（`ハナジ` は助詞「は」をまたぐため内容語として成立しない）。これにより `observed_is_common_reading: true` は 22/112問＝19.64%。
- 任意3件: `c-0726` の文末を「今はもう帰ってしまった」→「今はもう閉まってしまった」（花屋が閉まった意味に。input `…イマハモウシマッテシマッタ。`）、`c-0718` の左文脈を「ベランダを見上げたら」→「ベランダに出てみたら」、`c-0739` の箇条書きを「刃の先を研ぐ」→「包丁を研ぐ」（input `…ホウチョウヲトグ…`）。
- c-0359: GA4 の2問目（`ジーエーヨン`）をやめ、`audit_fixes.py` による GA4 差し替え前の元問題（`tech_web` / `latin_abbrev` / `left` / d2:「画面の案内で、」＋`キューアールコードヲスマホデヨミトッテクダサイ` →「QRコードをスマホで読み取ってください」）に戻した。これに伴い `addon-dictionary` タグ・`requires_addon_dict: true` は 91問→90問、`acceptable` 付与は 248問（空752問。最終監査フォロー後は247問・空753問、さらに c-0502 差し替え・辞書2ペア削除で246問・空754問。§11.5・§11.6）。GA4 問題は `c-0353`（`ジーエーフォー`）の1問のみ。
- 最終ハッシュ: `ime-bench-v1-clean-850.jsonl` 660536 bytes SHA-256 `527080b9a60e543b39eb586e29dc5f7725b875a12e0b6124ae4a66327481e9bc` ／ `ime-bench-v1-flick-150.jsonl` 168722 bytes SHA-256 `28aee828ed149f90b673b9a1cc40fccb7b430e35a22358313d728945bcd0618a` ／ `ime-bench-v1-1000.jsonl` 829258 bytes SHA-256 `28e4e4d6ff1ddde580af08ed8e1eac71d35c8386f1f2ae805c61dc965ab23f41`。

### 11.4 最終公開監査レポート指摘 A〜D 対応（2026-12-19）

最終公開監査レポートの指摘 A〜D を反映した。`input` / `expected` / `acceptable` / `forbidden` / `split` 等の採点対象・問題内容は変更しておらず、問題ID・件数（Clean 850 ／ Flick 150 ／ 計1,000問）・split（dev 600 / test 400、Clean dev 510 / test 340、Flick dev 90 / test 60）も不変。23評価行の再推論は不要。

- A（レコード内 `license` フィールドの統一とハッシュ再発行）: `ime-bench-v1-1000.jsonl`・`ime-bench-v1-clean-850.jsonl`・`ime-bench-v1-flick-150.jsonl` の全1,000行の `license` フィールドを旧値 `CC0-1.0` から `CC BY 4.0` へ書き換え、§5.1・§7.1・manifest の `license`（`CC BY 4.0`、SPDX: `CC-BY-4.0`）と3者で統一した。生成スクリプト `work/ime-bench-v1-build/v1lib.py` の `build_clean` / `build_flick` の出力も `CC BY 4.0` に更新し、スクリプトから再生成した JSONL が納品ファイルとバイト単位で一致することを確認した。全自動検証（`validate_common` / `validate_flick_physical` / `validate_strengthened` / `reading_check.check_reading`）はエラー0件。新ハッシュは次のとおり（manifest・本仕様書・検証レポート・評価レポートの旧ハッシュとファイルサイズはすべて差し替え済み）:
  - `ime-bench-v1-clean-850.jsonl`: 660,536 bytes / SHA-256 `527080b9a60e543b39eb586e29dc5f7725b875a12e0b6124ae4a66327481e9bc` / MD5 `3862d1dee1d4b37d72b5929aaf8c6b0b`
  - `ime-bench-v1-flick-150.jsonl`: 168,722 bytes / SHA-256 `28aee828ed149f90b673b9a1cc40fccb7b430e35a22358313d728945bcd0618a` / MD5 `42a8e8dda93ed94732cb7f734133592e`
  - `ime-bench-v1-1000.jsonl`: 829,258 bytes / SHA-256 `28e4e4d6ff1ddde580af08ed8e1eac71d35c8386f1f2ae805c61dc965ab23f41` / MD5 `52be9c1eb674247f5d81a2cb37c80b0e`
  - 旧注記「JSONL 内の `license` は `CC0-1.0` だが manifest が正本」は削除・更新した（§5.1・§7.1・検証レポート§0・manifest `license_scope.record_license_field_note`）。
- B（評価レポートの数値統一・小数第2位）: 評価レポートの全パーセンテージ表記および `pt` 差分を、`work/ime-eval/summary_v1_1000.json`（23行×1,000問の予測ログ `work/ime-eval/v1_1000_preds/*.json` から再採点して全項目の一致を確認済みの、生の正解件数に基づく比率）から、小数第3位を四捨五入（ROUND_HALF_UP）して小数第2位で表示するよう統一した（例: `zenz-v3.1-xsmall` の Clean strict Acc@1 = 666/850 = 78.3529…% → 78.35%、`zenz-v3.1-small` = 699/850 = 82.2353…% → 82.24%、`ZeroCon Nano v4.2b Q8` = 666/850 → 78.35%）。§4 比較表・§5.3 考察の zenz-v3.1-xsmall 等の数値と差分も、生の正解件数からの再計算値（78.35%、+3.88pt 等）に整合させた。差分は表示値の引き算ではなく丸め前の生値同士の差を四捨五入している。この丸め仕様は本仕様書 §6.5 と評価レポート冒頭に明記し、`work/ime-eval/make_v1_report.py` も同じ規則で再生成するよう更新した。CSV（`work/ime-bench-v1-eval-results.csv`・`work/ime-bench-v1-eval-breakdowns.csv`）は既存の4桁小数のまま変更していない。
- C（`acceptable` 件数表現の統一）: 仕様上の許容上限は `acceptable` 配列で最大8件（§3.3・§10.1・検証スクリプトの上限。`expected` は含まない）、実データの最大登録数は7件（`c-0180`・`c-0271` の2問。この2問は `expected` を含め8通りになるため `acceptable` は7件）。「上限7件」と混同されないよう、§3.3・§5.1・§8・§10.1・§11.2 の件数表現をこの区別が伝わる書き方に揃えた。
- D（継承元ベンチマークの件数表記の明確化）: §7.1 の参照先表・§7.2、検証レポート§0・§5、manifest `license_scope.inherited_parts` の `so-5699/japanese-flick-typo-correction-benchmark` について、「重複検査時点で参照したのは 1,847問版〔2026-12-17 凍結〕、現行公開版は仕様修正後の 1,800問」と明記した。検証レポート§5 の重複検査がローカルの 1,847件版で実施された事実の記録（1,847問・該当ID・一致件数）はそのまま保持している。

### 11.5 最終監査フォロー 3問修正（2026-12-19）

最終監査で指摘された以下の3問を、生成元スクリプト（`work/ime-bench-v1-build/`）に反映して修正し、3つの JSONL を再生成した。`split` は dev 600 / test 400（Clean dev 510 / test 340、Flick dev 90 / test 60）を維持し、変更はこの3問のみ（他997問は不変）。

- `ime-bench-v1-c-0392`（dev / tech_web / dev_terms / left / d2）: `input` を `コベツニテストヲサイシッコウスル` → `コベツニテストヲサイジッコウスル` に修正（`expected`「個別にテストを再実行する」は不変）。読み対応のため `reading_check.py` の「再実行」の読みを `さいじっこう` に修正した。
- `ime-bench-v1-c-0395`（dev / tech_web / dev_terms / left / d2）: `input` を `カエリチノタイプヲメイカクニスル` → `カエリチノカタヲメイカクニスル` に修正（`expected`「返り値の型を明確にする」は不変）。読み対応のため `reading_check.py` の「型」の読みを `かた` に修正した。
- `ime-bench-v1-c-0475`（test / proper_noun / latest_terms / none / d2）: `input` を `セイセイエーアイヲベンキョウスル`、`expected` を `生成AIを勉強する`、`acceptable` を `[]` に差し替え（`tags: ["proper-noun", "latin-alnum", "addon-dictionary"]`、`requires_addon_dict: true`、`license: "CC BY 4.0"` 等のその他属性は維持）。`audit_fixes.py` の旧 c-0475 パッチ（acceptable 追加）は空に更新した。

再生成・検証: `build_partial.py --save` で3つの JSONL を再生成。`v1lib.validate_common`・`validate_flick_physical`・`validate_strengthened`・`reading_check.check_reading` の全自動検証はエラー0件、`overlap_check.py` も完全一致・12-gram の該当件数に変化なし（流用0件）。該当3問のみを全23評価行で再推論して `work/ime-eval/v1_1000_preds/*.json` の該当3問を更新し、`build_results_v1_1000.py`→`make_v1_report.py` で全1,000問を再採点・再集計した（Clean 850問 23行平均 79.50%、範囲 73.76〜83.06%、全23行正解 422問・全行不正解 56問〔§11.6の再採点後〕）。

- 最新ハッシュ:
  - `ime-bench-v1-clean-850.jsonl`: 660,536 bytes / SHA-256 `527080b9a60e543b39eb586e29dc5f7725b875a12e0b6124ae4a66327481e9bc` / MD5 `3862d1dee1d4b37d72b5929aaf8c6b0b`
  - `ime-bench-v1-flick-150.jsonl`: 168,722 bytes / SHA-256 `28aee828ed149f90b673b9a1cc40fccb7b430e35a22358313d728945bcd0618a` / MD5 `42a8e8dda93ed94732cb7f734133592e`（変更なし）
  - `ime-bench-v1-1000.jsonl`: 829,258 bytes / SHA-256 `28e4e4d6ff1ddde580af08ed8e1eac71d35c8386f1f2ae805c61dc965ab23f41` / MD5 `52be9c1eb674247f5d81a2cb37c80b0e`

- 件数への影響: `c-0475` の `acceptable` を空にしたため、`acceptable` 付与は 248問（空 752問）→ 247問（空 753問） になった（§8・検証レポート・manifest の現行件数を更新）。`c-0475` の `addon-dictionary` タグ・`requires_addon_dict: true` は維持しているため、追加辞書依存90問は不変。その後、§11.6 の c-0502 差し替え・辞書2ペア削除で 246問（空 754問） になった。

### 11.6 最終監査フォロー c-0502差し替え・読み違い2ペア削除（2026-12-19）

最終監査の残り1件（`c-0502` と §3.3 辞書）を修正し、3つの JSONL を再生成した。`split` は dev 600 / test 400（Clean dev 510 / test 340、Flick dev 90 / test 60）を維持し、変更は c-0502 の1問のみ（他999問は不変）。

- `ime-bench-v1-c-0502`（dev / proper_noun / unpredictable_name / left / d3）: `input` を `タキレンタロウノコウジョウノツキヲレンシュウスル`、`expected` を `滝廉太郎の荒城の月を練習する`、`acceptable` を `[]` に差し替え（`left_context: 音楽の授業で、`、`right_context: ""`、`tags: ["unpredictable-name", "proper-noun", "addon-dictionary"]`、`requires_addon_dict: true`、`difficulty: 3`、`license: CC BY 4.0` は維持）。生成元 `data_proper.py` を同期した。
- §3.3 表記ゆれ辞書から読み違い2ペアを削除: `ベートーベン`／`ベートーヴェン` と `ジェネレーティブ`／`ジェネレイティブ` を `audit_fixes.py` の `SUB_RULES` および仕様書 §3.3 から削除した（読みが異なる語を acceptable にしていたため）。
- 再生成・検証: `build_partial.py --save` で3つの JSONL を再生成。`v1lib.validate_common`・`validate_flick_physical`・`validate_strengthened`・`reading_check.check_reading` の全自動検証はエラー0件、`overlap_check.py` もエラー0件・流用0件（完全一致 full 9 / target 19 / input 10、12-gram surface 41 / reading 19 で変化なし、c-0502 は該当なし）。該当1問のみを全23評価行で再推論して `work/ime-eval/v1_1000_preds/*.json` の c-0502 を更新し（未変更の対照問題で既存予測と一致することを確認済み）、`build_results_v1_1000.py`→`make_v1_report.py` で全1,000問を再採点・再集計した（Clean 850問 23行平均 79.50%、範囲 73.76〜83.06%、全23行正解 422問・全行不正解 56問。c-0502 の正解は 0/23→1/23 で mitsume-v1-nano のみ正解、Clean acc は mitsume-v1-nano が 81.29%→81.41%、他22行の Acc@1 は不変。MinCER は参照長の変化により全23行で微変）。
- 件数への影響: `c-0502` の acceptable が空になり、辞書2ペア削除と合わせて `acceptable` 付与は 247問（空 753問）→ 246問（空 754問）（2026-12-21 の Flick 38問差し替え後は 243問・空 757問。§11.8）。追加辞書依存90問は不変。
- 最新ハッシュ:
  - `ime-bench-v1-clean-850.jsonl`: 660,536 bytes / SHA-256 `527080b9a60e543b39eb586e29dc5f7725b875a12e0b6124ae4a66327481e9bc` / MD5 `3862d1dee1d4b37d72b5929aaf8c6b0b`
  - `ime-bench-v1-flick-150.jsonl`: 168,722 bytes / SHA-256 `28aee828ed149f90b673b9a1cc40fccb7b430e35a22358313d728945bcd0618a` / MD5 `42a8e8dda93ed94732cb7f734133592e`（変更なし）
  - `ime-bench-v1-1000.jsonl`: 829,258 bytes / SHA-256 `28e4e4d6ff1ddde580af08ed8e1eac71d35c8386f1f2ae805c61dc965ab23f41` / MD5 `52be9c1eb674247f5d81a2cb37c80b0e`

- 補足（2026-12-21 の24評価行化後）: のちに `zenz-v3.5-xsmall` を24評価行目として追加して再集計した。現行値は Clean 850問 24行平均 79.53%・範囲 73.76〜83.06%・全24行正解 418問（49.18%）・全行不正解 56問（6.59%）（§11.7）。上記の23行時点の数値は当時の記録として残す。

### 11.7 zenz-v3.5-xsmall 追加・24評価行化（2026-12-21）

`Miwa-Keita/zenz-v3.5-xsmall`（31,195,520 パラメータ、BF16 safetensors、`trust_remote_code=True`、CC BY-SA 4.0）を24評価行目として実測し、評価レポート・CSV 群・`summary_v1_1000.json` を24行で再集計した。当時、データ本体（1,000問）は変更していなかった（当時の SHA-256 は `28e4e4d6ff1ddde580af08ed8e1eac71d35c8386f1f2ae805c61dc965ab23f41`。その後 §11.8 の差し替えで再発行した）。

- モデル仕様の確認: モデルカード（`https://huggingface.co/Miwa-Keita/zenz-v3.5-xsmall`）と同梱の `modeling_zenz_hc.py`・`config.json` を確認した。アーキテクチャは `zenz_hc4`（幅256・8層・HC4・Engram・GQA・Top-1 MoE）、最大系列長256トークン。モデルカードには右文脈（`\uEE07`）の記述がなく、AJIMEE-Bench も「文脈あり＝左文脈、文脈なし」の2条件のみ。right-context-dependent の both 25問で `\uEE07` 付き／なしを照合したところ、出力一致 24/25・正解は付き 18・なし 19 で、右文脈の効果は確認できなかった。
- プロンプト: zenz-v3 と同じ `\uEE02{左文脈40字}\uEE00{カタカナ入力}\uEE01`（左文脈がなければ `\uEE00{入力}\uEE01`）。左文脈40字は azooKey の `ZenzPromptBuilder` の既定値と同じ。特殊タグは `\uEE00`（入力開始）・`\uEE01`（出力開始）・`\uEE02`（左文脈）を使用。
- 推論設定: トークナイザーは `use_fast=False`、`trust_remote_code=True`、`dtype=torch.float32`。CPU 4コアで FP32 が BF16 より速く（1問あたり約0.12秒 対 約0.17〜0.23秒）安定したため FP32 を採用した。貪欲法（greedy、`do_sample=False`。毎回いちばん確率の高い文字を選ぶ方式）、`max_new_tokens=96`。100問×10チャンクに分割して実行し、predictions 1,000件・clean_input（当時112件）の欠落0を確認した（差し替え後の現行は clean_input 150件）。
- 実測結果（24行中13位）: Clean 850問 strict Acc@1 80.24%（682/850、width も 80.24%、MinCER 3.55%、corpus CER 3.37%、95%CI 77.53–82.94%、dev 80.00% / test 80.59%）。当時の flick_repair 112問は input 0.89%（1/112）・clean_input 92.86%（104/112）。差し替え38問の再推論後（現行）は flick_repair 150問で input 1.33%（2/150）・clean_input 92.67%（139/150）。
- 24評価行の集計: Clean 850問 平均 79.53%・SD 2.73・範囲 73.76〜83.06%、80%以上は13行（`zenz-v3.5-xsmall` の 80.24% が13位）、dev 平均 79.75% / test 平均 79.20%、全24行正解 418問（49.18%）・全行不正解 56問（6.59%）。Flick の当時の値は flick_repair clean_input 平均 92.22%（範囲 85.71〜94.64%）だった。差し替え38問の再推論後の現行値は §11.8 を参照。層別平均や内訳は評価レポートと `docs/ime-bench-v1-eval-breakdowns.csv`（2,496行）を参照。
- 成果物: `predictions/zenz-v3.5-xsmall.json`（1,000件＋clean_input 150件）、`docs/ime-bench-v1-eval-results.csv`（24行）、`docs/ime-bench-v1-eval-breakdowns.csv`（2,496行）、`docs/ime-bench-v1-eval-summary.json`、`docs/ime-bench-v1-eval-report.md`、`README.md`。

### 11.8 旧・正常入力保持区分の38問→flick_repair 38問差し替え（2026-12-21）

全体（1,000問）を通す前提で、フリック入力の正しい入力を書き換えない問題（旧・正常入力保持区分）38問（`ime-bench-v1-f-0113`〜`f-0150`）を、12キーフリックの物理ルールを満たす実際の誤タップ問題（`flick_repair`）38問に差し替え、Flick Typo Track 150問をすべて `flick_repair` にした（通常入力850問＋フリック誤り150問＝1,000問）。旧・正常入力保持区分は廃止した。

- 変更した問題: `ime-bench-v1-f-0113`〜`f-0150` の38問のみ。既存の Clean 850問と `flick_repair` 112問（`f-0001`〜`f-0112`）は1文字も変更していない。ID・件数・`split`（dev 600 / test 400、Flick dev 90 / test 60）は不変で、各IDの `split` は `frozen_splits_v1.json` でそのまま維持した（`f-0113`〜`f-0150` は旧区分時と同じ dev 23 / test 15）。
- 差し替え38問の内訳: 誤り型は `same_key_direction` 6・`adjacent_key_same_direction` 4・`adjacent_key_tap` 4・`direction_to_center` 3・`modifier_omission_dakuten` 4・`modifier_mismatch` 3・`modifier_omission_small` 3・`prolonged` 2・`deletion_sokuon` 2・`nasal` 1・`transposition` 2・`insertion_double` 1・`deletion` 1・`two_errors` 2。場面は `daily_chat` 10・`business` 9・`tech_web` 5・`travel` 4・`food` 4・`health` 4・`school` 2。文脈は none 19・left 15・both 4、難易度は d2 25・d3 13。`observed_is_common_reading: true` は5問（全体で22→27問、27/150＝18.00%）。
- 物理ルール: 12キー配列から `typo` のキー・方向・修飾・位置を全問再計算して検証し、`same_key_direction` の180度真逆0件・`modifier_extra` 0件・単一要素変化違反0件・入力文字種違反0件・読み一致（SudachiPy）0件を確認した。`adjacent_key_tap` は「intended が非中心の方向フリック、observed が隣接キーの中心タップ」のみ、`insertion_double` は重複元の文字の直後に同文字を挿入する形のみ。
- 生成元スクリプト: `work/ime-bench-v1-build/data_flick.py`（38問を `flick_repair` として追加）・`audit_fixes.py`（旧38問向けの個別パッチを削除）・`v1lib.py`（旧・正常入力保持区分の生成・検証を廃止）・`build_partial.py --save`（`frozen_splits_v1.json` の split を適用し、5つの JSONL を出力）。`reading_check.check_reading` も全問エラー0件。
- 再推論: 差し替えた38問のみ、全24評価行で `input` と `clean_input` の両方を推論し（既存の850問＋112問の予測は再利用）、24行分の予測ログへ統合した。`clean_input_predictions` は112件→150件。どの行も手元のローカルモデル・エンジンで推論でき、推論不能な行はない（`shuntelligence-M5` は公式エンジン、`mitsume-v1-*` は公式 CLI、他は transformers / llama.cpp）。
- 再集計結果（24評価行・現行値）:
  - Clean 850問 strict Acc@1: 24行平均 79.53%、SD 2.73、範囲 73.76〜83.06%（Clean 850問の予測は不変のため数値は差し替え前と同じ）。
  - Flick Typo Track 150問（すべて `flick_repair`）: input（そのまま／End-to-End）は補正レイヤーを持たない23行が 0.67〜4.00%、`shuntelligence-M5 (End-to-End)` が 48.67%（Converter-only 0.67% から +48.00pt）。`clean_input` 基準は24行平均 91.89%（範囲 86.67〜94.67%）。
  - `shuntelligence-M5 (End-to-End)` の有害な補正は 13/150（8.67%）。補正により 1問→73問正解。
  - `zenz-v3.5-xsmall` は flick_repair 150問で input 1.33%（2/150）・clean_input 92.67%（139/150）。
  - 全24行が正解した Clean 850問は 418問（49.18%）、全行不正解は 56問（6.59%）。層別 CSV は 2,496行（24行×104区分）。
- 重複検査: 完全一致は full 9問・target 16問・input 8問（差し替え前の full 9・target 19・input 10 から減少し、新しい38問に完全一致はない）、文字12-gram は surface 39問・reading 20問（差し替え前 surface 41・reading 19。reading の1問 `f-0150` は既存公開データセットとの一般表現の重なりのみ）。文全体の流用0件・最長共通部分列 17文字（surface）／16文字（reading）は変わらない。
- 件数への影響: `acceptable` 付与は 246問（空 754問）→ 243問（空 757問）。Flick のタグは `homophone` 57→44、`number-notation` 5→3、`typo-flick` 112→150、旧・正常入力保持用タグ 38→0（タグ件数は延べ）。`overall` の難易度 d2 637・d3 235、文脈 none 404・left 411・both 185。
- 再発行ハッシュ（2026-12-21）:
  - `ime-bench-v1-1000.jsonl`: 831,056 bytes / SHA-256 `3c1591a3e981bd4fc97bdfc28a42f9fc4542364f7765c535c1941854e5451bf7` / MD5 `54a2795d7daa95bf60efe419a68fd964`
  - `ime-bench-v1-flick-150.jsonl`: 170,520 bytes / SHA-256 `063bde76a0c3fbf18951c3ff40859cd4e3fb8c69f24a48e2831c07712f407590` / MD5 `76e6096fabdf3748ba961218a98dc14a`
  - `ime-bench-v1-clean-850.jsonl`: 660,536 bytes / SHA-256 `527080b9a60e543b39eb586e29dc5f7725b875a12e0b6124ae4a66327481e9bc` / MD5 `3862d1dee1d4b37d72b5929aaf8c6b0b`（変更なし）
  - `ime-bench-v1-dev.jsonl`: 497,538 bytes / SHA-256 `0fb50c020c8432dfa187f783227fd1a87b60de9957c43a00451d1b8ba942b223`
  - `ime-bench-v1-test.jsonl`: 333,518 bytes / SHA-256 `4805d449bc1120e804c0aedd85eb97cf65a0cd9138f35bbca4a1fddf374e02e2`
- 検証: `python3 scripts/validate_dataset.py` 全項目合格、`python3 -m unittest discover -s tests -v` 全テスト合格。manifest・検証レポート・評価レポート・評価 CSV・summary JSON を再生成し、GitHub と Hugging Face（ともに Private）へ再反映した。

### 11.9 dev / test 分割の廃止・分割なしの1,000問一本（2026-12-21）

ユーザー決定「分割なしにしよう」に基づき、`dev` / `test` の分割を廃止し、通常入力 850問 ＋ フリック誤り 150問 ＝ 1,000問の分割なし1本に整理した。

- データ変更: `ime-bench-v1-1000.jsonl`・`ime-bench-v1-clean-850.jsonl`・`ime-bench-v1-flick-150.jsonl` の全レコードから `split` フィールドを削除した。変更は `split` フィールドの削除のみで、問題文・`input`・`clean_input`・`expected`・`acceptable`・`forbidden`・`tags`・`difficulty`・`unit`・`typo` 等は1文字も変えていない（全1,000問を旧版と突き合わせて確認）。
- ファイル削除: `ime-bench-v1-dev.jsonl`・`ime-bench-v1-test.jsonl` を削除した。生成スクリプト（`work/ime-bench-v1-build/build_partial.py`・`v1lib.py`）から `frozen_splits_v1.json` への依存と `split` 出力を外し、`v1lib.validate_common()` は `split` フィールドを持たないことを検証するようにした。
- 再推論: 不要（予測ログ24ファイル `predictions/*.json` は既存の全1,000問分をそのまま使用）。
- 再集計: `ime-bench-v1-eval-results.csv` から dev / test 別の10列（`clean_dev_*`・`clean_test_*`・`flick_repair_*dev_acc`・`flick_repair_*test_acc` 等）を削除し、`ime-bench-v1-eval-breakdowns.csv` から split 別の4グループ×2区分（192行）を削除（2,496行→2,304行）。`ime-bench-v1-eval-summary.json` から split 別キー（`clean_by_split`・`flick_repair_by_split`・`flick_repair_clean_input_by_split`・`flick_by_split`）を削除した。全体・Clean 850問・Flick 150問の数値（小数第3位四捨五入・小数第2位表示）は変わらない。
- 文書: `README.md`・`docs/ime-bench-v1-spec.md`・`docs/ime-bench-v1-eval-report.md`・`docs/ime-bench-v1-validation-report.md`・`data/ime-bench-v1-manifest.json` から、現行仕様としての dev / test（600問・400問・推奨運用）の記述を撤去し、分割なしの計1,000問（通常入力850問＋フリック誤り150問）に統一した。日付付き改訂履歴の過去ログだけは当時の記録として残している。
- 再発行ハッシュ（2026-12-21、分割なし）:
  - `ime-bench-v1-1000.jsonl`: 814,656 bytes / SHA-256 `aeda565b7c6eada3a6cfd53ac8bded28ea50fff4a0f76add7ab1e61e1c54a2f4` / MD5 `6becc47570acc4f29c90d35cda5f7552`
  - `ime-bench-v1-clean-850.jsonl`: 646,596 bytes / SHA-256 `e9a1fb335e1fa39976ea7c8f18521f15de2a2ce3b1f0c381d143784afb497ab6` / MD5 `9ffa06adf0edfca45357f7cf830db99e`
  - `ime-bench-v1-flick-150.jsonl`: 168,060 bytes / SHA-256 `45695f3d18324445d984e569e7e760502d9caaf2468c4b16c9917eda9b30feef` / MD5 `4912c62f5707ed368a617a69bb3fb649`
- 検証・反映: `python3 scripts/validate_dataset.py` 全項目合格、`python3 -m unittest discover -s tests -v` 全テスト合格。manifest・検証レポート・評価レポート・評価 CSV・summary JSON を再生成し、GitHub と Hugging Face（ともに Private、Hugging Face から旧 dev / test ファイルを削除）へ再反映した。
