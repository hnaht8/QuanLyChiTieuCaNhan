"""Các hàm xử lý số liệu, lưu ảnh hóa đơn & truy vấn SQLite."""

import uuid
from datetime import date
from pathlib import Path
from seed_data import EXPENSE_CATEGORIES, INCOME_CATEGORIES

UPLOAD_FOLDER = Path(__file__).parent / "static" / "uploads"
ALLOWED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".gif"} # cho phép định dạng ảnh .png, .jpg, .jpeg, .webp, .gif.


def save_receipt_image(file):
    """Lưu ảnh hóa đơn vào static/uploads/ và trả về tên file (hoặc '' nếu không có)."""
    if not file or not file.filename:
        return ""
    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise ValueError("Chỉ hỗ trợ file ảnh hóa đơn (.png, .jpg, .jpeg, .webp, .gif).")

    UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
    new_name = f"receipt_{uuid.uuid4().hex[:12]}{ext}"
    file.save(UPLOAD_FOLDER / new_name)
    return new_name


def format_vnd(value):
    """Định dạng số tiền sang VNĐ. Ví dụ: 50000 -> '50.000 đ'."""
    try:
        return f"{int(value):,}".replace(",", ".") + " đ"
    except (TypeError, ValueError):
        return "0 đ"


def build_filter_clause(user_id, selected_month, selected_type, selected_category, search_query):
    """Ghép điều kiện WHERE an toàn (dùng dấu ?) để lọc danh sách giao dịch."""
    clauses = ["user_id = ?"]
    params = [user_id]

    if selected_month:
        clauses.append("strftime('%Y-%m', date) = ?")
        params.append(selected_month)

    if selected_type in ("expense", "income"):
        clauses.append("type = ?")
        params.append(selected_type)

    if selected_category and selected_category != "all":
        clauses.append("category = ?")
        params.append(selected_category)

    if search_query:
        clauses.append("(title LIKE ? OR note LIKE ?)")
        like_term = f"%{search_query}%"
        params.extend([like_term, like_term])

    return " AND ".join(clauses), params


def get_filtered_transactions(conn, user_id, selected_month, selected_type, selected_category, search_query):
    """Lấy danh sách giao dịch khớp bộ lọc, sắp xếp mới nhất lên đầu."""
    where_sql, params = build_filter_clause(
        user_id, selected_month, selected_type, selected_category, search_query
    )
    return conn.execute(
        f"SELECT * FROM transactions WHERE {where_sql} ORDER BY date DESC, id DESC",
        params,
    ).fetchall()


def get_summary(conn, user_id, selected_month):
    """Tính tổng thu nhập, tổng chi tiêu, số dư và số lượng giao dịch."""
    where_sql = "user_id = ?"
    params = [user_id]
    if selected_month:
        where_sql += " AND strftime('%Y-%m', date) = ?"
        params.append(selected_month)

    row = conn.execute(
        f"""
        SELECT
            COALESCE(SUM(CASE WHEN type = 'income' THEN amount ELSE 0 END), 0) AS total_income,
            COALESCE(SUM(CASE WHEN type = 'expense' THEN amount ELSE 0 END), 0) AS total_expense,
            COUNT(CASE WHEN type = 'income' THEN 1 END) AS income_count,
            COUNT(CASE WHEN type = 'expense' THEN 1 END) AS expense_count
        FROM transactions
        WHERE {where_sql}
        """,
        params,
    ).fetchone()

    total_income = row["total_income"]
    total_expense = row["total_expense"]
    return {
        "total_income": total_income,
        "total_expense": total_expense,
        "balance": total_income - total_expense,
        "income_count": row["income_count"],
        "expense_count": row["expense_count"],
    }


def get_budget_status(conn, user_id, selected_month):
    """Lấy hạn mức ngân sách tháng và tính phần trăm đã chi tiêu."""
    budget_row = conn.execute(
        "SELECT value FROM settings WHERE user_id = ? AND key = 'monthly_budget'",
        (user_id,),
    ).fetchone()
    monthly_budget = int(budget_row["value"]) if budget_row else 5000000

    # Nếu không lọc tháng cụ thể thì tính ngân sách cho tháng hiện tại
    budget_month = selected_month if selected_month else date.today().strftime("%Y-%m")
    expense_row = conn.execute(
        """
        SELECT COALESCE(SUM(amount), 0) AS month_expense
        FROM transactions
        WHERE user_id = ? AND type = 'expense' AND strftime('%Y-%m', date) = ?
        """,
        (user_id, budget_month),
    ).fetchone()

    month_expense = expense_row["month_expense"]
    percent = round((month_expense / monthly_budget) * 100, 1) if monthly_budget > 0 else 0

    return {
        "monthly_budget": monthly_budget,
        "budget_month": budget_month,
        "budget_month_expense": month_expense,
        "budget_percent": percent,
    }


