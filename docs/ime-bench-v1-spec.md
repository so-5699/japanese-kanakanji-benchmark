# 日本語かな漢字変換ベンチマーク v1 設計仕様書

- 正式名称: 日本語かな漢字変換ベンチマーク（英語名・リポジトリ名: `japanese-kanakanji-benchmark`、GitHub: `so-5699/japanese-kanakanji-benchmark`、Hugging Face: `so-5699/japanese-kanakanji-benchmark`）
- 作成日: 2026-12-19（JST）
- 状態: v1.0 本番仕様（2026-12-21 に通常入力1,000問一本へ改訂、2026-12-22 に評価行を30へ追加）
- 対象: スマートフォンで動く個人開発の軽量日本語かな漢字変換モデル（xsmall / small / nano / 33M / M5 クラス）を、短い読みと文脈から正しい日本語表記へ変換する力で評価する。PC前提の大規模モデル（medium クラス以上）は主比較から外す。
- 関連ファイル
  - 本番1,000問: `data/ime-bench-v1-1000.jsonl`（1,000行）／`data/ime-bench-v1-manifest.json`／`docs/ime-bench-v1-validation-report.md`
  - 実測結果: `docs/ime-bench-v1-eval-report.md`／`docs/ime-bench-v1-eval-results.csv`／`docs/ime-bench-v1-eval-breakdowns.csv`／`docs/ime-bench-v1-eval-summary.json`
  - 重複チェック: `docs/ime-bench-v1-overlap-report.json`
  - 予測ログ: `predictions/*.json`（30評価行）
  - スクリプト: `scripts/score.py`／`scripts/build_results_v1_1000.py`／`scripts/validate_dataset.py`／`scripts/v1lib.py`

---

## この文書で使う用語

- 通常入力（clean）: 誤りのない正しい読みを、文脈込みで正しい漢字かな交じり表記に変換できるかを見る問題。全1,000問がこの種類（`track: clean`）。
- strict Acc@1: 出力の前後の空白と改行だけを整えてから、正解（`expected`）または許容表記（`acceptable`）と完全に一致したかを数えた正解率。主指標。
- width Acc@1: 全角の英数字・記号を半角に直してから数えた正解率。
- 貪欲法（greedy）: 各ステップでいちばん確率の高い文字だけを選んで、文の最後まで同じ手順を繰り返す作り方。
- MinCER: 正解との文字単位の編集距離を正解の文字数で割った値（正解候補との最小値）。小さいほど良い。
- 正解付きオープン公開（自己採点用）: 正解を含めて全問公開しており、隠したテストセットで実力を測るものではないこと。
- 12-gram: 12文字続きの並び。既存データとの重複を見つけるために使う。
- 同音異義語の書き分け（`double-homophone`）: 同一文・近接文脈内に同じ読みの同音異義語が複数回登場し、文脈に合った漢字を選び分ける必要がある問題。
- 追加辞書依存（`requires_addon_dict`）: 標準辞書だけでは正解に届きにくい語（固有名詞・専門語など）を含む問題。

## 0. 目的と基本方針

- 名称・公開先: 本ベンチマークの正式名称は 日本語かな漢字変換ベンチマーク、英語名・リポジトリ名は `japanese-kanakanji-benchmark`。問題ID・ファイル名は凍結時の ID 体系 `ime-bench-v1-*`（`ime-bench-v1-c-0001`〜`c-1000`、ファイル名 `ime-bench-v1-*.jsonl`）を維持する。
1. 主対象は「スマートフォン向けの軽量モデルによる日本語かな漢字変換」。スマートフォンで入力した短い読みを、文脈込みで正しい日本語に変換できるかを測る。主指標の比較表・順位・相関は xsmall / small / nano / 33M / M5 クラスで行う。
2. 日本語かな漢字変換を、実使用に寄せて測る。長文ビジネス文書や百科事典調の文章より、短文・チャット・検索・メモ、文節〜1文の変換、直前の会話文脈を評価の中心に置く。
3. 総数 1,000問（1問 = 0.1%）。通常入力1,000問の単一構成（トラック分け・分割なし）。既存850問（c-0001〜c-0850）＋新規150問（c-0851〜c-1000）。8層の配分は 20 / 10 / 10 / 10 / 10 / 10 / 10 / 20%。
4. 完全新規の書き下ろし（外部テキスト流用なし）。Wikipedia・青空文庫・既存コーパス・既存ベンチからの抜き出し・改変は禁止。すべて実生活・スマホ入力に即した書き下ろし文とする。
5. 許容表記と禁止表記を分離する。表記ゆれで不当に減点されないよう `acceptable`（許容解の配列）を明確に定義し、同音異義語ミスや明らかな誤変換は `forbidden`（出力に含まれたら不正解）で落とせるようにする。
6. モデル力と辞書力を分ける。追加辞書が無いと解けない語を含む問題は `requires_addon_dict: true` で分離し、標準辞書のみ／追加辞書ありの両方を報告する。
7. 全1,000問を正解ラベル付きでオープン公開する自己採点用ベンチマーク（正解付きオープン公開）。問題セットの分割は行わず、全1,000問を1本の評価セットとして使う。
8. 入力は常に正しい読みの全角カタカナである。
9. 外部コーパス・先行ベンチとの重複検査を実施済み（2026-12-19、2026-12-21 再実施）。詳細は検証レポート§5 と `docs/ime-bench-v1-overlap-report.json` を正本とする。

---

## 1. 全体構成

