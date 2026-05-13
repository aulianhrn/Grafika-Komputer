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
        self.root.geometry("1650x900")
        self.root.configure(bg="#e2e8f0")

        self.selected_shape = None
        self.shapes = []

        self.drag_data = {"x": 0, "y": 0}

        self.create_ui()

    # ======================================================
    # UI
    # ======================================================

    def create_ui(self):

        # ======================================================
        # APPBAR
        # ======================================================
        header = tk.Frame(
            self.root,
            bg="#0f172a",
            height=190
        )

        header.pack(fill=tk.X)

        # ======================================================
        # COLOR CONTAINER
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
        # SHAPE CONTAINER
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

        # BARIS 1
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

        # BARIS 2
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
        # TRANSFORM CONTAINER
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
            fg="white",
            font=("Segoe UI", 9, "bold")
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
            fg="white",
            font=("Segoe UI", 9, "bold")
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
            fg="white",
            font=("Segoe UI", 9, "bold")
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
            fg="white",
            font=("Segoe UI", 9, "bold")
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
            fg="white",
            font=("Segoe UI", 9, "bold")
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

        self.root.bind("<Delete>", self.delete_shape)

    # ======================================================
    # COLOR
    # ======================================================

    def choose_color(self):

        color = colorchooser.askcolor()[1]

        if color:

            self.color_preview.config(bg=color)

            if self.selected_shape:
                self.selected_shape.change_color(color)

    # ======================================================
    # CREATE SHAPES
    # ======================================================

    def create_shape(self, points):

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

        cx = 950
        cy = 180
        r = 80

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
    # SELECT & DRAG
    # ======================================================

    def select_shape(self, event):

        item = self.canvas.find_closest(
            event.x,
            event.y
        )

        for shape in self.shapes:

            if shape.id == item[0]:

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

                break

    def drag_shape(self, event):

        if self.selected_shape:

            dx = event.x - self.drag_data["x"]
            dy = event.y - self.drag_data["y"]

            self.selected_shape.translate(dx, dy)

            self.drag_data["x"] = event.x
            self.drag_data["y"] = event.y

    def delete_shape(self, event=None):

        if self.selected_shape:

            self.canvas.delete(self.selected_shape.id)

            self.shapes.remove(self.selected_shape)

            self.selected_shape = None

    # ======================================================
    # TRANSFORMATIONS
    # ======================================================

    def translate_shape(self):

        if self.selected_shape:

            dx = float(self.dx_entry.get())
            dy = float(self.dy_entry.get())

            self.selected_shape.translate(dx, dy)

    def scale_shape(self):

        if self.selected_shape:

            sx = float(self.sx_entry.get())
            sy = float(self.sy_entry.get())

            self.selected_shape.scale(sx, sy)

    def rotate_shape(self):

        if self.selected_shape:

            angle = float(self.angle_entry.get())

            self.selected_shape.rotate(angle)

    def shear_shape(self):

        if self.selected_shape:

            shx = float(self.shx_entry.get())
            shy = float(self.shy_entry.get())

            self.selected_shape.shear(shx, shy)

    def reflect_x_shape(self):

        if self.selected_shape:

            self.selected_shape.reflect_x()

    def reflect_y_shape(self):

        if self.selected_shape:

            self.selected_shape.reflect_y()


root = tk.Tk()

app = GraphicsApp(root)

root.mainloop()