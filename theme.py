# ui/theme.py

import tkinter as tk

# Central definition of theme palettes
THEMES = {
    "Light": {
        "bg": "#ffffff",
        "fg": "#000000",
        "panel_bg": "#f0f0f0",
        "accent": "#007acc",
        "logger_bg": "#000000",
        "logger_fg": "#00ff00",
        "canvas_bg": "#808080",  # match your existing PDF canvas background if needed
    },
    "Dark": {
        "bg": "#2b2b2b",
        "fg": "#f0f0f0",
        "panel_bg": "#3c3f41",
        "accent": "#569cd6",
        "logger_bg": "#000000",
        "logger_fg": "#00ff00",
        "canvas_bg": "#404040",
    },
}


def apply_theme(root: tk.Misc, theme_name: str) -> None:
    """
    Apply the given theme to the entire Tk widget tree starting at `root`.
    This is intentionally simple and minimal to avoid risk.
    """
    theme = THEMES.get(theme_name, THEMES["Light"])

    # Configure the root background
    try:
        root.configure(bg=theme["bg"])
    except tk.TclError:
        pass

    def style_widget(widget: tk.Misc) -> None:
        try:
            # Frames and containers
            if isinstance(widget, (tk.Frame, tk.LabelFrame)):
                widget.configure(bg=theme["panel_bg"])

            # Labels
            elif isinstance(widget, tk.Label):
                widget.configure(bg=theme["panel_bg"], fg=theme["fg"])

            # Buttons
            elif isinstance(widget, tk.Button):
                widget.configure(
                    bg=theme["accent"],
                    fg=theme["fg"],
                    activebackground=theme["accent"],
                    activeforeground=theme["fg"],
                    bd=0,
                )

            # Canvas (e.g., PDF display)
            elif isinstance(widget, tk.Canvas):
                widget.configure(bg=theme["canvas_bg"])

            # Text widgets (logger)
            elif isinstance(widget, tk.Text):
                widget.configure(bg=theme["logger_bg"], fg=theme["logger_fg"])
        except tk.TclError:
            # Some widgets may not support certain options; safely ignore
            pass

        for child in widget.winfo_children():
            style_widget(child)

    style_widget(root)
``