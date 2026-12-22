# 日本語かな漢字変換ベンチマーク v1 本番1,000問 検証レポート

- 名称: 日本語かな漢字変換ベンチマーク（英語名・リポジトリ名: `japanese-kanakanji-benchmark`、GitHub: `so-5699/japanese-kanakanji-benchmark`、Hugging Face: `so-5699/japanese-kanakanji-benchmark`）
- 構成: 通常入力（clean）1,000問の単一構成。全問に正解ラベルを付けたオープン公開の自己採点用ベンチマーク。
- ID 体系: `ime-bench-v1-c-0001`〜`c-1000`（既存850問 c-0001〜c-0850 ＋ 新規150問 c-0851〜c-1000）。
- 作成日: 2026-12-19（JST）、2026-12-21 に通常入力1,000問一本へ改訂。
- 対象: `data/ime-bench-v1-1000.jsonl`（1,000行）
- 仕様: `docs/ime-bench-v1-spec.md`

改訂（2026-12-21）: 旧150問を廃止して新規150問（c-0851〜c-1000）を追加し、通常入力1,000問一本へ整理した。さらに同日、全1,000問について表記揺れ許容（`acceptable`）の見直しと文脈の自然化修正（20問）、c-0857・c-0717 の修正を行い、該当問を全23評価行で再推論した。続いて同日、全23モデルで全員正解（23/23）だった222問（d2・d3）を、日常・実務で差がつく実用難問（同音異義語の書き分け・ひらがなで書く語・表記ゆれ・長文脈・固有表現など）へ入れ替え、該当222問を全23評価行で再推論した。これにより上位モデル `zenz-v3.2-small` の strict Acc@1 は 91.80% から 80.30% へ下がり、23行平均は 88.74% から 75.21%、全23行が正解した問題は 627問 から 432問 になった（層・カテゴリ構成と総数1,000問は不変）。新規150問は既存850問と同じ層・カテゴリ・文脈の比率に合わせつつ、同音異義語（文脈依存）・1文内の同音異義語・長文脈・複数文・複合名詞・誤変換しやすいビジネス/口語/固有表現を中心に難しめで作問した。あわせて名称を「日本語かな漢字変換ベンチマーク」／`japanese-kanakanji-benchmark` に統一した。続いて 2026-12-22 に、表記揺れ許容回答（`acceptable`）を391問・1,279件追加し、標準的な表記揺れと矛盾する `forbidden` を147問・162件（41種類）削除して、予測ログは変えずに全30評価行を再集計した（`acceptable` の上限を8件から128件へ引き上げた）。現在の本体ハッシュは 939,224 bytes / SHA-256 `e92df5da0ab6ad6b40f10c9c0c10129ce715813ee8300341685394e54a441e4c`、先頭850行は 776,730 bytes / SHA-256 `384b62db75c651d4ce1bd3e461a6da06866d545da310e41c1de7393d64b4d1e9` である。

## 0. 公開位置づけ・ライセンス・出典境界

- 公開位置づけ: 全1,000問を正解ラベル（`expected` / `acceptable` / `forbidden`）付きでオープン公開する自己採点用ベンチマーク（非ブラインド）。問題セットの分割は行わない。
- ライセンス: CC BY 4.0（SPDX: `CC-BY-4.0`、https://creativecommons.org/licenses/by/4.0/ ）。全レコードの `source` は `original`、`license` は `CC BY 4.0`。
- 出典境界: 例文・読み・正解・許容表記・禁止表記・タグ・難易度・文脈・検証スクリプトはすべて書き下ろし。タグ語彙の一部と評価観点（MinCER 等）は AJIMEE-Bench（JWTD_v2）を、カテゴリ構成・評価観点は ZeroConvert-IME を参照したが、問題文・データは不使用。継承した分類・データはない。

## 1. 結論サマリー

