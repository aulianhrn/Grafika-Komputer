"""
=============================================================
  GRAFIKA KOMPUTER — Paint & Transformation Tool
  Mata Kuliah Grafika Komputer

  Kelompok 4 :
  123230046 - Muhammad Ruhul
  123230047 - Aulia Putri Naharani
  123230051 - Hafid Dwi Saputra
  123230053 - Khatama Putra
=============================================================
  RUMUS DARI MATERI
  ┌──────────────────────────────────────────────────────┐
  │ TRANSLASI                                            │
  │   x' = x + tx                                       │
  │   y' = y + ty                                       │
  │                                                      │
  │ SKALA (terhadap fixed point / centroid)              │
  │   x' = xf + (x - xf) · sx                           │
  │   y' = yf + (y - yf) · sy                           │
  │   Komposit: S(sx1)·S(sx2) = S(sx1·sx2, sy1·sy2)    │
  │                                                      │
  │ ROTASI (terhadap pivot point / centroid)             │
  │   x' = xp + (x-xp)·cosθ - (y-yp)·sinθ              │
  │   y' = yp + (x-xp)·sinθ + (y-yp)·cosθ              │
  │   Komposit: R(θ1)·R(θ2) = R(θ1+θ2)                 │
  │                                                      │
  │ SHEAR-X: x' = x + shx·y,  y' = y                   │
  │ SHEAR-Y: x' = x,           y' = y + shy·x           │
  │                                                      │
  │ REFLEKSI-X: x' = x,   y' = -y  (thd sumbu X)       │
  │ REFLEKSI-Y: x' = -x,  y' = y   (thd sumbu Y)       │
  └──────────────────────────────────────────────────────┘
=============================================================
"""

import tkinter as tk
from tkinter import colorchooser, messagebox
import math


# ============================================================
# TEMA
# ============================================================

C = {
    "bg":        "#1a1d27",
    "panel":     "#22253a",
    "card":      "#2a2e45",
    "border":    "#383c5a",
    "accent":    "#6c8ef5",
    "accent2":   "#a78bfa",
    "green":     "#34d399",
    "red":       "#f87171",
    "yellow":    "#fbbf24",
    "white":     "#f1f5f9",
    "muted":     "#94a3b8",
    "canvas_bg": "#f0f4ff",
    "selected":  "#fbbf24",
    "toolbar":   "#13151f",
    "info_bg":   "#0f1624",
}

FONT_TITLE = ("Segoe UI", 11, "bold")
FONT_LABEL = ("Segoe UI", 9)
FONT_SMALL = ("Segoe UI", 8)
FONT_MONO  = ("Consolas", 9)
FONT_ICON  = ("Segoe UI Emoji", 13)
FONT_RUMUS = ("Consolas", 8)


# ============================================================
# CLASS TRANSFORM LOG — riwayat per objek
# ============================================================

class TransformLog:
    """
    Menyimpan riwayat transformasi setiap objek.
    Menghitung nilai kumulatif menggunakan rumus komposit materi dosen:
      - Skala komposit  : sx_total = sx1 * sx2 * ... (perkalian)
      - Rotasi komposit : θ_total  = θ1 + θ2 + ... (penjumlahan)
      - Shear komposit  : shx_total = shx1 + shx2 + ...
    """

    def __init__(self):
        # Nilai kumulatif
        self.scale_x   = 1.0   # S(sx) komposit: sx1 * sx2 * ...
        self.scale_y   = 1.0   # S(sy) komposit
        self.rotate    = 0.0   # R(θ)  komposit: θ1 + θ2 + ...
        self.shear_x   = 0.0   # shx kumulatif
        self.shear_y   = 0.0   # shy kumulatif

        # Counter berapa kali tiap operasi dilakukan
        self.n_scale   = 0
        self.n_rotate  = 0
        self.n_shear   = 0
        self.n_reflect = 0
        self.n_trans   = 0

        # Riwayat detail (untuk ditampilkan)
        self.history   = []    # list of str

    def log_scale(self, sx, sy):
        """
        Komposit skala: S(sx2,sy2)·S(sx1,sy1) = S(sx1·sx2, sy1·sy2)
        Sumber: Materi 08 - Matriks Transformasi Komposit, slide 7
        """
        self.scale_x *= sx
        self.scale_y *= sy
        self.n_scale += 1
        self.history.append(f"Scale ×({sx:.2f}, {sy:.2f})")

    def log_rotate(self, deg):
        """
        Komposit rotasi: R(θ2)·R(θ1) = R(θ1+θ2)
        Sumber: Materi 08 - Matriks Transformasi Komposit, slide 8
        """
        self.rotate += deg
        # Normalisasi ke (-180, 180]
        while self.rotate > 180:  self.rotate -= 360
        while self.rotate <= -180: self.rotate += 360
        self.n_rotate += 1
        self.history.append(f"Rotate {deg:+.1f}°")

    def log_shear(self, shx, shy):
        """Shear kumulatif (ditambahkan)."""
        self.shear_x += shx
        self.shear_y += shy
        self.n_shear += 1
        self.history.append(f"Shear X={shx:+.2f} Y={shy:+.2f}")

    def log_reflect(self, axis):
        self.n_reflect += 1
        self.history.append(f"Reflect-{axis}")

    def log_translate(self, dx, dy):
        self.n_trans += 1
        self.history.append(f"Translate ({dx:+.0f},{dy:+.0f})")

    def copy(self):
        t = TransformLog()
        t.scale_x   = self.scale_x
        t.scale_y   = self.scale_y
        t.rotate    = self.rotate
        t.shear_x   = self.shear_x
        t.shear_y   = self.shear_y
        t.n_scale   = self.n_scale
        t.n_rotate  = self.n_rotate
        t.n_shear   = self.n_shear
        t.n_reflect = self.n_reflect
        t.n_trans   = self.n_trans
        t.history   = list(self.history)
        return t


# ============================================================
# CLASS SHAPE
# ============================================================

class Shape:
    def __init__(self, canvas, points, color, label=""):
        self.canvas  = canvas
        self.points  = list(points)
        self.color   = color
        self.label   = label
        self.id      = None
        self.tlog    = TransformLog()
        self.draw()

    def draw(self):
        if self.id:
            self.canvas.delete(self.id)
        flat = [c for p in self.points for c in p]
        self.id = self.canvas.create_polygon(
            flat, fill=self.color,
            outline="#ffffff", width=2,
            smooth=False, tags="shape"
        )

    def set_selected(self, on):
        if self.id:
            self.canvas.itemconfig(
                self.id,
                outline=C["selected"] if on else "#ffffff",
                width=3 if on else 2
            )

    def get_center(self):
        n = len(self.points)
        return (sum(p[0] for p in self.points)/n,
                sum(p[1] for p in self.points)/n)

    def hit_test(self, mx, my):
        n, inside, j = len(self.points), False, len(self.points)-1
        for i in range(n):
            xi, yi = self.points[i]
            xj, yj = self.points[j]
            if ((yi > my) != (yj > my)) and \
               (mx < (xj-xi)*(my-yi)/(yj-yi+1e-9)+xi):
                inside = not inside
            j = i
        return inside

    # ─── Transformasi (rumus dari materi dosen) ───

    def translate(self, tx, ty, log=True):
        """
        Translasi: x' = x + tx,  y' = y + ty
        Materi 07 - Transformasi Dasar, slide 3
        """
        self.points = [(x + tx, y + ty) for x, y in self.points]
        if log:
            self.tlog.log_translate(tx, ty)
        self.draw()

    def scale(self, sx, sy, log=True):
        """
        Skala terhadap centroid (fixed point = titik tengah objek):
          x' = xf + (x - xf) · sx
          y' = yf + (y - yf) · sy
        Materi 07 - Transformasi Dasar, slide 10
        Materi 08 - Matriks Transformasi Komposit, slide 14-16
        """
        xf, yf = self.get_center()
        self.points = [
            (xf + (x - xf) * sx, yf + (y - yf) * sy)
            for x, y in self.points
        ]
        if log:
            self.tlog.log_scale(sx, sy)
        self.draw()

    def rotate(self, deg, log=True):
        """
        Rotasi terhadap pivot point (titik tengah objek):
          x' = xp + (x-xp)·cosθ - (y-yp)·sinθ
          y' = yp + (x-xp)·sinθ + (y-yp)·cosθ
        Materi 07 - Transformasi Dasar, slide 15
        Materi 08 - Matriks Transformasi Komposit, slide 9-13
        """
        xp, yp = self.get_center()
        rad = math.radians(deg)
        ca, sa = math.cos(rad), math.sin(rad)
        self.points = [
            (xp + (x - xp)*ca - (y - yp)*sa,
             yp + (x - xp)*sa + (y - yp)*ca)
            for x, y in self.points
        ]
        if log:
            self.tlog.log_rotate(deg)
        self.draw()

    def shear(self, shx, shy, log=True):
        """
        Shear-X: x' = x + shx·y,  y' = y
        Shear-Y: x' = x,           y' = y + shy·x
        (diterapkan relatif terhadap centroid)
        Materi 09 - Transformasi Lain, slide 10 & 12
        """
        xc, yc = self.get_center()
        new_pts = []
        for x, y in self.points:
            dx, dy = x - xc, y - yc
            nx = dx + shx * dy   # x' = x + shx·y
            ny = dy + shy * dx   # y' = y + shy·x
            new_pts.append((xc + nx, yc + ny))
        self.points = new_pts
        if log:
            self.tlog.log_shear(shx, shy)
        self.draw()

    def _bbox(self):
        xs = [x for x, _ in self.points]
        ys = [y for _, y in self.points]
        return min(xs), min(ys), max(xs), max(ys)

    def _clear_mirror_axis(self):
        self.canvas.delete("mirror_axis")

    def _draw_mirror_axis(self, orientation, axis_pos):
        self._clear_mirror_axis()
        w = self.canvas.winfo_width() or 1
        h = self.canvas.winfo_height() or 1
        color = C["selected"]
        if orientation == "horizontal":
            self.canvas.create_line(0, axis_pos, w, axis_pos,
                                    fill=color, dash=(6, 4), width=3,
                                    tags="mirror_axis")
        else:
            self.canvas.create_line(axis_pos, 0, axis_pos, h,
                                    fill=color, dash=(6, 4), width=3,
                                    tags="mirror_axis")
        self.canvas.after(900, self._clear_mirror_axis)

    def reflect_x(self, log=True):
        """
        Refleksi terhadap garis maya horizontal pada tepi objek.
        Untuk membuat efek pencerminan terlihat, garis maya dipasang pada
        tepi objek yang berada di sebelah tengah canvas:
          - jika objek berada di bagian atas, gunakan tepi bawah (max_y)
          - jika objek berada di bagian bawah, gunakan tepi atas (min_y)
        """
        min_x, min_y, max_x, max_y = self._bbox()
        _, yc = self.get_center()
        canvas_h = self.canvas.winfo_height() or 1
        axis_y = max_y if yc <= canvas_h / 2 else min_y
        self.points = [(x, 2 * axis_y - y) for x, y in self.points]
        if log:
            self.tlog.log_reflect("X")
        self.draw()
        self._draw_mirror_axis("horizontal", axis_y)

    def reflect_y(self, log=True):
        """
        Refleksi terhadap garis maya vertikal pada tepi objek.
        Untuk membuat efek pencerminan terlihat, garis maya dipasang pada
        tepi objek yang berada di sebelah tengah canvas:
          - jika objek berada di sisi kiri, gunakan tepi kanan (max_x)
          - jika objek berada di sisi kanan, gunakan tepi kiri (min_x)
        """
        min_x, min_y, max_x, max_y = self._bbox()
        xc, _ = self.get_center()
        canvas_w = self.canvas.winfo_width() or 1
        axis_x = max_x if xc <= canvas_w / 2 else min_x
        self.points = [(2 * axis_x - x, y) for x, y in self.points]
        if log:
            self.tlog.log_reflect("Y")
        self.draw()
        self._draw_mirror_axis("vertical", axis_x)

    def change_color(self, color):
        self.color = color
        self.draw()


