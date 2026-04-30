# stream.py
import tkinter as tk
from tkinter import messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.dates import DateFormatter, AutoDateLocator
from datetime import datetime
import threading
import time
from openpyxl import Workbook
from openpyxl.chart import LineChart, Reference
import shared_data
from eco560_driver import ECO560

# Farben
BG = "#1e1e1e"
FG = "#ffffff"
BUTTON_BG = "#333333"
BUTTON_ACTIVE = "#555555"

streaming = False
paused = False
stop_requested = False
eco = None


# =======================
# START-POPUP: HEAD?
# =======================
def ask_head_on_start():
    return messagebox.askyesno(
        "Teststart",
        "Soll der Head heruntergefahren werden?"
    )


# =======================
# LOAD
# =======================
def load(root):
    global streaming, paused, stop_requested
    streaming = False
    paused = False
    stop_requested = False

    frame = tk.Frame(root, bg=BG)
    frame.grid(row=0, column=0, sticky="nsew")

    frame.columnconfigure(0, weight=1)
    frame.rowconfigure(2, weight=1)

    status_label = tk.Label(frame, text="Bereit", bg=BG, fg=FG, font=("Segoe UI", 12))
    status_label.grid(row=0, column=0, sticky="w", padx=10, pady=5)

    button_row = tk.Frame(frame, bg=BG)
    button_row.grid(row=1, column=0, sticky="ew", pady=5)
    button_row.columnconfigure((0,1,2,3), weight=1)

    # =======================
    # BUTTONS
    # =======================
    def toggle_pause():
        global paused
        paused = not paused
        if eco:
            eco.set_flow(not paused)
        status_label.config(text="⏸ Pause" if paused else "▶ Running")

    def head_control():
        global eco
        if not eco:
            return

        try:
            current = eco.get_head()
            if current == 1:
                eco.set_head(False)
                status_label.config(text="🔼 Head oben")
            else:
                eco.set_head(True)
                status_label.config(text="🔽 Head unten")
        except Exception as e:
            messagebox.showerror("Fehler", str(e))

    def start():
        global streaming, eco, stop_requested

        if streaming:
            return

        data = shared_data.user_data
        if not data.get("temperaturen"):
            messagebox.showerror("Fehler", "Keine Daten vorhanden")
            return

        try:
            eco = ECO560(data.get("port"))
        except Exception as e:
            messagebox.showerror("Verbindung", str(e))
            return

        # ✅ START-POPUP
        if ask_head_on_start():
            eco.set_head(True)
        else:
            eco.set_head(False)

        stop_requested = False
        streaming = True

        threading.Thread(
            target=lambda: stream_loop(frame, eco, data),
            daemon=True
        ).start()

    def stop():
        global stop_requested, streaming, eco

        stop_requested = True
        streaming = False

        try:
            if eco:
                eco.set_flow(False)
                eco.set_head(False)
        except:
            pass

        status_label.config(text="⏹ Gestoppt")
        streaming_popup(frame)

    tk.Button(button_row, text="▶ Start", command=start,
              bg=BUTTON_BG, fg=FG, activebackground=BUTTON_ACTIVE)\
        .grid(row=0, column=0, sticky="ew", padx=5)

    tk.Button(button_row, text="⏸ Pause", command=toggle_pause,
              bg=BUTTON_BG, fg=FG, activebackground=BUTTON_ACTIVE)\
        .grid(row=0, column=1, sticky="ew", padx=5)

    tk.Button(button_row, text="🔼 Head", command=head_control,
              bg=BUTTON_BG, fg=FG, activebackground=BUTTON_ACTIVE)\
        .grid(row=0, column=2, sticky="ew", padx=5)

    tk.Button(button_row, text="⏹ Stop", command=stop,
              bg=BUTTON_BG, fg=FG, activebackground=BUTTON_ACTIVE)\
        .grid(row=0, column=3, sticky="ew", padx=5)

    # =======================
    # PLOT
    # =======================
    fig, ax = plt.subplots(figsize=(10, 5))
    fig.patch.set_facecolor(BG)
    ax.set_facecolor("#2e2e2e")

    ax.set_title("Temperaturverlauf", color=FG)
    ax.tick_params(colors=FG)

    for spine in ax.spines.values():
        spine.set_color(FG)

    ax.xaxis.set_major_formatter(DateFormatter('%H:%M:%S'))
    ax.xaxis.set_major_locator(AutoDateLocator())

    line, = ax.plot([], [], color="cyan", label="IST")
    setpoint_line = ax.axhline(y=0, color="white", linestyle="--", label="SOLL")

    ax.legend(facecolor=BG, edgecolor=FG, labelcolor=FG)

    canvas = FigureCanvasTkAgg(fig, master=frame)
    canvas.get_tk_widget().grid(row=2, column=0, sticky="nsew")

    frame.line = line
    frame.setpoint_line = setpoint_line
    frame.ax = ax
    frame.canvas = canvas
    frame.status_label = status_label


