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