| 検証項目 | 結果 |
|---|---|
| 総数・行数 | 1,000問（通常入力のみ）— 一致（分割なしの1本） |
| 先頭850行（c-0001〜c-0850）のハッシュ | 776,730 bytes / SHA-256 `384b62db75c651d4ce1bd3e461a6da06866d545da310e41c1de7393d64b4d1e9`（2026-12-22 表記揺れ許容回答追加後） |
| レコード内 `split` フィールド | 0件 |
| スキーマ・必須フィールド・enum・文脈長・禁止語・許容解の自動検証 | エラー 0件 |
| 読み対応（`input` ↔ `expected`・`acceptable`、SudachiPy 全1,000問） | 不一致 0件 |
| 入力文字種（全1,000問の `input` が全角カタカナのみ） | 違反 0件 |
| `expected` / `acceptable` / `forbidden` の整合 | 違反 0件 |
| `long_context` 200問の文脈長 60〜150文字・`unit` / `category` 整合 | 違反 0件（60〜107文字） |
| 1,000問内の重複（入力文字列・正解文字列・入力＋文脈） | 0件 |
| `double-homophone`（1文・近接文脈内の同音異義語の書き分け） | 48問 |
| `acceptable` 付与 | 付与 649問／空 351問（最大95件・`c-0694`） |
| `forbidden` 付与 | 2026-12-22 に147問・162件（41種類）を削除（表記揺れ許容回答の追加に伴う矛盾解消） |
| 文脈長 | 左 最大60文字（上限64）／右 最大19文字（上限32） |
| 外部データとの重複（新規150問） | 完全一致 0件・12-gram 0件 |
| 外部データとの重複（全1,000問） | 完全一致: full 4問・target 9問・input 4問／12-gram: surface 39問・reading 10問（すべて定型句・一般表現の重なり） |

## 2. 件数一致

### 2.1 層（stratum）・細分類（category）

| stratum | 問数 | 細分類（問数） |
|---|---:|---|
| `smartphone_short` | 200 | `daily_chat` 58 ／ `sns_memo` 51 ／ `over_kanji_hiragana_open` 42 ／ `cold_start_short` 49 |
| `spoken` | 100 | `conversational` 35 ／ `voice_transcription` 35 ／ `contraction` 30 |
| `business` | 100 | `email_greeting` 28 ／ `internal_chat` 28 ／ `honorific_auxiliary` 22 ／ `meeting_schedule` 22 |
| `tech_web` | 100 | `latin_abbrev` 35 ／ `dev_terms` 35 ／ `web_ui_terms` 30 |
| `proper_noun` | 100 | `place_station_facility` 28 ／ `person_work_brand` 28 ／ `latest_terms` 22 ／ `unpredictable_name` 22 |
| `numeric_units` | 100 | `counters` 28 ／ `kanji_vs_arabic` 21 ／ `time_date_price` 28 ／ `unit_symbol` 23 |
| `orthography` | 100 | `hiragana_open` 28 ／ `ijidokun` 28 ／ `okurigana` 21 ／ `compound_kana` 23 |
| `long_context` | 200 | `multi_sentence` 58 ／ `paragraph_bullets` 42 ／ `right_context_boundary` 58 ／ `document_style` 42 |
| 合計 | 1000 | |

### 2.2 難易度・文脈（層別）

| stratum | 問数 | d1 | d2 | d3 | none | left | both |
|---|---:|---:|---:|---:|---:|---:|---:|
| `smartphone_short` | 200 | 37 | 100 | 63 | 93 | 79 | 28 |
| `spoken` | 100 | 13 | 59 | 28 | 45 | 41 | 14 |
| `business` | 100 | 13 | 61 | 26 | 42 | 44 | 14 |
| `tech_web` | 100 | 11 | 65 | 24 | 43 | 42 | 15 |
| `proper_noun` | 100 | 11 | 63 | 26 | 47 | 45 | 8 |
| `numeric_units` | 100 | 13 | 60 | 27 | 47 | 46 | 7 |
| `orthography` | 100 | 18 | 50 | 32 | 47 | 42 | 11 |
| `long_context` | 200 | 19 | 140 | 41 | 53 | 46 | 101 |
| 合計 | 1000 | 135 | 598 | 267 | 417 | 385 | 198 |

- 新規150問（c-0851〜c-1000）の難易度: d1 7 / d2 60 / d3 83（4.7% / 40.0% / 55.3%）。実測での30行平均は新規150問 84.18%、既存850問 86.06%（新規150問が 1.88pt 低い。2026-12-22 の表記揺れ許容回答追加後、30評価行）。
- 新規150問のタグ（延べ）: homophone 54, number-notation 37, functional-word 33, long-unit 32, right-context-dependent 27, over-kanji 26, context-dependent 24, addon-dictionary 17, proper-noun 15, colloquial-form 12, orthographic-variant 12, double-homophone 8, latin-alnum 8, basic-maintenance 7, unit-symbol 6, unpredictable-name 3。

### 2.3 タグ件数（延べ）

