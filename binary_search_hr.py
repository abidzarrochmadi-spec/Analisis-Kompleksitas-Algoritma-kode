"""Tugas Besar: Binary Search pada data karyawan (SDM & HR Analytics).

Cara pakai:  python binary_search_hr.py [nama_file.csv]
"""
import sys
import time
from pathlib import Path

import pandas as pd

# Nama kolom bisa berbeda antar versi dataset
KANDIDAT = {
    "Jam kerja bulanan": ["average_montly_hours", "average_monthly_hours"],
    "Lama bekerja (tahun)": ["time_spend_company", "time_spent_company"],
}


def lower_bound(data, target):
    """Indeks pertama dengan nilai >= target. O(log n)."""
    kiri, kanan = 0, len(data)
    while kiri < kanan:
        tengah = (kiri + kanan) // 2
        if data[tengah] < target:
            kiri = tengah + 1
        else:
            kanan = tengah
    return kiri


def upper_bound(data, target):
    """Indeks pertama dengan nilai > target. O(log n)."""
    kiri, kanan = 0, len(data)
    while kiri < kanan:
        tengah = (kiri + kanan) // 2
        if data[tengah] <= target:
            kiri = tengah + 1
        else:
            kanan = tengah
    return kiri


def linear_search(data, bawah, atas):
    """Pembanding: periksa semua data satu per satu. O(n)."""
    return [i for i, nilai in enumerate(data) if bawah <= nilai <= atas]


def cari_kolom(df, kandidat):
    peta = {k.strip().lower(): k for k in df.columns}
    for nama in kandidat:
        if nama in peta:
            return peta[nama]
    return None


def ukur(fungsi, ulang):
    """Rata-rata waktu eksekusi dalam mikrodetik."""
    mulai = time.perf_counter()
    for _ in range(ulang):
        fungsi()
    return (time.perf_counter() - mulai) / ulang * 1_000_000


def baca_angka(pesan):
    while True:
        try:
            return float(input(pesan))
        except ValueError:
            print("Masukkan angka.")


def main():
    # Tanpa argumen: baca Employee_HR.csv di folder yang sama dengan program
    lokasi = Path(__file__).parent / "Employee_HR.csv"
    if len(sys.argv) > 1:
        lokasi = Path(sys.argv[1])
    if not lokasi.exists():
        sys.exit(f"File tidak ditemukan: {lokasi}")
    df = pd.read_csv(lokasi)

    tersedia = []
    for label, kandidat in KANDIDAT.items():
        kolom = cari_kolom(df, kandidat)
        if kolom:
            tersedia.append((label, kolom))
    if not tersedia:
        sys.exit(f"Kolom tidak ditemukan. Kolom di file: {list(df.columns)}")

    # Urutkan sekali per kolom: O(n log n)
    terurut = {}
    for _, kolom in tersedia:
        urut = df.dropna(subset=[kolom]).sort_values(kolom, kind="stable")
        terurut[kolom] = (urut, urut[kolom].tolist())

    while True:
        print(f"\n=== PENCARIAN KARYAWAN ({len(df)} data) ===")
        for no, (label, _) in enumerate(tersedia, 1):
            print(f"{no}. Cari berdasarkan {label}")
        print("0. Keluar")
        pilih = input("Pilih: ").strip()
        if pilih == "0":
            break
        if pilih not in [str(i) for i in range(1, len(tersedia) + 1)]:
            print("Pilihan tidak ada.")
            continue

        label, kolom = tersedia[int(pilih) - 1]
        urut, nilai = terurut[kolom]
        print("Untuk mencari satu nilai, isi batas bawah = batas atas.")
        bawah = baca_angka("Batas bawah: ")
        atas = baca_angka("Batas atas : ")
        if bawah > atas:
            print("Batas bawah tidak boleh lebih besar dari batas atas.")
            continue

        awal = lower_bound(nilai, bawah)
        akhir = upper_bound(nilai, atas)
        hasil = urut.iloc[awal:akhir]

        print(f"\nDitemukan {len(hasil)} karyawan.")
        if len(hasil):
            print(hasil.head(10).to_string())
            if len(hasil) > 10:
                print("... (hanya 10 baris pertama yang ditampilkan)")

        t_biner = ukur(lambda: (lower_bound(nilai, bawah),
                                upper_bound(nilai, atas)), 1000)
        t_linear = ukur(lambda: linear_search(nilai, bawah, atas), 20)
        print(f"\nBinary Search: {t_biner:.2f} mikrodetik")
        print(f"Linear Search: {t_linear:.2f} mikrodetik")
        cocok = len(linear_search(nilai, bawah, atas)) == len(hasil)
        print("Jumlah hasil kedua metode sama:", "YA" if cocok else "TIDAK")


if __name__ == "__main__":
    main()