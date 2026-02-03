import tkinter as tk
from tkinter import filedialog, messagebox
from ui import settings_window
import fitz
import os
import sys
import shutil

def create_menu_bar(root, app_state, pdf_canvas=None, render_page=None, set_theme=None, logger_frame=None):
    menu_bar = tk.Menu(root)

    # ---------- File Menu ----------
    file_menu = tk.Menu(menu_bar, tearoff=0)

    def open_file():
        file_path = filedialog.askopenfilename(filetypes=[("PDF files", "*.pdf")])
        if file_path:
            if hasattr(app_state, 'log_message') and app_state.log_message:
                app_state.log_message(f"Selected file: {file_path}")
            try:
                if hasattr(app_state, 'open_pdf'):
                    app_state.open_pdf(file_path)
                else:
                    app_state.pdf_doc = fitz.open(file_path)
                    app_state.current_pdf_path = file_path
                    app_state.current_page_index = 0
                    if render_page:
                        render_page()
            except Exception as e:
                if hasattr(app_state, 'log_message') and app_state.log_message:
                    app_state.log_message(f"Error opening PDF: {e}")

    def save_processed_pdf_as():
        if not hasattr(app_state, 'processed_files') or not app_state.processed_files:
            messagebox.showwarning("Save PDF", "No processed PDF available to save.")
            return

        processed_path = app_state.processed_files[0]
        file_name = os.path.basename(processed_path)
        save_path = filedialog.asksaveasfilename(
            initialfile=file_name,
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")]
        )
        if save_path:
            try:
                shutil.copyfile(processed_path, save_path)
                messagebox.showinfo("Save PDF", f"Processed PDF saved as:\n{save_path}")
                if hasattr(app_state, 'log_message') and app_state.log_message:
                    app_state.log_message(f"Processed PDF saved: {save_path}")
            except Exception as e:
                messagebox.showerror("Save PDF Error", f"Error saving file: {e}")
                if hasattr(app_state, 'log_message') and app_state.log_message:
                    app_state.log_message(f"Error saving processed PDF: {e}")

    def restart_app():
        if hasattr(app_state, 'log_message') and app_state.log_message:
            app_state.log_message("Restarting application...")
        root.destroy()
        os.execl(sys.executable, sys.executable, *sys.argv)

    file_menu.add_command(label="Open", command=open_file)
    file_menu.add_command(label="Save Processed PDF As...", command=save_processed_pdf_as)
    file_menu.add_separator()
    file_menu.add_command(label="Restart", command=restart_app)
    file_menu.add_separator()
    file_menu.add_command(label="Exit", command=root.destroy)
    menu_bar.add_cascade(label="File", menu=file_menu)

    # ---------- View Menu ----------
    view_menu = tk.Menu(menu_bar, tearoff=0)
    show_logger_var = tk.BooleanVar(value=True)

    def toggle_logger():
        if show_logger_var.get():
            if logger_frame:
                logger_frame.pack(fill="x", padx=10, pady=5)
        else:
            if logger_frame:
                logger_frame.pack_forget()

    view_menu.add_checkbutton(label="Show Logger", variable=show_logger_var, command=toggle_logger)
    menu_bar.add_cascade(label="View", menu=view_menu)

    # ---------- Settings Menu ----------
    def open_settings():
        if settings_window:
            settings_window.setup_settings_window(
                root,
                app_state,
                canvas=pdf_canvas.canvas if pdf_canvas else None,
                log_message=getattr(app_state, 'log_message', None),
                set_theme=set_theme if set_theme else lambda mode: None
            )

    menu_bar.add_command(label="⚙️ Settings", command=open_settings)

    root.config(menu=menu_bar)