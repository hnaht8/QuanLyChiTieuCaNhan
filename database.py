"""Kết nối và khởi tạo cơ sở dữ liệu SQLite (expenses.db)."""

import sqlite3
from pathlib import Path
from werkzeug.security import generate_password_hash
from seed_data import SIX_MONTH_SAMPLE_TRANSACTIONS

# Đường dẫn tới file database nằm cùng thư mục với code
DB_PATH = Path(__file__).parent / "expenses.db"


def get_db_connection():
    """Mở kết nối tới SQLite. row_factory = sqlite3.Row giúp đọc cột theo tên (vd: row['title'])."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Tạo 3 bảng (users, transactions, settings) nếu chưa có và nạp tài khoản mẫu."""
    conn = get_db_connection()

    # 1. Bảng tài khoản người dùng
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            full_name TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    # 2. Bảng giao dịch thu/chi (mỗi giao dịch gắn với 1 user_id)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL DEFAULT 1,
            title TEXT NOT NULL,
            amount INTEGER NOT NULL CHECK(amount > 0),
            type TEXT NOT NULL CHECK(type IN ('expense', 'income')),
            category TEXT NOT NULL,
            date TEXT NOT NULL,
            note TEXT DEFAULT '',
            receipt_image TEXT DEFAULT '',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
        """
    )

    # Nếu database cũ chưa có cột receipt_image thì tự động thêm cột mới
    tx_cols = [row["name"] for row in conn.execute("PRAGMA table_info(transactions)").fetchall()]
    if "receipt_image" not in tx_cols:
        conn.execute("ALTER TABLE transactions ADD COLUMN receipt_image TEXT DEFAULT ''")

    # 3. Bảng lưu cài đặt (vd: hạn mức ngân sách tháng của từng user)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS settings (
            user_id INTEGER NOT NULL DEFAULT 1,
            key TEXT NOT NULL,
            value TEXT NOT NULL,
            PRIMARY KEY (user_id, key)
        )
        """
    )

    # Nếu chưa có tài khoản nào -> tạo sẵn tài khoản demo: sinhvien / 123456
    user_count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    if user_count == 0:
        conn.execute(
            "INSERT INTO users (username, full_name, password_hash) VALUES (?, ?, ?)",
            ("sinhvien", "Tô Trường Thành", generate_password_hash("123456")),
        )
        demo_id = conn.execute(
            "SELECT id FROM users WHERE username = 'sinhvien'"
        ).fetchone()["id"]

        conn.execute(
            "INSERT OR IGNORE INTO settings (user_id, key, value) VALUES (?, 'monthly_budget', '5500000')",
            (demo_id,),
        )
        conn.executemany(
            """
            INSERT INTO transactions (user_id, title, amount, type, category, date, note)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            [(demo_id, *row) for row in SIX_MONTH_SAMPLE_TRANSACTIONS],
        )

    conn.commit()
    conn.close()
