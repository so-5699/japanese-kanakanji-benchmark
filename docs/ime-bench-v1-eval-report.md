# 日本語フリック入力 かな漢字変換ベンチマーク v1 本番1,000問 スマホ向け軽量モデル実測評価レポート

- 名称: **日本語フリック入力 かな漢字変換ベンチマーク**（英語名・リポジトリ名: `japanese-flick-kanakanji-benchmark`、公開予定: `so-5699/japanese-flick-kanakanji-benchmark`）。問題ID・ファイル名は凍結時の ID 体系 `ime-bench-v1-*` を維持する（名称変更ではデータ本体・ID・SHA-256 は変更していない。2026-12-19 の最終公開監査指摘 A 対応でレコード内 `license` フィールドのみ `CC BY 4.0` に統一して SHA-256 を再発行し、`input` / `expected` / `acceptable` / `forbidden` / `split` 等の採点対象・問題内容は変更していないため、当時の実測結果・23評価行はそのまま有効。その後、下記「改訂（2026-12-19 最終監査フォロー 3問修正）」で3問を修正・再推論・再採点し、さらに「改訂（2026-12-19 最終監査フォロー c-0502差し替え・辞書2ペア削除）」で c-0502 を差し替えて再推論・再採点した）。
- 実施日: 2026-12-19（JST）／追記: 2026-12-21（JST、zenz-v3.5-xsmall 追加）
- 改訂（2026-12-19 最終監査フォロー 3問修正）: 最終監査で指摘された3問（`ime-bench-v1-c-0392`・`c-0395`・`c-0475`）を修正し、生成元スクリプトと3つの JSONL を再生成。該当3問のみ全23評価行で再推論し、全1,000問を再採点して本レポート・CSV・`summary_v1_1000.json` を更新した。`split` 600/400 と他の997問は不変。
- 改訂（2026-12-19 最終監査フォロー c-0502差し替え・辞書2ペア削除）: 最終監査の残り1件。`ime-bench-v1-c-0502` を `input`=`タキレンタロウノコウジョウノツキヲレンシュウスル`、`expected`=`滝廉太郎の荒城の月を練習する`、`acceptable`=[] に差し替え、仕様書 §3.3 の表記ゆれ辞書から読み違いの2ペア（`ベートーベン`／`ベートーヴェン`、`ジェネレーティブ`／`ジェネレイティブ`）を削除した。生成元スクリプトと3つの JSONL を再生成（SHA-256 `28e4e4d6ff1ddde580af08ed8e1eac71d35c8386f1f2ae805c61dc965ab23f41`、829,258 bytes）。該当1問のみ全23評価行で再推論し、全1,000問を再採点して本レポート・CSV・`summary_v1_1000.json` を更新した。`split` 600/400 と他の999問は不変。`acceptable` 付与は 247問→246問（空 753→754問）。
- 追記（2026-12-21 zenz-v3.5-xsmall 追加）: `Miwa-Keita/zenz-v3.5-xsmall`（31,195,520 パラメータ、BF16 safetensors、CC BY-SA 4.0）を加えて **24評価行**（8ファミリー・21モデル＋参考2行＋End-to-End 1行）とした。モデルカードに右文脈の記載がないため、プロンプトは zenz-v3 と同じ左文脈40字・右文脈なし（`\uEE02左(40) \uEE00カタカナ入力 \uEE01`）で、`\uEE07` を付けた場合の対照（right-context-dependent の both 25問）では出力一致24/25・正解 18 対 19 で右文脈の効果は確認できなかった。トークナイザーは `use_fast=False`、`trust_remote_code=True`、CPU では BF16 より速く安定する FP32（BF16 チェックポイントを読み込み時に FP32 化）で推論した。データ本体は変更していない（SHA-256 `28e4e4d6ff1ddde580af08ed8e1eac71d35c8386f1f2ae805c61dc965ab23f41` のまま）。
- 対象データ: `work/ime-bench-v1-1000.jsonl`（Clean Track 850問 ＋ Flick Typo Track 150問）
  - SHA-256: `28e4e4d6ff1ddde580af08ed8e1eac71d35c8386f1f2ae805c61dc965ab23f41`（829,258 bytes、1000行）
  - 構成: clean 850（dev 510 / test 340）＋ flick_typo 150（flick_repair 112 / flick_preserve 38、dev 90 / test 60）。`split` は 100問評価時から凍結維持（変更0件）。
  - 全自動検証（スキーマ・読み対応 SudachiPy・12キー物理整合・文字種・単一要素変化・acceptable整合・重複・long_context 60〜150字）: **エラー0件**（`work/ime-bench-v1-validation-report.md`）
- 公開方針・ライセンス: **全1,000問（`test` 400問を含む）を正解ラベル付きでオープン公開する自己採点用ベンチマークであり、ブラインド（非公開テストセット）評価ではない**。推奨運用は `dev` 600問＝開発・調整用、`test` 400問＝最終比較用（test での調整は避ける）。公開ライセンスは **CC BY 4.0**（出典・継承境界は `work/ime-bench-v1-spec.md` §7.1、検証レポート§0）。
- 数値表記: 本レポートのパーセンテージ（%）および `pt` 差分は、CSV の4桁丸め値や表示値を流用せず、生の正解件数に基づく比率（`work/ime-eval/summary_v1_1000.json`。24行×1,000問の予測ログ `work/ime-eval/v1_1000_preds/*.json` からの再採点結果と一致を確認済み）から計算し、**小数第3位を四捨五入（ROUND_HALF_UP）して小数第2位まで表示**する（例: `zenz-v3.1-xsmall` の Clean strict Acc@1 は 666/850 = 78.3529…% → 78.35%）。`pt` 差分も丸め前の生値同士の差を小数第3位四捨五入で小数第2位に揃える（表示値同士の引き算とは 0.01pt ずれる場合がある）。AJIMEE 200問側の参考値など外部由来の数値は元ソースの精度（小数第1位）に従う。
- 対象: スマホ搭載クラスの軽量モデルの **24評価行**（8ファミリー・21モデル＋参考2行〔`ZeroCon Standard v4.5 Q8 (参考)`・`ZeroCon Nano v4.5 Q8 (参考)`〕＋同一モデル `shuntelligence-M5` の End-to-End 構成1行。`medium` は除外）。100問評価の24行から `mitsume-v1-medium` を除いた22行に、新たに `zenz-v3.5-xsmall` を加えた。`shuntelligence-M5` は Converter-only と End-to-End の2行として計上する（同一モデルの補正構成や参考行を含む **24評価行**であり、24個の別モデルからなるわけではない）。以下「24行」はすべてこの24評価行を指す。
- 推論・採点: 100問評価（`work/ime-bench-100-v2-eval-report.md`）と同じ環境・スクリプト・プロンプト・貪欲法（greedy。毎回いちばん確率の高い文字を選んで続ける方式）。採点は `work/ime-eval/score.py`（仕様書第6章準拠、clean 正規化の strict、width 併記、forbidden 優先）。
- 予測ログ: `work/ime-eval/v1_1000_preds/*.json`（24行×1,000問、Flick repair は `clean_input` 予測112件を併収録）
- 集計: `work/ime-eval/summary_v1_1000.json`／`work/ime-bench-v1-eval-results.csv`（24行の横長表）／`work/ime-bench-v1-eval-breakdowns.csv`（2,640行の層別縦長表）

---

## この文書で使う用語