| 種別 | 問題数 | ファイル | 入力 → 出力 | 主な評価 |
|---|---:|---|---|---|
| 通常入力（clean） | 1,000 | `data/ime-bench-v1-1000.jsonl` | 正しい読み（全角カタカナ）＋文脈 → 正解表記 | かな漢字変換の精度（strict Acc@1 / width Acc@1 / MinCER） |
| 合計 | 1,000 | 同上 | | |

- 1行1問の UTF-8 JSONL。フィールド仕様は第5章。
- 問題IDは `ime-bench-v1-c-0001`〜`c-1000`。`c-0001`〜`c-0850` が旧850問、`c-0851`〜`c-1000` が 2026-12-21 に追加した新規150問である。同日の全1,000問監査で、全問の `acceptable` を見直し、一部（20問）の文脈を自然化修正した。
- 分割なしの1,000問一本とし、`split` フィールドを持たない。
- 全問 `source: "original"`、`license: "CC BY 4.0"`。公開方針は正解付きオープン公開（§0-7）。

## 2. カテゴリ配分

### 2.1 場面（stratum）× 細分類（category）

| stratum | 問数 | category（問数） |
|---|---:|---|
| `smartphone_short`（スマホ短文・チャット・SNS・メモ） | 200 | `daily_chat` 58 ／ `sns_memo` 51 ／ `over_kanji_hiragana_open` 42 ／ `cold_start_short` 49 |
| `spoken`（口語・話し言葉・音声書き起こし風） | 100 | `conversational` 35 ／ `voice_transcription` 35 ／ `contraction` 30 |
| `business`（メール・社内チャット） | 100 | `email_greeting` 28 ／ `internal_chat` 28 ／ `honorific_auxiliary` 22 ／ `meeting_schedule` 22 |
| `tech_web`（技術・Web・IT） | 100 | `latin_abbrev` 35 ／ `dev_terms` 35 ／ `web_ui_terms` 30 |
| `proper_noun`（固有名詞・専門語・最新語） | 100 | `place_station_facility` 28 ／ `person_work_brand` 28 ／ `latest_terms` 22 ／ `unpredictable_name` 22 |
| `numeric_units`（数字・単位・記号混在） | 100 | `counters` 28 ／ `kanji_vs_arabic` 21 ／ `time_date_price` 28 ／ `unit_symbol` 23 |
| `orthography`（表記規範・異字同訓・送り仮名） | 100 | `hiragana_open` 28 ／ `ijidokun` 28 ／ `okurigana` 21 ／ `compound_kana` 23 |
| `long_context`（長文・複合文節・文書構造） | 200 | `multi_sentence` 58 ／ `paragraph_bullets` 42 ／ `right_context_boundary` 58 ／ `document_style` 42 |
| 合計 | 1,000 | |

- 一つの問題に主たる場面（stratum）を1つ、細分類（category）を1つ付ける。難所タグ（`tags`）は別に複数付与する（§2.4）。
- 長さの目安: `smartphone_short` は短文中心、`long_context` は `left_context` + `input` + `right_context` の合計が60〜150文字（全200問が60文字以上）。
- `unit` の定義と実体一致: `sentence`=単文1文／`clause`=節・従属句／`bunsetsu`=文節・文の断片／`paragraph`=2文以上の複数文または箇条書きブロック。`long_context` では `multi_sentence`・`paragraph_bullets` は `paragraph`、`right_context_boundary` は右文脈で完結する断片=`bunsetsu`（右文脈のない完結文は `sentence`）、`document_style` は複数文=`paragraph`／見出し・単文=`sentence`／文の断片・件名・名詞句=`bunsetsu` とする。
- `category` の実体: `multi_sentence` は input が必ず2文以上、`paragraph_bullets` は input に箇条書き記号 `・` を含む、`right_context_boundary` は右文脈があって初めて文が完成する断片、`document_style` は見出し（`〜：`）や案内文・注意書きの文書表現。
- 既存850問は旧850問の8層比率（20/10/10/10/10/10/10/20%）を維持し、新規150問も同じ比率に比例配分した。

### 2.2 難易度配分

難易度の定義

| 難易度 | ラベル | 定義 |
|---|---|---|
| `1` | 基本・維持 | 1つの単純な変換。日常語彙。文脈なしでも一意に決まり、従来IMEもほぼ正解する水準。「過剰補正しないか」「基本をちゃんと変換できるか」の維持枠。 |
| `2` | 難所 | 文脈依存の同音異義語、助数詞の読み変化（ろっぽん／さんぼん等）、表記ゆれ、口語表現、英字・数字混在など、辞書ベースIMEや軽量LLMが落としやすい水準。 |
| `3` | 高難度・複合 | 複数の難所の組み合わせ（左右文脈＋同音異義＋表記ゆれ等）、1文内の同音異義語の書き分け、長文・段落、複合名詞、未知語・固有名詞の読みなど、d2よりさらに落としやすい水準。 |

難易度配分（本番1,000問）

| stratum | d1 基本・維持 | d2 難所 | d3 高難度 | 計 |
|---|---:|---:|---:|---:|
| `smartphone_short` | 37 | 100 | 63 | 200 |
| `spoken` | 13 | 59 | 28 | 100 |
| `business` | 13 | 61 | 26 | 100 |
| `tech_web` | 11 | 65 | 24 | 100 |
| `proper_noun` | 11 | 63 | 26 | 100 |
| `numeric_units` | 13 | 60 | 27 | 100 |
| `orthography` | 18 | 50 | 32 | 100 |
| `long_context` | 19 | 140 | 41 | 200 |
| 合計（％） | 135（13.5%） | 598（59.8%） | 267（26.7%） | 1,000 |