def get_category_stats(conn, user_id, selected_month):
    """Thống kê tổng chi tiêu theo từng danh mục để vẽ biểu đồ tròn."""
    where_sql = "type = 'expense' AND user_id = ?"
    params = [user_id]
    if selected_month:
        where_sql += " AND strftime('%Y-%m', date) = ?"
        params.append(selected_month)

    rows = conn.execute(
        f"""
        SELECT category, SUM(amount) AS total
        FROM transactions
        WHERE {where_sql}
        GROUP BY category
        ORDER BY total DESC
        """,
        params,
    ).fetchall()
    return [dict(row) for row in rows]


def get_chart_data(conn, user_id, selected_month):
    """Lấy dữ liệu Thu/Chi theo ngày (nếu đã chọn tháng) hoặc 6 tháng gần nhất."""
    if selected_month:
        rows = conn.execute(
            """
            SELECT
                date AS label,
                COALESCE(SUM(CASE WHEN type = 'income' THEN amount ELSE 0 END), 0) AS income,
                COALESCE(SUM(CASE WHEN type = 'expense' THEN amount ELSE 0 END), 0) AS expense
            FROM transactions
            WHERE user_id = ? AND strftime('%Y-%m', date) = ?
            GROUP BY date
            ORDER BY date ASC
            """,
            (user_id, selected_month),
        ).fetchall()
        title = f"Thu & Chi Theo Ngày (Tháng {selected_month})"
    else:
        rows = conn.execute(
            """
            SELECT
                strftime('%Y-%m', date) AS label,
                COALESCE(SUM(CASE WHEN type = 'income' THEN amount ELSE 0 END), 0) AS income,
                COALESCE(SUM(CASE WHEN type = 'expense' THEN amount ELSE 0 END), 0) AS expense
            FROM transactions
            WHERE user_id = ?
            GROUP BY strftime('%Y-%m', date)
            ORDER BY label ASC
            LIMIT 6
            """,
            (user_id,),
        ).fetchall()
        title = "Thu & Chi 6 Tháng Gần Nhất"

    return [dict(row) for row in rows], title


def _calc_percent_text(current_val, prev_val, label):
    """Tạo câu so sánh % giữa tháng hiện tại và tháng trước."""
    if prev_val == 0:
        return "Chưa có dữ liệu tháng trước"
    diff = current_val - prev_val
    pct = round(abs(diff) / prev_val * 100, 1)
    if diff > 0:
        return f"{label} tăng {pct}% so với tháng trước"
    if diff < 0:
        return f"{label} giảm {pct}% so với tháng trước"
    return f"{label} bằng tháng trước"


def get_month_comparison(conn, user_id, selected_month):
    """So sánh tổng thu & chi của tháng đang xem với tháng liền trước."""
    target_month = selected_month if selected_month else date.today().strftime("%Y-%m")
    year_str, month_str = target_month.split("-")
    year, month = int(year_str), int(month_str)

    if month == 1:
        prev_month = f"{year - 1:04d}-12"
    else:
        prev_month = f"{year:04d}-{month - 1:02d}"

    curr = get_summary(conn, user_id, target_month)
    prev = get_summary(conn, user_id, prev_month)

    return {
        "target_month": target_month,
        "prev_month": prev_month,
        "income_text": _calc_percent_text(curr["total_income"], prev["total_income"], f"Tháng {month_str}"),
        "expense_text": _calc_percent_text(curr["total_expense"], prev["total_expense"], f"Tháng {month_str}"),
    }


def build_app_payload(transactions, chart_stats, category_stats):
    """Đóng gói dữ liệu sạch dạng dict/JSON để JavaScript trên trình duyệt sử dụng."""
    return {
        "expenseCategories": EXPENSE_CATEGORIES,
        "incomeCategories": INCOME_CATEGORIES,
        "chartStats": chart_stats,
        "categoryStats": category_stats,
        "transactions": [
            {
                "id": tx["id"],
                "date": tx["date"],
                "title": tx["title"],
                "note": tx["note"] or "",
                "category": tx["category"],
                "type": tx["type"],
                "amount_vnd": format_vnd(tx["amount"]),
                "receipt_image": tx["receipt_image"] or "",
            }
            for tx in transactions
        ],
    }