- **通常入力850問（Clean Track）**: 誤タップのない正しい読みを、正しい漢字かな表記に変換できるかを見る問題。`track: clean`。
- **誤タップあり150問（Flick Typo Track）**: フリック入力の誤タップが混じった読みを扱う問題。`track: flick_typo`。
  - **誤タップを直す問題（`flick_repair`）**: 112問。誤った読み（`input`）を元の正しい読み（`clean_input`）に戻し、変換できるかを見る。
  - **誤補正チェック（正しい入力を書き換えない問題、`flick_preserve`）**: 38問。正しい入力を余計に書き換えずにそのまま変換できるかを見る。
- **dev / test（split）**: 問題の分かれ方。`dev` は開発・調整用の600問、`test` は評価用の400問。
- **End-to-End**: タイポ補正とかな漢字変換をまとめて1回で行う方式。
- **Converter-only**: タイポ補正をかけず、変換器だけを通す方式。
- **strict Acc@1**: 出力の前後の空白と改行だけを整えてから、正解（`expected`）または許容表記（`acceptable`）と完全に一致したかを数えた正解率。主指標。
- **width Acc@1**: 全角の英数字・記号を半角に直してから数えた正解率。
- **MinCER**: 正解との文字単位の編集距離（挿入・削除・置換の回数）を正解の文字数で割った値（正解候補との最小値）。小さいほど良い。
- **corpus CER**: 全問題の正解文字数に対する、誤った文字数の割合。小さいほど良い。
- **forbidden（禁止表記）**: 出てきたら不正解にする表記。部分一致で判定する。
- **貪欲法（greedy）**: 各ステップでいちばん確率の高い文字だけを選んで、文の最後まで同じ手順を繰り返す作り方。
- **SD（標準偏差）**: 行ごとのスコアのばらつきの大きさ。
- **95%CI（95%信頼区間）**: 正解率の推定のぶれ幅。問題を入れ替えて1万回計算し、真ん中の95%が収まる範囲（ブートストラップ法）。
- **正解付きオープン公開（自己採点用）**: 正解を含めて全問公開しており、隠したテストセットで実力を測るものではないこと。
- **学習データとの重複**: テスト問題がモデルの学習データに混ざっていて、実力以上に点数が高く出てしまうこと。

---

## 1. 結論サマリー

### 1.1 総合

- **Clean 850問 strict Acc@1（24行）**: 平均 **79.53%**、SD 2.73、範囲 **73.76〜83.06%**（73.76% は jinen-v2-xsmall、最上位は ZeroCon Standard v4.5 Q8 (参考)）。
- **上位グループ（80%以上）が13行**: 1位 `ZeroCon Standard v4.5 Q8 (参考)` 83.06%、2位 `sweet-zenz-v1.2-small` 82.71%、3位 `zenz-v3.1-small` 82.35%、4位 `ZeroCon Standard v4.2b Q8` 82.35%、5位 `zenz-v3.2-small` 82.24% … 12位 `kanakanji-edge-33m` 80.82%、13位 `zenz-v3.5-xsmall` 80.24%。
- **目標水準との比較**: 「上位モデル 80〜85%」の目標はおおむね達成（上位13行が 80.24〜83.06%）。一方、**「中堅 `zenz-v3.2` 70〜75%前後」の目標に対しては、`zenz-v3.2-small` 82.24%／`zenz-v3.2-xsmall` 78.82% と、目標帯上限 75% を small +7.24pt・xsmall +3.82pt 上回る**。1,000問全体では zenz-v3.2 は上位グループに入る。
- **MinCER（Clean 850問）**: 平均 3.52%、範囲 2.83%〜4.92%。strict Acc@1 と強い負相関（Pearson −0.83／Spearman −0.88）で整合的（最高 Acc の `ZeroCon Standard v4.5 Q8 (参考)` が MinCER 2.85%、最低 Acc の `jinen-v2-xsmall` が 4.54%）。
- **dev / test の一貫性**: 24行平均で dev 79.75% / test 79.20%（dev − test = +0.55pt）。24行すべてで dev・test 差は ±4.90pt 以内（最大差は jinen-v2-small の 4.90pt、ついで jinen-v2-xsmall の 3.82pt）。
- **width正規化の影響**: strict と width の差は平均 +0.38pt、最大 +1.65pt（全角数字の半角写像のみで救われる問題が少数）。strict を主指標とする。

### 1.2 Flick Typo Track 150問

- **flick_repair 112問（input＝そのまま/E2E）**: タイポ補正レイヤーを持たない23行（24評価行のうち End-to-End 構成の1行を除く）は **0.89〜4.46%**（実質 Converter-only）。補正レイヤーを ON にした `shuntelligence-M5 (End-to-End)` のみ **48.21%**（Converter-only 0.89% から +47.32pt）。
- **flick_repair 112問（clean_input 基準）**: **24行平均 92.22%（範囲 85.71〜94.64%）**。誤タップを直した後の変換力は Clean 850問（平均 79.53%）より高い水準で、天井化はしていない（最高 94.64%）。
- **flick_preserve 38問（正常入力の保持）**: 範囲 **68.42%**（shunt E2E）〜**89.47%**（nagamochi-v1・sweet-zenz-v1.2-xsmall）、平均 81.03%。カテゴリ別では `slang_colloquial` が 24行平均 57.50% と最も低く、`homophone_neighbor` 92.50%・`kana_pattern` 85.90%。
- **副作用率（`shuntelligence-M5 (End-to-End)` の typo 補正 ON のみ）**: preserve 38問で変更 2件（5.26%）・誤補正 2件（5.26%）、全150問で有害な補正 12件（8.00%）。補正により repair は 112問中 **+53問改善・0問悪化**（1→54問正解）だが、preserve は 73.68%→68.42%（−5.26pt）に下がる（`あざす`→`明日`、`それな`→`それは`）。タイポ補正 OFF の23行は仕様上 changed=0・誤補正=0・有害=0。

### 1.3 層別・特徴

- **場面（層）別**の24行平均: `tech_web` 88.38%・`business` 85.49% が高く、**`long_context` 70.61% が最も低い**（`multi_sentence` 47.87%・`paragraph_bullets` 66.90%）。ついで `smartphone_short` 78.24%、`orthography` 79.46%。
- **細分類**の24行平均ワースト: `multi_sentence` 47.87%、`compound_kana` 61.62%、`paragraph_bullets` 66.90%、`unit_symbol` 67.32%、`person_work_brand` 70.83%、`over_kanji_hiragana_open` 71.41%。上位は `latest_terms` 96.06%、`place_station_facility` 93.75%、`web_ui_terms` 93.50%、`honorific_auxiliary` 92.13%、`okurigana` 92.36%。
- **文脈長別（左右文脈の合計文字数）**: 0文字(none) 80.17%、1–19字 78.79%、20–39字 71.92%、40–59字 79.90%、60字以上 97.42%（n=21）。20–39字帯が最も難しい（long_context の複数文・箇条書きがここに集中）。60字以上帯は document_style の見出し・様式文中心で高得点。
- **文脈種別**: none 80.17%／left 77.45%／both 82.43%（both は右文脈が効くモデルと long_context 等が混在）。**難易度別**: d1 85.90%／d2 79.15%／d3 76.32%。**追加辞書**: 標準辞書のみ(760問) 79.67%／追加辞書あり(90問) 78.38%。
- **天井・床**: Clean 850問のうち **24行すべてが正解 = 418問（49.18%）**、**全行不正解 = 56問（6.59%）**、21行以上正解 = 582問、12行未満正解 = 145問。difficulty 設定と実測難度の乖離（d1 や 0/24 問題の存在）は §5.5 に記載。