- 既存850問は d1 128 / d2 538 / d3 184（15.1% / 63.3% / 21.6%）。
- 新規150問（c-0851〜c-1000）は、既存850問で約半数が全モデル正解になる天井を踏まえ、「差がつく難しめ」の方針で作問している（2026-12-21 の難易度調整後は d1 7 / d2 60 / d3 83＝4.7% / 40.0% / 55.3%）。同音異義語（文脈依存）・1文内の同音異義語の書き分け・長文脈・複数文・複合名詞・誤変換しやすいビジネス／口語／固有表現を中心に作問している。
- 2026-12-21 の難易度調整で、当時の全23モデルが正解していた222問（d2・d3）を実用難問へ入れ替えた（difficulty の内訳は上表のとおり変わっている）。
- 難所（d2＋d3）＝全体の 86.5%（865問）。

### 2.3 文脈条件の配分

| stratum | 文脈なし (`none`) | 左のみ (`left`) | 左右 (`both`) | 計 |
|---|---:|---:|---:|---:|
| `smartphone_short` | 93 | 79 | 28 | 200 |
| `spoken` | 45 | 41 | 14 | 100 |
| `business` | 42 | 44 | 14 | 100 |
| `tech_web` | 43 | 42 | 15 | 100 |
| `proper_noun` | 47 | 45 | 8 | 100 |
| `numeric_units` | 47 | 46 | 7 | 100 |
| `orthography` | 47 | 42 | 11 | 100 |
| `long_context` | 53 | 46 | 101 | 200 |
| 合計（％） | 417（41.7%） | 385（38.5%） | 198（19.8%） | 1,000 |

- 文脈条件は `context_type` で明示する（`none` / `left` / `both`）。文脈なしのときは `left_context`・`right_context` とも空文字にする（`"なし"` のような文字列は入れない）。
- 左文脈は文の先頭または句読点の直後から始め、最大60文字（上限64）。右文脈は文末または句読点の直前で終え、最大19文字（上限32）。文の途中から機械的に切り出さない。
- 右文脈あり（`both` 198問）は、右文脈対応モデルでは右文脈あり／なしの両条件で評価できる。右文脈のない問題は右文脈なしで評価する。

### 2.4 難所タグ語彙と件数（本番1,000問の実績）

1問に複数タグを付けてよい。

| tag | 定義 | 件数（延べ） |
|---|---|---:|
| `homophone` | 同音異義語の選択が難所 | 328 |
| `right-context-dependent` | 右文脈が正解を決める | 186 |
| `number-notation` | 数字表記（漢数字／算用数字）・読み下しが論点 | 179 |
| `over-kanji` | 過剰漢字・当て字の抑止が論点 | 163 |
| `long-unit` | 長単位・複数文・段落 | 157 |
| `context-dependent` | 文脈がないと正解が一意に決まらない | 151 |
| `basic-maintenance` | 基本・維持枠（d1） | 135 |
| `functional-word` | 機能語・補助用言の漢字／ひらがな選択が難所 | 131 |
| `addon-dictionary` | 追加辞書依存（`requires_addon_dict: true` と対応） | 113 |
| `proper-noun` | 固有名詞（一般的な変換ルールで対応できるもの） | 102 |
| `orthographic-variant` | 送り仮名・表記ゆれ・異字同訓が論点 | 63 |
| `colloquial-form` | 口語特有の表現（縮約・言いさし等） | 53 |
| `latin-alnum` | 英字・英数字・記号が混在 | 51 |
| `double-homophone` | 同一文・近接文脈内に同じ読みの同音異義語が複数回登場し、書き分けが必要 | 48 |
| `unit-symbol` | 単位・記号（%、時刻、価格、住所等） | 33 |
| `unpredictable-name` | 文脈から一意に決まらない固有名詞（知識が要る） | 22 |
| `slang-abbreviation` | 略語・ネットスラング・カタカナ口語 | 1 |

- 件数は延べ数（1問に複数タグがあるため合計は問題数を超える）。正本は `data/ime-bench-v1-manifest.json` の `counts.tags`。
- 同音異義語の書き分け（`double-homophone`）: 全体で48問（既存850問 40問＋新規150問 8問）。例:「公園で講演を聞く」「成果が出たので、生花を送る」「機嫌がいいからといって、期限を延ばすわけにはいかない」。言葉遊びの早口言葉は使わない。
- タグは「その問題の難所」を表す。単にジャンルを示すためだけに付けない（ジャンルは `stratum` / `category`）。
- タグ語彙の設計は AJIMEE-Bench（JWTD_v2）の語彙・評価観点を参照している（出典・ライセンス境界は §7）。

## 3. 作問ルール

### 3.1 出典・書き下ろし

- 全1,000問を完全新規の書き下ろしにする。Wikipedia、青空文庫、既存コーパス、既存ベンチ（AJIMEE v1/v2、ZeroConvert-IME 等）からの抜き出し・改変・言い換えは禁止。
- 実在の私人の名前・連絡先・住所・勤務先など個人情報を入れない。固有名詞は公共性の高い駅名・施設名・作品名などに限る。
- 1文は実生活でスマホに入力する自然な日本語にする。不自然なテスト用文にしない。
- 1問につき難所を1つ以上（d2/d3）。d1 は基本・維持枠として難所を入れない。

### 3.2 入力（`input`）と読みの決め方

