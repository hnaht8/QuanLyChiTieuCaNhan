# Ví Sinh Viên — Quản Lý Chi Tiêu Cá Nhân (Bản Dễ Hiểu)

Dự án web quản lý thu chi bằng **Python (Flask)** + **SQLite**, được tách nhỏ thành từng file theo đúng chức năng để người mới học Python dễ đọc và dễ theo dõi luồng chạy.

---

## 1. Cấu trúc thư mục (Mỗi file làm đúng 1 việc)

```text
QuanLyChiTieuCaNhan/
├── app.py              # Cửa vào chính: tạo app Flask, gắn route, bật server
├── database.py         # Kết nối SQLite & tạo 3 bảng (users, transactions, settings)
├── seed_data.py        # Dữ liệu danh mục & 6 tháng giao dịch mẫu
├── auth.py             # Đăng nhập (/login), Đăng ký (/register), Đăng xuất (/logout)
├── services.py         # Các hàm tính KPI, ngân sách, lọc dữ liệu, biểu đồ
├── transactions.py     # Trang chủ (/), Thêm (/add), Sửa (/edit), Xóa (/delete), Xuất CSV
├── templates/          # Giao diện HTML (login, register, index, edit)
├── static/style.css    # Giao diện màu sắc, bố cục, Dark Mode
├── chay_web.bat        # File bấm chạy nhanh trên Windows
└── requirements.txt    # Danh sách thư viện cần cài (Flask)
```

---

## 2. Thứ tự chạy từ A–Z

1. Bạn chạy **`chay_web.bat`** (hoặc gõ `python app.py` trong terminal).
2. **`app.py`** tạo ứng dụng Flask, đăng ký các đường dẫn từ **`auth.py`** và **`transactions.py`**, rồi gọi `init_db()` trong **`database.py`** để tạo file `expenses.db` + tài khoản mẫu (`sinhvien` / `123456`).
3. Khi bạn mở `http://127.0.0.1:5000`:
   - Chưa đăng nhập -> `@login_required` trong `auth.py` chuyển bạn sang `/login`.
   - Đăng nhập xong -> `session["user_id"]` ghi nhớ tài khoản của bạn và mở trang chủ `/`.
   - Trang chủ `/` trong `transactions.py` gọi các hàm nhỏ ở `services.py` để lấy số liệu và hiển thị lên `templates/index.html`.
   - Mọi thao tác Thêm / Sửa / Xóa / Đổi ngân sách gửi `POST` về `transactions.py`, lưu vào SQLite rồi quay lại `/` để cập nhật màn hình.
