"""Dữ liệu danh mục và giao dịch mẫu 6 tháng cho tài khoản demo."""

EXPENSE_CATEGORIES = [
    "Ăn uống",
    "Di chuyển",
    "Học tập",
    "Nhà trọ & Điện nước",
    "Giải trí",
    "Mua sắm",
    "Sức khỏe",
    "Khác",
]

INCOME_CATEGORIES = [
    "Lương",
    "Trợ cấp gia đình",
    "Làm thêm",
    "Học bổng",
    "Thưởng",
    "Khác",
]

ALL_CATEGORIES = EXPENSE_CATEGORIES + [
    c for c in INCOME_CATEGORIES if c not in EXPENSE_CATEGORIES
]

# Dữ liệu mẫu thực tế trong 6 tháng (Tháng 07/2026 -> Tháng 12/2026)
SIX_MONTH_SAMPLE_TRANSACTIONS = [
    # --- THÁNG 07/2026 ---
    ("Lương tháng 7", 12000000, "income", "Lương", "2026-07-05", "Lương chính thức"),
    ("Tiền ăn tuần 1 (T7)", 500000, "expense", "Ăn uống", "2026-07-04", "Ăn uống hàng ngày"),
    ("Tiền ăn tuần 2 (T7)", 500000, "expense", "Ăn uống", "2026-07-11", "Ăn uống hàng ngày"),
    ("Tiền xăng tháng 7", 450000, "expense", "Di chuyển", "2026-07-12", "Đổ xăng đi học & làm"),
    ("Nhà trọ & Điện nước T7", 2200000, "expense", "Nhà trọ & Điện nước", "2026-07-15", "Phòng trọ + điện nước"),
    ("Tiền ăn tuần 3 (T7)", 500000, "expense", "Ăn uống", "2026-07-18", "Ăn uống hàng ngày"),
    ("Mua sách chuyên ngành", 600000, "expense", "Học tập", "2026-07-20", "Giáo trình học kỳ mới"),
    ("Tiền ăn tuần 4 (T7)", 500000, "expense", "Ăn uống", "2026-07-25", "Ăn uống hàng ngày"),

    # --- THÁNG 08/2026 ---
    ("Lương tháng 8", 12500000, "income", "Lương", "2026-08-05", "Lương chính thức"),
    ("Tiền ăn tuần 1 (T8)", 550000, "expense", "Ăn uống", "2026-08-03", "Ăn uống & siêu thị"),
    ("Tiền ăn tuần 2 (T8)", 550000, "expense", "Ăn uống", "2026-08-10", "Ăn uống & siêu thị"),
    ("Tiền xăng tháng 8", 500000, "expense", "Di chuyển", "2026-08-12", "Đổ xăng cả tháng"),
    ("Nhà trọ & Điện nước T8", 2100000, "expense", "Nhà trọ & Điện nước", "2026-08-15", "Phòng trọ + điện nước"),
    ("Tiền ăn tuần 3 (T8)", 550000, "expense", "Ăn uống", "2026-08-17", "Ăn uống hàng ngày"),
    ("Xem phim & Cà phê", 400000, "expense", "Giải trí", "2026-08-22", "Đi chơi cuối tuần"),
    ("Tiền ăn tuần 4 (T8)", 550000, "expense", "Ăn uống", "2026-08-24", "Ăn uống hàng ngày"),

    # --- THÁNG 09/2026 ---
    ("Lương tháng 9", 13000000, "income", "Lương", "2026-09-05", "Lương chính thức"),
    ("Học bổng khuyến khích", 2000000, "income", "Học bổng", "2026-09-18", "Học bổng kỳ 1"),
    ("Tiền ăn tuần 1 (T9)", 500000, "expense", "Ăn uống", "2026-09-04", "Ăn uống hàng ngày"),
    ("Tiền ăn tuần 2 (T9)", 500000, "expense", "Ăn uống", "2026-09-11", "Ăn uống hàng ngày"),
    ("Tiền xăng tháng 9", 500000, "expense", "Di chuyển", "2026-09-12", "Đổ xăng cả tháng"),
    ("Nhà trọ & Điện nước T9", 2300000, "expense", "Nhà trọ & Điện nước", "2026-09-15", "Tiền điện điều hòa"),
    ("Khóa học Python Web", 1500000, "expense", "Học tập", "2026-09-16", "Đăng ký khóa học online"),
    ("Tiền ăn tuần 3 (T9)", 500000, "expense", "Ăn uống", "2026-09-19", "Ăn uống hàng ngày"),
    ("Tiền ăn tuần 4 (T9)", 500000, "expense", "Ăn uống", "2026-09-26", "Ăn uống hàng ngày"),

    # --- THÁNG 10/2026 ---
    ("Lương tháng 10", 13000000, "income", "Lương", "2026-10-05", "Lương chính thức"),
    ("Tiền ăn tuần 1 (T10)", 520000, "expense", "Ăn uống", "2026-10-03", "Ăn uống hàng ngày"),
    ("Tiền ăn tuần 2 (T10)", 520000, "expense", "Ăn uống", "2026-10-10", "Ăn uống hàng ngày"),
    ("Tiền xăng tháng 10", 480000, "expense", "Di chuyển", "2026-10-12", "Đổ xăng cả tháng"),
    ("Nhà trọ & Điện nước T10", 2000000, "expense", "Nhà trọ & Điện nước", "2026-10-15", "Phòng trọ + điện nước"),
    ("Tiền ăn tuần 3 (T10)", 520000, "expense", "Ăn uống", "2026-10-17", "Ăn uống hàng ngày"),
    ("Mua áo khoác mùa thu", 750000, "expense", "Mua sắm", "2026-10-20", "Mua sắm cá nhân"),
    ("Khám sức khỏe & Thuốc", 300000, "expense", "Sức khỏe", "2026-10-22", "Vitamin & khám định kỳ"),
    ("Tiền ăn tuần 4 (T10)", 520000, "expense", "Ăn uống", "2026-10-24", "Ăn uống hàng ngày"),

    # --- THÁNG 11/2026 ---
    ("Lương tháng 11", 13500000, "income", "Lương", "2026-11-05", "Lương chính thức"),
    ("Tiền ăn tuần 1 (T11)", 500000, "expense", "Ăn uống", "2026-11-03", "Chi phí ăn uống tuần 1"),
    ("Tiền ăn tuần 2 (T11)", 500000, "expense", "Ăn uống", "2026-11-10", "Chi phí ăn uống tuần 2"),
    ("Tiền xăng tháng 11", 500000, "expense", "Di chuyển", "2026-11-12", "Đổ xăng cả tháng"),
    ("Tiền điện tháng 11", 2000000, "expense", "Nhà trọ & Điện nước", "2026-11-15", "Hóa đơn điện tháng 11"),
    ("Tiền ăn tuần 3 (T11)", 500000, "expense", "Ăn uống", "2026-11-17", "Chi phí ăn uống tuần 3"),
    ("Tiền ăn tuần 4 (T11)", 500000, "expense", "Ăn uống", "2026-11-24", "Chi phí ăn uống tuần 4"),

    # --- THÁNG 12/2026 ---
    ("Lương tháng 12", 13500000, "income", "Lương", "2026-12-01", "Lương chính thức"),
    ("Tiền ăn tuần 1 (T12)", 500000, "expense", "Ăn uống", "2026-12-02", "Ăn uống đầu tháng"),
    ("Tiền xăng tháng 12", 500000, "expense", "Di chuyển", "2026-12-02", "Đổ xăng đầu tháng"),
    ("Tiền điện tháng 12", 2000000, "expense", "Nhà trọ & Điện nước", "2026-12-03", "Hóa đơn điện tháng 12"),
]
