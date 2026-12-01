import datetime
from decimal import Decimal

from sqlalchemy import DATE, INTEGER, NUMERIC, VARCHAR

from main import validate_csv


# テスト用の列定義（inspector.get_columns() が返すものと同じ形）
# ※実際の orders_practice の型は未確認。テストのために仮に決めたもの
CSV_COLUMNS = [
    {"name": "order_id",   "type": INTEGER(),      "nullable": False},
    {"name": "order_date", "type": DATE(),         "nullable": False},
    {"name": "branch",     "type": VARCHAR(10),    "nullable": False},
    {"name": "category",   "type": VARCHAR(20),    "nullable": False},
    {"name": "channel",    "type": VARCHAR(10),    "nullable": False},
    {"name": "quantity",   "type": INTEGER(),      "nullable": False},
    {"name": "amount",     "type": NUMERIC(10, 0), "nullable": False},
]
KEY_COLUMN = "order_id"
CSV_ENCODING = "utf-8"


def test_valid_csv_all_rows_pass(tmp_path):
    """正しいCSVは、全行が登録対象（good_rows）になる"""
    # 準備：一時フォルダにCSVを書き出す
    csv_path = tmp_path / "valid.csv"
    csv_path.write_text(
        "order_id,order_date,branch,category,channel,quantity,amount\n"
        "1,2026-04-03,大阪,日用品,店舗,2,1800\n"
        "2,2026-04-04,大阪,家電,店舗,1,15000\n",
        encoding=CSV_ENCODING,
    )

    # 実行
    header, good_rows, rejects, header_error = validate_csv(
        csv_path, CSV_COLUMNS, KEY_COLUMN, CSV_ENCODING
    )

    # 確認
    assert header_error is None
    assert rejects == []
    assert len(good_rows) == 2
    assert good_rows[0] == {
        "order_id": 1,
        "order_date": datetime.date(2026, 4, 3),
        "branch": "大阪",
        "category": "日用品",
        "channel": "店舗",
        "quantity": 2,
        "amount": Decimal("1800"),
    }
    assert isinstance(good_rows[0]["amount"], Decimal)


def test_header_mismatch_rejects_all_rows(tmp_path):
    """ヘッダーが列定義と違うと、データ行が正しくても全行が却下される"""
    # 準備：最後の列名だけ amount → price に変えたCSV（データ行は正しい）
    csv_path = tmp_path / "header_mismatch.csv"
    csv_path.write_text(
        "order_id,order_date,branch,category,channel,quantity,price\n"
        "1,2026-04-03,大阪,日用品,店舗,2,1800\n"
        "2,2026-04-04,大阪,家電,店舗,1,15000\n",
        encoding=CSV_ENCODING,
    )

    # 実行
    header, good_rows, rejects, header_error = validate_csv(
        csv_path, CSV_COLUMNS, KEY_COLUMN, CSV_ENCODING
    )

    # 確認
    assert header_error is not None
    assert "CSVの項目定義がDBと一致しません" in header_error
    assert good_rows == []
    assert rejects == [
        (2, ["1", "2026-04-03", "大阪", "日用品", "店舗", "2", "1800"],
         ["ヘッダーがDBと一致しません"]),
        (3, ["2", "2026-04-04", "大阪", "家電", "店舗", "1", "15000"],
         ["ヘッダーがDBと一致しません"]),
    ]


def test_wrong_column_count_rejects_only_that_row(tmp_path):
    """項目数が違う行だけが却下され、正しい行は通る"""
    # 準備：3行目だけ amount の値がなく6項目（ヘッダーと2行目は正しい）
    csv_path = tmp_path / "wrong_column_count.csv"
    csv_path.write_text(
        "order_id,order_date,branch,category,channel,quantity,amount\n"
        "1,2026-04-03,大阪,日用品,店舗,2,1800\n"
        "2,2026-04-04,大阪,家電,店舗,1\n",
        encoding=CSV_ENCODING,
    )

    # 実行
    header, good_rows, rejects, header_error = validate_csv(
        csv_path, CSV_COLUMNS, KEY_COLUMN, CSV_ENCODING
    )

    # 確認
    assert header_error is None
    assert len(good_rows) == 1
    assert good_rows[0]["order_id"] == 1
    assert rejects == [
        (3, ["2", "2026-04-04", "大阪", "家電", "店舗", "1"],
         ["6項目 / 正常7項目"]),
    ]


