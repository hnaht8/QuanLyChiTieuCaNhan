"""Xử lý Đăng nhập, Đăng ký, Đăng xuất và cổng kiểm tra đăng nhập."""

from functools import wraps
from flask import flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash
from database import get_db_connection


def login_required(view_func):
    """Cổng bảo vệ: kiểm tra người dùng đã đăng nhập chưa trước khi cho mở trang."""
    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            flash("Vui lòng đăng nhập để tiếp tục.", "error")
            return redirect(url_for("login"))
        return view_func(*args, **kwargs)

    return wrapped_view


def register_auth_routes(app):
    """Đăng ký 3 đường dẫn xác thực (/login, /register, /logout) vào ứng dụng Flask."""

    @app.route("/login", methods=["GET", "POST"])
    def login():
        """
        - GET: Hiển thị trang đăng nhập (login.html).
        - POST: Kiểm tra username & mật khẩu -> lưu session -> chuyển về trang chủ.
        """
        if "user_id" in session:
            return redirect(url_for("index"))

        if request.method == "POST":
            username = request.form.get("username", "").strip().lower()
            password = request.form.get("password", "")

            conn = get_db_connection()
            user = conn.execute(
                "SELECT * FROM users WHERE username = ?", (username,)
            ).fetchone()
            conn.close()

            if user is None or not check_password_hash(user["password_hash"], password):
                flash("Tên đăng nhập hoặc mật khẩu không đúng.", "error")
                return redirect(url_for("login"))

            # Lưu thông tin người dùng vào session để ghi nhớ trạng thái đăng nhập
            session.clear()
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["full_name"] = user["full_name"]
            flash(f"Chào mừng {user['full_name']} quay trở lại!", "success")
            return redirect(url_for("index"))

        return render_template("login.html")

    @app.route("/register", methods=["GET", "POST"])
    def register():
        """
        - GET: Hiển thị trang đăng ký (register.html).
        - POST: Kiểm tra dữ liệu hợp lệ -> tạo user mới -> tự đăng nhập -> về trang chủ.
        """
        if "user_id" in session:
            return redirect(url_for("index"))

        if request.method == "POST":
            full_name = request.form.get("full_name", "").strip()
            username = request.form.get("username", "").strip().lower()
            password = request.form.get("password", "")
            confirm = request.form.get("confirm_password", "")

            if not full_name or not username or not password:
                flash("Vui lòng điền đầy đủ thông tin.", "error")
                return redirect(url_for("register"))

            if len(username) < 3 or " " in username:
                flash("Tên đăng nhập phải từ 3 ký tự trở lên và không chứa dấu cách.", "error")
                return redirect(url_for("register"))

            if len(password) < 6:
                flash("Mật khẩu phải có ít nhất 6 ký tự.", "error")
                return redirect(url_for("register"))

            if password != confirm:
                flash("Mật khẩu xác nhận không khớp.", "error")
                return redirect(url_for("register"))

            conn = get_db_connection()
            existing = conn.execute(
                "SELECT id FROM users WHERE username = ?", (username,)
            ).fetchone()
            if existing is not None:
                conn.close()
                flash("Tên đăng nhập này đã có người sử dụng.", "error")
                return redirect(url_for("register"))

            cursor = conn.execute(
                "INSERT INTO users (username, full_name, password_hash) VALUES (?, ?, ?)",
                (username, full_name, generate_password_hash(password)),
            )
            new_user_id = cursor.lastrowid
            conn.execute(
                "INSERT INTO settings (user_id, key, value) VALUES (?, 'monthly_budget', '5000000')",
                (new_user_id,),
            )
            conn.commit()
            conn.close()

            session.clear()
            session["user_id"] = new_user_id
            session["username"] = username
            session["full_name"] = full_name
            flash("Đăng ký tài khoản thành công!", "success")
            return redirect(url_for("index"))

        return render_template("register.html")

    @app.route("/logout")
    def logout():
        """Xóa session đăng nhập hiện tại và đưa người dùng về trang /login."""
        session.clear()
        flash("Bạn đã đăng xuất.", "success")
        return redirect(url_for("login"))
