from database import init_db
from seed_data import seed
import operations as op


def menu():
    init_db()
    seed()

    while True:
        print("\n================ QUẢN LÝ SIÊU THỊ (SQLITE) ================")
        print("1. Xem danh sách mặt hàng")
        print("2. Thêm mặt hàng mới")
        print("3. Nhập thêm hàng vào kho")
        print("4. Thêm khách hàng mới")
        print("5. Lập hóa đơn bán hàng (Transaction)")
        print("6. Xem chi tiết một hóa đơn (JOIN)")
        print("7. Thống kê: Top mặt hàng bán chạy (GROUP BY + SUM)")
        print("8. Thống kê: Doanh thu theo tháng")
        print("9. Thống kê: Cảnh báo hàng sắp hết")
        print("10. Thống kê: Khách hàng & tổng chi tiêu")
        print("0. Thoát")
        choice = input("Chọn chức năng: ").strip()

        try:
            if choice == "1":
                op.liet_ke_mat_hang()
            elif choice == "2":
                ten = input("Tên mặt hàng: ").strip()
                dvi = input("Đơn vị (Chai/Túi/Hộp...): ").strip()
                gia = float(input("Đơn giá: "))
                ton = int(input("Số lượng tồn ban đầu: "))
                op.them_mat_hang(ten, dvi, gia, ton)
            elif choice == "3":
                ma = int(input("Mã mặt hàng: "))
                sl = int(input("Số lượng nhập thêm: "))
                op.nhap_them_hang(ma, sl)
            elif choice == "4":
                ten = input("Họ tên khách hàng: ").strip()
                sdt = input("Số điện thoại: ").strip()
                op.them_khach_hang(ten, sdt)
            elif choice == "5":
                ma_kh_raw = input("Mã khách hàng (Enter nếu khách lẻ): ").strip()
                ma_kh = int(ma_kh_raw) if ma_kh_raw else None
                n = int(input("Số loại mặt hàng muốn mua: "))
                ds_mua = []
                for _ in range(n):
                    mh = int(input("  - Mã mặt hàng: "))
                    sl = int(input("  - Số lượng: "))
                    ds_mua.append((mh, sl))
                op.lap_hoa_don(ma_kh, ds_mua)
            elif choice == "6":
                ma_hd = int(input("Nhập mã hóa đơn: "))
                op.xem_chi_tiet_hoa_don(ma_hd)
            elif choice == "7":
                op.top_mat_hang_ban_chay()
            elif choice == "8":
                op.doanh_thu_theo_thang()
            elif choice == "9":
                op.canh_bao_hang_sap_het()
            elif choice == "10":
                op.bang_xep_hang_khach_hang()
            elif choice == "0":
                print("Tạm biệt!")
                break
            else:
                print("Lựa chọn không hợp lệ.")
        except ValueError as e:
            print(f"Lỗi dữ liệu nhập: {e}")
        except Exception as e:
            print(f"Lỗi hệ thống/CSDL: {e}")


if __name__ == "__main__":
    menu()