- `input` はすべて全角カタカナで書く。ひらがな・漢字・半角カナ・ASCII の英数字は混入させない。
- 使える文字は全角カタカナ（U+30A1〜U+30F6）・長音符 `ー`・許諾記号（`、` `。` `？` `！` `：` `・`）のみ。
- 英字略語・URL・数字も読み下しを全角カタカナで書く（例: `API`→`エーピーアイ`、`URL`→`ユーアールエル`、`10%`→`ジュッパーセント`、`3`→`サン`）。
- 長音は発音どおりに書く（カタカナ語は「ー」、和語は「オウ」「エイ」など）。
- 数詞＋単位・助数詞は自然な音便・促音読み（例：10%＝`ジュッパーセント`、1分＝`イップン`、6本＝`ロッポン`、30分＝`サンジュップン`）を用いる。非音便表記は使わない。
- 助詞・送り仮名を含め、読みをそのまま全角カタカナにしたものを入力する。句読点は `、` `。` を使い、入力に対応する句読点を `expected` にも持つ。
- `input` をひらがなに写した読みは、`expected` および各 `acceptable` の読みと完全一致しなければならない（SudachiPy による検算）。
- `expected` は正規解1件（原文どおりの表記）。

### 3.3 `acceptable`（許容解）のルール

- 正規解と同じ読みで、一般に妥当な異表記だけを最大8件入れる（仕様上の許容上限は `acceptable` 配列で最大8件）。判定は「語」単位・問題の観点単位で行い、その問題が何を問うているか（`stratum` / `category` / `tags` / `forbidden`）で許容を決める。
- 表記ゆれ辞書（全1,000問に機械適用）: 次の規則を expected と既存 acceptable に閉包適用し、独立な揺れの組み合わせも最大8件まで登録する。
  - すこし／少し: standard は「少し」。expected「少し」→ acceptable「すこし」を追加し、「少し」を forbidden に入れない。
  - 分かる／わかる: expected の「分か」→ acceptable の「わか」、expected「わかり」→ acceptable「分かり」。
  - 私／わたし: expected「私」→ acceptable「わたし」（「私服」は対象外）。逆方向も可。
  - 様子／ようす: 相互に acceptable。
  - いたします／致します、いただけます／頂けます、いただければ／頂ければ: 相互に acceptable。
  - ください／下さい: 相互に acceptable。
  - 後で／あとで: 相互に acceptable。
  - お疲れさま／お疲れ様、かわりに／代わりに、お互いに／おたがいに、無くさ／なくさ: 相互に acceptable。
  - 収めた／納めたは表記ゆれ辞書に入れない: 異字同訓の書き分け対象として扱う。
  - あとは／後は: 「あとは」開きを正とし、「後は」は acceptable に追加しない（over-kanji 問題では forbidden として維持してよい）。
  - 数詞漢数字⇔算用数字: expected の算用数字＋単位・助数詞（分・秒・時・日・月・年・円・人・本・個・枚・回・歳・冊・台・階・匹・杯・つ・番・号・度・点・キロメートル・リットル・メートル・ヘクタール・グラム・% など）を漢数字表記に一括変換した全文形を追加（例: `30分`→`三十分`、`2.5時間`→`二点五時間`、`10%`→`十パーセント`）。逆に漢数字 expected の代表例には算用数字形を明示追加する。
- 入れないもの: 別の読みの語、単なる言い換え・当て字、誤変換、標準から外れる古い表記、及び `forbidden` と矛盾する表記。
- `acceptable` の各要素も `expected` と同じ読みに対応する。全角/半角の差は `width` 指標で扱い、acceptable には追加しない。
- 表記が一つに定まらない語を `expected` に選ばない。`expected` は最も標準的な1件にする。

### 3.4 `forbidden`（禁止表記）のルール

- `forbidden` は部分文字列一致（contains）で判定する。出力（正規化後）に含まれたら即不正解（理由 `forbidden`）。
- 1要素は2文字以上。1文字の禁止語は誤爆するため禁止。
- `forbidden` の文字列は `expected` または `acceptable` の部分文字列になってはいけない。
- 入れるもの: 同音異義語ミス、過剰漢字・当て字ミス、明らかな誤変換。
- 表記選択の運用方針: over-kanji / hiragana_open 等でその語自体が判別対象の場合は禁止語を forbidden に残して採点根拠を明示する。別の観点を問う問題で標準的な異表記にすぎない語は forbidden にせず acceptable に回す。
- 無理に埋めない。妥当な禁止例が無い問題は `[]` でよい。

### 3.5 文脈（`left_context` / `right_context`）

- `left_context`: 会話の相手の直前の発言、自分の確定済み文、文書の前文・見出しなど。文頭・句読点の直後から始め、最大60文字。
- `right_context`: 文の続き・確定前の後半。文末・句読点の直前まで、最大15文字。
- 文脈がない問題は空文字 `""`。`"なし"` 等のプレースホルダは使わない。
- `context_type` と文脈の有無を一致させる（`none` なら両方空、`left` なら左のみ、`both` なら両方非空）。
- 左右文脈の問題は、右文脈を削ると正解が一意でなくなるように設計する（`right-context-dependent` タグを付ける）。

### 3.6 1問ごとのメタデータ

- `tags` は第2.4節の語彙から1つ以上。`difficulty` は1〜3。`unit` は `bunsetsu` / `clause` / `sentence` / `paragraph`。
- `requires_addon_dict`: 標準辞書（追加辞書なしのベースライン）では正解に届かない語を含むなら `true`。
- `annotation`: 読み検算・人手レビュー回数を記録する。

## 4. 難しさの設計（同音異義語・複合語・長文脈）

