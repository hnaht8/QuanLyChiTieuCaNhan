"""Các đường dẫn (route) chính cho Trang chủ, Thêm, Sửa, Xóa, Ngân sách và Xuất CSV."""

import csv
import io
from datetime import date
from flask import Response, flash, jsonify, redirect, render_template, request, session, url_for
from auth import login_required
from database import get_db_connection
from seed_data import ALL_CATEGORIES, EXPENSE_CATEGORIES, INCOME_CATEGORIES
from services import (
    build_app_payload,
    format_vnd,
    get_budget_status,
    get_category_stats,
    get_chart_data,
    get_filtered_transactions,
    get_month_comparison,
    get_summary,
    save_receipt_image,
)


def register_transaction_routes(app):
    """Đăng ký toàn bộ đường dẫn quản lý thu/chi vào ứng dụng Flask."""

    @app.route("/")
    @login_required
    def index():
        """
        - Nhận vào: Bộ lọc trên URL (month, type, category, q) của user đang đăng nhập.
        - Xử lý: Gọi các hàm trong services.py để lấy giao dịch, KPI, ngân sách và biểu đồ.
        - Trả về: Trang giao diện chính (index.html).
        """
        user_id = session["user_id"]
        selected_month = request.args.get("month", "")
        selected_type = request.args.get("type", "all")
        selected_category = request.args.get("category", "all")
        search_query = request.args.get("q", "").strip()

        conn = get_db_connection()
        transactions = get_filtered_transactions(
            conn, user_id, selected_month, selected_type, selected_category, search_query
        )
        summary = get_summary(conn, user_id, selected_month)
        budget = get_budget_status(conn, user_id, selected_month)
        category_stats = get_category_stats(conn, user_id, selected_month)
        chart_stats, chart_title = get_chart_data(conn, user_id, selected_month)
        comparison = get_month_comparison(conn, user_id, selected_month)
        conn.close()

        app_payload = build_app_payload(transactions, chart_stats, category_stats)

        return render_template(
            "index.html",
            transactions=transactions,
            app_payload=app_payload,
            total_income=summary["total_income"],
            total_expense=summary["total_expense"],
            income_count=summary["income_count"],
            expense_count=summary["expense_count"],
            balance=summary["balance"],
            monthly_budget=budget["monthly_budget"],
            budget_month=budget["budget_month"],
            budget_month_expense=budget["budget_month_expense"],
            budget_percent=budget["budget_percent"],
            comparison=comparison,
            category_stats=category_stats,
            chart_stats=chart_stats,
            chart_title=chart_title,
            expense_categories=EXPENSE_CATEGORIES,
            income_categories=INCOME_CATEGORIES,
            all_categories=ALL_CATEGORIES,
            today=date.today().isoformat(),
            selected_month=selected_month,
            selected_type=selected_type,
            selected_category=selected_category,
            search_query=search_query,
            current_user=session.get("full_name", "Sinh viên"),
        )

    @app.route("/api/transactions")
    @login_required
    def api_transactions():
        """
        - Nhận vào: Bộ lọc từ JavaScript (month, type, category, q).
        - Xử lý: Lấy giao dịch + tính lại KPI, ngân sách, biểu đồ theo đúng bộ lọc.
        - Trả về: JSON đầy đủ để trang web cập nhật đồng bộ không cần tải lại trang.
        """
        user_id = session["user_id"]
        selected_month = request.args.get("month", "")
        selected_type = request.args.get("type", "all")
        selected_category = request.args.get("category", "all")
        search_query = request.args.get("q", "").strip()

        conn = get_db_connection()
        rows = get_filtered_transactions(
            conn, user_id, selected_month, selected_type, selected_category, search_query
        )
        summary = get_summary(conn, user_id, selected_month)
        budget = get_budget_status(conn, user_id, selected_month)
        category_stats = get_category_stats(conn, user_id, selected_month)
        chart_stats, chart_title = get_chart_data(conn, user_id, selected_month)
        comparison = get_month_comparison(conn, user_id, selected_month)
        conn.close()

        items = [
            {
                "id": r["id"],
                "date": r["date"],
                "title": r["title"],
                "note": r["note"] or "",
                "category": r["category"],
                "type": r["type"],
                "amount": r["amount"],
                "amount_vnd": format_vnd(r["amount"]),
                "receipt_image": r["receipt_image"] or "",
            }
            for r in rows
        ]
        return jsonify({
            "count": len(items),
            "transactions": items,
            "summary": {
                **summary,
                "total_income_vnd": format_vnd(summary["total_income"]),
                "total_expense_vnd": format_vnd(summary["total_expense"]),
                "balance_vnd": format_vnd(summary["balance"]),
            },
            "budget": {
                **budget,
                "monthly_budget_vnd": format_vnd(budget["monthly_budget"]),
                "budget_month_expense_vnd": format_vnd(budget["budget_month_expense"]),
            },
            "category_stats": [
                {**c, "total_vnd": format_vnd(c["total"])} for c in category_stats
            ],
            "chart_stats": chart_stats,
            "chart_title": chart_title,
            "comparison": comparison,
        })

    @app.route("/add", methods=["POST"])
    @login_required
    def add_transaction():
        """
        - Nhận vào: Form thêm giao dịch (title, amount, type, category, date, note).
        - Xử lý: Kiểm tra dữ liệu hợp lệ -> lưu dòng mới vào bảng transactions.
        - Trả về: Chuyển hướng về trang chủ (/).
        """
        user_id = session["user_id"]
        title = request.form.get("title", "").strip()
        amount_raw = request.form.get("amount", "").strip()
        tx_type = request.form.get("type", "expense")
        category = request.form.get("category", "Khác")
        tx_date = request.form.get("date", date.today().isoformat())
        note = request.form.get("note", "").strip()

        if not title:
            flash("Vui lòng nhập nội dung giao dịch.", "error")
            return redirect(url_for("index"))

        try:
            amount = int(amount_raw)
            if amount <= 0:
                raise ValueError
        except ValueError:
            flash("Số tiền phải là số nguyên dương.", "error")
            return redirect(url_for("index"))

        if tx_type not in ("expense", "income"):
            tx_type = "expense"

        try:
            receipt_image = save_receipt_image(request.files.get("receipt_image"))
        except ValueError as exc:
            flash(str(exc), "error")
            return redirect(url_for("index"))

        conn = get_db_connection()
        conn.execute(
            """
            INSERT INTO transactions (user_id, title, amount, type, category, date, note, receipt_image)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (user_id, title, amount, tx_type, category, tx_date, note, receipt_image),
        )
        conn.commit()
        conn.close()

        flash("Đã thêm giao dịch thành công!", "success")
        return redirect(url_for("index"))

    @app.route("/edit/<int:tx_id>", methods=["GET", "POST"])
    @login_required
    def edit_transaction(tx_id):
        """
        - GET: Lấy giao dịch cũ theo (tx_id, user_id) và mở trang sửa (edit.html).
        - POST: Kiểm tra dữ liệu mới -> cập nhật vào SQLite -> quay về trang chủ (/).
        """
        user_id = session["user_id"]
        conn = get_db_connection()
        tx = conn.execute(
            "SELECT * FROM transactions WHERE id = ? AND user_id = ?",
            (tx_id, user_id),
        ).fetchone()

        if tx is None:
            conn.close()
            flash("Không tìm thấy giao dịch cần sửa.", "error")
            return redirect(url_for("index"))

        if request.method == "POST":
            title = request.form.get("title", "").strip()
            amount_raw = request.form.get("amount", "").strip()
            tx_type = request.form.get("type", "expense")
            category = request.form.get("category", "Khác")
            tx_date = request.form.get("date", tx["date"])
            note = request.form.get("note", "").strip()

            if not title:
                conn.close()
                flash("Nội dung không được để trống.", "error")
                return redirect(url_for("edit_transaction", tx_id=tx_id))

            try:
                amount = int(amount_raw)
                if amount <= 0:
                    raise ValueError
            except ValueError:
                conn.close()
                flash("Số tiền phải là số nguyên dương.", "error")
                return redirect(url_for("edit_transaction", tx_id=tx_id))

            try:
                new_receipt = save_receipt_image(request.files.get("receipt_image"))
            except ValueError as exc:
                conn.close()
                flash(str(exc), "error")
                return redirect(url_for("edit_transaction", tx_id=tx_id))
            receipt_image = new_receipt if new_receipt else (tx["receipt_image"] or "")

            conn.execute(
                """
                UPDATE transactions
                SET title = ?, amount = ?, type = ?, category = ?, date = ?, note = ?, receipt_image = ?
                WHERE id = ? AND user_id = ?
                """,
                (title, amount, tx_type, category, tx_date, note, receipt_image, tx_id, user_id),
            )
            conn.commit()
            conn.close()
            flash("Đã cập nhật giao dịch!", "success")
            return redirect(url_for("index"))

        conn.close()
        return render_template("edit.html", tx=tx, categories=ALL_CATEGORIES)

    @app.route("/delete/<int:tx_id>", methods=["POST"])
    @login_required
    def delete_transaction(tx_id):
        """
        - Nhận vào: Mã giao dịch tx_id cần xóa.
        - Xử lý: Xóa đúng giao dịch của user hiện tại (id = ? AND user_id = ?).
        - Trả về: Chuyển hướng về trang chủ (/).
        """
        user_id = session["user_id"]
        conn = get_db_connection()
        conn.execute(
            "DELETE FROM transactions WHERE id = ? AND user_id = ?",
            (tx_id, user_id),
        )
        conn.commit()
        conn.close()
        flash("Đã xóa giao dịch.", "success")
        return redirect(url_for("index"))

    @app.route("/budget", methods=["POST"])
    @login_required
    def update_budget():
        """
        - Nhận vào: Số tiền hạn mức tháng mới từ form.
        - Xử lý: Lưu vào bảng settings cho user hiện tại.
        - Trả về: Chuyển hướng về trang chủ (/).
        """
        user_id = session["user_id"]
        budget_raw = request.form.get("monthly_budget", "").strip()
        try:
            budget = int(budget_raw)
            if budget <= 0:
                raise ValueError
        except ValueError:
            flash("Ngân sách phải là số nguyên dương.", "error")
            return redirect(url_for("index"))

        conn = get_db_connection()
        conn.execute(
            "INSERT OR REPLACE INTO settings (user_id, key, value) VALUES (?, 'monthly_budget', ?)",
            (user_id, str(budget)),
        )
        conn.commit()
        conn.close()

        flash("Đã cập nhật hạn mức ngân sách tháng!", "success")
        return redirect(url_for("index"))

    @app.route("/export")
    @login_required
    def export_csv():
        """
        - Nhận vào: Bộ lọc hiện tại trên URL.
        - Xử lý: Đọc danh sách giao dịch khớp bộ lọc và ghi thành nội dung CSV (UTF-8).
        - Trả về: File chi_tieu_ca_nhan.csv để trình duyệt tải xuống.
        """
        user_id = session["user_id"]
        selected_month = request.args.get("month", "")
        selected_type = request.args.get("type", "all")
        selected_category = request.args.get("category", "all")
        search_query = request.args.get("q", "").strip()

        conn = get_db_connection()
        rows = get_filtered_transactions(
            conn, user_id, selected_month, selected_type, selected_category, search_query
        )
        conn.close()

        output = io.StringIO()
        output.write("\ufeff")  # BOM UTF-8 để Excel mở tiếng Việt không bị lỗi font
        writer = csv.writer(output)
        writer.writerow(["Ngày", "Loại", "Danh mục", "Nội dung", "Số tiền (VNĐ)", "Ghi chú"])
        for r in rows:
            loai = "Thu nhập" if r["type"] == "income" else "Chi tiêu"
            writer.writerow([r["date"], loai, r["category"], r["title"], r["amount"], r["note"]])

        return Response(
            output.getvalue(),
            mimetype="text/csv; charset=utf-8",
            headers={"Content-Disposition": "attachment; filename=chi_tieu_ca_nhan.csv"},
        )

    @app.route("/import", methods=["POST"])
    @login_required
    def import_csv():
        """
        - Nhận vào: File CSV tải lên (cùng cấu trúc với file Xuất CSV).
        - Xử lý: Đọc từng dòng, bỏ qua dòng tiêu đề/lỗi, thêm các dòng hợp lệ vào SQLite.
        - Trả về: Chuyển hướng về trang chủ (/) và thông báo số dòng đã nhập.
        """
        file = request.files.get("csv_file")
        if not file or not file.filename.lower().endswith(".csv"):
            flash("Vui lòng chọn file định dạng .csv hợp lệ.", "error")
            return redirect(url_for("index"))

        try:
            text = file.read().decode("utf-8-sig")
        except UnicodeDecodeError:
            flash("File CSV phải được lưu theo bảng mã UTF-8.", "error")
            return redirect(url_for("index"))

        reader = csv.reader(io.StringIO(text))
        user_id = session["user_id"]
        rows_to_insert = []

        for row in reader:
            if len(row) < 5:
                continue
            tx_date = row[0].strip()
            raw_type = row[1].strip().lower()
            category = row[2].strip() or "Khác"
            title = row[3].strip()
            raw_amount = row[4].strip().replace(".", "").replace(",", "")
            note = row[5].strip() if len(row) > 5 else ""

            # Bỏ qua dòng tiêu đề hoặc dòng có số tiền không hợp lệ
            if not title or not raw_amount.isdigit() or int(raw_amount) <= 0:
                continue

            tx_type = "income" if raw_type in ("thu nhập", "income") else "expense"
            rows_to_insert.append(
                (user_id, title, int(raw_amount), tx_type, category, tx_date or date.today().isoformat(), note)
            )

        if not rows_to_insert:
            flash("Không tìm thấy dòng giao dịch hợp lệ nào trong file CSV.", "error")
            return redirect(url_for("index"))

        conn = get_db_connection()
        conn.executemany(
            """
            INSERT INTO transactions (user_id, title, amount, type, category, date, note)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            rows_to_insert,
        )
        conn.commit()
        conn.close()

        flash(f"Đã nhập thành công {len(rows_to_insert)} giao dịch từ file CSV!", "success")
        return redirect(url_for("index"))
