# このプロジェクトについて
- Python と PostgreSQL 16 の個人学習用リポジトリ（詳細は README.md）
- main.py：CSV をチェックして PostgreSQL に登録するバッチ（設定は config.ini）
- analysis.py：DB のデータを pandas で集計し、グラフを作るスクリプト

# 実行方法
- 仮想環境：source .venv/bin/activate
- DB のパスワードは環境変数 DB_PASSWORD から読む。config.ini やコードにパスワードを書かない
- python main.py orders_practice.csv
- python analysis.py

# ルール
- 学習目的なので、指示があるまでファイルを直接書き換えず、修正案の説明にとどめる
- コードを変更する前に、何をするかと理由を説明する
- DB2 の構文と PostgreSQL 16 の構文を混ぜない
- Python の説明は、SQL の処理と比べて説明する
- 不要なコードや定義の重複を作らない
- 動作確認用に新しい CSV などのファイルを作らない。既存のファイルで確認する

# 作業ログ（work_log/）
- 新しく残す作業の記録（pytest の結果、作業報告など）は work_log/ にだけ置く
- 既存のログ・出力（process.log、log_path、reject_*.csv、result.csv、summary.csv、sales_summary.csv、*.png など）と入力CSVは、移動・名前変更・上書き・書き換え・削除をしない。work_log/ へ移すこともしない
- work_log/ のファイル名には実行日時を入れる（例：pytest_20261130_114500.txt）。1回の記録につき新しいファイルを1つ作り、既存のファイルに上書き・追記しない
- work_log/ の中のファイルの削除・整理は、指示があるときだけ
- work_log/ に、パスワード・トークン・DB_PASSWORD の値を書かない
- main.py のログの出力先（config.ini の log_path、reject_prefix）は、指示があるまで変えない
- pytest を実行したら、テストで使ったCSV（tmp_path に作られたもの）のコピーを、記録と同じ日時のフォルダ work_log/csv_YYYYMMDD_HHMMSS/ に置く。テスト自体は今までどおり tmp_path を使い、既存のCSVは使わない

# 現在の状況（2026-11-30 時点）
- フェーズ1（完了）：CSV受け取り→検証→PostgreSQL登録→件数確認→ログ（main.py）
- フェーズ2（基本は完了）：orders_practice（150行、架空データ）をSQLで集計し、同じ集計をpandas（analysis.py）で行い、グラフ（monthly_sum.png、monthly_by_category.png）を作った。SQLとpandasの結果は一致した
- 今日：validate_csv の自動テスト（pytest）を開始。pytest 9.2.0 を .venv に入れ、test_main.py にテストを5つ書いた（正しいCSVが全行通る、ヘッダー不一致、項目数の違い、キー列の重複、必須項目の空欄）。5個中5個合格を確認。結果は work_log/ に日本語のまとめ付きで保存した
- GitHub（公開リポジトリ masahitoooki/python-study）に、必須項目空欄テスト（fc5f0ab）と CLAUDE.md（85ee244）まで上げた。最新のコミットは git log で確認する
- 0843ff4「CSVファイルを追加」で公開された10ファイルを確認した。名字は架空のデータで、問題なし
- テストの列定義の型は仮のもの。実際の orders_practice の型は未確認
- 正しいデータ行の文字列が5つのテストで重複している。定数にまとめるかは未相談
- work_log/ の古い記録は、ユーザーが自分で削除している（解決済み。消えていても異常ではない）

# これからやること（順番）
1. 却下されるケースのテストを1つずつ追加する（ヘッダー不一致、項目数の違い、キー列の重複、必須項目の空欄、整数・数値・日付の形式違い、文字数オーバー）
2. （完了）0843ff4「CSVファイルを追加」で公開されたCSVの中身を確認する（公開リポジトリのため）
3. （完了）CLAUDE.md を GitHub に上げるか決める → 上げた（85ee244）

# 進め方のルール
- 一度に1ステップだけ。何をするか先に説明し、結果を私が確認してから次へ進む
- コードを出すときは、理由と、追加したコードの説明を付ける
- 現状は推測せず、確認できていないことは「未確認」と書く
- 私がまだやったことのない内容を、いきなり質問や課題として出さない。聞くときは選択式にする
- 勝手につけた呼び名を、説明なしに使わない。ファイル名や見た目で指す
- パスワードやトークンは扱わない。git add . は使わない。コミットとプッシュは、私が頼んだときだけ