- 文脈依存の同音異義語: 橋／箸、柿／牡蠣、期限／機嫌、対象／対照、鑑賞／感傷／干渉、乾燥／感想、先方／戦法、規格／企画、機械／機会 など。文脈がないと正解が一意に決まらない問題には `context-dependent`、右文脈で決まる問題には `right-context-dependent` を付ける。
- 1文内の同音異義語の書き分け（`double-homophone`）: 「公園で講演を聞く」「成果が出たので、生花を送る」「紙に今日の予定を書いて、髪の毛を整える」のように、同じ読みの語が1文・近接文脈に複数回現れる自然な文を使う。言葉遊びの早口言葉は使わない。
- 複合名詞・専門語・固有名詞: 「会員限定の事前予約制」「国際規格の承認手続き」「環境変数の設定」など、辞書ベースIMEや軽量モデルが落としやすい複合語。固有名詞・IT語は追加辞書依存として分離する。
- ビジネス・口語表現: 敬語の補助動詞（いたします／致します、いただけます／頂けます）、慣用句、口語の縮約（〜ちゃう、〜なくちゃ）を自然な文で使う。
- 数字・単位・日付: 助数詞の音便（6本＝ろっぽん、3本＝さんぼん）、日付（6月1日＝ろくがつついたち）、小数・時刻・価格の表記揺れを扱う。
- 表記規範: ひらがなで書く語（できるだけ、とりあえず、なるべく、ほとんど、せっかく等）、送り仮名、異字同訓（耳を澄ます、暑い日は日陰で休む、土を掘ってから種をまく 等）。
- 長文脈: `long_context` は合計60〜150文字。複数文（`multi_sentence`）、箇条書き（`paragraph_bullets`）、右文脈で完成する断片（`right_context_boundary`）、案内文・記録文（`document_style`）を含む。
- 新規150問（c-0851〜c-1000）は上記の難所を中心に、既存850問と同じ層・カテゴリ・文脈の比率を保ちつつ d3 を多く配分した（§2.2）。

## 5. JSONL の項目

### 5.1 フィールド一覧

| フィールド | 型 | 説明 |
|---|---|---|
| `bench_version` | string | `"1.0"` |
| `id` | string | 問題ID（`ime-bench-v1-c-0001`〜`c-1000`） |
| `track` | string | 全問 `"clean"`（通常入力） |
| `stratum` | string | 場面・層（§2.1） |
| `category` | string | 細分類（§2.1） |
| `input_mode` | string | 全問 `"kana"` |
| `context_type` | string | `"none"` / `"left"` / `"both"` |
| `left_context` | string | 左文脈（0〜60文字） |
| `right_context` | string | 右文脈（0〜15文字） |
| `input` | string | 入力する読み（全角カタカナ） |
| `expected` | string | 正解（正規解1件） |
| `acceptable` | string[] | 許容する表記の配列（最大8件） |
| `forbidden` | string[] | 禁止表記の配列（部分一致） |
| `tags` | string[] | 難所タグ（§2.4） |
| `expected_action` | string | 全問 `"convert"`（変換） |
| `unit` | string | `bunsetsu` / `clause` / `sentence` / `paragraph` |
| `difficulty` | int | 1〜3 |
| `requires_addon_dict` | bool | 追加辞書依存か |
| `source` | string | 全問 `"original"` |
| `license` | string | 全問 `"CC BY 4.0"` |
| `provenance` | object | `{"method": "human_written", "created_at": "..."}` |
| `annotation` | object | `{"reading_check": "human+script", "review_count": 1}` |

- `split` など旧版の分割用フィールドは持たない。

## 6. 採点ルール

### 6.1 正規化と判定

- clean 正規化: `\r`・`\n` を消し、前後の空白（全角スペース U+3000 も含む）を取る。
- width 正規化: clean 正規化のあと、全角の英数字・記号（U+FF01〜U+FF5E）を半角へ写像する（NFKC は使わない）。
- 判定順: (1) `forbidden` の部分一致（当てはまったら不正解、理由 `forbidden`）→ (2) `expected` と完全一致（`exact`）→ (3) `acceptable` のいずれかと完全一致（`acceptable`）→ (4) それ以外は不正解（`mismatch`）。
- strict Acc@1 は clean 正規化、width Acc@1 は width 正規化で判定した正解率。

### 6.2 指標

- Acc@1（strict / width）: 正解数 ÷ 問題数。
- exact / acceptable / forbidden_rate: 各判定理由の割合。
- MinCER: 正解候補（expected・acceptable）との文字単位編集距離の最小値を、その候補の文字数で割った値の平均。
- corpus CER: 文字単位編集距離の最小値の合計 ÷ 参照文字数の合計。
- 95% 信頼区間: 項目単位のブートストラップ（10,000回、seed 20261218、パーセンタイル法）。

### 6.3 層別集計

- 全体（`clean_overall`）、層（`clean_stratum`）、細分類（`clean_category`）、難易度（`clean_difficulty`）、文脈（`clean_context`）、文脈長（`clean_context_length`）、追加辞書（`clean_addon`）ごとに同じ指標を集計する。
- 表記は CSV・JSON ともに比率は4桁小数、レポートのパーセンテージは小数第3位を四捨五入して小数第2位まで表示する。

## 7. ライセンスと出典

### 7.1 ライセンス

- データセット（本番1,000問）: CC BY 4.0（SPDX: `CC-BY-4.0`、https://creativecommons.org/licenses/by/4.0/ ）。
- 同梱スクリプト（`scripts/`・`tests/`）: MIT。
- 全レコードの `license` は `CC BY 4.0`、`source` は `original`。

### 7.2 出典・参照の境界

