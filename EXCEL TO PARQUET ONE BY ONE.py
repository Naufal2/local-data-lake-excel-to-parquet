import os
import duckdb
from dotenv import load_dotenv

# 1. LOAD CONFIGURATION
load_dotenv()

file_excel = os.getenv("FILE_EXCEL", "single_excel_file.xlsx")
folder_master_hive = os.getenv("FOLDER_MASTER_HIVE", "parquet_master")

os.makedirs(folder_master_hive, exist_ok=True)

# Gunakan koneksi database (default in-memory)
con = duckdb.connect()
con.execute("INSTALL spatial; LOAD spatial;")

print(f"🚀 Memproses: {os.path.basename(file_excel)}...")

try:
    # 💡 TIPS: Jika error "Too many columns" masih muncul,
    # ganti SELECT * menjadi SELECT "Nama_Kolom1", "Nama_Kolom2", ...

    con.execute(f"""
        COPY (
            SELECT *, 
                   YEAR("Posting Date") as year, 
                   MONTH("Posting Date") as month 
            FROM st_read('{file_excel}', layer='Sheet1')
            WHERE "Posting Date" IS NOT NULL  -- 🛡️ Filter pelindung agar tidak ada year=None
        ) TO '{folder_master_hive}' 
        (FORMAT PARQUET, PARTITION_BY (year, month), OVERWRITE_OR_IGNORE)
    """)

    print(
        f"✨ BERHASIL! File {os.path.basename(file_excel)} sudah masuk ke Hive.")

except Exception as e:
    # Jika masih error "Adding too many columns", ini solusinya:
    if "too many columns" in str(e).lower():
        print("⚠️ Masih terlalu berat. Disarankan untuk membatasi kolom (pilih hanya kolom penting).")
    else:
        print(f"❌ ERROR: {e}")

finally:
    con.close()
