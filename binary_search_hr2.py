"""
TUGAS BESAR AKA
Implementasi dan Analisis Binary Search pada Employee HR Dataset

Cara menjalankan:
    python binary_search_hr.py
Dataset:
    File CSV dari Kaggle, misalnya HR_comma_sep.csv

Program menggunakan pustaka standar Python (tidak perlu install pandas).
"""

import csv
import os
import time
from typing import Dict, List, Tuple, Optional

# Nama kolom yang mungkin digunakan oleh dataset HR.
FIELD_ALIASES = {
    "average_montly_hours": [
        "average_montly_hours",
        "average_monthly_hours",
        "average monthly hours",
    ],
    "time_spend_company": [
        "time_spend_company",
        "time_spent_company",
        "time spend company",
    ],
}


def normalize_name(name: str) -> str:
    """Normalisasi nama kolom agar variasi spasi/huruf besar bisa dikenali."""
    return name.strip().lower().replace("-", "_")


def load_csv(path: str) -> List[Dict[str, str]]:
    """Membaca CSV dan mengembalikan daftar baris sebagai dictionary."""
    if not os.path.isfile(path):
        raise FileNotFoundError(f"File tidak ditemukan: {path}")

    with open(path, "r", newline="", encoding="utf-8-sig") as file:
        sample = file.read(4096)
        file.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
        except csv.Error:
            dialect = csv.excel

        reader = csv.DictReader(file, dialect=dialect)
        if not reader.fieldnames:
            raise ValueError("CSV tidak memiliki header kolom.")

        rows = list(reader)

    if not rows:
        raise ValueError("Dataset kosong.")
    return rows


def find_real_column(rows: List[Dict[str, str]], logical_name: str) -> Optional[str]:
    """Mencari nama kolom yang cocok dengan salah satu alias."""
    available = {normalize_name(c): c for c in rows[0].keys() if c}
    for alias in FIELD_ALIASES[logical_name]:
        key = normalize_name(alias)
        if key in available:
            return available[key]
    return None


def numeric_value(row: Dict[str, str], column: str) -> Optional[float]:
    """Mengubah nilai kolom menjadi angka; nilai kosong/tidak valid dilewati."""
    try:
        return float(str(row.get(column, "")).strip())
    except (TypeError, ValueError):
        return None


def prepare_data(
    rows: List[Dict[str, str]], column: str
) -> List[Tuple[float, Dict[str, str]]]:
    """Menyaring nilai numerik dan mengurutkan data berdasarkan kolom."""
    prepared = []
    for row in rows:
        value = numeric_value(row, column)
        if value is not None:
            prepared.append((value, row))
    prepared.sort(key=lambda item: item[0])
    return prepared


def binary_search_all(
    data: List[Tuple[float, Dict[str, str]]], target: float
) -> Tuple[List[Dict[str, str]], int]:
    """
    Mencari semua baris dengan nilai target menggunakan Binary Search.
    Dua pencarian batas (lower bound dan upper bound) menangani nilai duplikat.
    comparisons menghitung perbandingan nilai elemen dengan target.
    """
    comparisons = 0
    n = len(data)

    # Temukan indeks pertama yang nilainya >= target.
    left, right = 0, n
    while left < right:
        mid = (left + right) // 2
        comparisons += 1
        if data[mid][0] < target:
            left = mid + 1
        else:
            right = mid
    first = left

    # Jika target tidak ada, berhenti.
    if first == n:
        return [], comparisons

    comparisons += 1
    if data[first][0] != target:
        return [], comparisons

    # Temukan indeks pertama yang nilainya > target.
    left, right = first, n
    while left < right:
        mid = (left + right) // 2
        comparisons += 1
        if data[mid][0] <= target:
            left = mid + 1
        else:
            right = mid
    after_last = left

    matches = [data[i][1] for i in range(first, after_last)]
    return matches, comparisons


def linear_search_all(
    rows: List[Dict[str, str]], column: str, target: float
) -> Tuple[List[Dict[str, str]], int]:
    """Mencari semua baris secara berurutan tanpa mensyaratkan data terurut."""
    matches = []
    comparisons = 0
    for row in rows:
        value = numeric_value(row, column)
        if value is None:
            continue
        comparisons += 1
        if value == target:
            matches.append(row)
    return matches, comparisons


def show_matches(matches: List[Dict[str, str]], limit: int = 10) -> None:
    """Menampilkan maksimal 10 hasil agar layar tidak terlalu panjang."""
    if not matches:
        print("Tidak ada karyawan dengan nilai tersebut.")
        return

    print(f"\nJumlah karyawan ditemukan: {len(matches)}")
    for index, row in enumerate(matches[:limit], start=1):
        print(f"{index}. {row}")
    if len(matches) > limit:
        print(f"... dan {len(matches) - limit} data lainnya.")