| 参照先 | ライセンス | 参照したこと | データの使用 |
|---|---|---|---|
| AJIMEE-Bench（`JWTD_v2` v1=200問／v2=628問） | JWTD 由来データ: CC BY-SA 3.0 ／ 独自ドメイン項目: CC0 1.0 ／ 評価コード: CC0 1.0 | タグ語彙の一部、評価観点（MinCER・accuracy@1 等）、許容解を並べる設計 | 不使用（ライセンス継承なし） |
| ZeroConvert-IME（`g0083/ZeroConvert-IME`） | 独自部分: All Rights Reserved ／ ベンチデータの再配布ライセンスは不明記 | カテゴリ構成・評価観点の着想、比較参考 | 不使用（重複チェックのみ） |
| その他の外部コーパス・データセット群 | 各出典のライセンス | 重複チェックの照合対象 | 不使用 |

- 継承したデータ・分類はない。
- 重複チェックは、手元にあった外部データ33ファイル（延べ 285,333件）に対して、正規化後の完全一致と文字12-gram の一致を検査した。詳細は検証レポート§5 と `docs/ime-bench-v1-overlap-report.json`。
- 照合できていない外部データ: 日本語 Wikipedia ダンプ、`zenz-v2.5-dataset`（train_wikipedia / train_llm-jp-corpus-v3）、`llm-jp-corpus`（いずれもローカルに実体なし）。そのため「学習データとの重複はゼロ」とは言い切らない。

## 8. 件数・配分のまとめ

- 総数 1,000問（通常入力のみ）。
- 層: `smartphone_short` 200 ／ `spoken` 100 ／ `business` 100 ／ `tech_web` 100 ／ `proper_noun` 100 ／ `numeric_units` 100 ／ `orthography` 100 ／ `long_context` 200。
- 難易度: d1 135 ／ d2 598 ／ d3 267。
- 文脈: none 417 ／ left 385 ／ both 198。
- 追加辞書依存: true 113 ／ false 887。
- `acceptable` 付与: 408問（空 592問）、最大件数8件（`c-0984`。expected 含め9通り）。
- `double-homophone`: 48問。
- `long_context`: 200問（60〜150文字、最短60・最長107文字）。

## 9. 検証

- `scripts/validate_dataset.py`: ファイル構成（`data/` は 1000 ファイルと manifest のみ）、件数1,000、ハッシュ、先頭850行のハッシュ、分割用フィールド不在、スキーマ・制約、入力文字種、`expected` / `acceptable` / `forbidden` の整合、`long_context` の長さ・unit を検証する。
- 読み対応: `reading_check.check_reading`（SudachiPy Tokenizer SplitMode.C）で全1,000問の `input` と `expected` / `acceptable` の読みが完全一致することを確認。
- 単体テスト: `python3 -m unittest discover -s tests -v`（採点ロジック、データ検証、再採点と評価 CSV の一致）。

## 10. `acceptable` の決め方（校正の原則）

10.1 基本原則
- 正規解と同じ読みで、一般に妥当な異表記だけを入れる。
- 問題が何を問うているか（判別対象）を表記揺れ辞書と forbidden で明示する。判別対象語は acceptable に入れない。
- 独立な揺れの組み合わせは閉包として登録する（最大8件）。

10.2 判別対象と許容の分かれ目
- over-kanji / hiragana_open 等で語自体が判別対象の場合は forbidden に残し、acceptable にしない。
- 別の観点を問う問題で標準的な異表記にすぎない語は acceptable に回す。

10.3 全角/半角・正規化
- 全角句読点・記号と半角の差は `acceptable` ではなく `width` 指標で扱う。
- 全角/半角だけが異なる出力は acceptable に追加しない。

10.4 辞書依存・固有名詞
- `requires_addon_dict: true` の問題でのカタカナ表記・誤綴りは acceptable にしない。追加辞書なしモデルの失敗として分離指標で評価する。

10.5 校正時の検証
1. `expected` と重複しない／既存 `acceptable` と重複しない。
2. `forbidden` のいずれの部分文字列も含まない。
3. `acceptable` は8件以内。
4. 各要素が `expected` と同じ読みに対応する。
5. 合成可能な独立の揺れは組み合わせも登録され、漏れがない。

10.6 2026-12-21 全1,000問監査での運用
- `ごはん`/`ご飯`、`ひらがな`/`漢字`、送り仮名、同義の漢字表記（`上げる`/`あげる`、`聞く`/`聴く` など）、単位表記（`メートル`/`m`、`グラム`/`g`、`度`/`℃` など）の自然な表記揺れを、`forbidden` と判別対象（orthography 層・over_kanji_hiragana_open の対象語など）を壊さない範囲で `acceptable` に追加した。
- 文脈が不自然・矛盾・重複していた20問（c-0533, c-0697, c-0715, c-0717, c-0728, c-0772, c-0798, c-0855, c-0857, c-0865, c-0915, c-0925, c-0928, c-0929, c-0939, c-0955, c-0970, c-0976, c-0984, c-0986）を修正し、該当20問は全23評価行で再推論した。

## 11. 改訂履歴

### 11.1 2026-12-21 通常入力1,000問一本化・新規150問追加・名称統一

