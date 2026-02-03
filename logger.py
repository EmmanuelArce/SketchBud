# ui/logger.py
import tkinter as tk

def create_logger(root, state):
    log_box = tk.Text(root, height=10, width=120, state="disabled")
    log_box.pack(pady=10)

    def log_message(msg):
        log_box.config(state="normal")
        log_box.insert(tk.END, msg + "\n")
        log_box.see(tk.END)
        log_box.config(state="disabled")

    return log_box, log_message