def choose_column(rows: List[Dict[str, str]]) -> Tuple[str, str]:
    """Meminta pengguna memilih atribut yang tersedia pada CSV."""
    options = [
        ("average_montly_hours", "Rata-rata jam kerja bulanan"),
        ("time_spend_company", "Lama bekerja di perusahaan"),
    ]

    available = []
    print("\nPilih atribut pencarian:")
    for logical, description in options:
        real = find_real_column(rows, logical)
        if real:
            available.append((real, description))
            print(f"{len(available)}. {description} (kolom: {real})")

    if not available:
        raise ValueError(
            "Kolom average_montly_hours/average_monthly_hours atau "
            "time_spend_company tidak ditemukan pada CSV."
        )

    while True:
        choice = input("Masukkan pilihan: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(available):
            return available[int(choice) - 1]
        print("Pilihan tidak valid.")


def run_search(rows: List[Dict[str, str]]) -> None:
    """Menjalankan pencarian dan membandingkan kedua algoritma."""
    column, description = choose_column(rows)
    data = prepare_data(rows, column)

    print(f"\nAtribut: {description}")
    print(f"Jumlah data valid: {len(data)}")
    raw_target = input("Masukkan nilai yang ingin dicari: ").strip()

    try:
        target = float(raw_target)
    except ValueError:
        print("Target harus berupa angka.")
        return

    # Pengukuran hanya mencakup proses pencarian, bukan pembacaan/pengurutan.
    start = time.perf_counter()
    binary_matches, binary_comparisons = binary_search_all(data, target)
    binary_time = time.perf_counter() - start

    start = time.perf_counter()
    linear_matches, linear_comparisons = linear_search_all(rows, column, target)
    linear_time = time.perf_counter() - start

    print("\n=== HASIL BINARY SEARCH ===")
    show_matches(binary_matches)
    print(f"Jumlah perbandingan: {binary_comparisons}")
    print(f"Waktu pencarian: {binary_time:.9f} detik")

    print("\n=== HASIL LINEAR SEARCH ===")
    print(f"Jumlah data ditemukan: {len(linear_matches)}")
    print(f"Jumlah perbandingan: {linear_comparisons}")
    print(f"Waktu pencarian: {linear_time:.9f} detik")

    print("\n=== PEMBANDINGAN ===")
    print("Hasil kedua algoritma sama:",
          len(binary_matches) == len(linear_matches))
    print("Catatan: Binary Search memakai data yang sudah diurutkan.")
    print("Waktu pengurutan tidak termasuk waktu pencarian di atas.")


def run_experiment(rows: List[Dict[str, str]]) -> None:
    """Menguji jumlah perbandingan pada beberapa ukuran data."""
    column, description = choose_column(rows)
    valid_rows = [
        row for row in rows if numeric_value(row, column) is not None
    ]

    print(f"\nEksperimen atribut: {description}")
    print("Ukuran data | Perbandingan Binary Search | Perbandingan Linear Search")
    print("-" * 72)

    sizes = [100, 500, 1000, 5000, 10000, len(valid_rows)]
    tested = sorted(set(size for size in sizes if size <= len(valid_rows)))

    for size in tested:
        subset = valid_rows[:size]
        sorted_data = prepare_data(subset, column)

        # Gunakan nilai tengah dari data terurut sebagai target eksperimen.
        target = sorted_data[len(sorted_data) // 2][0]

        _, binary_count = binary_search_all(sorted_data, target)
        _, linear_count = linear_search_all(subset, column, target)

        print(f"{size:11d} | {binary_count:26d} | {linear_count:27d}")

    print("\nCatatan:")
    print("- Jumlah perbandingan adalah ukuran operasi dasar yang lebih stabil.")
    print("- Hasil waktu eksekusi dapat berubah karena kondisi komputer.")
    print("- Pengurutan data adalah tahap persiapan dengan biaya O(n log n).")


def main() -> None:
    print("=" * 60)
    print("BINARY SEARCH PADA EMPLOYEE HR DATASET")
    print("Mata Kuliah: Analisis Kompleksitas Algoritma")
    print("=" * 60)

    path = input("Masukkan nama/lokasi file CSV (contoh: HR_comma_sep.csv): ").strip()
    try:
        rows = load_csv(path)
    except (OSError, ValueError, csv.Error) as error:
        print(f"Gagal membaca dataset: {error}")
        return

    print(f"\nDataset berhasil dibaca: {len(rows)} baris.")
    print("Kolom tersedia:", ", ".join(rows[0].keys()))

    while True:
        print("\nMENU")
        print("1. Cari karyawan dan bandingkan algoritma")
        print("2. Eksperimen jumlah perbandingan")
        print("3. Keluar")
        choice = input("Pilih menu: ").strip()

        if choice == "1":
            try:
                run_search(rows)
            except ValueError as error:
                print(f"Kesalahan: {error}")
        elif choice == "2":
            try:
                run_experiment(rows)
            except ValueError as error:
                print(f"Kesalahan: {error}")
        elif choice == "3":
            print("Program selesai. Terima kasih.")
            break
        else:
            print("Pilihan tidak valid.")


if __name__ == "__main__":
    main()