- 通常入力1,000問の単一構成（分割なし）へ整理した。
- この時点では既存の通常入力850問（c-0001〜c-0850）は中身・ID・予測ログを変更せずそのまま維持した（先頭850行が改訂前の clean-850 とバイト単位で一致、646,596 bytes / SHA-256 `e9a1fb335e1fa39976ea7c8f18521f15de2a2ce3b1f0c381d143784afb497ab6`）。（この状態は同日の 11.2 の監査で更新された。）
- 旧150問を廃止し、新規150問（c-0851〜c-1000）を追加した。新規150問は既存850問と同じ層・カテゴリ・文脈の比率に合わせつつ、「差がつく難しめ」の方針で同音異義語（文脈依存）・1文内の同音異義語の書き分け・長文脈・複数文・複合名詞・誤変換しやすいビジネス／口語／固有表現を中心に作問した（d1 7 / d2 58 / d3 85、`double-homophone` 8問）。
- データファイルは `data/ime-bench-v1-1000.jsonl` と `data/ime-bench-v1-manifest.json` のみに整理し、旧分割ファイルを削除した。
- 評価行は 23モデル（23評価行）に整理した。新規150問のみ全23評価行で推論して予測ログに統合し、既存850問の予測は保持した。評価 CSV・集計 JSON・レポートを23行・通常入力1,000問で再生成した。
- 公開名称を「日本語かな漢字変換ベンチマーク」、英語名・リポジトリ名を `japanese-kanakanji-benchmark`、公開先を `so-5699/japanese-kanakanji-benchmark`（GitHub・Hugging Face）に統一した。
- 新ハッシュ:
  - `ime-bench-v1-1000.jsonl`: 771,105 bytes / SHA-256 `24c9fb7567ef77831cd4496f9cc3035c4606dacbf5619e41198f8abcec2fdcbc` / MD5 `74bb70ecdc2718da73e9ff4d774dc538`
- 検証: `python3 scripts/validate_dataset.py` 全項目合格、`python3 -m unittest discover -s tests -v` 全テスト合格。新規150問の外部データ重複は完全一致0件・12-gram 0件。

### 11.2 2026-12-21 全1,000問の表記揺れ許容見直し・文脈自然化20問・再推論

- 全1,000問について全23評価行の出力を確認し、自然な表記揺れを `acceptable` に追加した（`acceptable` が空でない問: 277問→457問）。
- 文脈が不自然・矛盾・重複していた20問（c-0533, c-0697, c-0715, c-0717, c-0728, c-0772, c-0798, c-0855, c-0857, c-0865, c-0915, c-0925, c-0928, c-0929, c-0939, c-0955, c-0970, c-0976, c-0984, c-0986）の左右文脈等を修正し、該当20問を全23評価行で再推論して予測ログを更新した。c-0857 は「夜ごはん」「夜ご飯」の両方を許容する。
- 評価 CSV・内訳 CSV・集計 JSON・評価レポートを再生成した。
- 新ハッシュ:
  - `ime-bench-v1-1000.jsonl`: 799,242 bytes / SHA-256 `2cc24123b20db06703004369c843ed28e6fed81d8248d34037313cb37ea59142` / MD5 `0a357342d88110c59c32f07bc3415542`
  - 先頭850行（c-0001〜c-0850）: 666,641 bytes / SHA-256 `6f9eeb2a2c7f99a8dcb6ba23a713909c6582ca52439f1819bf7c915e02b2e309`
- 検証: `python3 scripts/validate_dataset.py` 全項目合格、`python3 -m unittest discover -s tests -v` 全テスト合格。

### 11.3 2026-12-21 c-0857 の自然な文脈への修正・c-0717 の重複表現修正・再推論

- c-0857 の左文脈・入力を「先に家に帰って、外にいる家族にメッセージを送っていて、」「ヨルゴハンハイラナイカラ、デキレバハヤメニカエッテキテ」に、正解を「夜ごはんはいらないから、できれば早めに帰ってきて」に修正し、acceptable を「夜ご飯はいらないから、できれば早めに帰ってきて」「夜ごはんは要らないから、できれば早めに帰ってきて」「夜ご飯は要らないから、できれば早めに帰ってきて」の3件に更新した（forbidden の「出来れば」は維持）。
- 前回（11.2）文脈修正した他19問の目視確認で、左文脈と本文で「川の近くの畑」が重複していた c-0717 の left_context を「日曜日の午後、家族で出かけていた。週末の外遊びのとき、」に修正した。
- 該当2問（c-0717, c-0857）を全23評価行で再推論し、評価 CSV・内訳 CSV・集計 JSON・評価レポートを再生成した。
- 新ハッシュ:
  - `ime-bench-v1-1000.jsonl`: 799,297 bytes / SHA-256 `5d5a2506f05e3e78322f2e7e770692c059e9af7d9b0169fe66a518fb241938cf` / MD5 `158ee8bf61d181d102bdaedefd05afd3`
  - 先頭850行（c-0001〜c-0850）: 666,632 bytes / SHA-256 `9e9ab2a8e8d916f5846a16959f2f28a0f4dad5af600a135814b33974c9e91cf5`
- 検証: `python3 scripts/validate_dataset.py` 全項目合格、`python3 -m unittest discover -s tests -v` 全テスト合格。

### 11.4 2026-12-21 全員正解だった222問を実用難問へ入れ替え・全23評価行で再推論

