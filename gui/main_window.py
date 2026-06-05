import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np
from assets import theme as th
from core.koordinat import get_roket
from core.transformasi import (
    translasi, dilatasi, refleksi, komposisi,
    matriks_translasi, matriks_dilatasi, matriks_refleksi
)
from gui.canvas_roket import CanvasRoket
from gui.panel_info import PanelInfo


class MainWindow(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title('Transformasi Geometri — Roket 2D')
        self.configure(bg=th.BG_DARK)
        self.minsize(1100, 680)
        self._center_window(1280, 740)

        self._tombol_list = []
        self._status_var  = tk.StringVar(value='Siap')
        self._aktif_var   = tk.StringVar(value='—')

        self._build_layout()
        self._build_sidebar()
        self._build_canvas()
        self._build_panel_info()
        self._build_statusbar()

    # ----------------------------------------------------------
    #  WINDOW
    # ----------------------------------------------------------

    def _center_window(self, w, h):
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x  = (sw - w) // 2
        y  = (sh - h) // 2
        self.geometry(f'{w}x{h}+{x}+{y}')

    # ----------------------------------------------------------
    #  LAYOUT
    # ----------------------------------------------------------

    def _build_layout(self):
        # Titlebar
        self._titlebar = tk.Frame(self, bg=th.BG_PANEL, height=44)
        self._titlebar.pack(fill='x', side='top')
        self._titlebar.pack_propagate(False)

        tk.Label(
            self._titlebar,
            text='  🚀  Visualisasi Transformasi Geometri — Roket 2D',
            bg=th.BG_PANEL, fg=th.TEXT_SECONDARY,
            font=(th.FONT_FAMILY, 11)
        ).pack(side='left', padx=10, pady=10)

        tk.Frame(self, bg=th.BORDER, height=1).pack(fill='x')

        self._body = tk.Frame(self, bg=th.BG_DARK)
        self._body.pack(fill='both', expand=True)

    # ----------------------------------------------------------
    #  SIDEBAR
    # ----------------------------------------------------------

    def _build_sidebar(self):
        self._sidebar = tk.Frame(
            self._body, bg=th.BG_PANEL, width=th.SIDEBAR_WIDTH
        )
        self._sidebar.pack(side='left', fill='y')
        self._sidebar.pack_propagate(False)

        tk.Frame(self._body, bg=th.BORDER, width=1).pack(side='left', fill='y')

        self._section_transformasi()
        self._divider()
        self._section_parameter()
        self._divider()
        self._section_komposisi()
        self._divider()
        self._section_status()

    def _divider(self):
        tk.Frame(self._sidebar, bg=th.BORDER, height=1).pack(
            fill='x', padx=th.PADDING, pady=6
        )

    def _section_label(self, teks):
        tk.Label(
            self._sidebar, text=teks,
            bg=th.BG_PANEL, fg=th.TEXT_DIM,
            font=(th.FONT_FAMILY, 8), anchor='w'
        ).pack(fill='x', padx=th.PADDING, pady=(10, 4))

    # --- Tombol Transformasi ---

    def _section_transformasi(self):
        self._section_label('TRANSFORMASI')
        self._btn_translasi = self._tombol(
            'Translasi  T₁', th.COLOR_TRANSLASI, self._aksi_translasi
        )
        self._btn_dilatasi = self._tombol(
            'Dilatasi   T₂', th.COLOR_DILATASI, self._aksi_dilatasi
        )
        self._btn_refleksi = self._tombol(
            'Refleksi   T₃', th.COLOR_REFLEKSI, self._aksi_refleksi
        )

    def _tombol(self, teks, warna, command):
        btn = tk.Button(
            self._sidebar,
            text=teks,
            bg=th.BG_CARD,
            fg=warna,
            activebackground=th.BG_INPUT,
            activeforeground=warna,
            font=(th.FONT_FAMILY, 10, 'bold'),
            relief='flat',
            cursor='hand2',
            height=2,
            command=command
        )
        btn.pack(fill='x', padx=th.PADDING, pady=3)
        self._tombol_list.append(btn)
        return btn

    # --- Parameter ---

    def _section_parameter(self):
        self._section_label('PARAMETER')

        tk.Label(
            self._sidebar, text='Translasi  tx , ty',
            bg=th.BG_PANEL, fg=th.TEXT_SECONDARY,
            font=(th.FONT_FAMILY, 9), anchor='w'
        ).pack(fill='x', padx=th.PADDING, pady=(2, 1))

        frm_t = tk.Frame(self._sidebar, bg=th.BG_PANEL)
        frm_t.pack(fill='x', padx=th.PADDING, pady=(0, 8))
        self._entry_tx = self._entry(frm_t, '2', width=7)
        self._entry_tx.pack(side='left', padx=(0, 6))
        self._entry_ty = self._entry(frm_t, '3', width=7)
        self._entry_ty.pack(side='left')

        tk.Label(
            self._sidebar, text='Dilatasi  k',
            bg=th.BG_PANEL, fg=th.TEXT_SECONDARY,
            font=(th.FONT_FAMILY, 9), anchor='w'
        ).pack(fill='x', padx=th.PADDING, pady=(2, 1))
        self._entry_k = self._entry(self._sidebar, '1.5')
        self._entry_k.pack(fill='x', padx=th.PADDING, pady=(0, 8))

        tk.Label(
            self._sidebar, text='Refleksi terhadap',
            bg=th.BG_PANEL, fg=th.TEXT_SECONDARY,
            font=(th.FONT_FAMILY, 9), anchor='w'
        ).pack(fill='x', padx=th.PADDING, pady=(2, 1))

        self._refleksi_var = tk.StringVar(value='Sumbu-X')
        self._dropdown_refleksi = ttk.Combobox(
            self._sidebar,
            textvariable=self._refleksi_var,
            values=['Sumbu-X', 'Sumbu-Y', 'Garis y = x'],
            state='readonly',
            font=(th.FONT_FAMILY, 9)
        )
        self._dropdown_refleksi.pack(fill='x', padx=th.PADDING, pady=(0, 4))

        style = ttk.Style()
        style.configure('TCombobox',
                        fieldbackground=th.BG_INPUT,
                        background=th.BG_INPUT,
                        foreground=th.TEXT_PRIMARY)

    def _entry(self, parent, default, width=14):
        e = tk.Entry(
            parent,
            bg=th.BG_INPUT,
            fg=th.TEXT_PRIMARY,
            insertbackground=th.TEXT_PRIMARY,
            relief='flat',
            font=(th.FONT_MONO, 10),
            width=width,
            highlightthickness=1,
            highlightcolor=th.BORDER_FOCUS,
            highlightbackground=th.BORDER
        )
        e.insert(0, default)
        return e

    # --- Komposisi & Reset ---

    def _section_komposisi(self):
        self._section_label('KOMPOSISI & RESET')

        btn_k = tk.Button(
            self._sidebar,
            text='Komposisi  T₁∘T₂∘T₃',
            bg=th.BG_CARD, fg=th.COLOR_KOMPOSISI,
            activebackground=th.BG_INPUT,
            activeforeground=th.COLOR_KOMPOSISI,
            font=(th.FONT_FAMILY, 10, 'bold'),
            relief='flat', cursor='hand2', height=2,
            command=self._aksi_komposisi
        )
        btn_k.pack(fill='x', padx=th.PADDING, pady=3)
        self._tombol_list.append(btn_k)

        self._btn_reset = tk.Button(
            self._sidebar,
            text='Reset',
            bg=th.BG_CARD, fg=th.COLOR_RESET,
            activebackground=th.BG_INPUT,
            activeforeground=th.COLOR_RESET,
            font=(th.FONT_FAMILY, 10),
            relief='flat', cursor='hand2', height=2,
            command=self._aksi_reset
        )
        self._btn_reset.pack(fill='x', padx=th.PADDING, pady=3)

    # --- Status ---

    def _section_status(self):
        self._section_label('STATUS')

        frm = tk.Frame(
            self._sidebar, bg=th.BG_CARD,
            highlightbackground=th.BORDER, highlightthickness=1
        )
        frm.pack(fill='x', padx=th.PADDING, pady=3)

        tk.Label(frm, text='Aktif', bg=th.BG_CARD,
                 fg=th.TEXT_DIM, font=(th.FONT_FAMILY, 8)
                 ).pack(side='left', padx=10, pady=8)
        tk.Label(frm, textvariable=self._aktif_var, bg=th.BG_CARD,
                 fg=th.COLOR_DILATASI, font=(th.FONT_FAMILY, 9, 'bold')
                 ).pack(side='right', padx=10)

    # ----------------------------------------------------------
    #  CANVAS & PANEL
    # ----------------------------------------------------------

    def _build_canvas(self):
        self._canvas_frame = tk.Frame(self._body, bg=th.BG_DARK)
        self._canvas_frame.pack(side='left', fill='both', expand=True)
        tk.Frame(self._body, bg=th.BORDER, width=1).pack(side='left', fill='y')
        self._canvas_roket = CanvasRoket(self._canvas_frame)

    def _build_panel_info(self):
        self._panel_info = PanelInfo(self._body)
        self._panel_info.pack(side='left', fill='y')

    # ----------------------------------------------------------
    #  STATUS BAR
    # ----------------------------------------------------------

    def _build_statusbar(self):
        tk.Frame(self, bg=th.BORDER, height=1).pack(fill='x')
        bar = tk.Frame(self, bg=th.BG_PANEL, height=28)
        bar.pack(fill='x', side='bottom')
        bar.pack_propagate(False)
        tk.Label(
            bar, textvariable=self._status_var,
            bg=th.BG_PANEL, fg=th.TEXT_SECONDARY,
            font=(th.FONT_FAMILY, 9), anchor='w'
        ).pack(side='left', padx=14, pady=4)

    # ----------------------------------------------------------
    #  VALIDASI INPUT
    # ----------------------------------------------------------

    def _ambil_tx_ty(self):
        try:
            tx = float(self._entry_tx.get().strip())
            ty = float(self._entry_ty.get().strip())
            return tx, ty
        except ValueError:
            messagebox.showerror(
                'Input Tidak Valid',
                'tx dan ty harus berupa angka.\nContoh: 2  atau  -1.5'
            )
            return None, None

    def _ambil_k(self):
        try:
            k = float(self._entry_k.get().strip())
            if k == 0:
                messagebox.showerror('Input Tidak Valid', 'Nilai k tidak boleh 0.')
                return None
            return k
        except ValueError:
            messagebox.showerror(
                'Input Tidak Valid',
                'k harus berupa angka.\nContoh: 1.5  atau  2'
            )
            return None

    def _ambil_sumbu(self):
        mapping = {'Sumbu-X': 'x', 'Sumbu-Y': 'y', 'Garis y = x': 'xy'}
        return mapping.get(self._refleksi_var.get(), 'x')

    # ----------------------------------------------------------
    #  KONTROL TOMBOL
    # ----------------------------------------------------------

    def _disable_tombol(self):
        for btn in self._tombol_list:
            btn.config(state='disabled')
        self._btn_reset.config(state='disabled')

    def _enable_tombol(self):
        for btn in self._tombol_list:
            btn.config(state='normal')
        self._btn_reset.config(state='normal')

    # ----------------------------------------------------------
    #  AKSI TOMBOL
    # ----------------------------------------------------------

    def _jalankan(self, nama, points_hasil, T1=None, T2=None, T3=None, M=None):
        self._aktif_var.set(nama)
        self._status_var.set(f'Menjalankan {nama}...')
        self._disable_tombol()

        # Update panel info
        self._panel_info.update_transformasi(
            nama, T1=T1, T2=T2, T3=T3, M=M,
            points_hasil=points_hasil
        )

        # Rescale canvas SEBELUM animasi — agar roket tidak pernah keluar
        self._canvas_roket.rescale(points_hasil)

        # Jalankan animasi
        self._canvas_roket.jalankan_animasi(
            points_hasil,
            callback_selesai=self._on_animasi_selesai
        )

    def _on_animasi_selesai(self):
        self._status_var.set('Selesai — siap transformasi berikutnya')
        self._enable_tombol()

    def _aksi_translasi(self):
        tx, ty = self._ambil_tx_ty()
        if tx is None:
            return
        pts     = get_roket()
        T1      = matriks_translasi(tx, ty)
        M, hasil = translasi(pts, tx, ty)
        self._jalankan('Translasi', hasil, T1=T1, M=M)

    def _aksi_dilatasi(self):
        k = self._ambil_k()
        if k is None:
            return
        pts      = get_roket()
        T2       = matriks_dilatasi(k)
        M, hasil = dilatasi(pts, k)
        self._jalankan('Dilatasi', hasil, T2=T2, M=M)

    def _aksi_refleksi(self):
        sumbu    = self._ambil_sumbu()
        pts      = get_roket()
        T3       = matriks_refleksi(sumbu)
        M, hasil = refleksi(pts, sumbu)
        label    = {'x': 'Sumbu-X', 'y': 'Sumbu-Y', 'xy': 'y=x'}[sumbu]
        self._jalankan(f'Refleksi ({label})', hasil, T3=T3, M=M)

    def _aksi_komposisi(self):
        tx, ty = self._ambil_tx_ty()
        if tx is None:
            return
        k = self._ambil_k()
        if k is None:
            return
        sumbu              = self._ambil_sumbu()
        pts                = get_roket()
        T1, T2, T3, M, hasil = komposisi(pts, tx, ty, k, sumbu)
        self._jalankan('Komposisi T₁∘T₂∘T₃', hasil, T1=T1, T2=T2, T3=T3, M=M)

    def _aksi_reset(self):
        self._canvas_roket.reset()
        self._panel_info.reset()
        self._aktif_var.set('—')
        self._status_var.set('Siap')
        self._enable_tombol()