import tkinter as tk
import math

TEXT = "#e5e7eb"
AXIS = "#94a3b8"
BG = "#111827"
GRID = "#293548"
PANEL = "#1f2937"
GREEN = "#4ade80"
BLUE = "#60a5fa"
ORANGE = "#f97316"


class DistanceApp:
    def __init__(self, root):
        self.root = root
        self.values = None
        self.entries = {}
        self.zoom = 1.0
        self.scale = 1.0
        self.center = (0, 0)
        self.bounds = (-10, 10, -10, 10)
        self.graph_center = (0, 0)

        root.title("Distance Between Parallel Lines")
        root.geometry("1000x640")
        root.minsize(700, 450)
        root.configure(bg=BG)

        self.build_interface()
        self.calculate()

        root.bind("<Return>", lambda event: self.calculate())

    def calculate(self):
        try:
            keys = ("a", "b", "c1", "c2")
            values = [float(self.entries[name].get()) for name in keys]

            distance = distance_between_parallel_lines(*values)
            p1, p2 = perpendicular_points(*values)

        except ValueError as error:
            self.values = None
            self.result.config(text=f"Error: {error}", fg="#f87171")
            self.details.config(text="")
            self.draw_graph()
            return

        self.values = values
        self.zoom = 1.0

        a, b, c1, c2 = values

        self.result.config(
            text=f"Distance = {distance:.6g}",
            fg=GREEN
        )

        slope = f"{-a / b:.6g}" if b != 0 else "Undefined"

        details = (
            f"Line 1:\n{format_equation(a, b, c1)}\n\n"
            f"Line 2:\n{format_equation(a, b, c2)}\n\n"
            f"Slope: {slope}\n\n"
            f"P₁ = ({p1[0]:.4g}, {p1[1]:.4g})\n"
            f"P₂ = ({p2[0]:.4g}, {p2[1]:.4g})"
        )

        if c1 == c2:
            details += "\n\nThe two lines coincide."

        self.details.config(text=details)
        self.draw_graph()

    def clear(self):
        for entry in self.entries.values():
            entry.delete(0, tk.END)

        self.values = None
        self.result.config(text="")
        self.details.config(text="")
        self.zoom = 1.0

        self.draw_graph()

    def reset_view(self):
        self.zoom = 1.0
        self.draw_graph()

    def mouse_zoom(self, event):
        if event.delta > 0:
            self.change_zoom(1.25)

        elif event.delta < 0:
            self.change_zoom(0.8)

    def change_zoom(self, factor):
        requested = factor * self.zoom
        self.zoom = max(0.1, min(10, requested))
        self.draw_graph()

    def draw_graph(self):
        self.canvas.delete("all")

        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()

        if width < 60 or height < 60:
            return

        try:
            self.configure_view(width, height)
            self.draw_grid()

            if self.values is None:
                return

            a, b, c1, c2 = self.values

            self.draw_parallel_line(a, b, c1, BLUE)
            self.draw_parallel_line(a, b, c2, ORANGE)
            self.draw_distance(a, b, c1, c2)

            self.canvas.create_text(
                12, 12,
                text=f"Zoom: {self.zoom:.2f}x",
                fill=AXIS,
                anchor="nw",
                font=("Arial", 10)
            )

        except (ValueError, OverflowError, ZeroDivisionError):
            self.canvas.delete("all")

            self.canvas.create_text(
                width / 2, height / 2,
                text="Values are outside the supported graph range.",
                fill="#f87171",
                font=("Arial", 11)
            )

    def configure_view(self, width, height):
        margin = 28

        usable_width = max(1, width - 2 * margin)
        usable_height = max(1, height - 2 * margin)

        self.graph_center = (width / 2, height / 2)

        if self.values:
            a, b, c1, c2 = self.values

            p1, p2 = perpendicular_points(a, b, c1, c2)
            distance = distance_between_parallel_lines(a, b, c1, c2)

            self.center = (
                p2[0] / 2 + p1[0] / 2,
                p2[1] / 2 + p1[1] / 2
            )

            half_span = max(4, distance * 0.8)

        else:
            self.center = (0, 0)
            half_span = 5

        self.scale = (
            min(usable_width, usable_height)
            / (2 * half_span)
            * self.zoom
        )

        cx, cy = self.center

        half_width = usable_width / (2 * self.scale)
        half_height = usable_height / (2 * self.scale)

        self.bounds = (
            cx - half_width,
            cx + half_width,
            cy - half_height,
            cy + half_height
        )

    def world_to_screen(self, x, y):
        gx, gy = self.graph_center
        cx, cy = self.center
        horizontal = (x - cx) * self.scale
        vertical = (y - cy) * self.scale

        return horizontal + gx, gy - vertical

    def draw_parallel_line(self, a, b, c, color):
        length = math.hypot(a, b)

        normal = (a / length, b / length)

        point = (
            -c / length * normal[0],
            -c / length * normal[1]
        )

        direction = (-normal[1], normal[0])

        visible_segment = clip_line(point, direction, self.bounds)

        if visible_segment is None:
            return

        start, end = visible_segment

        x1, y1 = self.world_to_screen(*start)
        x2, y2 = self.world_to_screen(*end)

        self.canvas.create_line(
            x1, y1, x2, y2,
            fill=color, width=3
        )

    def draw_distance(self, a, b, c1, c2):
        p1, p2 = perpendicular_points(a, b, c1, c2)
        distance = distance_between_parallel_lines(a, b, c1, c2)

        self.draw_point(p1, BLUE, "P₁")
        self.draw_point(p2, ORANGE, "P₂")

        if distance == 0:
            x, y = self.graph_center

            self.canvas.create_text(
                x, y - 25,
                text="Coincident lines: distance = 0",
                fill=GREEN,
                font=("Arial", 12, "bold")
            )

            return

        norm = math.hypot(a, b)
        direction = (a / norm, b / norm)

        xmin, xmax, ymin, ymax = self.bounds

        visible_line = clip_line(
            p1, direction, (xmin, xmax, ymin, ymax)
        )

        if visible_line is None:
            return

        def projection(point):
            return (
                (point[0] - p1[0]) * direction[0]
                + (point[1] - p1[1]) * direction[1]
            )

        segment_start = min(0, projection(p2))
        segment_end = max(0, projection(p2))

        visible_start = max(segment_start, projection(visible_line[0]))
        visible_end = min(segment_end, projection(visible_line[1]))

        if visible_start > visible_end:
            return

        first = (
            p1[0] + direction[0] * visible_start,
            p1[1] + direction[1] * visible_start
        )

        second = (
            p1[0] + direction[0] * visible_end,
            p1[1] + direction[1] * visible_end
        )

        x1, y1 = self.world_to_screen(*first)
        x2, y2 = self.world_to_screen(*second)

        self.canvas.create_line(
            x1, y1, x2, y2,
            fill=GREEN, width=3,
            dash=(6, 4), arrow=tk.BOTH
        )

        if self.point_visible(p1) and self.point_visible(p2):
            self.draw_right_angle(p1, p2, a, b)

        mid_x = (x2 + x1) / 2
        mid_y = (y2 + y1) / 2

        label = self.canvas.create_text(
            mid_x + 16, mid_y - 15,
            text=f"d = {distance:.6g}",
            fill=GREEN,
            font=("Arial", 12, "bold"),
            anchor="w"
        )

        label_bounds = self.canvas.bbox(label)

        if label_bounds:
            background = self.canvas.create_rectangle(
                label_bounds[0] - 4, label_bounds[1] - 3,
                label_bounds[2] + 4, label_bounds[3] + 3,
                fill=BG, outline=""
            )

            self.canvas.tag_lower(background, label)

    def draw_right_angle(self, p1, p2, a, b):
        x1, y1 = self.world_to_screen(*p1)
        x2, y2 = self.world_to_screen(*p2)

        length = math.hypot(x2 - x1, y2 - y1)

        if length < 10:
            return

        nx = (x2 - x1) / length
        ny = (y2 - y1) / length

        tx, ty = -ny, nx

        size = min(12, length / 3)

        points = (
            x1 + nx * size,
            y1 + ny * size,
            x1 + nx * size + tx * size,
            y1 + ny * size + ty * size,
            x1 + tx * size,
            y1 + ty * size
        )

        self.canvas.create_line(
            *points, fill=GREEN, width=1.5
        )

    def point_visible(self, point):
        x, y = point
        xmin, xmax, ymin, ymax = self.bounds

        return ymin <= y <= ymax and xmin <= x <= xmax

    def draw_point(self, point, color, label):
        if not self.point_visible(point):
            return

        x, y = self.world_to_screen(*point)

        self.canvas.create_oval(
            x - 5, y - 5, x + 5, y + 5,
            fill=color, outline=TEXT
        )

        self.canvas.create_text(
            x + 13, y - 14,
            text=label, fill=color,
            font=("Arial", 10, "bold")
        )

    def draw_grid(self):
        xmin, xmax, ymin, ymax = self.bounds

        spacing = grid_interval(48 / self.scale)

        if not math.isfinite(spacing) or spacing <= 0:
            return

        first_x = math.ceil(xmin / spacing)
        last_x = math.floor(xmax / spacing)

        first_y = math.ceil(ymin / spacing)
        last_y = math.floor(ymax / spacing)

        for tick in range(first_x, last_x + 1):
            coordinate = tick * spacing

            x1, y1 = self.world_to_screen(coordinate, ymin)
            x2, y2 = self.world_to_screen(coordinate, ymax)

            self.canvas.create_line(
                x1, y1, x2, y2, fill=GRID
            )

            if coordinate != 0:
                label_y = min(ymax, max(ymin, 0))
                lx, ly = self.world_to_screen(coordinate, label_y)

                self.canvas.create_text(
                    lx, ly + 12,
                    text=f"{coordinate:.4g}",
                    fill=AXIS,
                    font=("Arial", 8)
                )

        for tick in range(first_y, last_y + 1):
            coordinate = tick * spacing

            x1, y1 = self.world_to_screen(xmin, coordinate)
            x2, y2 = self.world_to_screen(xmax, coordinate)

            self.canvas.create_line(
                x1, y1, x2, y2, fill=GRID
            )

            if coordinate != 0:
                label_x = min(xmax, max(xmin, 0))
                lx, ly = self.world_to_screen(label_x, coordinate)

                self.canvas.create_text(
                    lx + 6, ly,
                    text=f"{coordinate:.4g}",
                    fill=AXIS,
                    anchor="w",
                    font=("Arial", 8)
                )

        if ymin <= 0 <= ymax:
            x1, y1 = self.world_to_screen(xmin, 0)
            x2, y2 = self.world_to_screen(xmax, 0)

            self.canvas.create_line(
                x1, y1, x2, y2,
                fill=AXIS, width=2, arrow=tk.LAST
            )

            self.canvas.create_text(
                x2 + 10, y2 - 10,
                text="X", fill=TEXT
            )

        if xmin <= 0 <= xmax:
            x1, y1 = self.world_to_screen(0, ymin)
            x2, y2 = self.world_to_screen(0, ymax)

            self.canvas.create_line(
                x1, y1, x2, y2,
                fill=AXIS, width=2, arrow=tk.LAST
            )

            self.canvas.create_text(
                x2 + 12, y2 - 10,
                text="Y", fill=TEXT
            )

    def make_button(self, parent, text, command, color):
        return tk.Button(
            parent, text=text, command=command,
            bg=color, fg="white",
            activebackground=color,
            activeforeground="white",
            relief="flat", padx=12, pady=6,
            cursor="hand2"
        )

    def build_interface(self):
        container = tk.Frame(self.root, bg=BG)
        container.pack(fill="both", expand=True, padx=12, pady=12)

        self.build_controls(container)
        self.build_graph(container)

    def build_controls(self, container):
        panel = tk.Frame(container, bg=PANEL, padx=18, pady=18)
        panel.pack(side="left", fill="y", padx=(0, 12))

        tk.Label(
            panel, text="Parallel Lines",
            font=("Arial", 18, "bold"),
            bg=PANEL, fg=TEXT
        ).pack(pady=(0, 10))

        tk.Label(
            panel,
            text="Ax + By + C₁ = 0\nAx + By + C₂ = 0",
            font=("Arial", 13),
            bg=PANEL, fg=TEXT
        ).pack(pady=(0, 16))

        input_frame = tk.Frame(panel, bg=PANEL)
        input_frame.pack(fill="x")

        input_fields = (
            ("a", "Coefficient A", "3"),
            ("b", "Coefficient B", "4"),
            ("c1", "Constant C₁", "6"),
            ("c2", "Constant C₂", "16")
        )

        for row, (key, label, default_value) in enumerate(input_fields):
            tk.Label(
                input_frame, text=label, bg=PANEL, fg=TEXT
            ).grid(row=row, column=0, sticky="w", pady=7)

            entry = tk.Entry(
                input_frame, width=12, bg=BG, fg=TEXT,
                insertbackground=TEXT, relief="flat",
                font=("Arial", 12)
            )

            entry.insert(0, default_value)
            entry.grid(row=row, column=1, padx=(12, 0), pady=7)

            self.entries[key] = entry

        self.make_button(
            panel, "Calculate", self.calculate, BLUE
        ).pack(fill="x", pady=(18, 5))

        self.make_button(
            panel, "Clear", self.clear, "#475569"
        ).pack(fill="x", pady=5)

        self.make_button(
            panel, "Reset View", self.reset_view, "#475569"
        ).pack(fill="x", pady=5)

        self.result = tk.Label(
            panel, text="", bg=PANEL, fg=GREEN,
            font=("Arial", 16, "bold"),
            wraplength=230
        )

        self.result.pack(pady=(20, 10))

        self.details = tk.Label(
            panel, text="", bg=PANEL, fg=TEXT,
            justify="left", wraplength=230
        )

        self.details.pack()

    def build_graph(self, container):
        graph_panel = tk.Frame(container, bg=BG)
        graph_panel.pack(side="right", fill="both", expand=True)

        tools = tk.Frame(graph_panel, bg=PANEL)
        tools.pack(fill="x")

        tk.Label(
            tools, text="Coordinate Graph",
            bg=PANEL, fg=TEXT,
            font=("Arial", 12, "bold")
        ).pack(side="left", padx=12, pady=8)

        self.make_button(
            tools, "+", lambda: self.change_zoom(1.25), "#475569"
        ).pack(side="right", padx=4, pady=5)

        self.make_button(
            tools, "-", lambda: self.change_zoom(0.8), "#475569"
        ).pack(side="right", padx=4, pady=5)

        self.canvas = tk.Canvas(
            graph_panel, bg=BG,
            highlightthickness=1,
            highlightbackground=GRID
        )

        self.canvas.pack(fill="both", expand=True)

        self.canvas.bind("<Configure>", lambda event: self.draw_graph())
        self.canvas.bind("<MouseWheel>", self.mouse_zoom)
        self.canvas.bind("<Button-4>", lambda event: self.change_zoom(1.25))
        self.canvas.bind("<Button-5>", lambda event: self.change_zoom(0.8))

        key_panel = tk.Frame(graph_panel, bg=PANEL)
        key_panel.pack(fill="x")

        for label, color in (
            ("Line 1", BLUE),
            ("Line 2", ORANGE),
            ("Perpendicular distance", GREEN)
        ):
            tk.Label(
                key_panel, text=label, fg=color,
                bg=PANEL, font=("Arial", 10, "bold")
            ).pack(side="left", padx=10, pady=10)


