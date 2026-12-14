from database import get_connection, init_db


def seed():
    init_db()
    with get_connection() as Ket_noi:
        But_ghi = Ket_noi.cursor()

        # Tránh chèn trùng nếu chạy seed nhiều lần
        count_kh = But_ghi.execute("SELECT COUNT(*) FROM khach_hang").fetchone()[0]
        if count_kh == 0:
            khach_hang_mau = [
                ("Nguyễn Minh Anh", "0912345678", 25),
                ("Trần Quốc Bảo", "0987654321", 12),
                ("Lê Thu Hà", "0905112233", 40),
                ("Phạm Đức Huy", "0933445566", 5),
            ]
            But_ghi.executemany(
                "INSERT INTO khach_hang (ho_ten, sdt, diem_tich_luy) VALUES (?, ?, ?)",
                khach_hang_mau,
            )

        count_mh = But_ghi.execute("SELECT COUNT(*) FROM mat_hang").fetchone()[0]
        if count_mh == 0:
            mat_hang_mau = [
                ("Gạo ST25 túi 5kg", "Túi", 135000, 30),
                ("Sữa tươi tiệt trùng lốc 4 hộp", "Lốc", 32000, 45),
                ("Dầu ăn thực vật 1L", "Chai", 42000, 8),
                ("Trứng gà sạch vỉ 10 quả", "Vỉ", 28000, 6),
                ("Mì gói thùng 30 gói", "Thùng", 118000, 20),
                ("Nước rửa chén 750ml", "Chai", 26000, 15),
                ("Bánh quy bơ hộp 300g", "Hộp", 48000, 4),
            ]
            But_ghi.executemany(
                """
                INSERT INTO mat_hang (ten_hang, don_vi, don_gia, so_luong_ton)
                VALUES (?, ?, ?, ?)
                """,
                mat_hang_mau,
            )

        count_hd = But_ghi.execute("SELECT COUNT(*) FROM hoa_don").fetchone()[0]
        if count_hd == 0:
            hoa_don_mau = [
                (1, "2026-11-15 09:30:00", 199000),
                (2, "2026-11-20 17:15:00", 126000),
                (None, "2026-12-02 10:05:00", 166000),
                (3, "2026-12-08 18:40:00", 298000),
            ]
            But_ghi.executemany(
                "INSERT INTO hoa_don (ma_kh, ngay_lap, tong_tien) VALUES (?, ?, ?)",
                hoa_don_mau,
            )

            chi_tiet_mau = [
                # Hóa đơn 1 (KH 1): 1 gạo (135k) + 2 sữa (64k) + 1 trứng (28k) -> 199k (giữ mẫu tổng trên)
                (1, 1, 1, 135000),
                (1, 2, 2, 32000),
                # Hóa đơn 2 (KH 2): 3 dầu ăn (126k)
                (2, 3, 3, 42000),
                # Hóa đơn 3 (Khách lẻ): 1 mì thùng (118k) + 1 bánh quy (48k) -> 166k
                (3, 5, 1, 118000),
                (3, 7, 1, 48000),
                # Hóa đơn 4 (KH 3): 2 gạo (270k) + 1 trứng (28k) -> 298k
                (4, 1, 2, 135000),
                (4, 4, 1, 28000),
            ]
            But_ghi.executemany(
                """
                INSERT INTO chi_tiet_hoa_don (ma_hd, ma_hang, so_luong, don_gia_ban)
                VALUES (?, ?, ?, ?)
                """,
                chi_tiet_mau,
            )

    print("Đã nạp dữ liệu mẫu thành công!")

seed()