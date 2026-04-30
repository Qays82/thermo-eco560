# home.py
import tkinter as tk
from tkinter import ttk, messagebox
import threading
import pyvisa
import shared_data as sd
from shared_data import reset_user_data, validate_user_data

# 🎨 Theme
BG = sd.THEME["bg"]
FG = sd.THEME["fg"]
ENTRY_BG = sd.THEME["entry_bg"]
FONT = sd.FONT

stop_scan = False

# 🔍 COM-Port Scan (UNVERÄNDERT)
def finde_alle_ports(callback, root, widget_ref):
    def scan():
        rm = pyvisa.ResourceManager()
        ports = []

        for res in rm.list_resources():
            if stop_scan:
                return
            try:
                instr = rm.open_resource(res)
                instr.write_termination = "\n"
                instr.read_termination = "\n"
                instr.timeout = 1000
                response = instr.query("*IDN?")
                instr.close()
                if "ECO" in response:
                    ports.insert(0, res)
                else:
                    ports.append(res)
            except Exception:
                continue

        result = ports if ports else ["Kein Gerät gefunden"]

        def safe_callback():
            if widget_ref.winfo_exists() and not stop_scan:
                callback(result)

        root.after(0, safe_callback)

    threading.Thread(target=scan, daemon=True).start()