def format_equation(a, b, c):
    sign_b = '+' if b >= 0 else '-'
    sign_c = '+' if c >= 0 else '-'
    return f"{a:g}x {sign_b} {abs(b):g}y {sign_c} {abs(c):g} = 0"


def grid_interval(value):
    if not math.isfinite(value) or value <= 0:
        return 1

    base = 10 ** math.floor(math.log10(value))
    ratio = value / base

    if ratio <= 1:
        return base

    for multiplier in (2, 5):
        if ratio <= multiplier:
            return multiplier * base

    return base * 10


def clip_line(point, direction, bounds):
    px, py = point
    dx, dy = direction
    xmin, xmax, ymin, ymax = bounds

    start_t = -math.inf
    end_t = math.inf

    for position, velocity, minimum, maximum in (
        (px, dx, xmin, xmax),
        (py, dy, ymin, ymax)
    ):
        if velocity == 0:
            if position < minimum or position > maximum:
                return None

            continue

        near_t = (minimum - position) / velocity
        far_t = (maximum - position) / velocity

        start_t = max(start_t, min(near_t, far_t))
        end_t = min(end_t, max(near_t, far_t))

        if start_t > end_t:
            return None

    return (
        (px + start_t * dx, py + start_t * dy),
        (px + end_t * dx, py + end_t * dy)
    )


def perpendicular_points(a, b, c1, c2):
    distance_between_parallel_lines(a, b, c1, c2)

    length = math.hypot(a, b)
    unit = (a / length, b / length)
    points = tuple(
        tuple(-constant / length * component for component in unit)
        for constant in (c1, c2)
    )

    if all(math.isfinite(value) for point in points for value in point):
        return points

    raise ValueError("Coordinates exceed the supported range.")


def distance_between_parallel_lines(a, b, c1, c2):
    coefficients = (a, b, c1, c2)

    if not all(map(math.isfinite, coefficients)):
        raise ValueError("Enter finite numbers.")

    if b == 0 and a == 0:
        raise ValueError("At least one of A or B must be nonzero.")

    length = math.hypot(a, b)
    offset1, offset2 = c1 / length, c2 / length
    distance = abs(offset2 - offset1)

    if math.isfinite(distance):
        return distance

    raise ValueError("Distance exceeds the supported range.")


def main():
    root = tk.Tk()
    DistanceApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
