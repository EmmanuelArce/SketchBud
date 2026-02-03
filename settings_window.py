# ui/settings_window.py
import tkinter as tk
from tkinter import ttk

def setup_settings_window(root, app_state, canvas=None, log_message=None, set_theme=None):
    """
    Opens the settings window. Requires:
    - root: main Tk window
    - app_state: the app's state object
    - canvas: reference to PDF canvas (for theme)
    - log_message: logging function
    - set_theme: function to actually switch theme
    """

    settings_window = tk.Toplevel(root)
    settings_window.title("Quill Settings")
    settings_window.geometry("400x300")

    # Sidebar + Content frame
    sidebar = tk.Frame(settings_window, width=120, bg="#e0e0e0")
    sidebar.pack(side="left", fill="y")
    content_frame = tk.Frame(settings_window, bg="white")
    content_frame.pack(side="right", fill="both", expand=True)

    # Display settings
    def show_display_settings():
        for widget in content_frame.winfo_children():
            widget.destroy()

        tk.Label(content_frame, text="Display Settings", font=("Arial", 14)).pack(pady=10)
        tk.Label(content_frame, text="Theme Mode:").pack(pady=5)

        theme_var = tk.StringVar(value=app_state.current_theme)
        theme_dropdown = ttk.Combobox(
            content_frame, textvariable=theme_var, values=["Light", "Dark"], state="readonly"
        )
        theme_dropdown.pack(pady=5)

        def apply_theme(event=None):
            if set_theme:
                set_theme(theme_var.get())

        theme_dropdown.bind("<<ComboboxSelected>>", apply_theme)

    tk.Button(sidebar, text="Display", command=show_display_settings, width=15).pack(pady=5)
