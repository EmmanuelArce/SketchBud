import tkinter as tk
from tkinter import ttk

def create_navigation_controls(parent, app_state, pdf_canvas):
    frame = tk.Frame(parent)
    frame.pack(pady=5)

    tk.Label(frame, text="View Mode:").grid(row=0, column=0, padx=2)
    view_modes = ["Page by Page", "Vertical"]
    view_mode_var = tk.StringVar(value=app_state.view_mode)
    view_mode_dropdown = ttk.Combobox(
        frame, textvariable=view_mode_var,
        values=view_modes, state="readonly", width=12
    )
    view_mode_dropdown.grid(row=0, column=1, padx=2)

    def on_view_mode_change(event=None):
        app_state.view_mode = view_mode_var.get()
        if app_state.log_message:
            app_state.log_message(f"View mode changed to: {app_state.view_mode}")
        if app_state.view_mode == "Vertical":
            pdf_canvas.switch_to_vertical()
        else:
            pdf_canvas.switch_to_page_mode()
        update_nav_entries()

    view_mode_dropdown.bind("<<ComboboxSelected>>", on_view_mode_change)

    prev_btn = tk.Button(frame, text="⯇ Prev Page", command=lambda: change_page(-1))
    prev_btn.grid(row=0, column=2, padx=5)
    next_btn = tk.Button(frame, text="Next Page ⯈", command=lambda: change_page(1))
    next_btn.grid(row=0, column=3, padx=5)

    page_entry = tk.Entry(frame, width=8, justify='center')
    page_entry.grid(row=0, column=4, padx=5)

    zoom_out_btn = tk.Button(frame, text="🔍-", command=lambda: pdf_canvas.zoom_at_cursor(0.9))
    zoom_out_btn.grid(row=0, column=5, padx=2)
    zoom_entry = tk.Entry(frame, width=6, justify='center')
    zoom_entry.grid(row=0, column=6, padx=2)
    zoom_in_btn = tk.Button(frame, text="🔍+", command=lambda: pdf_canvas.zoom_at_cursor(1.1))
    zoom_in_btn.grid(row=0, column=7, padx=2)
    reset_zoom_btn = tk.Button(frame, text="Reset Zoom", command=lambda: reset_zoom())
    reset_zoom_btn.grid(row=0, column=8, padx=2)

    def change_page(offset):
        if app_state.pdf_doc is None:
            return
        new_index = app_state.current_page_index + offset
        if 0 <= new_index < len(app_state.pdf_doc):
            app_state.current_page_index = new_index
            pdf_canvas.render_page(app_state.current_page_index)
            update_nav_entries()

    def goto_page():
        if app_state.pdf_doc is None:
            return
        try:
            page_num = int(page_entry.get())
            if 1 <= page_num <= len(app_state.pdf_doc):
                app_state.current_page_index = page_num - 1
                pdf_canvas.render_page(app_state.current_page_index)
                update_nav_entries()
            else:
                app_state.log_message("Page number out of range.")
        except ValueError:
            app_state.log_message("Invalid page number entered.")

    def set_zoom():
        if app_state.pdf_doc is None:
            return
        try:
            zoom_val = float(zoom_entry.get().replace('%', '').strip()) / 100
            if zoom_val > 0:
                app_state.zoom_factor = zoom_val
                pdf_canvas.render_page(app_state.current_page_index)
                update_nav_entries()
        except ValueError:
            app_state.log_message("Invalid zoom value entered.")

    def reset_zoom():
        if app_state.pdf_doc is None:
            return
        app_state.zoom_factor = 1.0
        pdf_canvas.render_page(app_state.current_page_index)
        update_nav_entries()

    page_entry.bind("<Return>", lambda e: goto_page())
    zoom_entry.bind("<Return>", lambda e: set_zoom())

    def on_scroll(event):
        if app_state.view_mode != "Page by Page":
            return
        delta = getattr(event, "delta", 0)
        if delta == 0:
            if getattr(event, "num", None) == 4:
                delta = 1
            elif getattr(event, "num", None) == 5:
                delta = -1
        if delta > 0:
            change_page(-1)
        elif delta < 0:
            change_page(1)

    frame.bind_all("<MouseWheel>", on_scroll)
    frame.bind_all("<Button-4>", on_scroll)
    frame.bind_all("<Button-5>", on_scroll)

    def update_nav_entries():
        if app_state.pdf_doc:
            page_entry.delete(0, tk.END)
            page_entry.insert(0, str(app_state.current_page_index + 1))
            zoom_entry.delete(0, tk.END)
            zoom_entry.insert(0, f"{app_state.zoom_factor*100:.0f}%")
            view_mode_var.set(app_state.view_mode)

    app_state.update_nav_entries = update_nav_entries

    return frame, prev_btn, next_btn, page_entry, zoom_entry, update_nav_entries
