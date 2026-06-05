import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.animation import FuncAnimation
from matplotlib.patches import Polygon
from assets import theme as th
from core.koordinat import get_roket
from utils.animasi import AnimasiController

# Offset label per titik agar tidak menumpuk [dx, dy] dalam unit koordinat
LABEL_OFFSET = {
    # Offset disesuaikan dengan desain Roket 2D multi-part (sumbu simetri x=3)
    # Format: (geser_x, geser_y) — positif = kanan/atas, negatif = kiri/bawah
    'P1' : ( 0.0,   0.35),   # P1(3,10)  puncak hidung      -> naik
    'P2' : ( 0.38,  0.20),   # P2(4,8)   bahu kanan atas    -> kanan atas
    'P3' : ( 0.36, -0.28),   # P3(4,3)   pinggang kanan     -> kanan bawah (sudut badan-sirip)
    'P4' : ( 0.38,  0.22),   # P4(5,3)   ujung sirip kanan  -> kanan atas
    'P5' : ( 0.36, -0.28),   # P5(4,1)   sirip bawah kanan  -> kanan bawah
    'P6' : ( 0.0,  -0.40),   # P6(3,0)   ekor / api         -> turun
    'P7' : (-0.36, -0.28),   # P7(2,1)   sirip bawah kiri   -> kiri bawah
    'P8' : (-0.38,  0.22),   # P8(1,3)   ujung sirip kiri   -> kiri atas
    'P9' : (-0.36, -0.28),   # P9(2,3)   pinggang kiri      -> kiri bawah (sudut badan-sirip)
    'P10': (-0.40,  0.20),   # P10(2,8)  bahu kiri atas     -> kiri atas
}