def test_duplicate_key_rejects_later_row(tmp_path):
    """キー列が重複すると、最初の行は通り、2回目以降の行が却下される"""
    # 準備：2行とも order_id が 1（ほかの値はどちらも正しい）
    csv_path = tmp_path / "duplicate_key.csv"
    csv_path.write_text(
        "order_id,order_date,branch,category,channel,quantity,amount\n"
        "1,2026-04-03,大阪,日用品,店舗,2,1800\n"
        "1,2026-04-04,大阪,家電,店舗,1,15000\n",
        encoding=CSV_ENCODING,
    )

    # 実行
    header, good_rows, rejects, header_error = validate_csv(
        csv_path, CSV_COLUMNS, KEY_COLUMN, CSV_ENCODING
    )

    # 確認
    assert header_error is None
    assert len(good_rows) == 1
    assert good_rows[0]["amount"] == Decimal("1800")
    assert rejects == [
        (3, ["1", "2026-04-04", "大阪", "家電", "店舗", "1", "15000"],
         ["order_idが2行目と重複しています (1)"]),
    ]


def test_blank_required_column_rejects_that_row(tmp_path):
    """NOT NULL の列が空欄の行は却下され、正しい行は通る"""
    # 準備：3行目だけ branch が空欄（ほかの値は正しい）
    csv_path = tmp_path / "blank_required.csv"
    csv_path.write_text(
        "order_id,order_date,branch,category,channel,quantity,amount\n"
        "1,2026-04-03,大阪,日用品,店舗,2,1800\n"
        "2,2026-04-04,,家電,店舗,1,15000\n",
        encoding=CSV_ENCODING,
    )

    # 実行
    header, good_rows, rejects, header_error = validate_csv(
        csv_path, CSV_COLUMNS, KEY_COLUMN, CSV_ENCODING
    )

    # 確認
    assert header_error is None
    assert len(good_rows) == 1
    assert good_rows[0]["order_id"] == 1
    assert rejects == [
        (3, ["2", "2026-04-04", "", "家電", "店舗", "1", "15000"],
         ["branchは必須項目です (NOT NULL)"]),
    ]


def test_invalid_integer_rejects_that_row(tmp_path):
    """整数の列に整数でない値がある行は却下され、正しい行は通る"""
    # 準備：3行目だけ quantity が abc（ほかの値は正しい）
    csv_path = tmp_path / "invalid_integer.csv"
    csv_path.write_text(
        "order_id,order_date,branch,category,channel,quantity,amount\n"
        "1,2026-04-03,大阪,日用品,店舗,2,1800\n"
        "2,2026-04-04,大阪,家電,店舗,abc,15000\n",
        encoding=CSV_ENCODING,
    )

    # 実行
    header, good_rows, rejects, header_error = validate_csv(
        csv_path, CSV_COLUMNS, KEY_COLUMN, CSV_ENCODING
    )

    # 確認
    assert header_error is None
    assert len(good_rows) == 1
    assert good_rows[0]["order_id"] == 1
    assert rejects == [
        (3, ["2", "2026-04-04", "大阪", "家電", "店舗", "abc", "15000"],
         ["quantityの型が不正です (abc)"]),
    ]


def test_invalid_numeric_rejects_that_row(tmp_path):
    """数値（NUMERIC）の列に数値として読めない値がある行は却下され、正しい行は通る"""
    # 準備：3行目だけ amount が abc（ほかの値は正しい）
    csv_path = tmp_path / "invalid_numeric.csv"
    csv_path.write_text(
        "order_id,order_date,branch,category,channel,quantity,amount\n"
        "1,2026-04-03,大阪,日用品,店舗,2,1800\n"
        "2,2026-04-04,大阪,家電,店舗,1,abc\n",
        encoding=CSV_ENCODING,
    )

    # 実行
    header, good_rows, rejects, header_error = validate_csv(
        csv_path, CSV_COLUMNS, KEY_COLUMN, CSV_ENCODING
    )

    # 確認
    assert header_error is None
    assert len(good_rows) == 1
    assert good_rows[0]["order_id"] == 1
    assert rejects == [
        (3, ["2", "2026-04-04", "大阪", "家電", "店舗", "1", "abc"],
         ["amountの型が不正です (abc)"]),
    ]


def test_invalid_date_format_rejects_that_row(tmp_path):
    """日付の列が YYYY-MM-DD の形でない行は却下され、正しい行は通る"""
    # 準備：3行目だけ order_date が 2026/04/04（スラッシュ区切り。ほかの値は正しい）
    csv_path = tmp_path / "invalid_date_format.csv"
    csv_path.write_text(
        "order_id,order_date,branch,category,channel,quantity,amount\n"
        "1,2026-04-03,大阪,日用品,店舗,2,1800\n"
        "2,2026/04/04,大阪,家電,店舗,1,15000\n",
        encoding=CSV_ENCODING,
    )

    # 実行
    header, good_rows, rejects, header_error = validate_csv(
        csv_path, CSV_COLUMNS, KEY_COLUMN, CSV_ENCODING
    )

    # 確認
    assert header_error is None
    assert len(good_rows) == 1
    assert good_rows[0]["order_id"] == 1
    assert rejects == [
        (3, ["2", "2026/04/04", "大阪", "家電", "店舗", "1", "15000"],
         ["order_dateの日付形式が不正です(2026/04/04 / YYYY-MM-DD)"]),
    ]
