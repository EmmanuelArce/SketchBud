import tkinter as tk
from tkinter import Canvas, Scrollbar
from pdf_logic.renderer import render_page, compute_page_offsets, update_visible_pages

class PDFCanvas:
    def __init__(self, parent, app_state, log_message=None):
        self.parent = parent
        self.app_state = app_state
        self.log_message = log_message or (lambda msg: None)

        # ---------- Canvas Frame & Scrollbars ----------
        self.frame = tk.Frame(parent)
        self.frame.pack(fill="both", expand=True)

        # ---------- Drawing Tool Panel ----------
        self.tool_panel = tk.Frame(self.frame, width=100, bg="#f0f0f0")
        self.tool_panel.pack(side="left", fill="y")

        tk.Label(self.tool_panel, text="Tools", bg="#f0f0f0", font=("Arial", 10, "bold")).pack(pady=(10, 5))
        tk.Button(self.tool_panel, text="Pan", width=10, command=lambda: self.set_active_tool("pan")).pack(pady=2)
        tk.Button(self.tool_panel, text="Pen", width=10, command=lambda: self.set_active_tool("draw") or self.set_drawing_mode("pen")).pack(pady=2)
        tk.Button(self.tool_panel, text="Line", width=10, command=lambda: self.set_active_tool("draw") or self.set_drawing_mode("line")).pack(pady=2)
        tk.Button(self.tool_panel, text="Rectangle", width=10, command=lambda: self.set_active_tool("draw") or self.set_drawing_mode("rectangle")).pack(pady=2)
        tk.Button(self.tool_panel, text="Eraser", width=10, command=lambda: self.set_active_tool("draw") or self.set_drawing_mode("eraser")).pack(pady=2)

        # ---------- Canvas and Scrollbars ----------
        self.v_scroll = Scrollbar(self.frame, orient="vertical")
        self.v_scroll.pack(side="right", fill="y")
        self.h_scroll = Scrollbar(self.frame, orient="horizontal")
        self.h_scroll.pack(side="bottom", fill="x")

        self.canvas = Canvas(
            self.frame,
            bg="gray",
            xscrollcommand=self.h_scroll.set,
            yscrollcommand=self.v_scroll.set
        )
        self.canvas.pack(side="left", fill="both", expand=True)
        self.v_scroll.config(command=self.canvas.yview)
        self.h_scroll.config(command=self.canvas.xview)

        # ---------- Mouse Bindings ----------
        self.PAN_SENSITIVITY = 0.75
        self.canvas.bind("<ButtonPress-1>", self.on_mouse_down)
        self.canvas.bind("<B1-Motion>", self.on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_mouse_up)

        # ---------- Zoom with Ctrl + Scroll ----------
        self.canvas.bind("<MouseWheel>", self.ctrl_scroll)
        self.canvas.bind("<Button-4>", self.ctrl_scroll)  # Linux scroll up
        self.canvas.bind("<Button-5>", self.ctrl_scroll)  # Linux scroll down

        # ---------- Lazy Rendering Scroll Bindings ----------
        self.canvas.bind("<Configure>", self.on_canvas_configure)
        self.canvas.bind_all("<MouseWheel>", self.on_mousewheel)
        self.canvas.bind_all("<Button-4>", self.on_mousewheel)
        self.canvas.bind_all("<Button-5>", self.on_mousewheel)

    # ---------- Tool Mode ----------
    def set_active_tool(self, tool):
        self.app_state.active_tool = tool
        self.log_message(f"Active tool set to: {tool}")

    def set_drawing_mode(self, mode):
        self.app_state.drawing_mode = mode
        self.log_message(f"Drawing mode set to: {mode}")

    # ---------- Mouse Event Handlers ----------
    def on_mouse_down(self, event):
        if self.app_state.active_tool == "pan":
            self.canvas.scan_mark(event.x, event.y)
        elif self.app_state.active_tool == "draw":
            if self.app_state.drawing_mode in ["line", "rectangle", "pen"]:
                self.app_state.start_x = self.canvas.canvasx(event.x)
                self.app_state.start_y = self.canvas.canvasy(event.y)
                self.app_state.current_draw = None

    def on_mouse_drag(self, event):
        x = self.canvas.canvasx(event.x)
        y = self.canvas.canvasy(event.y)

        if self.app_state.active_tool == "pan":
            self.canvas.scan_dragto(event.x, event.y, gain=int(1/self.PAN_SENSITIVITY))
            if self.app_state.view_mode == "Vertical":
                update_visible_pages(self.app_state, self.canvas, self.log_message)

        elif self.app_state.active_tool == "draw":
            if self.app_state.drawing_mode == "pen":
                line = self.canvas.create_line(self.app_state.start_x, self.app_state.start_y, x, y, fill="black", width=2)
                self.app_state.drawings.append({
                    "type": "line",
                    "coords": [self.app_state.start_x / self.app_state.zoom_factor,
                               self.app_state.start_y / self.app_state.zoom_factor,
                               x / self.app_state.zoom_factor,
                               y / self.app_state.zoom_factor],
                    "options": {"fill": "black", "width": 2}
                })
                self.app_state.start_x = x
                self.app_state.start_y = y

            elif self.app_state.drawing_mode in ["line", "rectangle"]:
                if self.app_state.current_draw:
                    self.canvas.delete(self.app_state.current_draw)
                if self.app_state.drawing_mode == "line":
                    self.app_state.current_draw = self.canvas.create_line(
                        self.app_state.start_x, self.app_state.start_y, x, y, fill="red", width=2)
                elif self.app_state.drawing_mode == "rectangle":
                    self.app_state.current_draw = self.canvas.create_rectangle(
                        self.app_state.start_x, self.app_state.start_y, x, y, outline="blue", width=2)

    def on_mouse_up(self, event):
        if self.app_state.active_tool == "draw":
            x = self.canvas.canvasx(event.x)
            y = self.canvas.canvasy(event.y)
            if self.app_state.drawing_mode in ["line", "rectangle"]:
                if self.app_state.current_draw:
                    shape = {
                        "type": self.app_state.drawing_mode,
                        "coords": [self.app_state.start_x / self.app_state.zoom_factor,
                                   self.app_state.start_y / self.app_state.zoom_factor,
                                   x / self.app_state.zoom_factor,
                                   y / self.app_state.zoom_factor],
                        "options": {"fill": "red"} if self.app_state.drawing_mode == "line" else {"outline": "blue", "width": 2}
                    }
                    self.app_state.drawings.append(shape)
                    self.app_state.current_draw = None

    def redraw_drawings(self):
        for shape in self.app_state.drawings:
            coords = [c * self.app_state.zoom_factor for c in shape["coords"]]
            if shape["type"] == "line":
                self.canvas.create_line(*coords, **shape["options"])
            elif shape["type"] == "rectangle":
                self.canvas.create_rectangle(*coords, **shape["options"])

    # ---------- Zoom Functions ----------
    def zoom_at_cursor(self, factor, event=None):
        if self.app_state.pdf_doc is None:
            return

        if self.app_state.view_mode == "Page by Page":
            canvas_x = self.canvas.canvasx(event.x) if event else self.app_state.canvas_width / 2
            canvas_y = self.canvas.canvasy(event.y) if event else self.app_state.canvas_height / 2

        self.app_state.zoom_factor *= factor

        if self.app_state.view_mode == "Page by Page":
            render_page(self.app_state, self.canvas, self.app_state.current_page_index, self.log_message)
            self.redraw_drawings()

            new_x0 = canvas_x * factor - (event.x if event else self.canvas.winfo_width()/2)
            new_y0 = canvas_y * factor - (event.y if event else self.canvas.winfo_height()/2)
            self.canvas.xview_moveto(new_x0 / max(self.app_state.canvas_width, 1))
            self.canvas.yview_moveto(new_y0 / max(self.app_state.canvas_height, 1))

        elif self.app_state.view_mode == "Vertical":
            for img, obj in self.app_state.rendered_images.values():
                self.canvas.delete(obj)
            self.app_state.rendered_images = {}

            compute_page_offsets(self.app_state, self.canvas)
            update_visible_pages(self.app_state, self.canvas, self.log_message)

    def zoom_in(self, event=None):
        self.zoom_at_cursor(1.1, event)

    def zoom_out(self, event=None):
        self.zoom_at_cursor(0.9, event)

    def ctrl_scroll(self, event):
        if self.app_state.pdf_doc is None:
            return
        if event.state & 0x4:  # Ctrl pressed
            if event.delta > 0 or getattr(event, 'num', 0) == 4:
                self.zoom_in(event)
            else:
                self.zoom_out(event)
            return "break"

    # ---------- Vertical Mode Handlers ----------
    def on_canvas_configure(self, event=None):
        if self.app_state.view_mode == "Vertical":
            compute_page_offsets(self.app_state, self.canvas)
            update_visible_pages(self.app_state, self.canvas, self.log_message)

    def on_mousewheel(self, event):
        if self.app_state.view_mode == "Vertical":
            if event.num == 4 or event.delta > 0:
                self.canvas.yview_scroll(-1, "units")
            elif event.num == 5 or event.delta < 0:
                self.canvas.yview_scroll(1, "units")
            update_visible_pages(self.app_state, self.canvas, self.log_message)

    # ---------- Switch Mode Helpers ----------
    def switch_to_vertical(self):
        for img, obj in self.app_state.rendered_images.values():
            self.canvas.delete(obj)
        self.app_state.rendered_images = {}
        compute_page_offsets(self.app_state, self.canvas)
        page_idx = self.app_state.current_page_index
        if 0 <= page_idx < len(self.app_state.page_offsets):
            y_offset = self.app_state.page_offsets[page_idx]
            if self.canvas.bbox("all"):
                self.canvas.yview_moveto(y_offset / self.canvas.bbox("all")[3])
        update_visible_pages(self.app_state, self.canvas, self.log_message)

    def switch_to_page_mode(self):
        self.clear_vertical_pages()
        render_page(self.app_state, self.canvas, self.app_state.current_page_index, self.log_message)
        self.redraw_drawings()

    def clear_vertical_pages(self):
        for img, obj in self.app_state.rendered_images.values():
            self.canvas.delete(obj)
        self.app_state.rendered_images = {}

    # ---------- NEW: Wrapper for render_page ----------
    def render_page(self, page_index):
        render_page(self.app_state, self.canvas, page_index, self.log_message)
        self.redraw_drawings()