# ============================================================
# CLASS APLIKASI
# ============================================================

class GraphicsApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Grafika Komputer — Paint & Transformation")
        self.root.geometry("1400x840")
        self.root.minsize(1080, 680)
        self.root.configure(bg=C["bg"])

        self.shapes         = []
        self.selected_shape = None
        self.drag_data      = {"x": 0, "y": 0, "active": False}
        self.undo_stack     = []
        self.redo_stack     = []
        self._active_tab    = None
        self._cartesian_tag = "cartesian_overlay"

        self._build_ui()
        self._bind_keys()

    # ─────────────────────────────────────────
    # UNDO / REDO
    # ─────────────────────────────────────────

    def _snap(self):
        return [{
            "pts": list(s.points),
            "clr": s.color,
            "lbl": s.label,
            "tlog": s.tlog.copy()
        } for s in self.shapes]

    def save_state(self):
        self.undo_stack.append(self._snap())
        self.redo_stack.clear()
        if len(self.undo_stack) > 80:
            self.undo_stack.pop(0)

    def _restore(self, state):
        for s in self.shapes:
            self.canvas.delete(s.id)
        self.shapes.clear()
        self.selected_shape = None
        for d in state:
            s = Shape(self.canvas, d["pts"], d["clr"], d["lbl"])
            s.tlog = d["tlog"]
            self.shapes.append(s)
        self._refresh_info()

    def undo(self, _=None):
        if not self.undo_stack:
            return self._status("Tidak ada yang bisa di-undo.", "warn")
        self.redo_stack.append(self._snap())
        self._restore(self.undo_stack.pop())
        self._status("Undo berhasil.", "ok")

    def redo(self, _=None):
        if not self.redo_stack:
            return self._status("Tidak ada yang bisa di-redo.", "warn")
        self.undo_stack.append(self._snap())
        self._restore(self.redo_stack.pop())
        self._status("Redo berhasil.", "ok")

    # ─────────────────────────────────────────
    # STATUS & INFO
    # ─────────────────────────────────────────

    def _status(self, msg, kind="info"):
        clr = {"info": C["accent"], "ok": C["green"],
               "warn": C["yellow"], "error": C["red"]}
        self._status_var.set(f"  {msg}")
        self._status_lbl.config(fg=clr.get(kind, C["accent"]))

    def _refresh_info(self):
        n   = len(self.shapes)
        sel = f"  ·  Dipilih: {self.selected_shape.label}" if self.selected_shape else ""
        self._status(
            f"Objek: {n}{sel}  ·  Undo: {len(self.undo_stack)}  ·  Redo: {len(self.redo_stack)}"
        )
        self._update_info_panel()

    def _update_info_panel(self):
        """Perbarui panel info objek terpilih dengan data transformasi."""
        s = self.selected_shape
        if not s:
            self._info_name.config(text="—")
            self._info_color_box.config(bg=C["card"])
            self._info_color_lbl.config(text="—")
            self._info_center.config(text="—")
            self._info_points.config(text="—")
            # Kosongkan tabel transformasi
            for row in self._tform_rows.values():
                row["init"].config(text="—")
                row["curr"].config(text="—")
                row["count"].config(text="—")
            self._history_text.config(state="normal")
            self._history_text.delete("1.0", "end")
            self._history_text.insert("end", "Belum ada objek dipilih.")
            self._history_text.config(state="disabled")
            return

        cx, cy = s.get_center()
        tl = s.tlog

        self._info_name.config(text=f"{s.label}")
        self._info_color_box.config(bg=s.color)
        self._info_color_lbl.config(text=s.color)
        self._info_center.config(text=f"({cx:.1f},  {cy:.1f})")
        self._info_points.config(text=str(len(s.points)))

        # Tabel: Skala
        self._tform_rows["scale"]["init"].config(text="sx=1.00  sy=1.00")
        self._tform_rows["scale"]["curr"].config(
            text=f"sx={tl.scale_x:.3f}  sy={tl.scale_y:.3f}")
        self._tform_rows["scale"]["count"].config(
            text=f"{tl.n_scale}×",
            fg=C["yellow"] if tl.n_scale > 0 else C["muted"])

        # Tabel: Rotasi
        self._tform_rows["rotate"]["init"].config(text="θ = 0.0°")
        self._tform_rows["rotate"]["curr"].config(
            text=f"θ = {tl.rotate:.1f}°")
        self._tform_rows["rotate"]["count"].config(
            text=f"{tl.n_rotate}×",
            fg=C["yellow"] if tl.n_rotate > 0 else C["muted"])

        # Tabel: Shear
        self._tform_rows["shear"]["init"].config(text="shx=0.00  shy=0.00")
        self._tform_rows["shear"]["curr"].config(
            text=f"shx={tl.shear_x:.3f}  shy={tl.shear_y:.3f}")
        self._tform_rows["shear"]["count"].config(
            text=f"{tl.n_shear}×",
            fg=C["yellow"] if tl.n_shear > 0 else C["muted"])

        # Tabel: Refleksi & Translasi (info tambahan)
        self._tform_rows["reflect"]["init"].config(text="belum dicermin")
        self._tform_rows["reflect"]["curr"].config(
            text="pernah dicermin" if tl.n_reflect > 0 else "belum dicermin")
        self._tform_rows["reflect"]["count"].config(
            text=f"{tl.n_reflect}×",
            fg=C["yellow"] if tl.n_reflect > 0 else C["muted"])

        self._tform_rows["trans"]["init"].config(text="belum digeser")
        self._tform_rows["trans"]["curr"].config(
            text=f"digeser {tl.n_trans}×" if tl.n_trans > 0 else "belum digeser")
        self._tform_rows["trans"]["count"].config(
            text=f"{tl.n_trans}×",
            fg=C["yellow"] if tl.n_trans > 0 else C["muted"])

        # Riwayat terakhir
        self._history_text.config(state="normal")
        self._history_text.delete("1.0", "end")
        if tl.history:
            hist = tl.history[-10:]  # 10 terakhir
            for i, h in enumerate(reversed(hist)):
                self._history_text.insert("end", f"  {len(hist)-i}. {h}\n")
        else:
            self._history_text.insert("end", "  Belum ada transformasi.")
        self._history_text.config(state="disabled")

    # ─────────────────────────────────────────
    # BUILD UI
    # ─────────────────────────────────────────

    def _build_ui(self):
        self._build_toolbar()
        self._build_main()
        self._build_statusbar()

    # ── TOOLBAR ──────────────────────────────

    def _build_toolbar(self):
        bar = tk.Frame(self.root, bg=C["toolbar"], height=62)
        bar.pack(fill=tk.X, side=tk.TOP)
        bar.pack_propagate(False)

        tk.Label(bar, text="🎨 Grafika Komputer",
                 bg=C["toolbar"], fg=C["white"],
                 font=("Segoe UI", 12, "bold")).pack(side=tk.LEFT, padx=16)
        self._vsep(bar)

        tk.Label(bar, text="BENTUK", bg=C["toolbar"],
                 fg=C["muted"], font=FONT_SMALL).pack(side=tk.LEFT, padx=(4, 2))
        for icon, tip, cmd in [
            ("■",  "Square",        self.add_square),
            ("▬",  "Rectangle",     self.add_rectangle),
            ("▲",  "Triangle",      self.add_triangle),
            ("●",  "Circle",        self.add_circle),
            ("▱",  "Parallelogram", self.add_parallelogram),
            ("⏢", "Trapesium",     self.add_trapezoid),
            ("★",  "Bintang",       self.add_star),
        ]:
            b = self._tbtn(bar, icon, cmd)
            self._tooltip(b, tip)
            b.pack(side=tk.LEFT, padx=2, pady=8)

        self._vsep(bar)

        tk.Label(bar, text="WARNA", bg=C["toolbar"],
                 fg=C["muted"], font=FONT_SMALL).pack(side=tk.LEFT, padx=(4, 4))
        self._color_btn = tk.Button(
            bar, text="  ", bg="#3b82f6", width=3,
            cursor="hand2", bd=0, relief="flat",
            command=self.choose_color)
        self._color_btn.pack(side=tk.LEFT, padx=2, pady=14, ipady=5)
        self._tooltip(self._color_btn, "Klik untuk pilih warna kustom")

        for clr in ["#f87171","#fb923c","#fbbf24","#34d399",
                    "#60a5fa","#a78bfa","#f472b6","#ffffff","#374151"]:
            b = tk.Button(bar, bg=clr, width=2, bd=0, cursor="hand2",
                          relief="flat",
                          command=lambda c=clr: self._apply_color(c))
            b.pack(side=tk.LEFT, padx=1, pady=16, ipady=3)

        self._vsep(bar)

        tk.Label(bar, text="AKSI", bg=C["toolbar"],
                 fg=C["muted"], font=FONT_SMALL).pack(side=tk.LEFT, padx=(4, 2))
        for icon, tip, cmd in [
            ("↶", "Undo  Ctrl+Z",  self.undo),
            ("↷", "Redo  Ctrl+Y",  self.redo),
            ("⧉", "Copy  Ctrl+C",  self.copy_shape),
            ("🗑", "Hapus  Del",    self.delete_shape),
        ]:
            b = self._tbtn(bar, icon, cmd)
            self._tooltip(b, tip)
            b.pack(side=tk.LEFT, padx=2, pady=8)

    def _vsep(self, parent):
        tk.Frame(parent, bg=C["border"], width=1).pack(
            side=tk.LEFT, fill=tk.Y, padx=8, pady=8)

    def _tbtn(self, parent, text, cmd):
        b = tk.Button(parent, text=text, command=cmd,
                      bg=C["card"], fg=C["white"],
                      activebackground=C["accent"],
                      activeforeground=C["white"],
                      font=FONT_ICON, bd=0, cursor="hand2",
                      relief="flat", width=3, pady=2)
        b.bind("<Enter>", lambda e, b=b: b.config(bg=C["accent"]))
        b.bind("<Leave>", lambda e, b=b: b.config(bg=C["card"]))
        return b

    # ── MAIN ─────────────────────────────────

    def _build_main(self):
        frame = tk.Frame(self.root, bg=C["bg"])
        frame.pack(fill=tk.BOTH, expand=True)

        wrap = tk.Frame(frame, bg=C["bg"])
        wrap.pack(side=tk.LEFT, fill=tk.BOTH, expand=True,
                  padx=(10, 4), pady=10)

        self.canvas = tk.Canvas(wrap, bg=C["canvas_bg"],
                                highlightthickness=2,
                                highlightbackground=C["border"],
                                cursor="crosshair")
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Button-1>",        self._on_click)
        self.canvas.bind("<B1-Motion>",       self._on_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_release)
        self.canvas.bind("<Configure>",       self._on_canvas_resize)

        self._build_right_panel(frame)

    # ── PANEL KANAN ───────────────────────────

    def _build_right_panel(self, parent):
        panel = tk.Frame(parent, bg=C["panel"], width=350)
        panel.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 10), pady=10)
        panel.pack_propagate(False)

        # Scrollable inner
        sc = tk.Canvas(panel, bg=C["panel"], highlightthickness=0)
        sb = tk.Scrollbar(panel, orient=tk.VERTICAL, command=sc.yview)
        inner = tk.Frame(sc, bg=C["panel"])
        win = sc.create_window((0, 0), window=inner, anchor="nw")
        sc.configure(yscrollcommand=sb.set)
        sc.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        inner.bind("<Configure>", lambda e: sc.configure(scrollregion=sc.bbox("all")))
        sc.bind("<Configure>", lambda e: sc.itemconfigure(win, width=e.width))

        def _wheel(event):
            wx, wy = self.root.winfo_pointerx(), self.root.winfo_pointery()
            target = self.root.winfo_containing(wx, wy)
            if target and str(target).startswith(str(sc)):
                sc.yview_scroll(int(-1*(event.delta/120)), "units")
        self.root.bind_all("<MouseWheel>", _wheel)

        self._build_info_section(inner)
        self._build_transform_tabs(inner)

    # ── SECTION: INFO OBJEK ───────────────────

    def _build_info_section(self, parent):
        """Panel info objek terpilih dengan tabel transformasi."""
        card = tk.Frame(parent, bg=C["card"],
                        highlightthickness=1, highlightbackground=C["border"])
        card.pack(fill=tk.X, padx=8, pady=(8, 4))

        tk.Label(card, text="📌  OBJEK TERPILIH",
                 bg=C["card"], fg=C["accent"], font=FONT_TITLE
                 ).pack(anchor="w", padx=10, pady=(8, 4))

        # Grid info dasar
        base = tk.Frame(card, bg=C["card"])
        base.pack(fill=tk.X, padx=10)
        base.columnconfigure(1, weight=1)

        def info_row(r, label, widget_factory):
            tk.Label(base, text=label, bg=C["card"], fg=C["muted"],
                     font=FONT_SMALL).grid(row=r, column=0, sticky="w", pady=1)
            w = widget_factory(base)
            w.grid(row=r, column=1, sticky="w", padx=(6, 0))
            return w

        self._info_name   = info_row(0, "Nama   :",
            lambda p: tk.Label(p, text="—", bg=C["card"],
                               fg=C["white"], font=("Segoe UI", 9, "bold")))
        # Warna: kotak + hex
        clr_frame = tk.Frame(base, bg=C["card"])
        clr_frame.grid(row=1, column=1, sticky="w", padx=(6, 0))
        self._info_color_box = tk.Frame(clr_frame, bg=C["card"],
                                        width=14, height=14, bd=1, relief="solid")
        self._info_color_box.pack(side=tk.LEFT)
        self._info_color_box.pack_propagate(False)
        self._info_color_lbl = tk.Label(clr_frame, text="—", bg=C["card"],
                                        fg=C["white"], font=FONT_MONO)
        self._info_color_lbl.pack(side=tk.LEFT, padx=(4, 0))
        tk.Label(base, text="Warna  :", bg=C["card"], fg=C["muted"],
                 font=FONT_SMALL).grid(row=1, column=0, sticky="w", pady=1)

        self._info_center = info_row(2, "Pusat  :",
            lambda p: tk.Label(p, text="—", bg=C["card"],
                               fg=C["white"], font=FONT_MONO))
        self._info_points = info_row(3, "Titik  :",
            lambda p: tk.Label(p, text="—", bg=C["card"],
                               fg=C["white"], font=FONT_MONO))

        # ── Tabel transformasi ───────────────────
        tk.Frame(card, bg=C["border"], height=1
                 ).pack(fill=tk.X, padx=10, pady=(8, 0))

        tk.Label(card, text="⚙  RIWAYAT TRANSFORMASI",
                 bg=C["card"], fg=C["accent2"], font=("Segoe UI", 9, "bold")
                 ).pack(anchor="w", padx=10, pady=(6, 2))

        # Header kolom
        hdr = tk.Frame(card, bg=C["info_bg"])
        hdr.pack(fill=tk.X, padx=10)
        for col, txt, w in [
            (0, "Transformasi", 90),
            (1, "Awal",         80),
            (2, "Saat ini",     90),
            (3, "Dilakukan",    60),
        ]:
            tk.Label(hdr, text=txt, bg=C["info_bg"],
                     fg=C["muted"], font=FONT_SMALL,
                     width=w//8, anchor="w"
                     ).grid(row=0, column=col, padx=3, pady=3, sticky="w")

        # Baris tabel
        ROWS = [
            ("scale",   "⤢ Skala",   C["green"]),
            ("rotate",  "↻ Rotasi",  C["accent"]),
            ("shear",   "⟗ Shear",   C["accent2"]),
            ("reflect", "⇆ Cermin",  C["yellow"]),
            ("trans",   "⟺ Geser",   C["muted"]),
        ]
        self._tform_rows = {}
        for i, (key, lbl, clr) in enumerate(ROWS):
            bg = C["card"] if i % 2 == 0 else C["info_bg"]
            row_f = tk.Frame(card, bg=bg)
            row_f.pack(fill=tk.X, padx=10)

            tk.Label(row_f, text=lbl, bg=bg, fg=clr,
                     font=("Segoe UI", 8, "bold"), width=10, anchor="w"
                     ).grid(row=0, column=0, padx=3, pady=3, sticky="w")
            init_lbl = tk.Label(row_f, text="—", bg=bg, fg=C["muted"],
                                font=FONT_RUMUS, anchor="w")
            init_lbl.grid(row=0, column=1, padx=3, sticky="w")
            curr_lbl = tk.Label(row_f, text="—", bg=bg, fg=C["white"],
                                font=FONT_RUMUS, anchor="w")
            curr_lbl.grid(row=0, column=2, padx=3, sticky="w")
            cnt_lbl  = tk.Label(row_f, text="—", bg=bg, fg=C["muted"],
                                font=("Segoe UI", 8, "bold"), anchor="center", width=5)
            cnt_lbl.grid(row=0, column=3, padx=3)

            self._tform_rows[key] = {
                "init":  init_lbl,
                "curr":  curr_lbl,
                "count": cnt_lbl,
            }

        # Rumus referensi
        tk.Frame(card, bg=C["border"], height=1
                 ).pack(fill=tk.X, padx=10, pady=(4, 0))
        tk.Label(card, text="📐  RUMUS",
                 bg=C["card"], fg=C["accent2"], font=("Segoe UI", 9, "bold")
                 ).pack(anchor="w", padx=10, pady=(6, 2))

        rumus_box = tk.Frame(card, bg=C["info_bg"])
        rumus_box.pack(fill=tk.X, padx=10, pady=(0, 4))
        RUMUS = (
            "Translasi : x'=x+tx,  y'=y+ty\n"
            "Skala     : x'=xf+(x-xf)·sx\n"
            "            y'=yf+(y-yf)·sy\n"
            "Rotasi    : x'=xp+(x-xp)cosθ-(y-yp)sinθ\n"
            "            y'=yp+(x-xp)sinθ+(y-yp)cosθ\n"
            "Shear-X   : x'=x+shx·y,  y'=y\n"
            "Shear-Y   : x'=x,  y'=y+shy·x\n"
            "Refleksi-X: x'=x,  y'=-y\n"
            "Refleksi-Y: x'=-x, y'=y\n"
            "Komposit  : S1·S2=S(sx1·sx2,sy1·sy2)\n"
            "            R1·R2=R(θ1+θ2)"
        )
        tk.Label(rumus_box, text=RUMUS, bg=C["info_bg"],
                 fg=C["green"], font=FONT_RUMUS,
                 justify=tk.LEFT, anchor="w", padx=6, pady=6
                 ).pack(fill=tk.X)

        # Riwayat 10 terakhir
        tk.Frame(card, bg=C["border"], height=1
                 ).pack(fill=tk.X, padx=10, pady=(4, 0))
        tk.Label(card, text="📋  10 AKSI TERAKHIR",
                 bg=C["card"], fg=C["accent2"], font=("Segoe UI", 9, "bold")
                 ).pack(anchor="w", padx=10, pady=(6, 2))
        self._history_text = tk.Text(
            card, height=6, bg=C["info_bg"], fg=C["muted"],
            font=FONT_RUMUS, bd=0, relief="flat",
            state="disabled", padx=6, pady=4,
            wrap=tk.WORD
        )
        self._history_text.pack(fill=tk.X, padx=10, pady=(0, 10))

        self._update_info_panel()

    # ── SECTION: TRANSFORMASI ────────────────

    def _build_transform_tabs(self, parent):
        tk.Label(parent, text="⚙  TRANSFORMASI",
                 bg=C["panel"], fg=C["white"], font=FONT_TITLE
                 ).pack(anchor="w", padx=8, pady=(6, 2))

        tab_bar = tk.Frame(parent, bg=C["panel"])
        tab_bar.pack(fill=tk.X, padx=8)

        TABS = [
            ("translate", "⟺ Geser"),
            ("scale",     "⤢ Skala"),
            ("rotate",    "↻ Putar"),
            ("shear",     "⟗ Shear"),
            ("reflect",   "⇆ Cermin"),
        ]
        self._tab_btns = {}
        for key, lbl in TABS:
            b = tk.Button(tab_bar, text=lbl,
                          bg=C["border"], fg=C["muted"],
                          activebackground=C["accent"],
                          activeforeground=C["white"],
                          font=("Segoe UI", 8, "bold"),
                          bd=0, cursor="hand2", pady=5, padx=5,
                          command=lambda k=key: self._switch_tab(k))
            b.pack(side=tk.LEFT, padx=1)
            self._tab_btns[key] = b

        self._tab_host = tk.Frame(parent, bg=C["card"],
                                  highlightthickness=1,
                                  highlightbackground=C["border"])
        self._tab_host.pack(fill=tk.X, padx=8, pady=6)

        self._tab_frames = {
            "translate": self._tab_translate(self._tab_host),
            "scale":     self._tab_scale(self._tab_host),
            "rotate":    self._tab_rotate(self._tab_host),
            "shear":     self._tab_shear(self._tab_host),
            "reflect":   self._tab_reflect(self._tab_host),
        }
        self._switch_tab("translate")

    def _switch_tab(self, key):
        for f in self._tab_frames.values():
            f.pack_forget()
        for k, b in self._tab_btns.items():
            b.config(bg=C["border"], fg=C["muted"])
        self._tab_frames[key].pack(fill=tk.X)
        self._tab_btns[key].config(bg=C["accent"], fg=C["white"])
        self._active_tab = key
        if key == "reflect":
            self._draw_cartesian_overlay()
        else:
            self._clear_cartesian_overlay()

    # ─── TAB TRANSLATE ───────────────────────

    def _tab_translate(self, host):
        f = tk.Frame(host, bg=C["card"])
        self._tab_head(f, "⟺ Translasi",
                       "x' = x + tx     y' = y + ty")

        pad = tk.Frame(f, bg=C["card"])
        pad.pack(pady=4)
        bc = dict(bg=C["border"], fg=C["white"],
                  activebackground=C["accent"], activeforeground=C["white"],
                  font=("Segoe UI", 16), bd=0, cursor="hand2", width=3, height=1)

        tk.Button(pad, text="▲", command=lambda: self._tdir(0, -1), **bc).grid(row=0, column=1, padx=2, pady=2)
        tk.Button(pad, text="◀", command=lambda: self._tdir(-1, 0), **bc).grid(row=1, column=0, padx=2, pady=2)
        tk.Frame(pad, bg=C["card"], width=42, height=34).grid(row=1, column=1)
        tk.Button(pad, text="▶", command=lambda: self._tdir(1, 0), **bc).grid(row=1, column=2, padx=2, pady=2)
        tk.Button(pad, text="▼", command=lambda: self._tdir(0, 1), **bc).grid(row=2, column=1, padx=2, pady=2)

        tk.Label(f, text="Langkah (tx = ty):", bg=C["card"],
                 fg=C["muted"], font=FONT_SMALL).pack(pady=(2, 0))
        self._t_step = tk.IntVar(value=20)
        srow = tk.Frame(f, bg=C["card"])
        srow.pack(fill=tk.X, padx=14)
        lbl = tk.Label(srow, text="20 px", bg=C["card"], fg=C["white"],
                       font=("Segoe UI", 10, "bold"), width=6)
        lbl.pack(side=tk.RIGHT)
        tk.Scale(srow, variable=self._t_step, from_=1, to=200,
                 orient=tk.HORIZONTAL, bg=C["card"], fg=C["white"],
                 troughcolor=C["border"], highlightthickness=0,
                 showvalue=False, length=160,
                 command=lambda v, l=lbl: l.config(text=f"{int(float(v))} px")
                 ).pack(side=tk.LEFT, fill=tk.X, expand=True)

        tk.Label(f, text="Preset:", bg=C["card"],
                 fg=C["muted"], font=FONT_SMALL).pack(pady=(2, 2))
        pr = tk.Frame(f, bg=C["card"])
        pr.pack()
        for v in [5, 10, 20, 50, 100]:
            tk.Button(pr, text=str(v),
                      command=lambda v=v: self._t_step.set(v),
                      bg=C["border"], fg=C["white"], bd=0, cursor="hand2",
                      font=FONT_SMALL, padx=6, pady=3
                      ).pack(side=tk.LEFT, padx=2)

        self._divider(f)
        tk.Label(f, text="Manual (tx, ty):", bg=C["card"],
                 fg=C["muted"], font=FONT_SMALL).pack(pady=(2, 4))
        er = tk.Frame(f, bg=C["card"])
        er.pack()
        self._dx = tk.StringVar(value="20")
        self._dy = tk.StringVar(value="0")
        self._entry_pair(er, "tx", self._dx, "ty", self._dy)
        self._apply_btn(f, self._translate_manual)
        return f

    def _tdir(self, sx, sy):
        if not self._chk(): return
        step = self._t_step.get()
        self.save_state()
        self.selected_shape.translate(sx*step, sy*step)
        self._refresh_info()

    def _translate_manual(self):
        if not self._chk(): return
        dx = self._fval(self._dx, "tx", 20)
        dy = self._fval(self._dy, "ty", 0)
        if dx is None or dy is None: return
        self.save_state()
        self.selected_shape.translate(dx, dy)
        self._status(f"Translate tx={dx:+.0f}, ty={dy:+.0f}.", "ok")
        self._refresh_info()

    # ─── TAB SCALE ───────────────────────────

    def _tab_scale(self, host):
        f = tk.Frame(host, bg=C["card"])
        self._tab_head(f, "⤢ Skala",
                       "x'=xf+(x-xf)·sx    y'=yf+(y-yf)·sy\n"
                       "xf,yf = centroid objek")

        tk.Label(f, text="Tombol cepat:", bg=C["card"],
                 fg=C["muted"], font=FONT_SMALL).pack(pady=(2, 2))
        r1 = tk.Frame(f, bg=C["card"])
        r1.pack()
        for lbl, sx, sy, clr in [
            ("¼×", 0.25, 0.25, "#ef4444"),
            ("½×", 0.5,  0.5,  C["red"]),
            ("¾×", 0.75, 0.75, "#fb923c"),
        ]:
            tk.Button(r1, text=lbl, bg=clr, fg=C["white"],
                      bd=0, cursor="hand2", font=("Segoe UI", 11, "bold"),
                      padx=10, pady=6,
                      command=lambda a=sx, b=sy: self._scale_q(a, b)
                      ).pack(side=tk.LEFT, padx=4)
        r2 = tk.Frame(f, bg=C["card"])
        r2.pack(pady=4)
        for lbl, sx, sy, clr in [
            ("1.5×", 1.5, 1.5, "#22c55e"),
            ("2×",   2.0, 2.0, C["green"]),
            ("3×",   3.0, 3.0, C["accent"]),
        ]:
            tk.Button(r2, text=lbl, bg=clr, fg=C["white"],
                      bd=0, cursor="hand2", font=("Segoe UI", 11, "bold"),
                      padx=10, pady=6,
                      command=lambda a=sx, b=sy: self._scale_q(a, b)
                      ).pack(side=tk.LEFT, padx=4)

        tk.Label(f, text="Slider seragam (sx = sy):", bg=C["card"],
                 fg=C["muted"], font=FONT_SMALL).pack(pady=(6, 0))
        self._sc_uni = tk.DoubleVar(value=1.5)
        srow = tk.Frame(f, bg=C["card"])
        srow.pack(fill=tk.X, padx=14)
        sc_lbl = tk.Label(srow, text="1.50×", bg=C["card"], fg=C["white"],
                          font=("Segoe UI", 10, "bold"), width=6)
        sc_lbl.pack(side=tk.RIGHT)
        tk.Scale(srow, variable=self._sc_uni, from_=0.1, to=4.0,
                 resolution=0.05, orient=tk.HORIZONTAL,
                 bg=C["card"], fg=C["white"],
                 troughcolor=C["border"], highlightthickness=0,
                 showvalue=False, length=160,
                 command=lambda v, l=sc_lbl: l.config(text=f"{float(v):.2f}×")
                 ).pack(side=tk.LEFT, fill=tk.X, expand=True)
        self._apply_btn(f, lambda: self._scale_q(self._sc_uni.get(), self._sc_uni.get()))

        self._divider(f)
        tk.Label(f, text="Manual (sx, sy):", bg=C["card"],
                 fg=C["muted"], font=FONT_SMALL).pack(pady=(2, 4))
        er = tk.Frame(f, bg=C["card"])
        er.pack()
        self._sx = tk.StringVar(value="1.5")
        self._sy = tk.StringVar(value="1.5")
        self._entry_pair(er, "sx", self._sx, "sy", self._sy)
        self._apply_btn(f, self._scale_manual)
        return f

    def _scale_q(self, sx, sy):
        if not self._chk(): return
        self.save_state()
        self.selected_shape.scale(sx, sy)
        self._status(f"Scale sx={sx}, sy={sy}.", "ok")
        self._refresh_info()

    def _scale_manual(self):
        if not self._chk(): return
        sx = self._fval(self._sx, "sx", 1.5)
        sy = self._fval(self._sy, "sy", 1.5)
        if sx is None or sy is None: return
        if sx == 0 or sy == 0:
            return self._status("Faktor tidak boleh 0!", "error")
        self.save_state()
        self.selected_shape.scale(sx, sy)
        self._status(f"Scale sx={sx}, sy={sy}.", "ok")
        self._refresh_info()

    # ─── TAB ROTATE ──────────────────────────

    def _tab_rotate(self, host):
        f = tk.Frame(host, bg=C["card"])
        self._tab_head(f, "↻ Rotasi",
                       "x'=xp+(x-xp)cosθ-(y-yp)sinθ\n"
                       "y'=yp+(x-xp)sinθ+(y-yp)cosθ\n"
                       "xp,yp = centroid (pivot point)")

        tk.Label(f, text="Searah jarum jam (θ<0):", bg=C["card"],
                 fg=C["muted"], font=FONT_SMALL).pack(pady=(2, 2))
        r1 = tk.Frame(f, bg=C["card"])
        r1.pack()
        for deg, lbl in [(-180,"180°"), (-90,"90°"), (-45,"45°"), (-15,"15°")]:
            tk.Button(r1, text=lbl, bg=C["red"], fg=C["white"],
                      bd=0, cursor="hand2", font=FONT_LABEL, padx=8, pady=5,
                      command=lambda d=deg: self._rot_q(d)
                      ).pack(side=tk.LEFT, padx=3)

        tk.Label(f, text="Berlawanan jarum jam (θ>0):", bg=C["card"],
                 fg=C["muted"], font=FONT_SMALL).pack(pady=(4, 2))
        r2 = tk.Frame(f, bg=C["card"])
        r2.pack()
        for deg, lbl in [(15,"+15°"), (45,"+45°"), (90,"+90°"), (180,"+180°")]:
            tk.Button(r2, text=lbl, bg=C["green"], fg=C["white"],
                      bd=0, cursor="hand2", font=FONT_LABEL, padx=8, pady=5,
                      command=lambda d=deg: self._rot_q(d)
                      ).pack(side=tk.LEFT, padx=3)

        tk.Label(f, text="Slider θ (derajat):", bg=C["card"],
                 fg=C["muted"], font=FONT_SMALL).pack(pady=(6, 0))
        self._rot_v = tk.IntVar(value=30)
        srow = tk.Frame(f, bg=C["card"])
        srow.pack(fill=tk.X, padx=14)
        rot_lbl = tk.Label(srow, text="+30°", bg=C["card"], fg=C["white"],
                           font=("Segoe UI", 10, "bold"), width=6)
        rot_lbl.pack(side=tk.RIGHT)
        tk.Scale(srow, variable=self._rot_v, from_=-180, to=180,
                 orient=tk.HORIZONTAL, bg=C["card"], fg=C["white"],
                 troughcolor=C["border"], highlightthickness=0,
                 showvalue=False, length=160,
                 command=lambda v, l=rot_lbl: l.config(text=f"{int(float(v)):+d}°")
                 ).pack(side=tk.LEFT, fill=tk.X, expand=True)
        self._apply_btn(f, lambda: self._rot_q(self._rot_v.get()))
        return f

    def _rot_q(self, deg):
        if not self._chk(): return
        self.save_state()
        self.selected_shape.rotate(deg)
        self._status(f"Rotate θ={deg:+d}°.", "ok")
        self._refresh_info()

    # ─── TAB SHEAR ───────────────────────────

    def _tab_shear(self, host):
        f = tk.Frame(host, bg=C["card"])
        self._tab_head(f, "⟗ Shear",
                       "Shear-X: x'=x+shx·y,  y'=y\n"
                       "Shear-Y: x'=x,  y'=y+shy·x")

        tk.Label(f, text="Shear Horizontal (shx):", bg=C["card"],
                 fg=C["muted"], font=FONT_SMALL).pack(pady=(4, 2))
        rx = tk.Frame(f, bg=C["card"])
        rx.pack()
        for v, lbl in [(-0.5,"−0.5"), (-0.3,"−0.3"), (-0.1,"−0.1"),
                        (0.1,"+0.1"), (0.3,"+0.3"),  (0.5,"+0.5")]:
            tk.Button(rx, text=lbl, bg=C["accent"], fg=C["white"],
                      bd=0, cursor="hand2", font=FONT_SMALL, padx=5, pady=5,
                      command=lambda v=v: self._shear_p(v, 0)
                      ).pack(side=tk.LEFT, padx=2)

        tk.Label(f, text="Shear Vertikal (shy):", bg=C["card"],
                 fg=C["muted"], font=FONT_SMALL).pack(pady=(6, 2))
        ry = tk.Frame(f, bg=C["card"])
        ry.pack()
        for v, lbl in [(-0.5,"−0.5"), (-0.3,"−0.3"), (-0.1,"−0.1"),
                        (0.1,"+0.1"), (0.3,"+0.3"),  (0.5,"+0.5")]:
            tk.Button(ry, text=lbl, bg=C["accent2"], fg=C["white"],
                      bd=0, cursor="hand2", font=FONT_SMALL, padx=5, pady=5,
                      command=lambda v=v: self._shear_p(0, v)
                      ).pack(side=tk.LEFT, padx=2)

        self._divider(f)
        tk.Label(f, text="Manual (shx, shy):", bg=C["card"],
                 fg=C["muted"], font=FONT_SMALL).pack(pady=(2, 4))
        er = tk.Frame(f, bg=C["card"])
        er.pack()
        self._shx = tk.StringVar(value="0.3")
        self._shy = tk.StringVar(value="0.0")
        self._entry_pair(er, "shx", self._shx, "shy", self._shy)
        self._apply_btn(f, self._shear_manual)
        return f

    def _shear_p(self, shx, shy):
        if not self._chk(): return
        self.save_state()
        self.selected_shape.shear(shx, shy)
        self._status(f"Shear shx={shx:+.2f}, shy={shy:+.2f}.", "ok")
        self._refresh_info()

    def _shear_manual(self):
        if not self._chk(): return
        shx = self._fval(self._shx, "shx", 0.3)
        shy = self._fval(self._shy, "shy", 0.0)
        if shx is None or shy is None: return
        self.save_state()
        self.selected_shape.shear(shx, shy)
        self._status(f"Shear shx={shx:+.2f}, shy={shy:+.2f}.", "ok")
        self._refresh_info()

    # ─── TAB REFLECT ─────────────────────────

    def _tab_reflect(self, host):
        f = tk.Frame(host, bg=C["card"])
        self._tab_head(f, "⇆ Refleksi",
                       "Refleksi-X: x'=x,  y'=-y\n"
                       "Refleksi-Y: x'=-x, y'=y\n"
                       "(relatif terhadap centroid)")

        illus = tk.Canvas(f, bg=C["card"], width=280, height=80,
                          highlightthickness=0)
        illus.pack(pady=4)
        illus.create_line(10, 40, 130, 40, fill=C["muted"], dash=(3, 3))
        illus.create_text(125, 32, text="X", fill=C["muted"], font=FONT_SMALL)
        illus.create_polygon(30,14,90,14,90,36, fill=C["accent"], outline=C["white"])
        illus.create_polygon(30,44,90,44,90,66, fill="#3b50b0", outline=C["white"])
        illus.create_text(60, 74, text="Cermin X", fill=C["muted"], font=FONT_SMALL)
        illus.create_line(185, 5, 185, 75, fill=C["muted"], dash=(3, 3))
        illus.create_text(188, 8, text="Y", fill=C["muted"], font=FONT_SMALL, anchor="w")
        illus.create_polygon(145,20,182,20,182,60, fill=C["green"], outline=C["white"])
        illus.create_polygon(188,20,225,20,188,60, fill="#1a6b40", outline=C["white"])
        illus.create_text(215, 74, text="Cermin Y", fill=C["muted"], font=FONT_SMALL)

        br = tk.Frame(f, bg=C["card"])
        br.pack(fill=tk.X, padx=14, pady=6)
        tk.Button(br, text="↕  Cermin Sumbu-X\n(Atas ↔ Bawah)",
                  command=self.reflect_x_shape,
                  bg=C["accent"], fg=C["white"],
                  activebackground=C["accent2"],
                  font=("Segoe UI", 10, "bold"),
                  bd=0, cursor="hand2", pady=12
                  ).pack(fill=tk.X, pady=3)
        tk.Button(br, text="↔  Cermin Sumbu-Y\n(Kiri ↔ Kanan)",
                  command=self.reflect_y_shape,
                  bg=C["accent2"], fg=C["white"],
                  activebackground=C["accent"],
                  font=("Segoe UI", 10, "bold"),
                  bd=0, cursor="hand2", pady=12
                  ).pack(fill=tk.X, pady=3)
        return f

    # ─────────────────────────────────────────
    # STATUS BAR
    # ─────────────────────────────────────────

    def _build_statusbar(self):
        bar = tk.Frame(self.root, bg=C["toolbar"], height=26)
        bar.pack(fill=tk.X, side=tk.BOTTOM)
        bar.pack_propagate(False)
        self._status_var = tk.StringVar(
            value="  Selamat datang! Pilih bentuk dari toolbar atas.")
        self._status_lbl = tk.Label(
            bar, textvariable=self._status_var,
            bg=C["toolbar"], fg=C["accent"],
            font=("Consolas", 8), anchor="w"
        )
        self._status_lbl.pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Label(bar,
                 text="Ctrl+Z Undo  ·  Ctrl+C Copy  ·  Del Hapus  ·  Arrow Key Geser  ",
                 bg=C["toolbar"], fg=C["muted"], font=("Segoe UI", 8)
                 ).pack(side=tk.RIGHT)

    # ─────────────────────────────────────────
    # WIDGET HELPERS
    # ─────────────────────────────────────────

    def _tab_head(self, parent, title, desc=""):
        tk.Label(parent, text=title, bg=C["card"], fg=C["white"],
                 font=("Segoe UI", 10, "bold")
                 ).pack(anchor="w", padx=10, pady=(8, 0))
        if desc:
            tk.Label(parent, text=desc, bg=C["card"], fg=C["green"],
                     font=FONT_RUMUS, justify=tk.LEFT
                     ).pack(anchor="w", padx=10, pady=(1, 4))

    def _divider(self, parent):
        tk.Frame(parent, bg=C["border"], height=1
                 ).pack(fill=tk.X, padx=10, pady=4)

    def _apply_btn(self, parent, cmd):
        tk.Button(parent, text="▶  Terapkan",
                  command=cmd,
                  bg=C["green"], fg="#0d1117",
                  activebackground="#5eead4",
                  font=("Segoe UI", 10, "bold"),
                  bd=0, cursor="hand2", pady=8
                  ).pack(fill=tk.X, padx=14, pady=6)

    def _on_canvas_resize(self, event):
        if self._active_tab == "reflect":
            self._draw_cartesian_overlay()

    def _draw_cartesian_overlay(self):
        self._clear_cartesian_overlay()
        w = self.canvas.winfo_width() or 1
        h = self.canvas.winfo_height() or 1
        cx, cy = w // 2, h // 2

        self.canvas.create_line(0, cy, w, cy,
                                fill="#334155", dash=(4, 4),
                                width=2, tags=self._cartesian_tag)
        self.canvas.create_line(cx, 0, cx, h,
                                fill="#334155", dash=(4, 4),
                                width=2, tags=self._cartesian_tag)
        self.canvas.create_oval(cx-4, cy-4, cx+4, cy+4,
                                outline="#f8fafc", width=2,
                                tags=self._cartesian_tag)
        self.canvas.create_text(cx+28, cy+14,
                                text="(0,0)", fill="#f8fafc",
                                font=FONT_MONO, tags=self._cartesian_tag)
        self.canvas.create_text(w-30, cy-12,
                                text="X", fill="#f8fafc",
                                font=FONT_SMALL, tags=self._cartesian_tag)
        self.canvas.create_text(cx+12, 14,
                                text="Y", fill="#f8fafc",
                                font=FONT_SMALL, tags=self._cartesian_tag)
        self.canvas.create_text(10, cy-14,
                                text="-X", fill="#94a3b8",
                                anchor="w", font=FONT_SMALL,
                                tags=self._cartesian_tag)
        self.canvas.create_text(cx-10, 10,
                                text="+Y", fill="#94a3b8",
                                anchor="e", font=FONT_SMALL,
                                tags=self._cartesian_tag)
        self.canvas.tag_lower(self._cartesian_tag)

    def _clear_cartesian_overlay(self):
        self.canvas.delete(self._cartesian_tag)

    def _entry_pair(self, parent, la, va, lb, vb):
        for lbl, var in [(la, va), (lb, vb)]:
            col = tk.Frame(parent, bg=C["card"])
            col.pack(side=tk.LEFT, padx=8)
            tk.Label(col, text=lbl+":", bg=C["card"], fg=C["muted"],
                     font=FONT_SMALL).pack()
            tk.Entry(col, textvariable=var, width=7,
                     font=FONT_MONO,
                     bg=C["info_bg"], fg=C["white"],
                     insertbackground=C["white"],
                     relief="flat", bd=4, justify="center"
                     ).pack()

    def _tooltip(self, w, text):
        tip = None
        def show(e):
            nonlocal tip
            x = w.winfo_rootx() + 20
            y = w.winfo_rooty() + w.winfo_height() + 4
            tip = tk.Toplevel(w)
            tip.wm_overrideredirect(True)
            tip.wm_geometry(f"+{x}+{y}")
            tk.Label(tip, text=text, bg="#1e293b", fg="white",
                     font=FONT_SMALL, padx=6, pady=3).pack()
        def hide(e):
            nonlocal tip
            if tip:
                tip.destroy(); tip = None
        w.bind("<Enter>", show)
        w.bind("<Leave>", hide)

    # ─────────────────────────────────────────
    # PARSE INPUT
    # ─────────────────────────────────────────

    def _fval(self, var, name, default):
        try:
            return float(var.get().strip().replace(",", "."))
        except ValueError:
            self._status(f"Input '{name}' tidak valid. Contoh: {default}", "error")
            return None

    def _chk(self):
        if not self.selected_shape:
            self._status("Pilih objek terlebih dahulu!", "warn")
            return False
        return True

    # ─────────────────────────────────────────
    # WARNA
    # ─────────────────────────────────────────

    def choose_color(self):
        res = colorchooser.askcolor(color=self._color_btn.cget("bg"),
                                    title="Pilih Warna")
        if res[1]:
            self._apply_color(res[1])

    def _apply_color(self, clr):
        self._color_btn.config(bg=clr)
        if self.selected_shape:
            self.save_state()
            self.selected_shape.change_color(clr)
            self._status(f"Warna → {clr}.", "ok")
        self._refresh_info()

    # ─────────────────────────────────────────
    # SHAPE FACTORY
    # ─────────────────────────────────────────

    def _ctr(self):
        self.canvas.update_idletasks()
        w = self.canvas.winfo_width()  or 800
        h = self.canvas.winfo_height() or 500
        return w // 2, h // 2

    def _make(self, pts, label):
        self.save_state()
        clr = self._color_btn.cget("bg")
        s = Shape(self.canvas, pts, clr, label)
        self.shapes.append(s)
        self._select(s)
        self._status(f"{label} ditambahkan.", "ok")

    def add_square(self):
        cx, cy = self._ctr(); d = 70
        self._make([(cx-d,cy-d),(cx+d,cy-d),(cx+d,cy+d),(cx-d,cy+d)], "Square")

    def add_rectangle(self):
        cx, cy = self._ctr()
        self._make([(cx-110,cy-55),(cx+110,cy-55),(cx+110,cy+55),(cx-110,cy+55)], "Rectangle")

    def add_triangle(self):
        cx, cy = self._ctr()
        self._make([(cx,cy-90),(cx-80,cy+60),(cx+80,cy+60)], "Triangle")

    def add_circle(self):
        cx, cy = self._ctr(); r, n = 75, 60
        self._make(
            [(cx+r*math.cos(2*math.pi*i/n), cy+r*math.sin(2*math.pi*i/n))
             for i in range(n)], "Circle")

    def add_parallelogram(self):
        cx, cy = self._ctr()
        self._make([(cx-80,cy-50),(cx+80,cy-50),(cx+110,cy+50),(cx-50,cy+50)],
                   "Parallelogram")

    def add_trapezoid(self):
        cx, cy = self._ctr()
        self._make([(cx-55,cy-50),(cx+55,cy-50),(cx+100,cy+50),(cx-100,cy+50)],
                   "Trapesium")

    def add_star(self):
        cx, cy = self._ctr(); ro, ri, n = 80, 35, 5
        pts = []
        for i in range(n*2):
            r = ro if i % 2 == 0 else ri
            a = math.radians(-90 + 360*i/(n*2))
            pts.append((cx+r*math.cos(a), cy+r*math.sin(a)))
        self._make(pts, "Bintang")

    # ─────────────────────────────────────────
    # SELEKSI & DRAG
    # ─────────────────────────────────────────

    def _select(self, shape):
        for s in self.shapes:
            s.set_selected(False)
        self.selected_shape = shape
        if shape:
            shape.set_selected(True)
            self.canvas.tag_raise(shape.id)
        self._refresh_info()

    def _on_click(self, event):
        hit = None
        for s in reversed(self.shapes):
            if s.hit_test(event.x, event.y):
                hit = s; break
        if hit:
            self._select(hit)
            self.drag_data.update(x=event.x, y=event.y, active=False)
        else:
            self._select(None)

    def _on_drag(self, event):
        if not self.selected_shape: return
        dx = event.x - self.drag_data["x"]
        dy = event.y - self.drag_data["y"]
        if not self.drag_data["active"] and (abs(dx) > 3 or abs(dy) > 3):
            self.save_state()
            self.drag_data["active"] = True
        if self.drag_data["active"]:
            self.selected_shape.translate(dx, dy)
            self.drag_data["x"] = event.x
            self.drag_data["y"] = event.y

    def _on_release(self, _):
        self.drag_data["active"] = False
        self._refresh_info()

    # ─────────────────────────────────────────
    # AKSI
    # ─────────────────────────────────────────

    def delete_shape(self):
        if not self.selected_shape:
            return self._status("Tidak ada objek terpilih.", "warn")
        self.save_state()
        lbl = self.selected_shape.label
        self.canvas.delete(self.selected_shape.id)
        self.shapes.remove(self.selected_shape)
        self.selected_shape = None
        self._status(f"{lbl} dihapus.", "ok")
        self._refresh_info()

    def copy_shape(self):
        if not self.selected_shape:
            return self._status("Tidak ada objek terpilih.", "warn")
        self.save_state()
        pts = [(x+30, y+30) for x, y in self.selected_shape.points]
        s = Shape(self.canvas, pts, self.selected_shape.color, self.selected_shape.label)
        # Copy juga riwayat transformasi
        s.tlog = self.selected_shape.tlog.copy()
        self.shapes.append(s)
        self._select(s)
        self._status(f"Copy {s.label} berhasil.", "ok")

    def reflect_x_shape(self):
        if not self._chk(): return
        self.save_state()
        self.selected_shape.reflect_x()
        self._status("Reflect sumbu X  (x'=x, y'=-y).", "ok")
        self._refresh_info()

    def reflect_y_shape(self):
        if not self._chk(): return
        self.save_state()
        self.selected_shape.reflect_y()
        self._status("Reflect sumbu Y  (x'=-x, y'=y).", "ok")
        self._refresh_info()

    # ─────────────────────────────────────────
    # KEYBOARD
    # ─────────────────────────────────────────

    def _bind_keys(self):
        self.root.bind("<Control-z>", self.undo)
        self.root.bind("<Control-Z>", self.undo)
        self.root.bind("<Control-y>", self.redo)
        self.root.bind("<Control-Y>", self.redo)
        self.root.bind("<Control-c>", lambda e: self.copy_shape())
        self.root.bind("<Delete>",    lambda e: self.delete_shape())
        self.root.bind("<Escape>",    lambda e: self._select(None))
        self.root.bind("<Up>",        lambda e: self._tdir(0, -1))
        self.root.bind("<Down>",      lambda e: self._tdir(0,  1))
        self.root.bind("<Left>",      lambda e: self._tdir(-1, 0))
        self.root.bind("<Right>",     lambda e: self._tdir(1,  0))


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":
    root = tk.Tk()
    try:
        root.iconbitmap(default="")
    except Exception:
        pass
    app = GraphicsApp(root)
    root.mainloop()