class CanvasRoket:

    def __init__(self, parent):
        self.parent       = parent
        self.points_awal  = get_roket()
        self.points_hasil = None
        self.ctrl         = AnimasiController()
        self.anim         = None
        self.on_anim_done = None

        self._setup_figure()
        self._setup_canvas()
        self._bind_mouse()
        self._gambar_roket_awal()

    # ----------------------------------------------------------
    #  SETUP
    # ----------------------------------------------------------

    def _setup_figure(self):
        plt.style.use('dark_background')
        self.fig, self.ax = plt.subplots(figsize=(6, 6))
        self.fig.patch.set_facecolor(th.CANVAS_BG)
        self.ax.set_facecolor(th.CANVAS_BG)
        self._reset_batas_awal()
        self._style_axes()

    def _reset_batas_awal(self):
        self.ax.set_xlim(-5, 12)
        self.ax.set_ylim(-3, 14)

    def _style_axes(self):
        ax = self.ax
        # Gunakan 'box' bukan 'datalim' agar tidak konflik dengan set_xlim/ylim
        ax.set_aspect('equal', adjustable='box')
        ax.grid(True, color=th.GRID_COLOR, linewidth=0.5, linestyle='-')
        ax.axhline(0, color=th.AXIS_COLOR, linewidth=1.2)
        ax.axvline(0, color=th.AXIS_COLOR, linewidth=1.2)
        ax.tick_params(colors=th.TEXT_DIM, labelsize=8)
        ax.set_xlabel('X', color=th.TEXT_SECONDARY, fontsize=10)
        ax.set_ylabel('Y', color=th.TEXT_SECONDARY, fontsize=10)
        for spine in ax.spines.values():
            spine.set_edgecolor(th.BORDER)
        self.fig.tight_layout(pad=1.5)

    def _setup_canvas(self):
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.parent)
        self.canvas.get_tk_widget().pack(fill='both', expand=True)

        self.toolbar = NavigationToolbar2Tk(
            self.canvas, self.parent, pack_toolbar=False
        )
        self.toolbar.config(background=th.BG_PANEL)
        for btn in self.toolbar.winfo_children():
            try:
                btn.config(background=th.BG_PANEL, foreground=th.TEXT_SECONDARY)
            except Exception:
                pass
        self.toolbar.pack(side='bottom', fill='x')
        self.toolbar.update()

    # ----------------------------------------------------------
    #  MOUSE / TOUCHPAD BINDING
    # ----------------------------------------------------------

    def _bind_mouse(self):
        widget = self.canvas.get_tk_widget()
        # Scroll zoom — Windows & Linux
        widget.bind('<MouseWheel>', self._on_scroll)
        # Scroll zoom — Linux (button 4/5)
        widget.bind('<Button-4>', self._on_scroll)
        widget.bind('<Button-5>', self._on_scroll)
        # Drag pan — klik tengah atau klik kanan
        widget.bind('<ButtonPress-2>',   self._on_pan_start)
        widget.bind('<B2-Motion>',       self._on_pan_move)
        widget.bind('<ButtonPress-3>',   self._on_pan_start)
        widget.bind('<B3-Motion>',       self._on_pan_move)

        self._pan_start = None

    def _on_scroll(self, event):
        """Zoom in/out dengan scroll mouse atau touchpad."""
        ax = self.ax
        xlim = ax.get_xlim()
        ylim = ax.get_ylim()

        xdata = ax.transData.inverted().transform((event.x, event.y))[0]
        ydata = ax.transData.inverted().transform((event.x, event.y))[1]

        # delta scroll: positif = zoom in, negatif = zoom out
        if hasattr(event, 'delta') and event.delta != 0:
            faktor = 0.85 if event.delta > 0 else 1.15
        elif event.num == 4:
            faktor = 0.85
        elif event.num == 5:
            faktor = 1.15
        else:
            faktor = 1.0

        # Zoom relatif terhadap posisi kursor
        ax.set_xlim([
            xdata - (xdata - xlim[0]) * faktor,
            xdata + (xlim[1] - xdata) * faktor
        ])
        ax.set_ylim([
            ydata - (ydata - ylim[0]) * faktor,
            ydata + (ylim[1] - ydata) * faktor
        ])
        self.canvas.draw_idle()

    def _on_pan_start(self, event):
        """Simpan posisi awal drag."""
        self._pan_start = (event.x, event.y)
        self._pan_xlim  = self.ax.get_xlim()
        self._pan_ylim  = self.ax.get_ylim()

    def _on_pan_move(self, event):
        """Geser canvas saat drag."""
        if self._pan_start is None:
            return
        ax = self.ax
        dx_px = event.x - self._pan_start[0]
        dy_px = event.y - self._pan_start[1]

        # Konversi pixel ke unit koordinat
        fig_w  = self.fig.get_figwidth()  * self.fig.dpi
        fig_h  = self.fig.get_figheight() * self.fig.dpi
        x_range = self._pan_xlim[1] - self._pan_xlim[0]
        y_range = self._pan_ylim[1] - self._pan_ylim[0]

        dx = -dx_px / fig_w  * x_range
        dy =  dy_px / fig_h  * y_range

        ax.set_xlim(self._pan_xlim[0] + dx, self._pan_xlim[1] + dx)
        ax.set_ylim(self._pan_ylim[0] + dy, self._pan_ylim[1] + dy)
        self.canvas.draw_idle()

    # ----------------------------------------------------------
    #  RESCALE
    # ----------------------------------------------------------

    def rescale(self, points_hasil):
        semua   = np.vstack([self.points_awal, points_hasil])
        x_min   = semua[:, 0].min()
        x_max   = semua[:, 0].max()
        y_min   = semua[:, 1].min()
        y_max   = semua[:, 1].max()

        x_range = max(x_max - x_min, 8)
        y_range = max(y_max - y_min, 8)

        self.ax.set_xlim(x_min - x_range * 0.22, x_max + x_range * 0.22)
        self.ax.set_ylim(y_min - y_range * 0.22, y_max + y_range * 0.22)

    # ----------------------------------------------------------
    #  GAMBAR
    # ----------------------------------------------------------

    def _hex_to_rgba(self, hex_color, alpha):
        hex_color = hex_color.lstrip('#')
        r, g, b   = tuple(int(hex_color[i:i+2], 16) / 255 for i in (0, 2, 4))
        return (r, g, b, alpha)

    def _buat_polygon(self, pts, warna_edge, warna_face=None, alpha=1.0,
                      linestyle='-', linewidth=1.8, zorder=3):
        """Buat satu patch Polygon dengan warna terpisah untuk edge dan fill."""
        if warna_face is None:
            face = self._hex_to_rgba(warna_edge, alpha * 0.18)
        else:
            face = self._hex_to_rgba(warna_face, alpha * 0.55)
        return Polygon(
            pts,
            closed=True,
            fill=True,
            facecolor=face,
            edgecolor=self._hex_to_rgba(warna_edge, alpha),
            linewidth=linewidth,
            linestyle=linestyle,
            zorder=zorder,
        )

    def _gambar_roket_multipart(self, pts, warna, alpha=1.0, linestyle='-', ghost=False):
        """
        Gambar roket dalam 5 bagian visual menggunakan 10 titik yang TIDAK BERUBAH:
          P1 (3,10)  P2 (4,8)   P3 (4,3)   P4 (5,3)   P5 (4,1)
          P6 (3,0)   P7 (2,1)   P8 (1,3)   P9 (2,3)   P10(2,8)

        Bagian:
          1. Badan    : P2, P3, P9, P10  — persegi panjang vertikal
          2. Hidung   : P1, P2, P10      — segitiga atas
          3. Sirip ↗  : P3, P4, P5       — segitiga kanan (sayap)
          4. Sirip ↖  : P9, P8, P7       — segitiga kiri  (sayap)
          5. Api      : P5, P6, P7       — segitiga bawah (oranye)
          6. Jendela  : lingkaran di tengah badan (dekoratif, ikut transformasi)
        """
        # Indeks sesuai ROKET_POINTS (0-based):
        # P1=0, P2=1, P3=2, P4=3, P5=4, P6=5, P7=6, P8=7, P9=8, P10=9
        P1, P2, P3, P4, P5 = pts[0], pts[1], pts[2], pts[3], pts[4]
        P6, P7, P8, P9, P10 = pts[5], pts[6], pts[7], pts[8], pts[9]

        lw = 1.6 if not ghost else 1.2
        ls = linestyle

        if ghost:
            # Ghost: satu outline tipis semua titik, tanpa warna khusus per bagian
            self.ax.add_patch(self._buat_polygon(
                [P1, P2, P3, P4, P5, P6, P7, P8, P9, P10],
                warna, alpha=alpha * 0.45, linestyle='--', linewidth=1.0
            ))
            return

        # --- 1. Badan roket (persegi panjang: P2-P3-P9-P10) ---
        self.ax.add_patch(self._buat_polygon(
            [P2, P3, P9, P10],
            warna_edge=warna,
            warna_face=warna,
            alpha=alpha,
            linestyle=ls,
            linewidth=lw,
            zorder=3,
        ))

        # --- 2. Hidung roket (segitiga: P1-P2-P10) ---
        self.ax.add_patch(self._buat_polygon(
            [P1, P2, P10],
            warna_edge=warna,
            warna_face=warna,
            alpha=alpha,
            linestyle=ls,
            linewidth=lw,
            zorder=4,
        ))

        # --- 3. Sirip kanan (segitiga: P3-P4-P5) ---
        self.ax.add_patch(self._buat_polygon(
            [P3, P4, P5],
            warna_edge=warna,
            warna_face=warna,
            alpha=alpha * 0.85,
            linestyle=ls,
            linewidth=lw,
            zorder=3,
        ))

        # --- 4. Sirip kiri (segitiga: P9-P8-P7) ---
        self.ax.add_patch(self._buat_polygon(
            [P9, P8, P7],
            warna_edge=warna,
            warna_face=warna,
            alpha=alpha * 0.85,
            linestyle=ls,
            linewidth=lw,
            zorder=3,
        ))

        # --- 5. Api / exhaust (segitiga: P5-P6-P7) — selalu oranye ---
        warna_api = th.COLOR_API
        self.ax.add_patch(self._buat_polygon(
            [P5, P6, P7],
            warna_edge=warna_api,
            warna_face=warna_api,
            alpha=alpha * 0.9,
            linestyle=ls,
            linewidth=lw,
            zorder=4,
        ))

        # --- 6. Jendela lingkaran dekoratif (ikut transformasi) ---
        # Titik tengah antara P2/P10 (bahu atas) dan P3/P9 (pinggang) ~ y=5.5
        cx = (P2[0] + P10[0]) / 2.0
        cy = (P2[1] + P9[1]) / 2.0 + (P2[1] - P9[1]) * 0.15
        # Radius ~14% dari lebar badan (jarak P2-P10 horizontal)
        lebar_badan = abs(P2[0] - P10[0])
        radius = max(lebar_badan * 0.30, 0.18)

        jendela = plt.Circle(
            (cx, cy),
            radius,
            fill=True,
            facecolor=self._hex_to_rgba(th.CANVAS_BG, alpha * 0.85),
            edgecolor=self._hex_to_rgba(warna, alpha),
            linewidth=lw + 0.4,
            zorder=5,
        )
        self.ax.add_patch(jendela)

        # Titik pusat jendela
        self.ax.plot(cx, cy, 'o',
                     color=self._hex_to_rgba(warna, alpha * 0.6),
                     markersize=2.5, zorder=6)

    def _buat_polygon_roket(self, points, warna, alpha=1.0, linestyle='-'):
        """Wrapper lama — dipertahankan agar tidak ada yang patah, tidak dipakai visual."""
        return Polygon(
            points,
            closed=True,
            fill=True,
            facecolor=self._hex_to_rgba(warna, alpha * 0.2),
            edgecolor=warna,
            linewidth=2.0,
            linestyle=linestyle,
            zorder=3
        )

    def _gambar_titik(self, points, warna, labels):
        for pt, label in zip(points, labels):
            self.ax.plot(pt[0], pt[1], 'o', color=warna, markersize=5, zorder=5)
            ox, oy = LABEL_OFFSET.get(label, (0.4, 0.4))
            self.ax.annotate(
                label,
                xy=(pt[0], pt[1]),
                xytext=(pt[0] + ox, pt[1] + oy),
                color=warna,
                fontsize=8,
                fontfamily=th.FONT_MONO,
                zorder=6,
                ha='center'
            )

    def _gambar_scene(self, points_gerak=None, tunjuk_hasil=False):
        from core.koordinat import get_labels
        labels = get_labels()

        self.ax.cla()
        self._style_axes()

        if points_gerak is not None or tunjuk_hasil:
            # Ghost: outline roket awal saat ada transformasi
            self._gambar_roket_multipart(
                self.points_awal, th.ROKET_GHOST, alpha=0.5, ghost=True
            )

        if points_gerak is not None:
            t = min(self.ctrl.frame_aktif / th.ANIM_FRAMES, 1.0)
            self._gambar_roket_multipart(
                points_gerak, th.ROKET_HASIL, alpha=t
            )
            self._gambar_titik(points_gerak, th.ROKET_HASIL, labels)
            self._tambah_legend(hanya_awal=False)

        elif tunjuk_hasil and self.points_hasil is not None:
            self._gambar_roket_multipart(
                self.points_hasil, th.ROKET_HASIL
            )
            self._gambar_titik(self.points_hasil, th.ROKET_HASIL, labels)
            self._tambah_legend(hanya_awal=False)

        else:
            self._gambar_roket_multipart(
                self.points_awal, th.ROKET_AWAL
            )
            self._gambar_titik(self.points_awal, th.ROKET_AWAL, labels)
            self._tambah_legend(hanya_awal=True)

        self.canvas.draw()

    def _tambah_legend(self, hanya_awal=False):
        handles = [mpatches.Patch(color=th.ROKET_AWAL, label='Posisi Awal')]
        if not hanya_awal:
            handles.append(
                mpatches.Patch(color=th.ROKET_HASIL, label='Hasil Transformasi')
            )
        self.ax.legend(
            handles=handles,
            loc='upper right',
            facecolor=th.BG_CARD,
            edgecolor=th.BORDER,
            labelcolor=th.TEXT_PRIMARY,
            fontsize=8
        )

    def _gambar_roket_awal(self):
        self._reset_batas_awal()
        self._gambar_scene()

    # ----------------------------------------------------------
    #  ANIMASI
    # ----------------------------------------------------------

    def jalankan_animasi(self, points_hasil, callback_selesai=None):
        if self.ctrl.sedang_jalan:
            return

        self.points_hasil = points_hasil
        self.on_anim_done = callback_selesai

        self.ctrl.mulai(
            self.points_awal,
            points_hasil,
            callback_selesai=self._setelah_animasi
        )

        if self.anim is not None:
            self.anim.event_source.stop()

        self.anim = FuncAnimation(
            self.fig,
            self._update_frame,
            interval=th.ANIM_INTERVAL_MS,
            blit=False,
            repeat=False,
            save_count=th.ANIM_FRAMES + 1,  # fix warning cache
            cache_frame_data=False           # fix warning cache
        )
        self.canvas.draw()

    def _update_frame(self, frame):
        pos = self.ctrl.step()
        if pos is None:
            return
        self._gambar_scene(points_gerak=pos)

    def _setelah_animasi(self):
        self._gambar_scene(tunjuk_hasil=True)
        if self.on_anim_done:
            self.on_anim_done()

    # ----------------------------------------------------------
    #  RESET
    # ----------------------------------------------------------

    def reset(self):
        if self.anim is not None:
            self.anim.event_source.stop()
            self.anim = None
        self.ctrl.reset()
        self.points_hasil = None
        self._gambar_roket_awal()