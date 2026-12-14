import sqlite3


def get_connection():
    Ket_noi = sqlite3.connect("sieu_thi.db")
    Ket_noi.execute("PRAGMA foreign_keys = ON;")
    return Ket_noi

def init_db():
    with get_connection() as Ket_noi:
        But_ghi = Ket_noi.cursor()
        
        But_ghi.executescript("""
        CREATE TABLE IF NOT EXISTS khach_hang (
            ma_kh INTEGER PRIMARY KEY AUTOINCREMENT,
            ho_ten TEXT NOT NULL,
            sdt TEXT UNIQUE NOT NULL,
            diem_tich_luy INTEGER DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS mat_hang (
            ma_hang INTEGER PRIMARY KEY AUTOINCREMENT,
            ten_hang TEXT NOT NULL,
            don_vi TEXT NOT NULL,
            don_gia REAL NOT NULL CHECK(don_gia >= 0),
            so_luong_ton INTEGER NOT NULL CHECK(so_luong_ton >= 0)
        );

        CREATE TABLE IF NOT EXISTS hoa_don (
            ma_hd INTEGER PRIMARY KEY AUTOINCREMENT,
            ma_kh INTEGER,
            ngay_lap TEXT DEFAULT (datetime('now', 'localtime')),
            tong_tien REAL DEFAULT 0,
            FOREIGN KEY (ma_kh) REFERENCES khach_hang(ma_kh) ON DELETE SET NULL
        );

        CREATE TABLE IF NOT EXISTS chi_tiet_hoa_don (
            ma_hd INTEGER NOT NULL,
            ma_hang INTEGER NOT NULL,
            so_luong INTEGER NOT NULL CHECK(so_luong > 0),
            don_gia_ban REAL NOT NULL,
            PRIMARY KEY (ma_hd, ma_hang),
            FOREIGN KEY (ma_hd) REFERENCES hoa_don(ma_hd) ON DELETE CASCADE,
            FOREIGN KEY (ma_hang) REFERENCES mat_hang(ma_hang) ON DELETE RESTRICT
        );
        """)


init_db()
print("Khởi tạo cơ sở dữ liệu siêu thị thành công!")