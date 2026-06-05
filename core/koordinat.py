import numpy as np

# Urutan titik: searah jarum jam dari puncak
# Roket menghadap ke ATAS — sumbu simetri di x=3
# Setiap baris = satu titik [x, y]
ROKET_POINTS = np.array([
    [3.0, 10.0],  # P1  - puncak hidung (atas)
    [4.0,  8.0],  # P2  - bahu kanan atas
    [4.0,  3.0],  # P3  - pinggang kanan
    [5.0,  3.0],  # P4  - ujung sirip kanan
    [4.0,  1.0],  # P5  - sirip bawah kanan
    [3.0,  0.0],  # P6  - titik api / ekor (bawah)
    [2.0,  1.0],  # P7  - sirip bawah kiri
    [1.0,  3.0],  # P8  - ujung sirip kiri
    [2.0,  3.0],  # P9  - pinggang kiri
    [2.0,  8.0],  # P10 - bahu kiri atas
], dtype=float)

# Label untuk tabel koordinat di GUI
POINT_LABELS = [f"P{i+1}" for i in range(len(ROKET_POINTS))]

# Nama bagian roket untuk kolom keterangan
POINT_PARTS = [
    "Puncak hidung",
    "Bahu kanan atas",
    "Pinggang kanan",
    "Ujung sirip kanan",
    "Sirip bawah kanan",
    "Titik api / ekor",
    "Sirip bawah kiri",
    "Ujung sirip kiri",
    "Pinggang kiri",
    "Bahu kiri atas",
]

def get_roket():
    """Kembalikan salinan koordinat roket agar data asli tidak berubah."""
    return ROKET_POINTS.copy()

def get_labels():
    return POINT_LABELS.copy()

def get_parts():
    return POINT_PARTS.copy()