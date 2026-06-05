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

    # ----------------------------------------------------------
    #  SETUP UI
    # ----------------------------------------------------------

    def _setup_ui(self):
        self._setup_scrollable()
        self._section_matriks()
        self._section_tabel()

    def _setup_scrollable(self):
        """Bungkus seluruh panel dalam canvas+scrollbar agar bisa di-scroll."""
        self._outer = tk.Frame(self, bg=th.BG_PANEL)
        self._outer.pack(fill='both', expand=True)

        scrollbar = tk.Scrollbar(self._outer, orient='vertical', bg=th.BG_PANEL)
        scrollbar.pack(side='right', fill='y')

        self._scroll_canvas = tk.Canvas(
            self._outer,
            bg=th.BG_PANEL,
            highlightthickness=0,
            yscrollcommand=scrollbar.set
        )
        self._scroll_canvas.pack(side='left', fill='both', expand=True)
        scrollbar.config(command=self._scroll_canvas.yview)

        self._inner = tk.Frame(self._scroll_canvas, bg=th.BG_PANEL)
        self._canvas_window = self._scroll_canvas.create_window(
            (0, 0), window=self._inner, anchor='nw'
        )

        self._inner.bind('<Configure>', self._on_inner_configure)
        self._scroll_canvas.bind('<Configure>', self._on_canvas_configure)
        self._scroll_canvas.bind('<MouseWheel>', self._on_mousewheel)

    def _on_inner_configure(self, event):
        self._scroll_canvas.configure(
            scrollregion=self._scroll_canvas.bbox('all')
        )

    def _on_canvas_configure(self, event):
        self._scroll_canvas.itemconfig(
            self._canvas_window, width=event.width
        )

    def _on_mousewheel(self, event):
        self._scroll_canvas.yview_scroll(int(-1 * (event.delta / 120)), 'units')

    # ----------------------------------------------------------
    #  HELPER WIDGET
    # ----------------------------------------------------------

    def _label_section(self, parent, teks):
        tk.Label(
            parent, text=teks,
            bg=th.BG_PANEL, fg=th.TEXT_DIM,
            font=(th.FONT_FAMILY, 8), anchor='w'
        ).pack(fill='x', padx=th.PADDING, pady=(th.PADDING, 4))

    def _card(self, parent):
        frame = tk.Frame(
            parent,
            bg=th.BG_CARD,
            highlightbackground=th.BORDER,
            highlightthickness=1
        )
        frame.pack(fill='x', padx=th.PADDING, pady=(0, 8))
        return frame

    def _label_card_title(self, parent, teks, warna):
        tk.Label(
            parent, text=teks,
            bg=th.BG_CARD, fg=warna,
            font=(th.FONT_FAMILY, 9, 'bold'), anchor='w'
        ).pack(fill='x', padx=th.PADDING_SM, pady=(th.PADDING_SM, 2))

    def _separator(self, parent):
        tk.Frame(parent, bg=th.BORDER, height=1).pack(fill='x')

    # ----------------------------------------------------------
    #  SECTION MATRIKS
    # ----------------------------------------------------------

    def _section_matriks(self):
        self._label_section(self._inner, 'MATRIKS TRANSFORMASI')

        self._card_t1 = self._card(self._inner)
        self._label_card_title(self._card_t1, 'T\u2081 \u2014 Translasi', th.COLOR_TRANSLASI)
        self._separator(self._card_t1)
        self._lbl_t1 = self._matriks_label(self._card_t1)

        self._card_t2 = self._card(self._inner)
        self._label_card_title(self._card_t2, 'T\u2082 \u2014 Dilatasi', th.COLOR_DILATASI)
        self._separator(self._card_t2)
        self._lbl_t2 = self._matriks_label(self._card_t2)

        self._card_t3 = self._card(self._inner)
        self._label_card_title(self._card_t3, 'T\u2083 \u2014 Refleksi', th.COLOR_REFLEKSI)
        self._separator(self._card_t3)
        self._lbl_t3 = self._matriks_label(self._card_t3)

        self._card_m = self._card(self._inner)
        self._label_card_title(self._card_m, 'M \u2014 Komposisi (T\u2083\u00b7T\u2082\u00b7T\u2081)', th.COLOR_KOMPOSISI)
        self._separator(self._card_m)
        self._lbl_m = self._matriks_label(self._card_m)

        self._reset_semua_matriks()

    def _matriks_label(self, parent):
        lbl = tk.Label(
            parent,
            text='—',
            bg=th.BG_CARD,
            fg=th.TEXT_SECONDARY,
            font=(th.FONT_MONO, 9),
            justify='left',
            anchor='w',
            padx=th.PADDING_SM,
            pady=th.PADDING_SM
        )
        lbl.pack(fill='x')
        return lbl

    def _format_matriks(self, M):
        baris = []
        for row in M:
            sel = '  '.join(f'{v:7.3f}' for v in row)
            baris.append(f'[ {sel} ]')
        return '\n'.join(baris)

    def _reset_semua_matriks(self):
        placeholder = '[ — ]'
        for lbl in [self._lbl_t1, self._lbl_t2, self._lbl_t3, self._lbl_m]:
            lbl.config(text=placeholder, fg=th.TEXT_DIM)

    # ----------------------------------------------------------
    #  SECTION TABEL KOORDINAT
    # ----------------------------------------------------------

    def _section_tabel(self):
        self._label_section(self._inner, 'TABEL KOORDINAT')

        card = self._card(self._inner)
        self._label_card_title(card, 'Sebelum & Sesudah Transformasi', th.TEXT_SECONDARY)
        self._separator(card)

        self._setup_tabel(card)

    def _setup_tabel(self, parent):
        style = ttk.Style()
        style.theme_use('default')
        style.configure(
            'Dark.Treeview',
            background=th.BG_CARD,
            foreground=th.TEXT_PRIMARY,
            fieldbackground=th.BG_CARD,
            rowheight=22,
            font=(th.FONT_MONO, 8)
        )
        style.configure(
            'Dark.Treeview.Heading',
            background=th.BG_INPUT,
            foreground=th.TEXT_SECONDARY,
            font=(th.FONT_FAMILY, 8, 'bold'),
            relief='flat'
        )
        style.map('Dark.Treeview', background=[('selected', th.BG_INPUT)])

        kolom = ('titik', 'awal', 'hasil')
        self._tabel = ttk.Treeview(
            parent,
            columns=kolom,
            show='headings',
            style='Dark.Treeview',
            height=10
        )

        self._tabel.heading('titik', text='Titik')
        self._tabel.heading('awal',  text='Koordinat Awal')
        self._tabel.heading('hasil', text='Koordinat Hasil')

        self._tabel.column('titik', width=40,  anchor='center')
        self._tabel.column('awal',  width=100, anchor='center')
        self._tabel.column('hasil', width=110, anchor='center')

        self._tabel.pack(fill='x', padx=th.PADDING_SM, pady=th.PADDING_SM)

        # Tag warna baris hasil
        self._tabel.tag_configure('hasil', foreground=th.COLOR_DILATASI)

        self._isi_tabel_awal()

    def _isi_tabel_awal(self):
        self._tabel.delete(*self._tabel.get_children())
        labels = get_labels()
        for label, pt in zip(labels, self._points_awal):
            self._tabel.insert('', 'end', values=(
                label,
                f'({pt[0]:.1f}, {pt[1]:.1f})',
                '—'
            ))

    # ----------------------------------------------------------
    #  UPDATE DARI LUAR (dipanggil main_window)
    # ----------------------------------------------------------

    def update_transformasi(self, nama, T1=None, T2=None, T3=None, M=None, points_hasil=None):
        """Update tampilan matriks dan tabel setelah transformasi dijalankan."""

        # Update matriks yang relevan
        if T1 is not None:
            self._lbl_t1.config(text=self._format_matriks(T1), fg=th.COLOR_TRANSLASI)
        if T2 is not None:
            self._lbl_t2.config(text=self._format_matriks(T2), fg=th.COLOR_DILATASI)
        if T3 is not None:
            self._lbl_t3.config(text=self._format_matriks(T3), fg=th.COLOR_REFLEKSI)
        if M is not None:
            self._lbl_m.config(text=self._format_matriks(M), fg=th.COLOR_KOMPOSISI)

        # Update tabel koordinat
        if points_hasil is not None:
            self._update_tabel(points_hasil)

    def _update_tabel(self, points_hasil):
        self._tabel.delete(*self._tabel.get_children())
        labels = get_labels()
        for label, pt_awal, pt_hasil in zip(labels, self._points_awal, points_hasil):
            self._tabel.insert('', 'end',
                values=(
                    label,
                    f'({pt_awal[0]:.1f}, {pt_awal[1]:.1f})',
                    f'({pt_hasil[0]:.2f}, {pt_hasil[1]:.2f})'
                ),
                tags=('hasil',)
            )

    def reset(self):
        self._reset_semua_matriks()
        self._isi_tabel_awal()