# 🔧 LOAD
def load(root):
    global stop_scan
    stop_scan = False

    frame = tk.Frame(root, bg=BG)
    frame.grid(row=0, column=0, sticky="nsew")

    # ✅ WICHTIG: Resize aktivieren
    frame.columnconfigure(0, weight=1)
    frame.rowconfigure(0, weight=1)

    # =========================
    # STYLE (Dark Mode)
    # =========================
    style = ttk.Style()
    style.theme_use("default")

    style.configure("Treeview",
        background=ENTRY_BG,
        foreground=FG,
        fieldbackground=ENTRY_BG,
        font=FONT,
        rowheight=24
    )

    style.configure("Treeview.Heading",
        background="#444",
        foreground=FG,
        font=FONT
    )

    style.configure("TCombobox",
        fieldbackground=ENTRY_BG,
        background=ENTRY_BG,
        foreground=FG
    )

    # =========================
    # MAIN LAYOUT
    # =========================
    left = tk.Frame(frame, bg=BG)
    left.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

    left.columnconfigure(1, weight=1)
    left.rowconfigure(5, weight=1)  # Treeview wächst

    # =========================
    # INPUTS
    # =========================
    def create_entry(label, row):
        tk.Label(left, text=label, bg=BG, fg=FG, font=FONT).grid(row=row, column=0, sticky="w", pady=2)
        entry = tk.Entry(left, font=FONT, bg=ENTRY_BG, fg=FG,
                         insertbackground=FG, relief="flat")
        entry.grid(row=row, column=1, sticky="ew", pady=2)
        return entry

    name_entry = create_entry("Name", 0)
    project_entry = create_entry("Projekt-Nr.", 1)

    # =========================
    # COM PORT
    # =========================
    tk.Label(left, text="Device-ID", bg=BG, fg=FG, font=FONT).grid(row=2, column=0, sticky="w", pady=5)

    port_var = tk.StringVar()
    port_menu = ttk.Combobox(left, textvariable=port_var, font=FONT)
    port_menu.grid(row=2, column=1, sticky="ew", pady=5)

    port_menu["values"] = ["Suche läuft..."]
    port_menu.set("Suche läuft...")

    finde_alle_ports(
        lambda ports: port_menu.configure(values=ports) or port_var.set(ports[0]),
        root,
        port_menu
    )

    # =========================
    # SENSOR
    # =========================
    tk.Label(left, text="Sensorwahl", bg=BG, fg=FG, font=FONT).grid(row=3, column=0, sticky="w", pady=5)

    sensor_var = tk.StringVar(value="AIR")
    sensor_menu = ttk.Combobox(left, textvariable=sensor_var,
                               values=["AIR", "DUT", "INTERN"])
    sensor_menu.grid(row=3, column=1, sticky="ew", pady=5)

    # =========================
    # TREEVIEW
    # =========================
    tk.Label(left, text="Temperaturtabelle", bg=BG, fg=FG,
             font=FONT).grid(row=4, column=0, columnspan=2, sticky="w", pady=(10, 2))

    columns = (
        "Starttemperatur (°C)",
        "Haltezeit Start (min)",
        "Endtemperatur (°C)",
        "Haltezeit Ende (min)",
        "Stepgröße (°C)",
        "Haltezeit Step (min)",
        "Wiederholung"
    )

    tree = ttk.Treeview(left, columns=columns, show="headings")
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, anchor="center", width=120)

    tree.grid(row=5, column=0, columnspan=2, sticky="nsew")

    # Scrollbar
    scrollbar = ttk.Scrollbar(left, orient="vertical", command=tree.yview)
    tree.configure(yscroll=scrollbar.set)
    scrollbar.grid(row=5, column=2, sticky="ns")

    # =========================
    # BUTTONS
    # =========================
    button_row = tk.Frame(left, bg=BG)
    button_row.grid(row=6, column=0, columnspan=3, sticky="ew", pady=10)

    button_row.columnconfigure((0,1,2,3), weight=1)

    def add_row():
        tree.insert("", "end", values=("", "", "", "", "", "", ""))

    def delete_selected():
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Keine Auswahl", "Bitte einen Eintrag auswählen.")
            return
        for item in selected:
            tree.delete(item)

    def delete_all():
        for item in tree.get_children():
            tree.delete(item)

    def save_data():
        port = port_var.get()
        if port == "Kein Gerät gefunden":
            messagebox.showerror("Portfehler", "Kein ECO560-Gerät gefunden.")
            return

        temperatur_data = []
        for item in tree.get_children():
            values = tree.item(item)["values"]
            try:
                temperatur_data.append(tuple(values))
            except:
                continue

        sd.user_data.update({
            "name": name_entry.get(),
            "projekt": project_entry.get(),
            "device": port,
            "sensor": sensor_var.get(),
            "port": port,
            "temperaturen": temperatur_data
        })

        messagebox.showinfo("Gespeichert", "Daten gespeichert.")

    tk.Button(button_row, text="➕ Hinzufügen", command=add_row,
              bg=sd.THEME["button"], fg=FG).grid(row=0, column=0, sticky="ew", padx=5)

    tk.Button(button_row, text="🗑️ Löschen", command=delete_selected,
              bg=sd.THEME["button"], fg=FG).grid(row=0, column=1, sticky="ew", padx=5)

    tk.Button(button_row, text="🧹 Alle", command=delete_all,
              bg=sd.THEME["button"], fg=FG).grid(row=0, column=2, sticky="ew", padx=5)

    tk.Button(button_row, text="💾 Speichern", command=save_data,
              bg=sd.THEME["button"], fg=FG).grid(row=0, column=3, sticky="ew", padx=5)

    # =========================
    # EDITIERBAR
    # =========================
    def on_double_click(event):
        item_id = tree.focus()
        col = tree.identify_column(event.x)
        col_index = int(col.replace("#", "")) - 1

        x, y, width, height = tree.bbox(item_id, col)
        value = tree.item(item_id, "values")[col_index]

        entry = tk.Entry(tree, bg=ENTRY_BG, fg=FG, insertbackground=FG)
        entry.place(x=x, y=y, width=width, height=height)
        entry.insert(0, value)
        entry.focus()

        def save_edit(event):
            values = list(tree.item(item_id, "values"))
            values[col_index] = entry.get()
            tree.item(item_id, values=values)
            entry.destroy()

        entry.bind("<Return>", save_edit)
        entry.bind("<FocusOut>", lambda e: entry.destroy())

    tree.bind("<Double-1>", on_double_click)

    # =========================
    # CLEANUP
    # =========================
    def on_destroy(event):
        global stop_scan
        stop_scan = True

    frame.bind("<Destroy>", on_destroy)