import glob
import os
import shutil
import duckdb
from dotenv import load_dotenv

# 1. LOAD CONFIGURATION
load_dotenv()

folder_excel = os.getenv("FOLDER_EXCEL", "raw_excel_folder")
folder_master_hive = os.getenv("FOLDER_MASTER_HIVE", "parquet_master")
temp_parquet_dir = "temp_parquets"  # Folder sementara untuk cicilan

# Buat folder jika belum ada
os.makedirs(folder_master_hive, exist_ok=True)
os.makedirs(temp_parquet_dir, exist_ok=True)

con = duckdb.connect()
con.execute("INSTALL spatial; LOAD spatial;")

# files = glob.glob(os.path.join(folder_excel, "*.xlsx"))
files = glob.glob(os.path.join(folder_excel, "**", "*.xlsx"), recursive=True)


print(f"🚀 Mulai memproses {len(files)} file secara bertahap...")

# STEP 1: CICIL EXCEL KE PARQUET (Biar enteng)
for i, file in enumerate(files, 1):
    file_name = os.path.basename(file)
    output_temp = os.path.join(temp_parquet_dir, f"part_{i}.parquet")

    print(f"⏳ [{i}/{len(files)}] Membaca: {file_name}...", end=" ", flush=True)

    try:
        # Kita ubah jadi parquet per file dulu. Ini jauh lebih cepat dibaca DuckDB nanti.
        con.execute(f"""
            COPY (
                SELECT *, 
                       YEAR("Posting Date") as year, 
                       MONTH("Posting Date") as month 
                FROM st_read('{file}', layer='Sheet1')
            ) TO '{output_temp}' (FORMAT PARQUET)
        """)
        print("✅ DONE")
    except Exception as e:
        print(f"❌ ERROR di file ini: {e}")

# STEP 2: GABUNGKAN SEMUA PARQUET KE HIVE (Proses ini bakal kilat)
print("\n📦 Menyusun struktur Hive Partitioning dari file sementara...")
con.execute(f"""
    COPY (
        SELECT * FROM read_parquet('{temp_parquet_dir}/*.parquet', union_by_name=true)
    ) TO '{folder_master_hive}' 
    (FORMAT PARQUET, PARTITION_BY (year, month), OVERWRITE_OR_IGNORE)
""")

# STEP 3: BERSIH-BERSIH
shutil.rmtree(temp_parquet_dir)
print(f"✨ SEMUA BERES! Data rapi di: {folder_master_hive}")

con.close()