- 全23モデルで全員正解（23/23）だった627問のうち、層・カテゴリの比率を保つように222問（d2・d3、d1 は対象外）を選び、日常・実務で差がつく実用難問へ、ID・層・カテゴリを保ったまま差し替えた（総数1,000問、層・カテゴリの問数は不変）。
- 入れ替えた問題の観点: 同音異義語・異字同訓の書き分け（対象/対照/対称、校正/構成、規程/規定、保証/保障、並行/平行、計る/測る など）、ひらがなで書く語・過剰漢字の抑止（おいしい/きれい/うれしい/たぶん/けっこう/いったん/しばらく/すべて/できるかぎり/なるべく/ぜひ/おそらく/ただし/なお など）、送り仮名と表記ゆれ、助数詞と数字表記（回/階、本/匹/冊、時間・日付・年齢）、ビジネス・技術・固有名詞の読み（OAuth/GraphQL/GitHub Actions/PostgreSQL など、勝尾寺/喜連瓜破駅/延暦寺 など、AIエージェント/生体認証 など）、長文脈・複数文・箇条書きでの判別。
- 差し替え後は全23評価行で該当222問を再推論し、予測ログ・評価CSV・内訳CSV・集計JSON・評価レポート・検証レポート・manifest を再生成した。
- 実測（strict Acc@1）: 最上位 `zenz-v3.2-small` 91.80% → 80.30%、23行平均 88.74% → 75.21%、範囲 70.00〜80.30%、全23行が正解した問題 627問 → 432問、AJIMEE-Bench との相関（15モデル）Pearson 0.766 / Spearman 0.685。
- 新ハッシュ:
  - `ime-bench-v1-1000.jsonl`: 805,618 bytes / SHA-256 `cd632b20e5aadc32a5ba954f5bed28dfaa9a9c0aff504084845cce9c43898fde` / MD5 `344c80c26ce8fde3e3612b096d0aa022`
  - 先頭850行（c-0001〜c-0850）: 672,699 bytes / SHA-256 `0e95bca0e1a3c1e1756dba12b4bdcf69e68b286d0be08cf7e31e7c042fa16576`
- 検証: `python3 scripts/validate_dataset.py` 全項目合格、`python3 -m unittest discover -s tests -v` 全テスト合格。新規150問（c-0851〜c-1000）の外部データ重複は完全一致0件・12-gram 0件。

### 11.5 2026-12-22 軽量〜中量7モデルを追加し30評価行で再集計

- 軽量〜中量7モデルを評価行に追加し、全1,000問を推論して予測ログ（`predictions/*.json`）に追加した。既存23評価行の予測とデータ本体 `data/ime-bench-v1-1000.jsonl` は変更していない（SHA-256 `cd632b20e5aadc32a5ba954f5bed28dfaa9a9c0aff504084845cce9c43898fde`、805,618 bytes のまま）。
- 追加した7モデルと推論条件（すべて CPU 推論、prompt は各モデルカードに準拠）:
  - `genmai-90M`（`subdiox/genmai-90M`、90.5M、BF16、beam=5・length_penalty=0.0、40文字超は公式分割）: strict Acc@1 76.40%（14位）
  - `Hoshiyomi-zenz-v3.2-small_v6`（`YozoraKurage/Hoshiyomi-zenz-v3.2-small_v6`、95.1M、Q5_K_M GGUF、zenz-v3.2形式・右文脈タグ付き、greedy）: 79.20%（2位）
  - `mio-zenz-v1-small`（`paleblue-2032/mio-zenz-v1`、90.5M、Q5_K_M GGUF、zenz-v3.1形式、greedy、文末の `<|endoftext|>` で停止）: 65.90%（30位）
  - `zenzai-plus-base`（`soichi1208/zenzai-plus` の `hf/base`、90.5M、BF16 safetensors を FP32 で推論、zenz-v2.5形式、greedy）: 78.30%（6位、`zenz-v2.5-small` と予測が全1,000問で一致）
  - `daifuku-prototype-v1 (ctx256 IQ4_XS)`（`haruuuuu-1256/daifuku-prototype-v1`、80.4M、IQ4_XS GGUF、n_ctx=256、zenz-v3.1形式、greedy）: 76.40%（15位）
  - `jinen-v2-small-karukan (r18)`（`OReOOreoaaaa/jinen-v2-small-karukan.gguf`、109.5M、Q8_0 GGUF、jinen形式・NFKC、greedy）: 74.40%（19位）
  - `jinen-v1-small`（`togatogah/jinen-v1-small.gguf`、110.4M、Q5_K_M GGUF、jinen形式・NFKC、greedy）: 68.50%（29位）
- 再集計（30評価行）: 30行平均 74.97%、範囲 65.90〜80.30%、中央値 76.25%、SD 3.51pt。AJIMEE-Bench 公開値との相関（20モデル）Pearson 0.713 / Spearman 0.659。全30行が正解した問題 379問（37.90%）。
- `docs/ime-bench-v1-eval-summary.json`・`docs/ime-bench-v1-eval-results.csv`（30行）・`docs/ime-bench-v1-eval-breakdowns.csv`（1,560行）・`docs/ime-bench-v1-eval-report.md`・`docs/ime-bench-v1-1000-comparison.png` を30評価行で再生成した。`python3 scripts/validate_dataset.py` と単体テストは全件合格。

### 11.6 これまでの主な改訂（概要）

- 2026-12-19: 本番1,000問の作成、外部監査・再監査の指摘反映、許容表記の校正、カタカナ入力統一、読み検算の整備、ライセンス CC BY 4.0 統一、未確認事項の整理を行った。
- 2026-12-21: 同日の通常入力1,000問一本化・名称統一（本節 11.1）、全1,000問監査（本節 11.2）、c-0857 の自然な文脈への修正・c-0717 の重複表現修正（本節 11.3）、全員正解222問の実用難問への入れ替え（本節 11.4）により、現行の名称・構成になった。
- 2026-12-22: 軽量〜中量7モデルを追加し、30評価行で再集計・再反映した（本節 11.5）。データ本体は不変。