### 1.4 AJIMEE との比較

- AJIMEE 200問（公開スコア）と本1,000問 Clean Acc@1 の相関（AJIMEE 掲載の15モデル、`mitsume-v1-medium` は対象外）: **Pearson r = 0.656 / Spearman ρ = 0.680**。100問 v2 評価の 16モデル（r=0.617 / ρ=0.627、`work/ime-bench-100-v2-eval-report.md`）と同程度の妥当な順位相関。

---

## 2. 手法・環境

1. **データ**: ステップ1で最終確定した `work/ime-bench-v1-1000.jsonl`（Clean 850 + Flick 150）。全 `input`／`clean_input` は全角カタカナ。
2. **推論環境**: CPU 4コア・PyTorch 2.16.0+cpu・transformers 5.27.1・llama-cpp-python 0.3.38・mitsume-ggml-eval（Rust/C++/ggml）・shuntelligence-open-engine-v2（C++17）。全モデル **greedy**（`do_sample=False` / `temp=0, top_k=1`）。
3. **プロンプト**: 100問評価と同一（`work/ime-eval/prompts.py`）。zenz-v3.2 のみ右文脈（`\uEE07`）を使用。zenz-v3.1・zenz-v3.5・sweet-zenz・nagamochi は左文脈40字（zenz-v3.5 は右文脈なし）、zenz-v2.5 は左文脈40字を入力後、kanakanji-edge は左文脈全長、jinen-v2 は左文脈64字＋NFKC、ZeroCon は左文脈全長＋数字 nam マスク、mitsume は AJIMEE 形式（左文脈のみ）、shuntelligence は公式エンジン API（左・右文脈）。
4. **シャントエンジンへの入力**: 本番データの入力は全角カタカナのため、`run_shunt.py` にカタカナ→ひらがな変換（長音符・記号は維持）を追加してエンジンへ渡した（100問サンプルはひらがな入力だったため未変換だった箇所の修正）。
5. **採点**: `score.judge`（clean 正規化→forbidden 部分一致優先→expected 完全一致→acceptable 完全一致）。指標は strict Acc@1、width Acc@1、MinCER、corpus CER、forbidden 率。95%CI は項目単位ブートストラップ（10,000回、seed 20261218、パーセンタイル法）。
6. **Flick の評価モード**: 各モデルの通常動作（タイポ補正 OFF）では `input` をそのまま変換した結果を E2E／Converter-only の両方として扱い、`clean_input` を別途推論した。`shuntelligence-M5` のみ Converter-only（typo=0）と End-to-End（typo=1, bias=0）の2行を別々に推論した。
7. **実行の分割**: 環境のプロセスCPU時間上限（300秒/プロセス）に合わせ、全モデルを 1問1回の生成が同一になるよう 8〜11 チャンクに分割して実行した（チャンクは `work/tmp/v1_1000_chunks/`、zenz-v3.5-xsmall は `work/tmp/v1_1000_chunks_z35/` の100問×10、実行ラッパー `work/ime-eval/run_chunks.sh`）。全モデルで predictions 1,000件・clean_input 112件の欠落0を確認。
8. **再現**: `IME_BENCH_DATA=work/ime-bench-v1-1000.jsonl IME_BENCH_PRED_DIR=work/ime-eval/v1_1000_preds` を指定して `run_transformers.py` / `run_llama.py` / `run_mitsume.py` / `run_shunt.py` を実行し、`python3 build_results_v1_1000.py` → `python3 make_v1_report.py`。

---

## 3. 結果一覧（全24行）

### 3.1 Clean Track 850問

`strict Acc@1` 降順。`width` は全角1〜5等を半角写像した正規化、`forbidden` は禁止語に該当した率。`参考:100問v2` は100問サンプル v2 評価の Clean 70問 Acc@1（`work/ime-eval/summary_v2_comparison.json` の `clean_v2`、同一モデルのみ）で、本表の他の百分率と同じく小数第3位を四捨五入して小数第2位で表示する。CI は strict Acc@1 の95%ブートストラップ区間。

| 順位 | モデル | サイズ／量子化 | Acc@1 strict | width | MinCER | corpus CER | forbidden | dev | test | 95%CI | 参考:100問v2 |
|---:|---|---|---:|---:|---:|---:|---:|---:|---:|---|---:|
| 1 | ZeroCon Standard v4.5 Q8 (参考) | 90.5M / Q8_0 GGUF (99.0MB) | 83.06 | 83.06 | 2.85 | 3.00 | 1.76 | 82.94 | 83.24 | 80.47–85.53 | 75.71 |
| 2 | sweet-zenz-v1.2-small | 90.5M / FP32 safetensors | 82.71 | 83.06 | 2.83 | 2.92 | 1.88 | 82.75 | 82.65 | 80.12–85.18 | 85.71 |
| 3 | zenz-v3.1-small | 90.5M / FP32 safetensors | 82.35 | 83.06 | 2.94 | 3.04 | 2.00 | 82.16 | 82.65 | 79.76–84.94 | 72.86 |
| 4 | ZeroCon Standard v4.2b Q8 | 90.5M / Q8_0 GGUF (99.0MB) | 82.35 | 82.35 | 3.17 | 3.08 | 1.88 | 82.55 | 82.06 | 79.76–84.82 | 77.14 |
| 5 | zenz-v3.2-small | 90.5M / FP32 safetensors | 82.24 | 82.24 | 2.97 | 3.03 | 1.76 | 82.94 | 81.18 | 79.65–84.71 | 75.71 |
| 6 | zenz-v2.5-small | 90.5M / FP32 safetensors | 82.12 | 82.94 | 3.04 | 2.91 | 1.88 | 82.94 | 80.88 | 79.53–84.59 | 80.00 |
| 7 | ZeroCon Standard v4.2b IQ4_emb8 | 90.5M / IQ4_NL/emb8 Q8 GGUF (56.5MB) | 81.76 | 81.76 | 3.11 | 3.10 | 1.65 | 82.16 | 81.18 | 79.18–84.35 | 77.14 |
| 8 | mitsume-v1-nano | 9.95M / F16 (safetensors bundle) | 81.41 | 81.41 | 3.50 | 3.40 | 2.00 | 81.57 | 81.18 | 78.82–83.88 | 85.71 |
| 9 | mitsume-v1-xsmall | 27.6M / F16 (safetensors bundle) | 81.29 | 81.53 | 3.20 | 3.20 | 2.24 | 81.37 | 81.18 | 78.59–83.88 | 81.43 |
| 10 | nagamochi-v1 (stage2) | 99.6M / Q5_K_M GGUF | 81.18 | 81.53 | 3.10 | 3.20 | 1.65 | 80.98 | 81.47 | 78.47–83.76 | 78.57 |
| 11 | mitsume-v1-small | 47.7M / F16 (safetensors bundle) | 81.06 | 81.41 | 3.10 | 3.26 | 2.00 | 81.96 | 79.71 | 78.35–83.65 | 84.29 |
| 12 | kanakanji-edge-33m | 33.5M / F16 GGUF | 80.82 | 81.53 | 3.07 | 3.15 | 2.12 | 80.59 | 81.18 | 78.12–83.41 | 80.00 |
| 13 | zenz-v3.5-xsmall | 31.2M / BF16 safetensors (FP32でCPU推論) | 80.24 | 80.24 | 3.55 | 3.37 | 2.00 | 80.00 | 80.59 | 77.53–82.94 | — |
| 14 | sweet-zenz-v1.2-xsmall | 22.5M / FP32 safetensors | 79.65 | 79.76 | 3.37 | 3.32 | 1.88 | 79.80 | 79.41 | 76.94–82.24 | 78.57 |
| 15 | zenz-v3.2-xsmall | 22.5M / FP32 safetensors | 78.82 | 78.82 | 4.92 | 3.99 | 2.00 | 78.63 | 79.12 | 76.00–81.53 | 75.71 |
| 16 | zenz-v3.1-xsmall | 22.5M / FP32 safetensors | 78.47 | 78.94 | 3.58 | 3.53 | 2.12 | 78.43 | 78.53 | 75.65–81.18 | 71.43 |
| 17 | ZeroCon Nano v4.2b Q8 | 26.7M / Q8_0 GGUF (25.8MB) | 78.47 | 78.59 | 3.78 | 3.72 | 2.00 | 78.24 | 78.82 | 75.65–81.18 | 75.71 |
| 18 | zenz-v2.5-xsmall | 22.5M / FP32 safetensors | 77.18 | 77.76 | 4.06 | 3.79 | 2.24 | 76.86 | 77.65 | 74.35–80.00 | 72.86 |
| 19 | ZeroCon Nano v4.5 Q8 (参考) | 26.7M / Q8_0 GGUF (25.8MB) | 77.18 | 77.18 | 3.90 | 3.87 | 2.35 | 76.67 | 77.94 | 74.24–80.00 | 71.43 |
| 20 | shuntelligence-M5 (Converter-only) | 15.8M / M5 19.7MB bin | 76.12 | 76.71 | 3.68 | 3.69 | 2.00 | 76.08 | 76.18 | 73.18–78.94 | 84.29 |
| 21 | shuntelligence-M5 (End-to-End) | 15.8M / M5 19.7MB bin | 76.00 | 76.47 | 3.73 | 3.69 | 2.00 | 75.88 | 76.18 | 73.06–78.82 | 81.43 |
| 22 | ZeroCon Nano v4.2b IQ4_emb8 | 26.7M / IQ4_NL/emb8 Q8 GGUF (16.3MB) | 75.29 | 75.41 | 4.27 | 4.17 | 2.12 | 76.08 | 74.12 | 72.24–78.12 | 67.14 |
| 23 | jinen-v2-small | 109.5M / Q8_0 GGUF | 75.29 | 76.94 | 4.22 | 4.26 | 1.65 | 77.25 | 72.35 | 72.35–78.12 | 75.71 |
| 24 | jinen-v2-xsmall | 35.7M / Q8_0 GGUF | 73.76 | 75.29 | 4.54 | 4.48 | 2.35 | 75.29 | 71.47 | 70.71–76.71 | 67.14 |

