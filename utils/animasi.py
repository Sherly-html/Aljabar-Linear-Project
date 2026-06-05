import numpy as np
from assets.theme import ANIM_FRAMES


def lerp(start, end, t):
    """
    Interpolasi linear antara start dan end.
    t = 0.0 -> posisi start
    t = 1.0 -> posisi end
    """
    return start + (end - start) * t


def easing(t):
    """
    Ease-in-out: animasi mulai pelan, cepat di tengah, pelan lagi di akhir.
    Membuat gerakan terasa natural, tidak kaku.
    """
    return t * t * (3 - 2 * t)


def buat_frame_animasi(points_awal, points_akhir):
    """
    Hasilkan daftar posisi roket untuk setiap frame animasi.
    Return: list of np.array shape (N, 2), panjang = ANIM_FRAMES + 1
    """
    frames = []
    for i in range(ANIM_FRAMES + 1):
        t_linear = i / ANIM_FRAMES
        t        = easing(t_linear)
        pos      = lerp(points_awal, points_akhir, t)
        frames.append(pos)
    return frames


class AnimasiController:
    """
    Mengontrol state animasi: apakah sedang berjalan,
    frame mana yang aktif, dan posisi roket saat ini.
    """

    def __init__(self):
        self.frames       = []
        self.frame_aktif  = 0
        self.sedang_jalan = False
        self.on_selesai   = None

    def mulai(self, points_awal, points_akhir, callback_selesai=None):
        self.frames       = buat_frame_animasi(points_awal, points_akhir)
        self.frame_aktif  = 0
        self.sedang_jalan = True
        self.on_selesai   = callback_selesai

    def step(self):
        """
        Maju satu frame. Dipanggil oleh FuncAnimation setiap 16ms.
        Return posisi roket saat ini, atau None jika animasi selesai.
        """
        if not self.sedang_jalan:
            return None

        pos = self.frames[self.frame_aktif]
        self.frame_aktif += 1

        if self.frame_aktif > ANIM_FRAMES:
            self.sedang_jalan = False
            if self.on_selesai:
                self.on_selesai()

        return pos

    def posisi_saat_ini(self):
        if not self.frames:
            return None
        idx = min(self.frame_aktif, ANIM_FRAMES)
        return self.frames[idx]

    def reset(self):
        self.frames       = []
        self.frame_aktif  = 0
        self.sedang_jalan = False
        self.on_selesai   = None