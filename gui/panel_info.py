import tkinter as tk
from tkinter import ttk
import numpy as np
from assets import theme as th
from core.koordinat import get_roket, get_labels, get_parts


class PanelInfo(tk.Frame):

    def __init__(self, parent):
        super().__init__(parent, bg=th.BG_PANEL, width=th.RIGHTPANEL_WIDTH)
        self.pack_propagate(False)
        self._points_awal = get_roket()
        self._setup_ui()

    def _setup_ui(self):
        self._build_matriks()
        tk.Frame(self, bg=th.BORDER, height=1).pack(fill='x')
        self._build_tabel()

    # ----------------------------------------------------------
    #  MATRIKS
    # ----------------------------------------------------------

    def _build_matriks(self):
        tk.Label(
            self, text='MATRIKS TRANSFORMASI',
            bg=th.BG_PANEL, fg=th.TEXT_DIM,
            font=(th.FONT_FAMILY, 9), anchor='w'
        ).pack(fill='x', padx=th.PADDING, pady=(th.PADDING, 6))

        entries = [
            ('T\u2081 \u2014 Translasi',                    th.COLOR_TRANSLASI,  '_lbl_t1', '_card_t1'),
            ('T\u2082 \u2014 Dilatasi',                    th.COLOR_DILATASI,   '_lbl_t2', '_card_t2'),
            ('T\u2083 \u2014 Refleksi',                    th.COLOR_REFLEKSI,   '_lbl_t3', '_card_t3'),
            ('M \u2014 Komposisi (T\u2083\u00b7T\u2082\u00b7T\u2081)', th.COLOR_KOMPOSISI, '_lbl_m',  '_card_m'),
        ]
        for title, color, lbl_attr, card_attr in entries:
            card = tk.Frame(self, bg=th.BG_CARD,
                            highlightbackground=th.BORDER, highlightthickness=1)
            card.pack(fill='x', padx=th.PADDING, pady=(0, 6))
            setattr(self, card_attr, card)

            tk.Label(card, text=title, bg=th.BG_CARD, fg=color,
                     font=(th.FONT_FAMILY, 10, 'bold'), anchor='w'
                     ).pack(fill='x', padx=th.PADDING_SM, pady=(th.PADDING_SM, 4))
            tk.Frame(card, bg=th.BORDER, height=1).pack(fill='x')

            lbl = tk.Label(card, text='[ \u2014 ]',
                           bg=th.BG_CARD, fg=th.TEXT_DIM,
                           font=(th.FONT_MONO, 10),
                           justify='left', anchor='w',
                           padx=th.PADDING_SM, pady=6)
            lbl.pack(fill='x')
            setattr(self, lbl_attr, lbl)

    def _format_matriks(self, M):
        baris = []
        for row in M:
            sel = '  '.join(f'{v:7.3f}' for v in row)
            baris.append(f'[ {sel} ]')
        return '\n'.join(baris)

    def _reset_semua_matriks(self):
        for attr in ['_lbl_t1', '_lbl_t2', '_lbl_t3', '_lbl_m']:
            getattr(self, attr).config(text='[ \u2014 ]', fg=th.TEXT_DIM)

    # ----------------------------------------------------------
    #  TABEL — expand mengisi sisa ruang panel
    # ----------------------------------------------------------

    def _build_tabel(self):
        tk.Label(
            self, text='TABEL KOORDINAT',
            bg=th.BG_PANEL, fg=th.TEXT_DIM,
            font=(th.FONT_FAMILY, 9), anchor='w'
        ).pack(fill='x', padx=th.PADDING, pady=(th.PADDING, 6))

        # Satu card besar expand ke bawah
        card = tk.Frame(self, bg=th.BG_CARD,
                        highlightbackground=th.BORDER, highlightthickness=1)
        card.pack(fill='both', expand=True, padx=th.PADDING, pady=(0, th.PADDING))

        # Header dalam card
        tk.Label(card, text='Sebelum & Sesudah Transformasi',
                 bg=th.BG_CARD, fg=th.TEXT_SECONDARY,
                 font=(th.FONT_FAMILY, 10, 'bold'), anchor='w'
                 ).pack(fill='x', padx=th.PADDING_SM, pady=(th.PADDING_SM, 4))
        tk.Frame(card, bg=th.BORDER, height=1).pack(fill='x')

        # Style tabel
        style = ttk.Style()
        style.theme_use('default')
        style.configure('Dark.Treeview',
                        background=th.BG_CARD,
                        foreground=th.TEXT_PRIMARY,
                        fieldbackground=th.BG_CARD,
                        rowheight=27,
                        font=(th.FONT_MONO, 9))
        style.configure('Dark.Treeview.Heading',
                        background=th.BG_INPUT,
                        foreground=th.TEXT_SECONDARY,
                        font=(th.FONT_FAMILY, 9, 'bold'),
                        relief='flat')
        style.map('Dark.Treeview', background=[('selected', th.BG_INPUT)])

        # Treeview + scrollbar dalam frame wrapper
        frm = tk.Frame(card, bg=th.BG_CARD)
        frm.pack(fill='both', expand=True,
                 padx=th.PADDING_SM, pady=th.PADDING_SM)

        vsb = tk.Scrollbar(frm, orient='vertical')
        vsb.pack(side='right', fill='y')

        self._tabel = ttk.Treeview(
            frm,
            columns=('titik', 'awal', 'hasil'),
            show='headings',
            style='Dark.Treeview',
            height=10,
            yscrollcommand=vsb.set
        )
        vsb.config(command=self._tabel.yview)
        self._tabel.pack(side='left', fill='both', expand=True)

        self._tabel.heading('titik', text='Titik')
        self._tabel.heading('awal',  text='Koordinat Awal')
        self._tabel.heading('hasil', text='Koordinat Hasil')

        self._tabel.column('titik', width=50,  minwidth=44,  anchor='center', stretch=False)
        self._tabel.column('awal',  width=155, minwidth=120, anchor='center', stretch=True)
        self._tabel.column('hasil', width=195, minwidth=150, anchor='center', stretch=True)

        self._tabel.tag_configure('hasil', foreground=th.COLOR_DILATASI)
        self._isi_tabel_awal()

    # ----------------------------------------------------------
    #  DATA
    # ----------------------------------------------------------

    def _isi_tabel_awal(self):
        self._tabel.delete(*self._tabel.get_children())
        for label, pt in zip(get_labels(), self._points_awal):
            self._tabel.insert('', 'end', values=(
                label,
                f'({pt[0]:.1f}, {pt[1]:.1f})',
                '\u2014'
            ))

    def _update_tabel(self, points_hasil):
        self._tabel.delete(*self._tabel.get_children())
        for label, pt_a, pt_h in zip(get_labels(), self._points_awal, points_hasil):
            self._tabel.insert('', 'end',
                values=(
                    label,
                    f'({pt_a[0]:.1f}, {pt_a[1]:.1f})',
                    f'({pt_h[0]:.2f}, {pt_h[1]:.2f})'
                ),
                tags=('hasil',)
            )

    # ----------------------------------------------------------
    #  API PUBLIK — dipanggil main_window, tidak berubah
    # ----------------------------------------------------------

    def update_transformasi(self, nama, T1=None, T2=None, T3=None, M=None, points_hasil=None):
        if T1 is not None:
            self._lbl_t1.config(text=self._format_matriks(T1), fg=th.COLOR_TRANSLASI)
        if T2 is not None:
            self._lbl_t2.config(text=self._format_matriks(T2), fg=th.COLOR_DILATASI)
        if T3 is not None:
            self._lbl_t3.config(text=self._format_matriks(T3), fg=th.COLOR_REFLEKSI)
        if M is not None:
            self._lbl_m.config(text=self._format_matriks(M), fg=th.COLOR_KOMPOSISI)
        if points_hasil is not None:
            self._update_tabel(points_hasil)

    def reset(self):
        self._reset_semua_matriks()
        self._isi_tabel_awal()