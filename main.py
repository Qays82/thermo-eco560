# main.py
import tkinter as tk
import importlib
from tkinter import messagebox
import traceback
import shared_data as sd

# 🎨 Theme
BG_COLOR = sd.THEME["bg"]
HEADER_COLOR = "#181818"
FG_COLOR = sd.THEME["fg"]
BUTTON_COLOR = sd.THEME["button"]
BUTTON_ACTIVE = sd.THEME["button_active"]
FONT = ("Segoe UI", 10)

VERSION_TEXT = "Version 1.0"

class MainApp(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("ECO560 GUI")
        self.configure(bg=BG_COLOR)
        self.geometry("1000x600")
        self.minsize(750, 450)

        self.protocol("WM_DELETE_WINDOW", self.on_close)

        # Layout vorbereiten
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        self.create_header()
        self.create_main_window()
        self.load_module("home")

    # =========================
    # CLOSE HANDLING (UNVERÄNDERT)
    # =========================
    def on_close(self):
        result = messagebox.askokcancel("Beenden", "Programm wirklich schließen?")
        if result:
            try:
                import stream
                if hasattr(stream, "stop_requested"):
                    stream.stop_requested = True
                if hasattr(stream, "eco") and stream.eco:
                    try:
                        stream.eco.set_flow(False)
                    except:
                        pass
            except:
                pass
            self.destroy()

    # =========================
    # HEADER (VERBESSERT)
    # =========================
    def create_header(self):
        header = tk.Frame(self, bg=HEADER_COLOR, height=90)
        header.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        header.grid_propagate(False)

        # Titel links
        tk.Label(header,
                 text="ECO560",
                 bg=HEADER_COLOR,
                 fg=FG_COLOR,
                 font=("Segoe UI", 16, "bold"))\
            .place(x=20, rely=0.5, anchor="w")

        # Button Container
        button_frame = tk.Frame(header, bg=HEADER_COLOR)
        button_frame.place(relx=0.5, rely=0.6, anchor="center")

        # Buttons
        self.btn_info = self.create_button(button_frame, "INFO",
                                           lambda: self.load_module("info"))
        self.btn_info.grid(row=0, column=0, padx=15)

        self.btn_stream = self.create_button(button_frame, "STREAM",
                                             lambda: self.load_module("stream"))
        self.btn_stream.grid(row=0, column=1, padx=15)

        self.btn_home = self.create_button(button_frame, "HOME",
                                           lambda: self.load_module("home"))
        self.btn_home.grid(row=0, column=2, padx=15)

        # Version rechts
        tk.Label(header,
                 text=VERSION_TEXT,
                 bg=HEADER_COLOR,
                 fg=FG_COLOR,
                 font=("Segoe UI", 10))\
            .place(relx=1.0, rely=0.5, anchor="e", x=-20)

    # =========================
    # MODERNE BUTTONS
    # =========================
    def create_button(self, parent, text, command):
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            bg=BUTTON_COLOR,
            fg=FG_COLOR,
            activebackground=BUTTON_ACTIVE,
            activeforeground=FG_COLOR,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            bd=0,
            padx=25,
            pady=10,
            cursor="hand2"
        )

        # Hover Effekt
        btn.bind("<Enter>", lambda e: btn.config(bg=BUTTON_ACTIVE))
        btn.bind("<Leave>", lambda e: btn.config(bg=BUTTON_COLOR))

        return btn

    # =========================
    # MAIN WINDOW
    # =========================
    def create_main_window(self):
        self.haupt_window = tk.Frame(self, bg=BG_COLOR)
        self.haupt_window.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)

        self.haupt_window.columnconfigure(0, weight=1)
        self.haupt_window.rowconfigure(0, weight=1)

    # =========================
    # MODULE LOADER
    # =========================
    def load_module(self, name):
        for widget in self.haupt_window.winfo_children():
            widget.destroy()

        try:
            module = importlib.import_module(name)

            if hasattr(module, "load"):
                module.load(self.haupt_window)
            else:
                raise AttributeError(f"Modul '{name}' hat keine load()-Funktion")

        except Exception:
            error_text = traceback.format_exc()

            tk.Label(
                self.haupt_window,
                text=f"Fehler beim Laden von {name}:\n\n{error_text}",
                bg="#330000",
                fg="white",
                font=FONT,
                justify="left"
            ).grid(row=0, column=0, sticky="nw", padx=10, pady=10)


# =========================
# START
# =========================
if __name__ == "__main__":
    app = MainApp()
    app.mainloop()