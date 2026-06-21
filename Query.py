import os
import duckdb
import pandas as pd
from dotenv import load_dotenv

# 1. LOAD CONFIGURATION
load_dotenv()

pd.options.display.float_format = lambda x: '{:,.0f}'.format(
    x).replace(',', '.')
# Konfigurasi Path
db_path = os.getenv("DB_PATH", "Local_Data_Lake.db")
master_folder = os.getenv("FOLDER_MASTER_HIVE", "parquet_master")


def rupiah(angka):
    # Menggunakan f-string dengan format ribuan koma, lalu ditukar
    # Ribuan jadi titik, desimal jadi koma
    return f"{angka:,.0f}".replace(",", ".")


# Koneksi ke database permanen
con = duckdb.connect(database=db_path)

# 1. Daftarkan folder Hive sebagai VIEW (Hanya 'link', tidak makan space)
con.execute(f"""
    CREATE OR REPLACE VIEW all_sales AS 
    SELECT * FROM read_parquet('{master_folder}/*/*/*.parquet', hive_partitioning=true)
""")

# Ambil daftar kolom
cols = con.execute("DESCRIBE all_sales").df()['column_name'].tolist()

# Fungsi sederhana untuk cetak menyamping (Grid)
n = 4  # Tampilkan 4 kolom per baris
for i in range(0, len(cols), n):
    print(f"{' | '.join(cols[i:i+n]):<100}")

# 2. Query Example: Aggregate Revenue by Customer Group
query = """
    SELECT
        "Desc. Cust. Grp3",
        SUM("Total Penjualan") FILTER (WHERE year = 2023) AS "Revenue 2023",
        SUM("Total Penjualan") FILTER (WHERE year = 2024) AS "Revenue 2024",
        SUM("Total Penjualan") FILTER (WHERE year = 2025) AS "Revenue 2025",
        SUM("Total Penjualan") FILTER (WHERE year = 2026) AS "Revenue 2026"
    FROM all_sales 
    WHERE year IN (2023, 2024, 2025, 2026) 
    AND "Text Material" LIKE '%KEYWORD%'
    AND month BETWEEN 1 AND 12
    GROUP BY 1
    ORDER BY "Revenue 2025" DESC
"""

df_result = con.execute(query).df()
print(df_result)

con.close()
