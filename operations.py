from database import get_connection


# --- 1. THAO TÁC MẶT HÀNG & KHÁCH HÀNG ---
def them_mat_hang(ten_hang: str, don_vi: str, don_gia: float, so_luong_ton: int):
    with get_connection() as Ket_noi:
        Ket_noi.execute(
            """
            INSERT INTO mat_hang (ten_hang, don_vi, don_gia, so_luong_ton)
            VALUES (?, ?, ?, ?)
            """,
            (ten_hang, don_vi, don_gia, so_luong_ton),
        )
    print(f"-> Đã thêm mặt hàng: {ten_hang}")


def nhap_them_hang(ma_hang: int, so_luong_nhap: int):
    with get_connection() as Ket_noi:
        But_ghi = Ket_noi.execute(
            """
            UPDATE mat_hang
            SET so_luong_ton = so_luong_ton + ?
            WHERE ma_hang = ?
            """,
            (so_luong_nhap, ma_hang),
        )
        if But_ghi.rowcount == 0:
            print("-> Không tìm thấy mã mặt hàng.")
        else:
            print(f"-> Đã nhập thêm {so_luong_nhap} cho mã hàng #{ma_hang}.")


def them_khach_hang(ho_ten: str, sdt: str):
    with get_connection() as Ket_noi:
        Ket_noi.execute(
            "INSERT INTO khach_hang (ho_ten, sdt) VALUES (?, ?)",
            (ho_ten, sdt),
        )
    print(f"-> Đã thêm khách hàng: {ho_ten} ({sdt})")


def liet_ke_mat_hang():
    with get_connection() as Ket_noi:
        rows = Ket_noi.execute(
            "SELECT ma_hang, ten_hang, don_vi, don_gia, so_luong_ton FROM mat_hang ORDER BY ma_hang"
        ).fetchall()
    print("\n--- DANH SÁCH MẶT HÀNG ---")
    for ma, ten, dvi, gia, ton in rows:
        print(f"#{ma:<3} | {ten:<30} | {dvi:<6} | {gia:>10,.0f}đ | Tồn: {ton}")