| tag | 件数 |
|---|---:|
| `homophone` | 328 |
| `right-context-dependent` | 186 |
| `number-notation` | 179 |
| `over-kanji` | 163 |
| `long-unit` | 157 |
| `context-dependent` | 151 |
| `basic-maintenance` | 135 |
| `functional-word` | 131 |
| `addon-dictionary` | 113 |
| `proper-noun` | 102 |
| `orthographic-variant` | 63 |
| `colloquial-form` | 53 |
| `latin-alnum` | 51 |
| `double-homophone` | 48 |
| `unit-symbol` | 33 |
| `unpredictable-name` | 22 |
| `slang-abbreviation` | 1 |

### 2.4 その他

- `requires_addon_dict: true` = 113問／`false` = 887問。
- `unit`: {"sentence": 774, "clause": 10, "bunsetsu": 97, "paragraph": 119}。
- 分割なし（全1,000問を1本の評価セットとして扱う）。

## 3. 同音異義語の書き分け問題（`double-homophone`・48問）

同一文・近接文脈内に同じ読みの同音異義語が複数回登場し、書き分けが必要な問題。

| id | stratum | context | input | expected |
|---|---|---|---|---|
| `ime-bench-v1-c-0004` | `smartphone_short` | `none` | ヨテイガイガイニハヤクオワッタノデ、イガイノヒトニレンラクスル | 予定が意外に早く終わったので、以外の人に連絡する |
| `ime-bench-v1-c-0009` | `smartphone_short` | `none` | アタラシイセイサクヲカンガエテ、キネンドウガヲセイサクスル | 新しい政策を考えて、記念動画を制作する |
| `ime-bench-v1-c-0010` | `smartphone_short` | `none` | アメノヒハアメヲナメナガラアルク | 雨の日は飴をなめながら歩く |
| `ime-bench-v1-c-0011` | `smartphone_short` | `none` | コンサートノカイジョウニツイテ、カイジョウジカンヲカクニンスル | コンサートの会場に着いて、開場時間を確認する |
| `ime-bench-v1-c-0013` | `smartphone_short` | `none` | チイキノキョウソウタイカイデ、ライバルトキョウソウスル | 地域の競走大会で、ライバルと競争する |
| `ime-bench-v1-c-0014` | `smartphone_short` | `none` | インサツノコウセイヲオエテ、サッシノコウセイヲカクニンスル | 印刷の校正を終えて、冊子の構成を確認する |
| `ime-bench-v1-c-0035` | `smartphone_short` | `left` | ムシガナクヨルニコドモガナク | 虫が鳴く夜に子どもが泣く |
| `ime-bench-v1-c-0042` | `smartphone_short` | `left` | シリツノガッコウノモンダイニツイテモハナス | 市立の学校の問題についても話す |
| `ime-bench-v1-c-0052` | `smartphone_short` | `none` | コウセイヲイソイデ、セイカクニカクニンスル | 校正を急いで、正確に確認する |
| `ime-bench-v1-c-0057` | `smartphone_short` | `none` | カゼガツヨイヒハカゼヲヒキヤスイ | 風が強い日は風邪をひきやすい |
| `ime-bench-v1-c-0060` | `smartphone_short` | `none` | カガクノジュギョウデ、カガクジッケンヲスル | 科学の授業で、化学実験をする |
| `ime-bench-v1-c-0061` | `smartphone_short` | `none` | ケントウヲツケルタメニ、センパイトケントウスル | 見当をつけるために、先輩と検討する |
| `ime-bench-v1-c-0062` | `smartphone_short` | `none` | カイギノヨウシヲヨウシニマトメル | 会議の要旨を用紙にまとめる |
| `ime-bench-v1-c-0064` | `smartphone_short` | `none` | セイサクガイシャデ、キネンヒンヲセイサクスル | 制作会社で、記念品を製作する |
| `ime-bench-v1-c-0068` | `smartphone_short` | `none` | ヘイコウシテススメルコウジハ、センロトヘイコウニハシル | 並行して進める工事は、線路と平行に走る |
| `ime-bench-v1-c-0083` | `smartphone_short` | `left` | ハシノウエデハシヲオトシソウニナッタ | 橋の上で箸を落としそうになった |
| `ime-bench-v1-c-0133` | `smartphone_short` | `none` | タイショウシャトタイショウグン | 対象者と対照群 |
| `ime-bench-v1-c-0148` | `smartphone_short` | `left` | ドアヲシメテカラ、ネクタイヲシメル | ドアを閉めてから、ネクタイを締める |
| `ime-bench-v1-c-0283` | `business` | `none` | ショトクゼイヲオサメ、リエキヲオサメル | 所得税を納め、利益を収める |
| `ime-bench-v1-c-0624` | `orthography` | `none` | カイギノメモヲトッテ、キネンシャシンヲトル | 会議のメモを取って、記念写真を撮る |
| `ime-bench-v1-c-0625` | `orthography` | `none` | カイシャニツトメナガラ、シカイヲツトメル | 会社に勤めながら、司会を務める |
| `ime-bench-v1-c-0626` | `orthography` | `none` | ジカンヲハカリ、キョリヲハカル | 時間を計り、距離を測る |
| `ime-bench-v1-c-0627` | `orthography` | `none` | アツイコーヒーヲノミナガラ、アツイホンヲヨム | 熱いコーヒーを飲みながら、厚い本を読む |
| `ime-bench-v1-c-0633` | `orthography` | `left` | カミヲトイテ、エノグヲトク | 髪を解いて、絵の具を溶く |
| `ime-bench-v1-c-0637` | `orthography` | `left` | ビョウインデミテモラッテカラ、エイガヲミルヤクソクヲシタ | 病院で診てもらってから、映画を見る約束をした |
| `ime-bench-v1-c-0640` | `orthography` | `none` | エノグヲトイテ、カードニカク | 絵の具を溶いて、カードに描く |
| `ime-bench-v1-c-0666` | `orthography` | `none` | フクヲキテカラ、カミヲキル | 服を着てから、髪を切る |
| `ime-bench-v1-c-0683` | `long_context` | `none` | キョウハゴゴカラビョウインデミテモラウ。オワッタラ、エイガヲミニイクコトニスル。ソノアトデユックリゴハンヲタベルツモリダ。タノシミダ。 | 今日は午後から病院で診てもらう。終わったら、映画を見に行くことにする。そのあとでゆっくりごはんを食べるつもりだ。楽しみだ。 |
| `ime-bench-v1-c-0684` | `long_context` | `none` | ユウショクニ、サケノツマミニヤイタサケヲタベタ。アブリカタガチョウドヨクテ、トテモオイシカッタ。マタツクリタイトオモッタ。 | 夕食に、酒のつまみに焼いた鮭を食べた。あぶり方がちょうどよくて、とてもおいしかった。また作りたいと思った。 |
| `ime-bench-v1-c-0694` | `long_context` | `none` | タナカラアメダマヲヒトツトリダシテ、コドモニアゲタ。ソトハアメガフッテイタノデ、イッショニサンポシナイコトニシタ。ヘヤデエイガヲミルコトニシタ。 | 棚から飴玉をひとつ取り出して、子どもにあげた。外は雨が降っていたので、一緒に散歩しないことにした。部屋で映画を見ることにした。 |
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
| `ime-bench-v1-c-0853` | `smartphone_short` | `none` | コウエンデコウエンヲキク | 公園で講演を聞く |
| `ime-bench-v1-c-0854` | `smartphone_short` | `none` | カミニキョウノヨテイヲカイテ、カミノケヲトトノエル | 紙に今日の予定を書いて、髪の毛を整える |
| `ime-bench-v1-c-0862` | `smartphone_short` | `none` | セイカガデタノデ、セイカヲオクル | 成果が出たので、生花を送る |
| `ime-bench-v1-c-0863` | `smartphone_short` | `none` | キゲンガイイカラトイッテ、キゲンヲノバスワケニハイカナイ | 機嫌がいいからといって、期限を延ばすわけにはいかない |
| `ime-bench-v1-c-0864` | `smartphone_short` | `left` | アタラシイキカイヲカウタメニ、キカイヲウカガウ | 新しい機械を買うために、機会をうかがう |
| `ime-bench-v1-c-0865` | `smartphone_short` | `left` | シャナイノキカクガ、ヒンシツノキカクニアウカドウカ、ケントウスル | 社内の企画が、品質の規格に合うかどうか、検討する |
| `ime-bench-v1-c-0866` | `smartphone_short` | `left` | カンセイノカイジョウデ、カンセイヲアゲル | 完成の会場で、歓声をあげる |
| `ime-bench-v1-c-0971` | `long_context` | `none` | キゲンヲマモルタメニ、アサハヤクニイエヲデル。チコクセズニスメバ、アイテノキゲンモソコナワナイ。カイギハジカンドオリニハジマリ、ケッカモヨカッタ。シゴトモハカドル。 | 期限を守るために、朝早くに家を出る。遅刻せずにすめば、相手の機嫌も損なわない。会議は時間どおりに始まり、結果もよかった。仕事もはかどる。 |