# =======================
# STREAM LOOP
# =======================
def stream_loop(frame, eco, data):
    global streaming, stop_requested

    line = frame.line
    setpoint_line = frame.setpoint_line
    ax = frame.ax
    canvas = frame.canvas

    times, temps = [], []

    try:
        eco.set_flow(True)

        for row in data["temperaturen"]:
            if stop_requested:
                break

            start_t, hold_s, end_t, hold_e, step, hold_step, repeat = row

            start_t = float(start_t)
            end_t = float(end_t)
            hold_s = float(hold_s)
            hold_e = float(hold_e)
            repeat = int(repeat)

            step_active = step not in ("", None)

            for _ in range(repeat):
                if stop_requested:
                    break

                # OHNE STEPS
                if not step_active:
                    process_setpoint(eco, start_t, hold_s,
                                     times, temps, line, setpoint_line, ax, canvas)

                    process_setpoint(eco, end_t, hold_e,
                                     times, temps, line, setpoint_line, ax, canvas)

                # MIT STEPS
                else:
                    step = float(step)
                    hold_step = float(hold_step)

                    run_sequence(eco, start_t, hold_s, end_t, hold_e,
                                 step, hold_step,
                                 times, temps, line, setpoint_line, ax, canvas)

        eco.set_flow(False)
        streaming_popup(frame)
        streaming = False

    except Exception as e:
        messagebox.showerror("Fehler", str(e))
        if eco:
            eco.set_flow(False)
        streaming = False


# =======================
# SEQUENZEN
# =======================
def run_sequence(eco, start, hold_s, end, hold_e, step, hold_step,
                 times, temps, line, setpoint_line, ax, canvas):

    current = start
    while (step > 0 and current <= end) or (step < 0 and current >= end):
        process_setpoint(eco, current, hold_step,
                         times, temps, line, setpoint_line, ax, canvas)
        current += step

    process_setpoint(eco, end, hold_e,
                     times, temps, line, setpoint_line, ax, canvas)


def process_setpoint(eco, setpoint, hold_time,
                     times, temps, line, setpoint_line, ax, canvas):

    eco.setpoint = setpoint
    setpoint_line.set_ydata([setpoint, setpoint])

    wait_until_stable(eco, setpoint, times, temps, line, ax, canvas)
    sleep_with_plot(eco, hold_time * 60, times, temps, line, ax, canvas)


def wait_until_stable(eco, setpoint, times, temps, line, ax, canvas,
                      tolerance=0.5, stable_time=10):

    stable_start = None

    while True:
        if stop_requested:
            return

        temp = eco.temperature_dut
        update_plot(temp, times, temps, line, ax, canvas)

        if abs(temp - setpoint) <= tolerance:
            if stable_start is None:
                stable_start = time.time()
            elif time.time() - stable_start >= stable_time:
                return
        else:
            stable_start = None

        time.sleep(1)


def sleep_with_plot(eco, duration, times, temps, line, ax, canvas):
    start = time.time()
    while time.time() - start < duration:
        if stop_requested:
            return
        temp = eco.temperature_dut
        update_plot(temp, times, temps, line, ax, canvas)
        time.sleep(1)


def update_plot(temp, times, temps, line, ax, canvas):
    times.append(datetime.now())
    temps.append(temp)
    line.set_data(times, temps)
    ax.relim()
    ax.autoscale_view()
    canvas.draw_idle()


# =======================
# ENDE & EXCEL
# =======================
def streaming_popup(frame):
    global eco
    result = messagebox.askyesno("Test Fertig", "Test beendet. Kopf hoch fahren?")
    if eco and result:
        eco.set_head(False)
    save_results_to_excel(frame)


def save_results_to_excel(frame):
    line = frame.line
    times = [d.strftime("%H:%M:%S") for d in line.get_xdata()]
    temps = line.get_ydata()

    filename = f"{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.xlsx"

    wb = Workbook()
    ws = wb.active
    ws.title = "Temperaturverlauf"

    ws.append(["Zeit", "Temperatur"])
    for t, temp in zip(times, temps):
        ws.append([t, temp])

    chart = LineChart()
    chart.title = "Temperaturverlauf"

    data = Reference(ws, min_col=2, min_row=1, max_row=len(temps)+1)
    cats = Reference(ws, min_col=1, min_row=2, max_row=len(times)+1)

    chart.add_data(data, titles_from_data=True)
    chart.set_categories(cats)
    ws.add_chart(chart, "E2")

    wb.save(filename)