- 24行平均 **79.53%**、中央値 80.53%、SD 2.73pt、範囲 73.76〜83.06%。CI 半幅は約 ±2.53〜3.00pt。
- `ZeroCon Standard v4.5 Q8 (参考)` と `ZeroCon Nano v4.5 Q8 (参考)` は参考行。v4.2b までを含む主対象22行では `sweet-zenz-v1.2-small` 82.71% が最上位。

### 3.2 Flick Typo Track 150問

`repair input(E2E)` は `flick_repair` 112問にモデルの通常モードで入力した Acc@1（タイポ補正なしのモデルでは Converter-only と同じ）。`repair clean_input` は誤りを直した読みでの Acc@1（天井）。劣化幅 = clean_input − input。`preserve` は `flick_preserve` 38問の保持率。`副作用` は preserve 変更率／誤補正率、有害は全150問の有害な補正率。

| モデル | 補正レイヤー | repair input(E2E) | repair clean_input | 劣化幅 | preserve | changed | 誤補正 | 有害 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| ZeroCon Standard v4.5 Q8 (参考) | なし | 2.68 | 93.75 | 91.07 | 81.58 | 0/38 | 0/38 | 0/150 |
| sweet-zenz-v1.2-small | なし | 0.89 | 92.86 | 91.96 | 86.84 | 0/38 | 0/38 | 0/150 |
| zenz-v3.1-small | なし | 1.79 | 91.96 | 90.18 | 84.21 | 0/38 | 0/38 | 0/150 |
| ZeroCon Standard v4.2b Q8 | なし | 1.79 | 93.75 | 91.96 | 81.58 | 0/38 | 0/38 | 0/150 |
| zenz-v3.2-small | なし | 1.79 | 94.64 | 92.86 | 86.84 | 0/38 | 0/38 | 0/150 |
| zenz-v2.5-small | なし | 2.68 | 93.75 | 91.07 | 81.58 | 0/38 | 0/38 | 0/150 |
| ZeroCon Standard v4.2b IQ4_emb8 | なし | 1.79 | 93.75 | 91.96 | 81.58 | 0/38 | 0/38 | 0/150 |
| mitsume-v1-nano | なし | 1.79 | 92.86 | 91.07 | 78.95 | 0/38 | 0/38 | 0/150 |
| mitsume-v1-xsmall | なし | 1.79 | 93.75 | 91.96 | 78.95 | 0/38 | 0/38 | 0/150 |
| nagamochi-v1 (stage2) | なし | 2.68 | 94.64 | 91.96 | 89.47 | 0/38 | 0/38 | 0/150 |
| mitsume-v1-small | なし | 1.79 | 91.96 | 90.18 | 78.95 | 0/38 | 0/38 | 0/150 |
| kanakanji-edge-33m | なし | 0.89 | 91.07 | 90.18 | 84.21 | 0/38 | 0/38 | 0/150 |
| zenz-v3.5-xsmall | なし | 0.89 | 92.86 | 91.96 | 84.21 | 0/38 | 0/38 | 0/150 |
| sweet-zenz-v1.2-xsmall | なし | 1.79 | 92.86 | 91.07 | 89.47 | 0/38 | 0/38 | 0/150 |
| zenz-v3.2-xsmall | なし | 2.68 | 92.86 | 90.18 | 81.58 | 0/38 | 0/38 | 0/150 |
| zenz-v3.1-xsmall | なし | 2.68 | 91.96 | 89.29 | 86.84 | 0/38 | 0/38 | 0/150 |
| ZeroCon Nano v4.2b Q8 | なし | 1.79 | 91.96 | 90.18 | 78.95 | 0/38 | 0/38 | 0/150 |
| zenz-v2.5-xsmall | なし | 2.68 | 93.75 | 91.07 | 71.05 | 0/38 | 0/38 | 0/150 |
| ZeroCon Nano v4.5 Q8 (参考) | なし | 4.46 | 91.96 | 87.50 | 78.95 | 0/38 | 0/38 | 0/150 |
| shuntelligence-M5 (Converter-only) | なし | 0.89 | 92.86 | 91.96 | 73.68 | 0/38 | 0/38 | 0/150 |
| shuntelligence-M5 (End-to-End) | あり | 48.21 | 91.96 | 43.75 | 68.42 | 2/38 | 2/38 | 12/150 |
| ZeroCon Nano v4.2b IQ4_emb8 | なし | 1.79 | 89.29 | 87.50 | 76.32 | 0/38 | 0/38 | 0/150 |
| jinen-v2-small | なし | 0.89 | 86.61 | 85.71 | 78.95 | 0/38 | 0/38 | 0/150 |
| jinen-v2-xsmall | なし | 1.79 | 85.71 | 83.93 | 81.58 | 0/38 | 0/38 | 0/150 |

