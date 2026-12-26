"""Điểm khởi chạy chính của Web Quản Lý Chi Tiêu Cá Nhân (Flask + SQLite)."""

import os
from flask import Flask
from auth import register_auth_routes
from database import DB_PATH, init_db
from services import format_vnd
from transactions import register_transaction_routes

# 1. Tạo ứng dụng Flask và khóa bí mật cho session đăng nhập
app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-for-student-project")

# 2. Đăng ký bộ lọc định dạng tiền VNĐ dùng trong các file HTML ({{ so_tien | vnd }})
app.add_template_filter(format_vnd, "vnd")

# 3. Gắn các đường dẫn URL từ 2 module: auth.py và transactions.py
register_auth_routes(app)
register_transaction_routes(app)

# 4. Tạo bảng SQLite & dữ liệu mẫu (nếu chưa có) ngay khi khởi động
init_db()


@app.before_request
def ensure_db_exists():
    """Nếu file expenses.db bị xóa khi web đang chạy thì tự động tạo lại."""
    if not DB_PATH.exists():
        init_db()

if __name__ == "__main__":
    app.run(debug=True, port=5000)