import tkinter as tk
from tkinter import colorchooser
import math


class Shape:

    def __init__(self, canvas, points, color):

        self.canvas = canvas
        self.points = points
        self.color = color
        self.id = None

        self.draw()

    def draw(self):

        if self.id:
            self.canvas.delete(self.id)

        flat = []

        for p in self.points:
            flat.extend(p)

        self.id = self.canvas.create_polygon(
            flat,
            fill=self.color,
            outline="white",
            width=3,
            smooth=False
        )

    def get_center(self):

        x = sum(p[0] for p in self.points) / len(self.points)
        y = sum(p[1] for p in self.points) / len(self.points)

        return x, y

    def translate(self, dx, dy):

        self.points = [
            (x + dx, y + dy)
            for x, y in self.points
        ]

        self.draw()

    def scale(self, sx, sy):

        cx, cy = self.get_center()

        new_points = []

        for x, y in self.points:

            x_new = cx + (x - cx) * sx
            y_new = cy + (y - cy) * sy

            new_points.append((x_new, y_new))

        self.points = new_points

        self.draw()

    def rotate(self, angle):

        cx, cy = self.get_center()

        rad = math.radians(angle)

        new_points = []

        for x, y in self.points:

            x_shift = x - cx
            y_shift = y - cy

            x_new = (
                x_shift * math.cos(rad)
                - y_shift * math.sin(rad)
            )

            y_new = (
                x_shift * math.sin(rad)
                + y_shift * math.cos(rad)
            )

            new_points.append((x_new + cx, y_new + cy))

        self.points = new_points

        self.draw()

    def shear(self, shx, shy):

        cx, cy = self.get_center()

        new_points = []

        for x, y in self.points:

            x_shift = x - cx
            y_shift = y - cy

            x_new = x_shift + shx * y_shift
            y_new = y_shift + shy * x_shift

            new_points.append((x_new + cx, y_new + cy))

        self.points = new_points

        self.draw()

    def reflect_x(self):

        cx, cy = self.get_center()

        self.points = [
            (x, 2 * cy - y)
            for x, y in self.points
        ]

        self.draw()

    def reflect_y(self):

        cx, cy = self.get_center()

        self.points = [
            (2 * cx - x, y)
            for x, y in self.points
        ]

        self.draw()

    def change_color(self, color):

        self.color = color

        self.draw()