- repair clean_input の **24行平均 92.22%**（最高は `zenz-v3.2-small`・`nagamochi-v1 (stage2)` の 94.64%）、preserve の24行平均 **81.03%**（最高 `nagamochi-v1`・`sweet-zenz-v1.2-xsmall` 89.47%）。
- `shuntelligence-M5 (End-to-End)` のみ補正レイヤーあり: repair input 48.21%、preserve 68.42%（Converter-only 73.68% から −5.26pt）、preserve 変更 2件・誤補正 2件、有害 12件（8.00%）。

### 3.3 Clean 850問 層別（stratum × モデル、strict Acc@1 %）

| モデル | `smartphone_short` | `spoken` | `business` | `tech_web` | `proper_noun` | `numeric_units` | `orthography` | `long_context` | 全体 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ZeroCon Standard v4.5 Q8 (参考) | 81.18 | 85.88 | 90.59 | 92.94 | 84.71 | 84.71 | 84.71 | 72.35 | 83.06 |
| sweet-zenz-v1.2-small | 81.76 | 81.18 | 85.88 | 85.88 | 87.06 | 84.71 | 83.53 | 77.65 | 82.71 |
| zenz-v3.1-small | 82.94 | 81.18 | 85.88 | 91.76 | 85.88 | 82.35 | 80.00 | 75.29 | 82.35 |
| ZeroCon Standard v4.2b Q8 | 78.82 | 85.88 | 90.59 | 90.59 | 83.53 | 85.88 | 82.35 | 73.53 | 82.35 |
| zenz-v3.2-small | 81.18 | 83.53 | 84.71 | 89.41 | 87.06 | 82.35 | 80.00 | 76.47 | 82.24 |
| zenz-v2.5-small | 81.76 | 84.71 | 88.24 | 88.24 | 84.71 | 80.00 | 81.18 | 75.29 | 82.12 |
| ZeroCon Standard v4.2b IQ4_emb8 | 79.41 | 84.71 | 88.24 | 90.59 | 82.35 | 85.88 | 82.35 | 72.35 | 81.76 |
| mitsume-v1-nano | 80.59 | 83.53 | 89.41 | 87.06 | 89.41 | 80.00 | 77.65 | 72.94 | 81.41 |
| mitsume-v1-xsmall | 78.24 | 83.53 | 89.41 | 85.88 | 88.24 | 84.71 | 81.18 | 71.76 | 81.29 |
| nagamochi-v1 (stage2) | 80.59 | 83.53 | 88.24 | 88.24 | 85.88 | 77.65 | 83.53 | 71.76 | 81.18 |
| mitsume-v1-small | 76.47 | 83.53 | 85.88 | 88.24 | 88.24 | 84.71 | 81.18 | 72.94 | 81.06 |
| kanakanji-edge-33m | 80.00 | 81.18 | 84.71 | 87.06 | 89.41 | 80.00 | 80.00 | 72.94 | 80.82 |
| zenz-v3.5-xsmall | 78.82 | 82.35 | 84.71 | 91.76 | 83.53 | 77.65 | 83.53 | 70.59 | 80.24 |
| sweet-zenz-v1.2-xsmall | 78.82 | 83.53 | 85.88 | 84.71 | 82.35 | 80.00 | 81.18 | 70.59 | 79.65 |
| zenz-v3.2-xsmall | 77.06 | 77.65 | 84.71 | 89.41 | 80.00 | 78.82 | 76.47 | 73.53 | 78.82 |
| zenz-v3.1-xsmall | 78.24 | 80.00 | 84.71 | 88.24 | 80.00 | 77.65 | 76.47 | 70.59 | 78.47 |
| ZeroCon Nano v4.2b Q8 | 80.00 | 81.18 | 83.53 | 90.59 | 80.00 | 81.18 | 76.47 | 65.88 | 78.47 |
| zenz-v2.5-xsmall | 77.65 | 77.65 | 83.53 | 89.41 | 81.18 | 76.47 | 77.65 | 65.29 | 77.18 |
| ZeroCon Nano v4.5 Q8 (参考) | 77.06 | 80.00 | 87.06 | 85.88 | 71.76 | 81.18 | 75.29 | 68.24 | 77.18 |
| shuntelligence-M5 (Converter-only) | 72.35 | 77.65 | 85.88 | 88.24 | 80.00 | 74.12 | 74.12 | 68.24 | 76.12 |
| shuntelligence-M5 (End-to-End) | 71.76 | 77.65 | 85.88 | 89.41 | 81.18 | 74.12 | 74.12 | 67.06 | 76.00 |
| ZeroCon Nano v4.2b IQ4_emb8 | 77.65 | 78.82 | 76.47 | 84.71 | 77.65 | 74.12 | 76.47 | 64.71 | 75.29 |
| jinen-v2-small | 72.35 | 69.41 | 81.18 | 85.88 | 83.53 | 81.18 | 77.65 | 64.71 | 75.29 |
| jinen-v2-xsmall | 72.94 | 70.59 | 76.47 | 87.06 | 83.53 | 74.12 | 80.00 | 60.00 | 73.76 |

- 層 n: `smartphone_short` 170、`spoken` 85、`business` 85、`tech_web` 85、`proper_noun` 85、`numeric_units` 85、`orthography` 85、`long_context` 170。
- 24行平均: `smartphone_short` 78.24%、`spoken` 80.78%、`business` 85.49%、`tech_web` 88.38%、`proper_noun` 83.38%、`numeric_units` 80.15%、`orthography` 79.46%、`long_context` 70.61%。

### 3.4 Clean 850問 細分類（カテゴリ）別

24行の平均・最小・最大と最上位モデル。全モデル×全27カテゴリの値は `work/ime-bench-v1-eval-breakdowns.csv`（`group=clean_category`）に収録。

