import numpy as np


# ============================================================
#  PEMBUAT MATRIKS TRANSFORMASI
# ============================================================

def matriks_translasi(tx, ty):
    return np.array([
        [1, 0, tx],
        [0, 1, ty],
        [0, 0,  1]
    ], dtype=float)


def matriks_dilatasi(k):
    return np.array([
        [k, 0, 0],
        [0, k, 0],
        [0, 0, 1]
    ], dtype=float)


def matriks_refleksi(sumbu):
    """
    sumbu: 'x'   -> refleksi terhadap sumbu-X
           'y'   -> refleksi terhadap sumbu-Y
           'xy'  -> refleksi terhadap garis y = x
    """
    if sumbu == 'x':
        return np.array([
            [ 1,  0, 0],
            [ 0, -1, 0],
            [ 0,  0, 1]
        ], dtype=float)
    elif sumbu == 'y':
        return np.array([
            [-1,  0, 0],
            [ 0,  1, 0],
            [ 0,  0, 1]
        ], dtype=float)
    elif sumbu == 'xy':
        return np.array([
            [0, 1, 0],
            [1, 0, 0],
            [0, 0, 1]
        ], dtype=float)
    else:
        raise ValueError(f"Sumbu refleksi tidak valid: {sumbu}")


# ============================================================
#  PENERAPAN TRANSFORMASI KE TITIK-TITIK
# ============================================================

def terapkan(matriks, points):
    """
    Terapkan matriks transformasi 3x3 ke semua titik.

    points : array shape (N, 2)
    return : array shape (N, 2) hasil transformasi
    """
    N = len(points)
    # Konversi ke koordinat homogen: tambah kolom 1 -> shape (N, 3)
    homogen = np.hstack([points, np.ones((N, 1))])
    # Kalikan: (3x3) @ (3xN) -> transpose dulu, lalu transpose balik
    hasil = (matriks @ homogen.T).T
    # Kembalikan hanya kolom x dan y
    return hasil[:, :2]


# ============================================================
#  KOMPOSISI TRANSFORMASI
# ============================================================

def matriks_komposisi(T1, T2, T3):
    """
    Urutan penerapan: T1 dulu, lalu T2, lalu T3.
    Perkalian matriks: M = T3 @ T2 @ T1
    """
    return T3 @ T2 @ T1


# ============================================================
#  FUNGSI TRANSFORMASI LENGKAP (return matriks + hasil titik)
# ============================================================

def translasi(points, tx, ty):
    M = matriks_translasi(tx, ty)
    return M, terapkan(M, points)


def dilatasi(points, k):
    M = matriks_dilatasi(k)
    return M, terapkan(M, points)


def refleksi(points, sumbu):
    M = matriks_refleksi(sumbu)
    return M, terapkan(M, points)


def komposisi(points, tx, ty, k, sumbu):
    T1 = matriks_translasi(tx, ty)
    T2 = matriks_dilatasi(k)
    T3 = matriks_refleksi(sumbu)
    M  = matriks_komposisi(T1, T2, T3)
    return T1, T2, T3, M, terapkan(M, points)