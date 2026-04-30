# info.py
import tkinter as tk
from tkinter import scrolledtext
import os
import sys
import shared_data as sd

# 🎨 Theme (zentral)
BG = sd.THEME["bg"]
FG = sd.THEME["fg"]
ENTRY_BG = sd.THEME["entry_bg"]
FONT = sd.FONT

# =======================
# Ressourcenpfad (UNVERÄNDERT)
# =======================
def get_resource_path(filename):
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, filename)
    return os.path.join(os.path.abspath("."), filename)

def lade_info_text():
    pfad = get_resource_path("Info.txt")
    try:
        with open(pfad, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"Fehler beim Laden der Info.txt: {e}"

def get_info_path():
    return os.path.join(os.getcwd(), "info.txt")

# =======================
# LOAD
# =======================
def load(root):
    frame = tk.Frame(root, bg=BG)
    frame.grid(row=0, column=0, sticky="nsew")

    # ✅ WICHTIG: Resize aktivieren
    frame.columnconfigure(0, weight=1)
    frame.rowconfigure(0, weight=1)

    # =======================
    # MAIN LAYOUT
    # =======================
    left = tk.Frame(frame, bg=BG)
    left.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)

    # 👉 Responsive machen
    left.columnconfigure(0, weight=1)
    left.rowconfigure(2, weight=1)

    # =======================
    # HEADER
    # =======================
    tk.Label(left, text="INFO", bg=BG, fg=FG,
             font=("Segoe UI", 12, "bold")).grid(row=0, column=0, sticky="w")

    # =======================
    # SUCHFELD
    # =======================
    search_var = tk.StringVar()

    search_entry = tk.Entry(
        left,
        textvariable=search_var,
        font=FONT,
        bg=ENTRY_BG,
        fg=FG,
        insertbackground=FG,
        relief="flat"
    )
    search_entry.grid(row=1, column=0, sticky="ew", pady=10)

    # =======================
    # TEXTBOX (JETZT RESIZABLE!)
    # =======================
    found_text = scrolledtext.ScrolledText(
        left,
        font=FONT,
        bg=ENTRY_BG,
        fg=FG,
        insertbackground=FG,
        relief="flat",
        wrap="word"
    )
    found_text.grid(row=2, column=0, sticky="nsew")

    # =======================
    # SUCHLOGIK (UNVERÄNDERT)
    # =======================
    def search_keyword(event=None):
        keyword = search_var.get().strip().lower()
        found_text.delete("1.0", tk.END)

        if not keyword:
            return

        info_path = get_info_path()
        if not os.path.exists(info_path):
            found_text.insert(tk.END, f"Datei info.txt nicht gefunden:\n{info_path}")
            return

        try:
            with open(info_path, "r", encoding="utf-8") as f:
                lines = f.readlines()
        except Exception as e:
            found_text.insert(tk.END, f"Fehler beim Lesen:\n{e}")
            return

        found = False

        for line in lines:
            if "]:" in line:
                tag_part, text_part = line.split("]:", 1)
                tags = tag_part.strip("[]").split(",")
                tags = [t.strip().lower() for t in tags]

                if keyword in tags:
                    found_text.insert(tk.END, text_part.strip() + "\n\n")
                    found = True

        if not found:
            found_text.insert(tk.END, "Kein Eintrag gefunden.")

    # =======================
    # EVENTS
    # =======================
    def clear_on_delete(*args):
        if not search_var.get().strip():
            found_text.delete("1.0", tk.END)

    search_var.trace_add("write", clear_on_delete)
    search_entry.bind("<Return>", search_keyword)

    # Fokus setzen (UX)
    search_entry.focus()