| stratum | category | n | 24行平均 | 最小 | 最大 | 最上位モデル |
|---|---|---:|---:|---:|---:|---|
| `smartphone_short` | `cold_start_short` | 42 | 89.98 | 78.57 | 95.24 | zenz-v3.1-small (95.24) |
| `smartphone_short` | `daily_chat` | 49 | 76.87 | 65.31 | 81.63 | ZeroCon Standard v4.5 Q8 (参考) (81.63) |
| `smartphone_short` | `over_kanji_hiragana_open` | 36 | 71.41 | 63.89 | 80.56 | ZeroCon Nano v4.2b Q8 (80.56) |
| `smartphone_short` | `sns_memo` | 43 | 74.03 | 62.79 | 88.37 | sweet-zenz-v1.2-small (88.37) |
| `spoken` | `contraction` | 25 | 81.67 | 64.00 | 92.00 | ZeroCon Nano v4.2b Q8 (92.00) |
| `spoken` | `conversational` | 30 | 77.22 | 66.67 | 90.00 | ZeroCon Standard v4.5 Q8 (参考) (90.00) |
| `spoken` | `voice_transcription` | 30 | 83.61 | 73.33 | 90.00 | zenz-v2.5-small (90.00) |
| `business` | `email_greeting` | 24 | 78.99 | 70.83 | 83.33 | ZeroCon Standard v4.5 Q8 (参考) (83.33) |
| `business` | `honorific_auxiliary` | 18 | 92.13 | 83.33 | 100.00 | ZeroCon Standard v4.5 Q8 (参考) (100.00) |
| `business` | `internal_chat` | 24 | 86.81 | 75.00 | 95.83 | mitsume-v1-xsmall (95.83) |
| `business` | `meeting_schedule` | 19 | 85.75 | 68.42 | 94.74 | ZeroCon Standard v4.5 Q8 (参考) (94.74) |
| `tech_web` | `dev_terms` | 30 | 90.00 | 83.33 | 96.67 | shuntelligence-M5 (Converter-only) (96.67) |
| `tech_web` | `latin_abbrev` | 30 | 82.50 | 73.33 | 93.33 | ZeroCon Standard v4.5 Q8 (参考) (93.33) |
| `tech_web` | `web_ui_terms` | 25 | 93.50 | 88.00 | 96.00 | ZeroCon Standard v4.5 Q8 (参考) (96.00) |
| `proper_noun` | `latest_terms` | 18 | 96.06 | 88.89 | 100.00 | ZeroCon Standard v4.5 Q8 (参考) (100.00) |
| `proper_noun` | `person_work_brand` | 24 | 70.83 | 58.33 | 87.50 | kanakanji-edge-33m (87.50) |
| `proper_noun` | `place_station_facility` | 24 | 93.75 | 83.33 | 100.00 | mitsume-v1-nano (100.00) |
| `proper_noun` | `unpredictable_name` | 19 | 74.12 | 47.37 | 94.74 | mitsume-v1-nano (94.74) |
| `numeric_units` | `counters` | 24 | 79.86 | 66.67 | 87.50 | ZeroCon Standard v4.5 Q8 (参考) (87.50) |
| `numeric_units` | `kanji_vs_arabic` | 18 | 81.48 | 66.67 | 94.44 | zenz-v3.1-small (94.44) |
| `numeric_units` | `time_date_price` | 24 | 89.58 | 75.00 | 95.83 | zenz-v3.1-small (95.83) |
| `numeric_units` | `unit_symbol` | 19 | 67.32 | 47.37 | 84.21 | jinen-v2-small (84.21) |
| `orthography` | `compound_kana` | 19 | 61.62 | 52.63 | 68.42 | ZeroCon Standard v4.5 Q8 (参考) (68.42) |
| `orthography` | `hiragana_open` | 24 | 85.94 | 79.17 | 91.67 | mitsume-v1-small (91.67) |
| `orthography` | `ijidokun` | 24 | 77.43 | 70.83 | 87.50 | nagamochi-v1 (stage2) (87.50) |
| `orthography` | `okurigana` | 18 | 92.36 | 83.33 | 100.00 | ZeroCon Standard v4.5 Q8 (参考) (100.00) |
| `long_context` | `document_style` | 36 | 78.70 | 58.33 | 88.89 | sweet-zenz-v1.2-small (88.89) |
| `long_context` | `multi_sentence` | 49 | 47.87 | 38.78 | 59.18 | sweet-zenz-v1.2-small (59.18) |
| `long_context` | `paragraph_bullets` | 36 | 66.90 | 47.22 | 80.56 | zenz-v3.2-small (80.56) |
| `long_context` | `right_context_boundary` | 49 | 90.14 | 83.67 | 95.92 | zenz-v3.2-small (95.92) |

### 3.5 文脈長・文脈種別・難易度・追加辞書別（Clean 850問）

文脈長は `left_context + right_context` の文字数。

| 区分 | 値 | n | 24行平均 | 最小 | 最大 |
|---|---|---:|---:|---:|---:|
| 文脈長 | 0 (none) | 340 | 80.17 | 72.65 | 85.00 |
| 文脈長 | 1-19 | 363 | 78.79 | 74.38 | 82.37 |
| 文脈長 | 20-39 | 46 | 71.92 | 60.87 | 78.26 |
| 文脈長 | 40-59 | 80 | 79.90 | 71.25 | 86.25 |
| 文脈長 | 60+ | 21 | 97.42 | 90.48 | 100.00 |
| 文脈種別 | `none` | 340 | 80.17 | 72.65 | 85.00 |
| 文脈種別 | `left` | 340 | 77.45 | 73.53 | 80.88 |
| 文脈種別 | `both` | 170 | 82.43 | 74.71 | 86.47 |
| 難易度 | d1 | 128 | 85.90 | 78.91 | 90.63 |
| 難易度 | d2 | 532 | 79.15 | 71.80 | 82.89 |
| 難易度 | d3 | 190 | 76.32 | 70.00 | 81.05 |
| 追加辞書 | 標準辞書のみ (requires_addon_dict=false) | 760 | 79.67 | 73.16 | 83.16 |
| 追加辞書 | 追加辞書あり (true) | 90 | 78.38 | 66.67 | 83.33 |

- d1 はモデル間差が小さく（78.91〜90.63%）、d2/d3 で差が広がる。
- 追加辞書ありは全体的にやや低いが、モデル差が大きい（最小 66.67%〜最大 83.33%）。

### 3.6 Flick Typo Track 詳細

**誤り型別（`flick_repair` 112問、24行平均と `shuntelligence-M5 (End-to-End)`）**

| error_type | n | input(E2E) 24行平均 | clean_input 24行平均 | shunt E2E input | shunt E2E clean_input |
|---|---:|---:|---:|---:|---:|
| `adjacent_key_same_direction` | 15 | 2.50 | 98.61 | 53.33 | 100.00 |
| `adjacent_key_tap` | 13 | 0.64 | 91.35 | 15.38 | 92.31 |
| `deletion` | 1 | 16.67 | 100.00 | 100.00 | 100.00 |
| `deletion_sokuon` | 3 | 1.39 | 100.00 | 33.33 | 100.00 |
| `direction_to_center` | 5 | 1.67 | 99.17 | 40.00 | 100.00 |
| `insertion_double` | 1 | 4.17 | 100.00 | 100.00 | 100.00 |
| `modifier_mismatch` | 8 | 3.65 | 87.50 | 75.00 | 87.50 |
| `modifier_omission_dakuten` | 17 | 7.35 | 88.48 | 64.71 | 94.12 |
| `modifier_omission_small` | 9 | 13.89 | 90.28 | 88.89 | 88.89 |
| `nasal` | 3 | 6.94 | 100.00 | 66.67 | 100.00 |
| `prolonged` | 7 | 2.38 | 82.14 | 57.14 | 71.43 |
| `same_key_direction` | 23 | 1.27 | 92.93 | 26.09 | 91.30 |
| `transposition` | 4 | 2.08 | 86.46 | 50.00 | 75.00 |
| `two_errors` | 3 | 0.00 | 97.22 | 0.00 | 100.00 |

- タイポ補正レイヤーを持たない21行（`shuntelligence-M5` の Converter-only／End-to-End 2行を除く）は、誤り型によらず input が平均 0.00〜10.61%（`modifier_omission_small` 10.61%・`modifier_omission_dakuten` 5.08% がやや高め。n=1 の `deletion` は 13.64%）で、`clean_input` は 83.12〜100.00%（`prolonged` 83.12%、`modifier_omission_dakuten` 87.97%、`modifier_mismatch` 87.50%、`transposition` 87.50% が難しめ）。
- `shuntelligence-M5 (End-to-End)` は `modifier_omission_small` 88.89%・`modifier_mismatch` 75.00%・`modifier_omission_dakuten` 64.71% は補正しやすい一方、`same_key_direction` 26.09%・`adjacent_key_tap` 15.38%・`two_errors` 0.00% が苦手。