class GraphicsApp:

    def __init__(self, root):

        self.root = root

        self.root.title("Graphic Transformation")
        self.root.geometry("1200x760")
        self.root.minsize(900, 600)
        self.root.configure(bg="#e2e8f0")

        self.selected_shape = None
        self.shapes = []

        self.drag_data = {"x": 0, "y": 0}

        self.delete_button = None

        self.undo_stack = []
        self.redo_stack = []

        self.create_ui()

    # ======================================================
    # STATE
    # ======================================================

    def save_state(self):

        state = []

        for shape in self.shapes:

            state.append({
                "points": shape.points.copy(),
                "color": shape.color
            })

        self.undo_stack.append(state)

        self.redo_stack.clear()

    def load_state(self, state):

        for shape in self.shapes:
            self.canvas.delete(shape.id)

        self.shapes.clear()

        if self.delete_button:
            self.canvas.delete(self.delete_button)
            self.delete_button = None

        for data in state:

            shape = Shape(
                self.canvas,
                data["points"],
                data["color"]
            )

            self.shapes.append(shape)

        self.selected_shape = None

    def undo(self):

        if self.undo_stack:

            current = []

            for shape in self.shapes:

                current.append({
                    "points": shape.points.copy(),
                    "color": shape.color
                })

            self.redo_stack.append(current)

            state = self.undo_stack.pop()

            self.load_state(state)

    def redo(self):

        if self.redo_stack:

            current = []

            for shape in self.shapes:

                current.append({
                    "points": shape.points.copy(),
                    "color": shape.color
                })

            self.undo_stack.append(current)

            state = self.redo_stack.pop()

            self.load_state(state)

    # ======================================================
    # UI
    # ======================================================

    def create_ui_legacy(self):

        header = tk.Frame(
            self.root,
            bg="#0f172a",
            height=190
        )

        header.pack(fill=tk.X)

        # ======================================================
        # COLOR
        # ======================================================

        color_container = tk.Frame(
            header,
            bg="#1e293b",
            width=180,
            height=145,
            bd=1,
            relief="solid"
        )

        color_container.pack(
            side=tk.LEFT,
            padx=(18, 10),
            pady=18
        )

        color_container.pack_propagate(False)

        tk.Label(
            color_container,
            text="WARNA",
            bg="#1e293b",
            fg="white",
            font=("Segoe UI", 12, "bold")
        ).pack(anchor="w", padx=12, pady=(8, 0))

        color_row = tk.Frame(
            color_container,
            bg="#1e293b"
        )

        color_row.pack(expand=True)

        self.color_preview = tk.Frame(
            color_row,
            bg="#3b82f6",
            width=55,
            height=55,
            bd=2,
            relief="solid"
        )

        self.color_preview.grid(
            row=0,
            column=0,
            padx=(0, 12)
        )

        tk.Button(
            color_row,
            text="🎨",
            command=self.choose_color,
            bg="#2563eb",
            fg="white",
            font=("Segoe UI", 12, "bold"),
            bd=0,
            cursor="hand2",
            width=4,
            height=1
        ).grid(row=0, column=1)

        # ======================================================
        # SHAPE
        # ======================================================

        shape_container = tk.Frame(
            header,
            bg="#1e293b",
            width=250,
            height=145,
            bd=1,
            relief="solid"
        )

        shape_container.pack(
            side=tk.LEFT,
            padx=10,
            pady=18
        )

        shape_container.pack_propagate(False)

        tk.Label(
            shape_container,
            text="BENTUK",
            bg="#1e293b",
            fg="white",
            font=("Segoe UI", 12, "bold")
        ).pack(anchor="w", padx=12, pady=(8, 0))

        shape_row = tk.Frame(
            shape_container,
            bg="#1e293b"
        )

        shape_row.pack(expand=True)

        shape_btn = {
            "font": ("Segoe UI", 14, "bold"),
            "bg": "#334155",
            "fg": "white",
            "activebackground": "#475569",
            "activeforeground": "white",
            "bd": 0,
            "cursor": "hand2",
            "width": 4,
            "height": 1,
            "padx": 4,
            "pady": 2
        }

        tk.Button(
            shape_row,
            text="■",
            command=self.add_square,
            **shape_btn
        ).grid(row=0, column=0, padx=6, pady=5)

        tk.Button(
            shape_row,
            text="▬",
            command=self.add_rectangle,
            **shape_btn
        ).grid(row=0, column=1, padx=6, pady=5)

        tk.Button(
            shape_row,
            text="▲",
            command=self.add_triangle,
            **shape_btn
        ).grid(row=0, column=2, padx=6, pady=5)

        tk.Button(
            shape_row,
            text="●",
            command=self.add_circle,
            **shape_btn
        ).grid(row=1, column=0, padx=6, pady=5)

        tk.Button(
            shape_row,
            text="▱",
            command=self.add_parallelogram,
            **shape_btn
        ).grid(row=1, column=1, padx=6, pady=5)

        tk.Button(
            shape_row,
            text="⏢",
            command=self.add_trapezoid,
            **shape_btn
        ).grid(row=1, column=2, padx=6, pady=5)

        # ======================================================
        # TRANSFORM
        # ======================================================

        transform_container = tk.Frame(
            header,
            bg="#1e293b",
            width=760,
            height=145,
            bd=1,
            relief="solid"
        )

        transform_container.pack(
            side=tk.LEFT,
            padx=10,
            pady=18
        )

        transform_container.pack_propagate(False)

        tk.Label(
            transform_container,
            text="TRANSFORMASI",
            bg="#1e293b",
            fg="white",
            font=("Segoe UI", 12, "bold")
        ).pack(anchor="w", padx=12, pady=(8, 0))

        transform_bar = tk.Frame(
            transform_container,
            bg="#1e293b"
        )

        transform_bar.pack(
            padx=12,
            pady=10
        )

        entry_style = {
            "font": ("Segoe UI", 10),
            "justify": "center",
            "bg": "#f8fafc",
            "width": 5
        }

        btn_style = {
            "font": ("Segoe UI", 9, "bold"),
            "bg": "#2563eb",
            "fg": "white",
            "activebackground": "#1d4ed8",
            "activeforeground": "white",
            "bd": 0,
            "cursor": "hand2",
            "padx": 8,
            "pady": 4
        }

        # TRANSLATE

        translate_frame = tk.Frame(
            transform_bar,
            bg="#1e293b"
        )

        translate_frame.grid(row=0, column=0, padx=10)

        tk.Label(
            translate_frame,
            text="Translate",
            bg="#1e293b",
            fg="white"
        ).pack()

        translate_input = tk.Frame(
            translate_frame,
            bg="#1e293b"
        )

        translate_input.pack(pady=3)

        tk.Label(
            translate_input,
            text="X",
            bg="#1e293b",
            fg="white"
        ).grid(row=0, column=0)

        self.dx_entry = tk.Entry(
            translate_input,
            **entry_style
        )

        self.dx_entry.insert(0, "20")

        self.dx_entry.grid(row=0, column=1, padx=3)

        tk.Label(
            translate_input,
            text="Y",
            bg="#1e293b",
            fg="white"
        ).grid(row=0, column=2)

        self.dy_entry = tk.Entry(
            translate_input,
            **entry_style
        )

        self.dy_entry.insert(0, "20")

        self.dy_entry.grid(row=0, column=3, padx=3)

        tk.Button(
            translate_frame,
            text="Apply",
            command=self.translate_shape,
            **btn_style
        ).pack()

        # SCALE

        scale_frame = tk.Frame(
            transform_bar,
            bg="#1e293b"
        )

        scale_frame.grid(row=0, column=1, padx=10)

        tk.Label(
            scale_frame,
            text="Scale",
            bg="#1e293b",
            fg="white"
        ).pack()

        scale_input = tk.Frame(
            scale_frame,
            bg="#1e293b"
        )

        scale_input.pack(pady=3)

        tk.Label(
            scale_input,
            text="X",
            bg="#1e293b",
            fg="white"
        ).grid(row=0, column=0)

        self.sx_entry = tk.Entry(
            scale_input,
            **entry_style
        )

        self.sx_entry.insert(0, "1.2")

        self.sx_entry.grid(row=0, column=1, padx=3)

        tk.Label(
            scale_input,
            text="Y",
            bg="#1e293b",
            fg="white"
        ).grid(row=0, column=2)

        self.sy_entry = tk.Entry(
            scale_input,
            **entry_style
        )

        self.sy_entry.insert(0, "1.2")

        self.sy_entry.grid(row=0, column=3, padx=3)

        tk.Button(
            scale_frame,
            text="Apply",
            command=self.scale_shape,
            **btn_style
        ).pack()

        # ROTATE

        rotate_frame = tk.Frame(
            transform_bar,
            bg="#1e293b"
        )

        rotate_frame.grid(row=0, column=2, padx=10)

        tk.Label(
            rotate_frame,
            text="Rotate",
            bg="#1e293b",
            fg="white"
        ).pack()

        self.angle_entry = tk.Entry(
            rotate_frame,
            **entry_style
        )

        self.angle_entry.insert(0, "30")

        self.angle_entry.pack(pady=3)

        tk.Button(
            rotate_frame,
            text="Apply",
            command=self.rotate_shape,
            **btn_style
        ).pack()

        # SHEAR

        shear_frame = tk.Frame(
            transform_bar,
            bg="#1e293b"
        )

        shear_frame.grid(row=0, column=3, padx=10)

        tk.Label(
            shear_frame,
            text="Shear",
            bg="#1e293b",
            fg="white"
        ).pack()

        shear_input = tk.Frame(
            shear_frame,
            bg="#1e293b"
        )

        shear_input.pack(pady=3)

        tk.Label(
            shear_input,
            text="X",
            bg="#1e293b",
            fg="white"
        ).grid(row=0, column=0)

        self.shx_entry = tk.Entry(
            shear_input,
            **entry_style
        )

        self.shx_entry.insert(0, "0.3")

        self.shx_entry.grid(row=0, column=1, padx=3)

        tk.Label(
            shear_input,
            text="Y",
            bg="#1e293b",
            fg="white"
        ).grid(row=0, column=2)

        self.shy_entry = tk.Entry(
            shear_input,
            **entry_style
        )

        self.shy_entry.insert(0, "0.0")

        self.shy_entry.grid(row=0, column=3, padx=3)

        tk.Button(
            shear_frame,
            text="Apply",
            command=self.shear_shape,
            **btn_style
        ).pack()

        # REFLECTION

        reflect_frame = tk.Frame(
            transform_bar,
            bg="#1e293b"
        )

        reflect_frame.grid(row=0, column=4, padx=10)

        tk.Label(
            reflect_frame,
            text="Reflection",
            bg="#1e293b",
            fg="white"
        ).pack(pady=(0, 6))

        tk.Button(
            reflect_frame,
            text="Reflect X",
            command=self.reflect_x_shape,
            **btn_style
        ).pack(pady=2)

        tk.Button(
            reflect_frame,
            text="Reflect Y",
            command=self.reflect_y_shape,
            **btn_style
        ).pack(pady=2)

        # ======================================================
        # ACTION
        # ======================================================

        action_frame = tk.Frame(
            header,
            bg="#1e293b",
            width=220,
            height=145,
            bd=1,
            relief="solid"
        )

        action_frame.pack(
            side=tk.LEFT,
            padx=10,
            pady=18
        )

        action_frame.pack_propagate(False)

        tk.Label(
            action_frame,
            text="AKSI",
            bg="#1e293b",
            fg="white",
            font=("Segoe UI", 12, "bold")
        ).pack(anchor="w", padx=12, pady=(8, 10))

        action_btn = {
            "font": ("Segoe UI", 10, "bold"),
            "bg": "#2563eb",
            "fg": "white",
            "bd": 0,
            "cursor": "hand2",
            "width": 12,
            "pady": 5
        }

        tk.Button(
            action_frame,
            text="📋 Copy",
            command=self.copy_shape,
            **action_btn
        ).pack(pady=4)

        tk.Button(
            action_frame,
            text="↶ Undo",
            command=self.undo,
            **action_btn
        ).pack(pady=4)

        tk.Button(
            action_frame,
            text="↷ Redo",
            command=self.redo,
            **action_btn
        ).pack(pady=4)

        # ======================================================
        # CANVAS
        # ======================================================

        self.canvas = tk.Canvas(
            self.root,
            bg="white",
            highlightthickness=0
        )

        self.canvas.pack(
            fill=tk.BOTH,
            expand=True,
            padx=12,
            pady=12
        )

        self.canvas.bind("<Button-1>", self.select_shape)
        self.canvas.bind("<B1-Motion>", self.drag_shape)

    def create_ui(self):

        app_frame = tk.Frame(
            self.root,
            bg="#e2e8f0"
        )

        app_frame.pack(
            fill=tk.BOTH,
            expand=True
        )

        sidebar_shell = tk.Frame(
            app_frame,
            bg="#0f172a",
            width=320
        )

        sidebar_shell.pack(
            side=tk.LEFT,
            fill=tk.Y
        )

        sidebar_shell.pack_propagate(False)

        sidebar_canvas = tk.Canvas(
            sidebar_shell,
            bg="#0f172a",
            highlightthickness=0
        )

        sidebar_scroll = tk.Scrollbar(
            sidebar_shell,
            orient=tk.VERTICAL,
            command=sidebar_canvas.yview
        )

        sidebar = tk.Frame(
            sidebar_canvas,
            bg="#0f172a"
        )

        sidebar_window = sidebar_canvas.create_window(
            (0, 0),
            window=sidebar,
            anchor="nw"
        )

        sidebar_canvas.configure(
            yscrollcommand=sidebar_scroll.set
        )

        sidebar_canvas.pack(
            side=tk.LEFT,
            fill=tk.BOTH,
            expand=True
        )

        sidebar_scroll.pack(
            side=tk.RIGHT,
            fill=tk.Y
        )

        def update_sidebar_scroll(_event=None):

            sidebar_canvas.configure(
                scrollregion=sidebar_canvas.bbox("all")
            )

        def resize_sidebar(event):

            sidebar_canvas.itemconfigure(
                sidebar_window,
                width=event.width
            )

        def on_mousewheel(event):

            x = self.root.winfo_pointerx()
            y = self.root.winfo_pointery()
            target = self.root.winfo_containing(x, y)

            if target and str(target).startswith(str(sidebar_canvas)):

                sidebar_canvas.yview_scroll(
                    int(-1 * (event.delta / 120)),
                    "units"
                )

        sidebar.bind("<Configure>", update_sidebar_scroll)
        sidebar_canvas.bind("<Configure>", resize_sidebar)
        self.root.bind_all("<MouseWheel>", on_mousewheel)

        canvas_area = tk.Frame(
            app_frame,
            bg="#e2e8f0"
        )

        canvas_area.pack(
            side=tk.LEFT,
            fill=tk.BOTH,
            expand=True
        )

        tk.Label(
            sidebar,
            text="Graphic Transformation",
            bg="#0f172a",
            fg="white",
            font=("Segoe UI", 16, "bold")
        ).pack(anchor="w", padx=18, pady=(18, 4))

        tk.Label(
            sidebar,
            text="Pilih bentuk, klik objek di canvas, lalu ubah transformasinya.",
            bg="#0f172a",
            fg="#cbd5e1",
            font=("Segoe UI", 9),
            wraplength=260,
            justify=tk.LEFT
        ).pack(anchor="w", padx=18, pady=(0, 14))

        def make_section(title):

            section = tk.Frame(
                sidebar,
                bg="#1e293b",
                highlightthickness=1,
                highlightbackground="#334155"
            )

            section.pack(
                fill=tk.X,
                padx=14,
                pady=8
            )

            tk.Label(
                section,
                text=title,
                bg="#1e293b",
                fg="white",
                font=("Segoe UI", 11, "bold")
            ).pack(anchor="w", padx=12, pady=(10, 8))

            body = tk.Frame(
                section,
                bg="#1e293b"
            )

            body.pack(fill=tk.X, padx=12, pady=(0, 12))

            return body

        def grid_columns(parent, count):

            for index in range(count):

                parent.grid_columnconfigure(
                    index,
                    weight=1,
                    uniform="controls"
                )

        entry_style = {
            "font": ("Segoe UI", 10),
            "justify": "center",
            "bg": "#f8fafc",
            "width": 7,
            "relief": "flat"
        }

        primary_btn = {
            "font": ("Segoe UI", 10, "bold"),
            "bg": "#2563eb",
            "fg": "white",
            "activebackground": "#1d4ed8",
            "activeforeground": "white",
            "bd": 0,
            "cursor": "hand2",
            "pady": 7
        }

        secondary_btn = {
            "font": ("Segoe UI", 10, "bold"),
            "bg": "#334155",
            "fg": "white",
            "activebackground": "#475569",
            "activeforeground": "white",
            "bd": 0,
            "cursor": "hand2",
            "pady": 8
        }

        color_row = make_section("WARNA")

        self.color_preview = tk.Frame(
            color_row,
            bg="#3b82f6",
            width=48,
            height=36,
            bd=2,
            relief="solid"
        )

        self.color_preview.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(0, 8)
        )

        tk.Button(
            color_row,
            text="Pilih Warna",
            command=self.choose_color,
            **primary_btn
        ).grid(row=0, column=1, sticky="ew")

        color_row.grid_columnconfigure(1, weight=1)

        shape_row = make_section("BENTUK")
        grid_columns(shape_row, 2)

        shape_buttons = [
            ("Square", self.add_square),
            ("Rectangle", self.add_rectangle),
            ("Triangle", self.add_triangle),
            ("Circle", self.add_circle),
            ("Parallelogram", self.add_parallelogram),
            ("Trapezoid", self.add_trapezoid),
        ]

        for index, (label, command) in enumerate(shape_buttons):

            tk.Button(
                shape_row,
                text=label,
                command=command,
                **secondary_btn
            ).grid(
                row=index // 2,
                column=index % 2,
                sticky="ew",
                padx=4,
                pady=4
            )

        transform_bar = make_section("TRANSFORMASI")
        transform_bar.grid_columnconfigure(0, weight=1)

        def make_transform_group(title, row):

            group = tk.Frame(
                transform_bar,
                bg="#263449"
            )

            group.grid(
                row=row,
                column=0,
                sticky="ew",
                pady=5
            )

            tk.Label(
                group,
                text=title,
                bg="#263449",
                fg="white",
                font=("Segoe UI", 10, "bold")
            ).grid(
                row=0,
                column=0,
                columnspan=2,
                sticky="w",
                padx=10,
                pady=(8, 4)
            )

            group.grid_columnconfigure(0, weight=1)

            return group

        def labeled_entry(parent, label, entry, column):

            label_column = column * 2
            entry_column = label_column + 1

            tk.Label(
                parent,
                text=label,
                bg="#263449",
                fg="white"
            ).grid(
                row=1,
                column=label_column,
                sticky="w",
                padx=(0, 4)
            )

            entry.grid(
                row=1,
                column=entry_column,
                sticky="ew",
                padx=(0, 8)
            )

            parent.grid_columnconfigure(entry_column, weight=1)

        translate_frame = make_transform_group("Translate", 0)
        translate_inputs = tk.Frame(translate_frame, bg="#263449")
        translate_inputs.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 8))
        translate_inputs.grid_columnconfigure(0, weight=1)
        translate_inputs.grid_columnconfigure(1, weight=1)

        self.dx_entry = tk.Entry(translate_inputs, **entry_style)
        self.dx_entry.insert(0, "20")
        self.dy_entry = tk.Entry(translate_inputs, **entry_style)
        self.dy_entry.insert(0, "20")
        labeled_entry(translate_inputs, "X", self.dx_entry, 0)
        labeled_entry(translate_inputs, "Y", self.dy_entry, 1)

        tk.Button(
            translate_frame,
            text="Apply",
            command=self.translate_shape,
            **primary_btn
        ).grid(row=1, column=1, sticky="ew", padx=(0, 10), pady=(0, 8))

        scale_frame = make_transform_group("Scale", 1)
        scale_inputs = tk.Frame(scale_frame, bg="#263449")
        scale_inputs.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 8))
        scale_inputs.grid_columnconfigure(0, weight=1)
        scale_inputs.grid_columnconfigure(1, weight=1)

        self.sx_entry = tk.Entry(scale_inputs, **entry_style)
        self.sx_entry.insert(0, "1.2")
        self.sy_entry = tk.Entry(scale_inputs, **entry_style)
        self.sy_entry.insert(0, "1.2")
        labeled_entry(scale_inputs, "X", self.sx_entry, 0)
        labeled_entry(scale_inputs, "Y", self.sy_entry, 1)

        tk.Button(
            scale_frame,
            text="Apply",
            command=self.scale_shape,
            **primary_btn
        ).grid(row=1, column=1, sticky="ew", padx=(0, 10), pady=(0, 8))

        rotate_frame = make_transform_group("Rotate", 2)

        self.angle_entry = tk.Entry(
            rotate_frame,
            **entry_style
        )

        self.angle_entry.insert(0, "30")
        self.angle_entry.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 8))

        tk.Button(
            rotate_frame,
            text="Apply",
            command=self.rotate_shape,
            **primary_btn
        ).grid(row=1, column=1, sticky="ew", padx=(0, 10), pady=(0, 8))

        shear_frame = make_transform_group("Shear", 3)
        shear_inputs = tk.Frame(shear_frame, bg="#263449")
        shear_inputs.grid(row=1, column=0, sticky="ew", padx=10, pady=(0, 8))
        shear_inputs.grid_columnconfigure(0, weight=1)
        shear_inputs.grid_columnconfigure(1, weight=1)

        self.shx_entry = tk.Entry(shear_inputs, **entry_style)
        self.shx_entry.insert(0, "0.3")
        self.shy_entry = tk.Entry(shear_inputs, **entry_style)
        self.shy_entry.insert(0, "0.0")
        labeled_entry(shear_inputs, "X", self.shx_entry, 0)
        labeled_entry(shear_inputs, "Y", self.shy_entry, 1)

        tk.Button(
            shear_frame,
            text="Apply",
            command=self.shear_shape,
            **primary_btn
        ).grid(row=1, column=1, sticky="ew", padx=(0, 10), pady=(0, 8))

        reflect_frame = make_transform_group("Reflection", 4)
        grid_columns(reflect_frame, 2)

        tk.Button(
            reflect_frame,
            text="Reflect X",
            command=self.reflect_x_shape,
            **primary_btn
        ).grid(row=1, column=0, sticky="ew", padx=(10, 4), pady=(0, 10))

        tk.Button(
            reflect_frame,
            text="Reflect Y",
            command=self.reflect_y_shape,
            **primary_btn
        ).grid(row=1, column=1, sticky="ew", padx=(4, 10), pady=(0, 10))

        action_frame = make_section("AKSI")
        grid_columns(action_frame, 2)

        tk.Button(
            action_frame,
            text="Undo",
            command=self.undo,
            **primary_btn
        ).grid(row=0, column=0, sticky="ew", padx=4, pady=4)

        tk.Button(
            action_frame,
            text="Redo",
            command=self.redo,
            **primary_btn
        ).grid(row=0, column=1, sticky="ew", padx=4, pady=4)

        tk.Button(
            action_frame,
            text="Copy",
            command=self.copy_shape,
            **primary_btn
        ).grid(row=1, column=0, columnspan=2, sticky="ew", padx=4, pady=4)

        self.canvas = tk.Canvas(
            canvas_area,
            bg="white",
            highlightthickness=0
        )

        self.canvas.pack(
            fill=tk.BOTH,
            expand=True,
            padx=14,
            pady=14
        )

        self.canvas.bind("<Button-1>", self.select_shape)
        self.canvas.bind("<B1-Motion>", self.drag_shape)

    # ======================================================
    # COLOR
    # ======================================================

    def choose_color(self):

        color = colorchooser.askcolor()[1]

        if color:

            self.color_preview.config(bg=color)

            if self.selected_shape:

                self.save_state()

                self.selected_shape.change_color(color)

    # ======================================================
    # SHAPE
    # ======================================================

    def create_shape(self, points):

        self.save_state()

        color = self.color_preview.cget("bg")

        shape = Shape(
            self.canvas,
            points,
            color
        )

        self.shapes.append(shape)

        self.selected_shape = shape

    def add_square(self):

        points = [
            (100, 100),
            (220, 100),
            (220, 220),
            (100, 220)
        ]

        self.create_shape(points)

    def add_rectangle(self):

        points = [
            (300, 100),
            (500, 100),
            (500, 220),
            (300, 220)
        ]

        self.create_shape(points)

    def add_triangle(self):

        points = [
            (650, 100),
            (560, 260),
            (740, 260)
        ]

        self.create_shape(points)

    def add_circle(self):

        points = []

        r = 80

        self.canvas.update_idletasks()

        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()

        cx = canvas_width / 2
        cy = canvas_height / 2

        if canvas_width > 1:

            cx = max(r + 30, min(cx, canvas_width - r - 30))

        if canvas_height > 1:

            cy = max(r + 30, min(cy, canvas_height - r - 30))

        for i in range(50):

            angle = 2 * math.pi * i / 50

            x = cx + r * math.cos(angle)
            y = cy + r * math.sin(angle)

            points.append((x, y))

        self.create_shape(points)

    def add_parallelogram(self):

        points = [
            (200, 350),
            (380, 350),
            (460, 470),
            (280, 470)
        ]

        self.create_shape(points)

    def add_trapezoid(self):

        points = [
            (300, 350),
            (420, 350),
            (500, 470),
            (220, 470)
        ]

        self.create_shape(points)

    # ======================================================
    # SELECT
    # ======================================================

    def select_shape(self, event):

        item = self.canvas.find_closest(
            event.x,
            event.y
        )

        found = False

        for shape in self.shapes:

            if shape.id == item[0]:

                found = True

                self.selected_shape = shape

                self.drag_data["x"] = event.x
                self.drag_data["y"] = event.y

                for s in self.shapes:

                    self.canvas.itemconfig(
                        s.id,
                        width=3
                    )

                self.canvas.itemconfig(
                    shape.id,
                    width=6
                )

                self.show_delete_button(shape)

                break

        if not found:

            self.selected_shape = None

            if self.delete_button:

                self.canvas.delete(self.delete_button)

                self.delete_button = None

    def show_delete_button(self, shape):

        if self.delete_button:

            self.canvas.delete(self.delete_button)

        bbox = self.canvas.bbox(shape.id)

        if bbox:

            _left, top, right, _bottom = bbox
            canvas_width = self.canvas.winfo_width()

            x = right + 16
            y = top - 16

            if canvas_width > 1:

                x = min(x, canvas_width - 18)

            y = max(y, 18)

        else:

            x, y = shape.get_center()

        self.delete_button = self.canvas.create_text(
            x,
            y,
            text="X",
            font=("Segoe UI", 18, "bold"),
            fill="red"
        )

        self.canvas.tag_raise(self.delete_button)

        self.canvas.tag_bind(
            self.delete_button,
            "<Button-1>",
            lambda e: self.delete_shape()
        )

    def drag_shape(self, event):

        if self.selected_shape:

            dx = event.x - self.drag_data["x"]
            dy = event.y - self.drag_data["y"]

            self.selected_shape.translate(dx, dy)

            self.drag_data["x"] = event.x
            self.drag_data["y"] = event.y

            self.show_delete_button(self.selected_shape)

    def delete_shape(self):

        if self.selected_shape:

            self.save_state()

            self.canvas.delete(self.selected_shape.id)

            if self.delete_button:

                self.canvas.delete(self.delete_button)

                self.delete_button = None

            self.shapes.remove(self.selected_shape)

            self.selected_shape = None

    # ======================================================
    # COPY
    # ======================================================

    def copy_shape(self):

        if self.selected_shape:

            self.save_state()

            new_points = []

            for x, y in self.selected_shape.points:

                new_points.append((x + 40, y + 40))

            new_shape = Shape(
                self.canvas,
                new_points,
                self.selected_shape.color
            )

            self.shapes.append(new_shape)

            self.selected_shape = new_shape

    # ======================================================
    # TRANSFORM
    # ======================================================

    def translate_shape(self):

        if self.selected_shape:

            self.save_state()

            dx = float(self.dx_entry.get())
            dy = float(self.dy_entry.get())

            self.selected_shape.translate(dx, dy)

            self.show_delete_button(self.selected_shape)

    def scale_shape(self):

        if self.selected_shape:

            self.save_state()

            sx = float(self.sx_entry.get())
            sy = float(self.sy_entry.get())

            self.selected_shape.scale(sx, sy)

            self.show_delete_button(self.selected_shape)

    def rotate_shape(self):

        if self.selected_shape:

            self.save_state()

            angle = float(self.angle_entry.get())

            self.selected_shape.rotate(angle)

            self.show_delete_button(self.selected_shape)

    def shear_shape(self):

        if self.selected_shape:

            self.save_state()

            shx = float(self.shx_entry.get())
            shy = float(self.shy_entry.get())

            self.selected_shape.shear(shx, shy)

            self.show_delete_button(self.selected_shape)

    def reflect_x_shape(self):

        if self.selected_shape:

            self.save_state()

            self.selected_shape.reflect_x()

            self.show_delete_button(self.selected_shape)

    def reflect_y_shape(self):

        if self.selected_shape:

            self.save_state()

            self.selected_shape.reflect_y()

            self.show_delete_button(self.selected_shape)


root = tk.Tk()

app = GraphicsApp(root)

root.mainloop()