# --- 2. LẬP HÓA ĐƠN (CÓ TRANSACTION & TRỪ TỒN KHO) ---
def lap_hoa_don(ma_kh: int | None, danh_sach_mua: list[tuple[int, int]]):
    """
    danh_sach_mua: danh sách các cặp (ma_hang, so_luong)
    """
    if not danh_sach_mua:
        print("-> Hóa đơn trống, hủy thao tác.")
        return

    Ket_noi = get_connection()
    try:
        But_ghi = Ket_noi.cursor()

        # Kiểm tra khách hàng nếu có truyền ma_kh
        if ma_kh is not None:
            kh = But_ghi.execute(
                "SELECT ma_kh, ho_ten FROM khach_hang WHERE ma_kh = ?", (ma_kh,)
            ).fetchone()
            if not kh:
                raise ValueError(f"Không tồn tại khách hàng mã #{ma_kh}")

        # Kiểm tra tồn kho và lấy đơn giá hiện tại
        chi_tiet_hop_le = []
        tong_tien = 0.0

        for ma_hang, so_luong in danh_sach_mua:
            if so_luong <= 0:
                raise ValueError(f"Số lượng mua của hàng #{ma_hang} phải lớn hơn 0.")

            mh = But_ghi.execute(
                "SELECT ten_hang, don_gia, so_luong_ton FROM mat_hang WHERE ma_hang = ?",
                (ma_hang,),
            ).fetchone()
            if not mh:
                raise ValueError(f"Không tồn tại mặt hàng mã #{ma_hang}")

            ten_hang, don_gia, ton_kho = mh
            if so_luong > ton_kho:
                raise ValueError(
                    f"Mặt hàng '{ten_hang}' chỉ còn {ton_kho}, không đủ bán {so_luong}."
                )

            thanh_tien = don_gia * so_luong
            tong_tien += thanh_tien
            chi_tiet_hop_le.append((ma_hang, so_luong, don_gia))

        # Tạo hóa đơn
        But_ghi.execute(
            "INSERT INTO hoa_don (ma_kh, tong_tien) VALUES (?, ?)",
            (ma_kh, tong_tien),
        )
        ma_hd = But_ghi.lastrowid

        # Ghi chi tiết hóa đơn và trừ tồn kho
        for ma_hang, so_luong, don_gia_ban in chi_tiet_hop_le:
            But_ghi.execute(
                """
                INSERT INTO chi_tiet_hoa_don (ma_hd, ma_hang, so_luong, don_gia_ban)
                VALUES (?, ?, ?, ?)
                """,
                (ma_hd, ma_hang, so_luong, don_gia_ban),
            )
            But_ghi.execute(
                """
                UPDATE mat_hang
                SET so_luong_ton = so_luong_ton - ?
                WHERE ma_hang = ?
                """,
                (so_luong, ma_hang),
            )

        # Cộng điểm tích lũy: 10.000đ = 1 điểm
        diem_cong = int(tong_tien // 10000)
        if ma_kh is not None and diem_cong > 0:
            But_ghi.execute(
                """
                UPDATE khach_hang
                SET diem_tich_luy = diem_tich_luy + ?
                WHERE ma_kh = ?
                """,
                (diem_cong, ma_kh),
            )

        Ket_noi.commit()
        print(f"-> Lập hóa đơn #{ma_hd} thành công! Tổng tiền: {tong_tien:,.0f}đ (+{diem_cong} điểm)")

    except Exception as e:
        Ket_noi.rollback()
        print(f"-> Lỗi khi lập hóa đơn, đã ROLLBACK toàn bộ: {e}")
    finally:
        Ket_noi.close()


# --- 3. CÁC CÂU TRUY VẤN THỐNG KÊ ĐỂ DEMO ---
def xem_chi_tiet_hoa_don(ma_hd: int):
    with get_connection() as Ket_noi:
        hd = Ket_noi.execute(
            """
            SELECT hd.ma_hd, hd.ngay_lap, COALESCE(kh.ho_ten, 'Khách vãng lai'), hd.tong_tien
            FROM hoa_don hd
            LEFT JOIN khach_hang kh ON hd.ma_kh = kh.ma_kh
            WHERE hd.ma_hd = ?
            """,
            (ma_hd,),
        ).fetchone()

        if not hd:
            print(f"-> Không tìm thấy hóa đơn #{ma_hd}")
            return

        items = Ket_noi.execute(
            """
            SELECT mh.ten_hang, ct.so_luong, ct.don_gia_ban, (ct.so_luong * ct.don_gia_ban) AS thanh_tien
            FROM chi_tiet_hoa_don ct
            JOIN mat_hang mh ON ct.ma_hang = mh.ma_hang
            WHERE ct.ma_hd = ?
            """,
            (ma_hd,),
        ).fetchall()

    print(f"\n=== HÓA ĐƠN #{hd[0]} ===")
    print(f"Ngày lập: {hd[1]} | Khách hàng: {hd[2]}")
    for ten, sl, gia, tt in items:
        print(f"  - {ten:<28} x{sl:<3} | {gia:>9,.0f}đ | TT: {tt:>10,.0f}đ")
    print(f"TỔNG CỘNG: {hd[3]:,.0f}đ")


def top_mat_hang_ban_chay(limit: int = 5):
    with get_connection() as Ket_noi:
        rows = Ket_noi.execute(
            """
            SELECT mh.ten_hang,
                   COALESCE(SUM(ct.so_luong), 0) AS tong_sl_ban,
                   COALESCE(SUM(ct.so_luong * ct.don_gia_ban), 0) AS doanh_thu_hang
            FROM mat_hang mh
            LEFT JOIN chi_tiet_hoa_don ct ON mh.ma_hang = ct.ma_hang
            GROUP BY mh.ma_hang, mh.ten_hang
            ORDER BY tong_sl_ban DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    print(f"\n--- TOP {limit} MẶT HÀNG BÁN CHẠY ---")
    for idx, (ten, sl, dt) in enumerate(rows, start=1):
        print(f"{idx}. {ten:<28} | Đã bán: {sl:<4} | Doanh thu: {dt:>10,.0f}đ")


def doanh_thu_theo_thang():
    with get_connection() as Ket_noi:
        rows = Ket_noi.execute(
            """
            SELECT substr(ngay_lap, 1, 7) AS thang,
                   COUNT(ma_hd) AS so_hoa_don,
                   SUM(tong_tien) AS doanh_thu
            FROM hoa_don
            GROUP BY thang
            ORDER BY thang DESC
            """
        ).fetchall()

    print("\n--- DOANH THU THEO THÁNG ---")
    for thang, so_hd, dt in rows:
        print(f"Tháng {thang} | Số hóa đơn: {so_hd:<3} | Doanh thu: {dt:>11,.0f}đ")


def canh_bao_hang_sap_het(nguong: int = 10):
    with get_connection() as Ket_noi:
        rows = Ket_noi.execute(
            """
            SELECT ma_hang, ten_hang, so_luong_ton
            FROM mat_hang
            WHERE so_luong_ton <= ?
            ORDER BY so_luong_ton ASC
            """,
            (nguong,),
        ).fetchall()

    print(f"\n--- CẢNH BÁO HÀNG TỒN KHO <= {nguong} ---")
    if not rows:
        print("Không có mặt hàng nào sắp hết.")
    for ma, ten, ton in rows:
        print(f"#{ma:<3} | {ten:<28} | Còn: {ton}")


def bang_xep_hang_khach_hang():
    with get_connection() as Ket_noi:
        rows = Ket_noi.execute(
            """
            SELECT kh.ho_ten,
                   kh.sdt,
                   kh.diem_tich_luy,
                   COUNT(hd.ma_hd) AS so_lan_mua,
                   COALESCE(SUM(hd.tong_tien), 0) AS tong_chi_tieu
            FROM khach_hang kh
            LEFT JOIN hoa_don hd ON kh.ma_kh = hd.ma_kh
            GROUP BY kh.ma_kh, kh.ho_ten, kh.sdt, kh.diem_tich_luy
            ORDER BY tong_chi_tieu DESC
            """
        ).fetchall()

    print("\n--- THỐNG KÊ KHÁCH HÀNG ---")
    for ten, sdt, diem, lan_mua, chi_tieu in rows:
        print(f"{ten:<20} | {sdt:<12} | Điểm: {diem:<3} | Lần mua: {lan_mua:<2} | Chi tiêu: {chi_tieu:>10,.0f}đ")