**preserve の細分類（38問）**

| category | n | 24行平均 | 最小 | 最大 |
|---|---:|---:|---:|---:|
| `homophone_neighbor` | 15 | 92.50 | 86.67 | 100.00 |
| `kana_pattern` | 13 | 85.90 | 69.23 | 100.00 |
| `slang_colloquial` | 10 | 57.50 | 20.00 | 80.00 |

**split別・共通読み（`observed_is_common_reading`）別**

| 指標 | n | 24行平均 | 最小 | 最大 |
|---|---:|---:|---:|---:|
| repair input dev | 67 | 3.48 | 0.00 | 47.76 |
| repair input test | 45 | 4.44 | 0.00 | 48.89 |
| repair clean_input dev | 67 | 92.29 | 83.58 | 95.52 |
| repair clean_input test | 45 | 92.13 | 84.44 | 95.56 |
| repair input common=true | 22 | 0.76 | 0.00 | 18.18 |
| repair input common=false | 90 | 4.63 | 1.11 | 55.56 |
| repair clean_input common=true | 22 | 90.15 | 81.82 | 95.45 |
| repair clean_input common=false | 90 | 92.73 | 85.56 | 95.56 |

- `observed_is_common_reading: true`（22問）は false（90問）より補正後・clean_input 後の正解率が低め（24行平均で false 4.63% vs true 0.76%、shunt E2E でも 55.56% vs 18.18%）。実際の語に似た誤入力は補正が難しい。

**副作用の詳細（`shuntelligence-M5 (End-to-End)`）**

| 項目 | 値 |
|---|---:|
| preserve 保持率（E2E） | 68.42%（Converter-only 73.68%） |
| preserve 変更率（changed） | 2/38 = 5.26% |
| preserve 誤補正率（false correction） | 2/38 = 5.26% |
| 有害な補正（全150問） | 12/150 = 8.00% |

- 変更された preserve 2件: `ime-bench-v1-f-0141`「あざす、助かりました」→「明日、助かりました」、`ime-bench-v1-f-0142`「それな、分かるわ」→「それは、分かるわ」（どちらも `slang_colloquial`）。
- 有害な補正12件の例: `f-0015`「コンテナを再起動する」→「こんな綱を再起動する」、`f-0017`「ホテルの部屋…」→「ホテリエの部屋…」、`f-0022`「体重が増えたので…」→「体重が減れたので…」、`f-0036`「家へ帰る」→「家で変える」、`f-0048`「空港のバス…」→「空港の中…」、`f-0074`「かばん」→「ジャパン」、`f-0107`「身長をはかる」→「伸長を兼ねる」。
- 一方で repair は 112問中 53問改善・0問悪化（Converter-only 1問正解 → E2E 54問正解）。preserve の `slang_colloquial` は 40.00%→20.00% と半減する。

---

## 4. 目標水準・AJIMEE との比較

| 目標・比較軸 | 目標／前回 | 本番1,000問の実測 | 判定・差分 |
|---|---|---|---|
| 上位モデル Clean Acc@1 | 80〜85% | 上位13行 80.24〜83.06%（24行平均 79.53%） | おおむね目標内（最上位は 83.06%、上位は 80%台） |
| 中堅 zenz-v3.2 | 70〜75%前後 | zenz-v3.2-small 82.24%／xsmall 78.82% | 目標帯上限 75% より small +7.24pt・xsmall +3.82pt 高い（100問v2の 75.71% から上昇） |
| zenz-v3.1（旧世代） | — | small 82.35%／xsmall 78.47% | v3.2 とほぼ同水準（small は v3.1 が +0.12pt、xsmall は v3.2 が +0.35pt） |
| 100問サンプル v2 との比較（v2 に収録の23行共通） | 平均 77.20% | 本番1,000問 平均 79.53% | +2.33pt。順位相関は Pearson 0.454／Spearman 0.349（サンプル100問の CI は ±10pt 程度と広く、v2 は校正用サンプル） |
| AJIMEE 200問との相関（15モデル） | v2: r=0.617 / ρ=0.627 | r=0.656 / ρ=0.680 | 同程度の正の順位相関を維持 |

### 4.1 AJIMEE とのモデル別比較

| モデル | AJIMEE 200問 | 本番1,000問 Clean |
|---|---:|---:|
| mitsume-v1-small | 91.0 | 81.06 |
| mitsume-v1-nano | 90.0 | 81.41 |
| mitsume-v1-xsmall | 90.0 | 81.29 |
| sweet-zenz-v1.2-small | 89.0 | 82.71 |
| zenz-v3.1-small | 87.0 | 82.35 |
| nagamochi-v1 (stage2) | 86.5 | 81.18 |
| zenz-v3.2-small | 85.0 | 82.24 |
| zenz-v2.5-small | 84.5 | 82.12 |
| kanakanji-edge-33m | 80.5 | 80.82 |
| jinen-v2-small | 80.5 | 75.29 |
| shuntelligence-M5 (Converter-only) | 77.5 | 76.12 |
| jinen-v2-xsmall | 73.5 | 73.76 |
| sweet-zenz-v1.2-xsmall | 72.5 | 79.65 |
| zenz-v3.2-xsmall | 71.5 | 78.82 |
| zenz-v3.1-xsmall | 69.5 | 78.47 |

- AJIMEE では上位の `mitsume` 系・`sweet-zenz-v1.2-small` は今回も上位（81.06〜82.71%）だが、AJIMEE で中位の `zenz-v3.2-small`（85.0）・`zenz-v3.1-small`（87.0）が本1,000問ではより上位（82.24／82.35%）に来ている。AJIMEE は文字種・語彙が異なるため順位は完全一致しない。

---

## 5. 発見事項・考察

### 5.1 long_context が最大の難所

- Clean 850問の20.00%（170問）を占める `long_context` が24行平均 70.61% と全層で最低。うち `multi_sentence`（49問）は 47.87%、`paragraph_bullets`（36問）は 66.90% と、複数文・長文の完全一致（strict は1文字でも違うと不正解）が支配的。
- 一方 `right_context_boundary`（49問）は 90.14%、`document_style`（36問）は 78.70%。long_context 170問の24行平均でみた誤答のうち約74.98%（multi_sentence 25.54問分＋paragraph_bullets 11.92問分）がこの2カテゴリに集中している。
- 上位モデルと下位の差も long_context で最も開く（例: sweet-zenz-v1.2-small 77.65% vs shuntelligence-M5 Converter-only 68.24% / jinen-v2-xsmall 60.00%）。スマホ用途でも長めの文脈付き入力を評価に含めることの重要性が示唆される。

### 5.2 天井と床の二極化

