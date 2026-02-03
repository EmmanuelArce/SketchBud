import tkinter as tk

class DrawingManager:
    def __init__(self, parent, app_state, log_message=None):
        self.parent = parent
        self.app_state = app_state
        self.log_message = log_message or (lambda msg: None)
        self.overlays = {}  # {page_index: Canvas}
        self.drawings = {}  # {page_index: [drawing_dicts]}
        self.active_tool = None
        self.drawing_mode = None
        self.start_x = None
        self.start_y = None
        self.current_draw = None
    def set_active_tool(self, tool):
        self.active_tool = tool
        self.log_message(f"Active tool set to: {tool}")

    def set_drawing_mode(self, mode):
        self.drawing_mode = mode
        self.log_message(f"Drawing mode set to: {mode}")

    def create_overlay(self, page_index, width, height, x=0, y=0):
        if page_index in self.overlays:
            return self.overlays[page_index]

        overlay = tk.Canvas(self.parent, width=width, height=height, bg="", highlightthickness=0)
        overlay.place(x=x, y=y)
        overlay.bind("<ButtonPress-1>", lambda e: self.on_mouse_down(e, page_index))
        overlay.bind("<B1-Motion>", lambda e: self.on_mouse_drag(e, page_index))
        overlay.bind("<ButtonRelease-1>", lambda e: self.on_mouse_up(e, page_index))
        self.overlays[page_index] = overlay
        return overlay

    def on_mouse_down(self, event, page_index):
        if self.active_tool == "draw":
            self.start_x = event.x
            self.start_y = event.y
            self.current_draw = None

    def on_mouse_drag(self, event, page_index):
        overlay = self.overlays.get(page_index)
        if not overlay or self.active_tool != "draw":
            return

        x, y = event.x, event.y

        if self.drawing_mode == "pen":
            line = overlay.create_line(self.start_x, self.start_y, x, y, fill="black", width=2)
            self.drawings.setdefault(page_index, []).append({
                "type": "line",
                "coords": [self.start_x, self.start_y, x, y],
                "options": {"fill": "black", "width": 2}
            })
            self.start_x = x
            self.start_y = y

        elif self.drawing_mode in ["line", "rectangle"]:
            if self.current_draw:
                overlay.delete(self.current_draw)
            if self.drawing_mode == "line":
                self.current_draw = overlay.create_line(self.start_x, self.start_y, x, y, fill="red", width=2)
            elif self.drawing_mode == "rectangle":
                self.current_draw = overlay.create_rectangle(self.start_x, self.start_y, x, y, outline="blue", width=2)

    def on_mouse_up(self, event, page_index):
        overlay = self.overlays.get(page_index)
        if not overlay or self.active_tool != "draw":
            return

        x, y = event.x, event.y

        if self.drawing_mode in ["line", "rectangle"] and self.current_draw:
            shape = {
                "type": self.drawing_mode,
                "coords": [self.start_x, self.start_y, x, y],
                "options": {"fill": "red"} if self.drawing_mode == "line" else {"outline": "blue", "width": 2}
            }
            self.drawings.setdefault(page_index, []).append(shape)
            self.current_draw = None

    def redraw_drawings(self, page_index):
        overlay = self.overlays.get(page_index)
        if not overlay:
            return

        overlay.delete("all")
        for shape in self.drawings.get(page_index, []):
            coords = shape["coords"]
            if shape["type"] == "line":
                overlay.create_line(*coords, **shape["options"])
            elif shape["type"] == "rectangle":
                overlay.create_rectangle(*coords, **shape["options"])