## 4. 検証方法と根拠

1. スキーマ・制約検証（`v1lib.validate_common`）: 必須フィールド・enum（track / stratum / category / context_type / unit / difficulty / tags）、ID 一意性、入力・正解の重複、文脈条件と左右文脈の整合、左右文脈長（64 / 32文字）、`acceptable` 最大128件、`forbidden` 2文字以上・正解/許容解の部分文字列でないこと、`addon-dictionary` タグと `requires_addon_dict` の一致、d1 と `basic-maintenance` タグの一致。`split` を持たないことも検査。
2. 読み対応検証（`reading_check.check_reading`、SudachiPy Tokenizer SplitMode.C）: 全角カタカナ入力（`input`）をひらがなへ写してから、`expected`（および `acceptable` 各要素）を SudachiPy で形態素解析した読みと完全一致することを全1,000問で確認。
3. 強化検証（`v1lib.validate_strengthened`）: 入力文字種（全角カタカナ・長音符・許諾記号のみ）、`expected`/`acceptable`/`forbidden` の整合、`long_context` 200問の文字数（60〜150文字）と `unit`/`category` の整合。
4. 重複チェック: 1,000問内の入力・正解・入力＋文脈の完全重複0件。外部コーパス・先行ベンチとの照合（§5）。
5. 成果物ハッシュ:

| file | lines | bytes | SHA-256 | MD5 |
|---|---:|---:|---|---|
| `ime-bench-v1-1000.jsonl` | 1000 | 939224 | `e92df5da0ab6ad6b40f10c9c0c10129ce715813ee8300341685394e54a441e4c` | `0b1f36ab755a4dcdeff350eca583944e` |

## 5. 外部コーパス・先行ベンチとの重複検査（2026-12-22 再実施）

- 対象: `data/ime-bench-v1-1000.jsonl` 全1,000問。照合した文字列は `full` = `left_context + expected + right_context`、`target` = `expected` / `acceptable`、`input` = `input`（読み）。
- 正規化: 表記 = NFKC + 空白（全角スペース含む）除去、読み = 上記に加えてひらがな→全角カタカナ統一。この正規化後の完全一致と文字 12-gram の重複を検査した。全量は `docs/ime-bench-v1-overlap-report.json`。
- 新規150問（c-0851〜c-1000）: 完全一致 0件・12-gram 0件（surface / reading とも）。

### 5.1 検査対象ファイル・件数

| グループ | ファイル数 | 延べ件数 | 重複除きの固有項目数 |
|---|---:|---:|---:|
| AJIMEE-Bench (JWTD_v2) | 5 | 1456 | 628 |
| ZeroConvert-IME | 13 | 2599 | 1259 |
| so-5699/japanese-flick-typo-correction-benchmark | 1 | 1847 | 1847 |
| so-5699 の既存公開データセット群 | 13 | 30417 | 30417 |
| Tatoeba 日本語文（一般文コーパス） | 1 | 249014 | 249014 |

### 5.2 全1,000問の完全一致・12-gram 一致

| 観点 | 一致した問題（ID数） |
|---|---:|
| 完全一致 `full` | 4 |
| 完全一致 `target` | 9 |
| 完全一致 `input` | 4 |
| 12-gram `surface` | 39 |
| 12-gram `reading` | 10 |

- 一致はすべて既存850問（c-0001〜c-0850）に由来する定型句・一般表現の重なりで、文全体の流用はない。最長共通部分文字列は surface 17文字／reading 15文字。
- 2026-12-22 の表記揺れ許容回答の追加後に再照合した。許容表記の追加により 12-gram `surface` の一致が1問増えた（`ime-bench-v1-c-0126`、既存850問の一般表現）。
- 詳細な ID・一致内容は `docs/ime-bench-v1-overlap-report.json` を参照。

## 6. 注記

- サンプル100問（`work/ime-bench-v1-samples-100.jsonl`）は本番1,000問に含めていない。
- 実測評価は30評価行・通常入力1,000問で `docs/ime-bench-v1-eval-report.md` に記載。