- Clean 850問の **49.18%（418問）が全24行正解**、**6.59%（56問）が全24行不正解**。1問あたりの正解率分布は二極化しており、項目識別力（SD）を計算すると、中間の難所（d1 の一部や易しめの d2/d3）を増やす余地が残る。
- 全行不正解56問の内訳は long_context 22問（multi_sentence 13・paragraph_bullets 5）、smartphone_short 10、orthography 7、business 6、spoken 5、tech_web 3、proper_noun 1、numeric_units 2 ほか。例: c-0063「朝のコーヒーがおいしかった」→全24行が「美味しかった」と出力、c-0010「飴をなめながら」→「雨をなめながら」、c-0267「さっそくですが」の形式語など、表記規範（ひらがな開き）・同音異義の完全一致で落ちる型が目立つ。
- 項目正解率90%以上のカテゴリ（latest_terms 96.06%、place_station_facility 93.75%、web_ui_terms 93.50%、honorific_auxiliary 92.13%、okurigana 92.36%、cold_start_short 89.98%）は難度設定を緩めてもよい候補。

### 5.3 モデル別の傾向

- **上位グループ**: ZeroCon Standard v4.2b Q8 82.35%・sweet-zenz-v1.2-small 82.71%・zenz-v3.1-small 82.35%・zenz-v3.2-small 82.24%・zenz-v2.5-small 82.12%・ZeroCon Standard v4.2b IQ4 81.76%。上位は 80%台前半に密集し、24行全体の SD は 2.73pt と小さい。
- **xsmall と small の差**: zenz-v3.2 は small 82.24% / xsmall 78.82%（+3.41pt）、sweet-zenz は 82.71% / 79.65%（+3.06pt）、zenz-v3.1 は 82.35% / 78.47%（+3.88pt）。mitsume は nano 81.41% ≒ xsmall 81.29% ≒ small 81.06%、jinen-v2 は small 75.29% / xsmall 73.76%（+1.53pt）。パラメータ差の効果はモデル系列によって異なる。
- **zenz-v3.5-xsmall（新規追加・31.2M）**: Clean 850問 strict Acc@1 は 80.24%（682/850、24行中13位）。同じ xsmall クラスの `zenz-v3.2-xsmall` 78.82% を +1.41pt 上回り、約3.5倍のサイズの `zenz-v3.2-small` 82.24% に 2.00pt 差まで迫る。dev 80.00% / test 80.59%、MinCER 3.55%、95%CI 77.53–82.94%。flick_repair の clean_input 基準 92.86%（104/112）・preserve 84.21%（32/38）。
- **ZeroCon の量子化差**: Standard v4.2b は Q8 82.35% / IQ4 81.76%（−0.59pt）と小さいが、Nano は Q8 78.47% / IQ4 75.29%（−3.18pt）。小さいモデルほど低ビット量子化の影響が大きい。
- **shuntelligence-M5**: Converter-only は Clean 76.12%（今回の24行中20位）だが、タイポ補正 ON で Flick repair input が 0.89%→48.21% に跳ね上がる。Clean は Converter-only 76.12%（647問正解）・E2E 76.00%（646問正解）で、Clean でも12問で出力が変わるが、正解数はほぼ同じ（差 1問）。
- **jinen-v2** は Clean 75.29%（small）/73.76%（xsmall）で最下位群。dev 77.25% vs test 72.35% と split 差が最も大きい。

### 5.4 width・forbidden・指標の注意

- strict と width の差は平均 +0.38pt、最大 +1.65pt。全角数字の半角写像程度で、順位は変わらない。
- forbidden 率は全モデルで 1.65〜2.35%。Acc@1 とは弱い負相関（r=−0.46）で、主な失点は forbidden 以外の mismatch による。
- MinCER は strict Acc@1 と強い負相関（Spearman −0.88）。ただし誤りの「近さ」は別情報で、zenz-v3.2-xsmall は Acc 78.82% に対して MinCER 4.92%（最悪値）＝遠い誤りが相対的に多い。

### 5.5 データ難度についての所見

- 100問 v2 サンプルでは「上位 80〜85%・zenz-v3.2 70〜75%」を狙って難度調整したが、本番1,000問では上位 13行が 80%以上、zenz-v3.2 が 78.82〜82.24% と、中堅の水準が想定より高く出た。これは 1,000問の Clean 850問において、`long_context` 以外の層（business 85.49%、tech_web 88.38% 等）や天井問題（49.18%）の比重が大きいため。
- 難度をさらに識別力を高めるには、(a) 天井問題（全行正解418問）の一部を d2/d3 の難所へ差し替える、(b) `multi_sentence`・`paragraph_bullets`・`compound_kana`・`unit_symbol` のような低得点カテゴリを増やす、(c) 全行不正解の表記規範問題（「おいしかった」等）を許容解の観点から再検討する、などの選択肢がある。本評価ではデータ変更は行っていない（1,000問は凍結確定版のまま）。
- ただし、全24評価行が正解する天井問題が418問（49.18%）あることは識別力を弱める要因だが、それだけで v1.0 を不適格とするものではない。v1.0 は実測結果と項目難度の分布を記録したうえでこのまま公開し、難度調整・差し替えは次版（v2 以降）で検討する。

### 5.6 制約・未実施

- `mitsume-v1-medium` はブリーフの指示どおり除外（100問評価では参考行に含まれていた）。
- zenz-v3.2 の右文脈なし条件（`_noright`）の対照実験は今回未実施（100問評価では実施済み、both 問題での差は small/xsmall とも 0.00pt だった）。本評価では zenz-v3.2 は右文脈ありの通常設定。
- `zenz-v3.5-xsmall` はモデルカードに右文脈の記載がないため、右文脈は使わず zenz-v3 と同じ左文脈40字のプロンプトで評価した。参考として right-context-dependent の both 25問で `\uEE07` 付き／なしを比べると出力一致 24/25、正解は付き 18・なし 19 で、右文脈の効果は確認できなかった（別集計で、24評価行には含めない）。左文脈40字は azooKey の `ZenzPromptBuilder` の既定値と同じ。
- 100問サンプル評価は再実行していない。比較値は `work/ime-eval/summary_v2_comparison.json` の既存結果を参照。
- 推論はすべて CPU・greedy の単一実行で、乱数要素はない（再現可能）。プロセスのCPU時間上限に合わせたチャンク分割の影響はない（各問独立生成）。

---

## 6. 成果物一覧

- `work/ime-bench-v1-1000.jsonl`（本番1,000問、SHA-256 `28e4e4d6ff1ddde580af08ed8e1eac71d35c8386f1f2ae805c61dc965ab23f41`）
- `work/ime-bench-v1-clean-850.jsonl` / `work/ime-bench-v1-flick-150.jsonl` / `work/ime-bench-v1-manifest.json` / `work/ime-bench-v1-validation-report.md` / `work/ime-bench-v1-spec.md`
- **本レポート**: `work/ime-bench-v1-eval-report.md`
- **主要結果CSV（24行）**: `work/ime-bench-v1-eval-results.csv`
- **層別CSV（2,640行）**: `work/ime-bench-v1-eval-breakdowns.csv`
- **サマリーJSON**: `work/ime-eval/summary_v1_1000.json`
- **予測ログ**: `work/ime-eval/v1_1000_preds/*.json`（24行）
- **スクリプト**: `work/ime-eval/build_results_v1_1000.py`, `work/ime-eval/make_v1_report.py`, `work/ime-eval/run_chunks.sh`
- **重複検査**: `work/ime-bench-v1-overlap-report.json`（スクリプト `work/ime-bench-v1-build/overlap_check.py`、要約は検証レポート§5・manifest `overlap_check`）
- **チャンク**: `work/tmp/v1_1000_chunks/`（zenz-v3.5-xsmall は `work/tmp/v1_1000_chunks_z35/`）

