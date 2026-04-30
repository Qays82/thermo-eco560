# shared_data.py

# =========================
# 🎨 GLOBAL THEME (NEU)
# =========================
THEME = {
    "bg": "#1e1e1e",
    "fg": "#ffffff",
    "entry_bg": "#2a2a2a",
    "button": "#333333",
    "button_active": "#555555",
    "plot_bg": "#2e2e2e"
}

FONT = ("Segoe UI", 10)

# =========================
# 📊 USER DATA (UNVERÄNDERT)
# =========================
user_data = {
    "name": "",
    "abteilung": "",
    "projekt": "",
    "device": "",
    "sensor": "",
    "port": "",
    "temperaturen": []  # Liste von Tupeln
}

# =========================
# 🔄 RESET
# =========================
def reset_user_data():
    global user_data
    user_data = {
        "name": "",
        "abteilung": "",
        "projekt": "",
        "device": "",
        "sensor": "",
        "port": "",
        "temperaturen": []
    }

# =========================
# ✅ VALIDIERUNG
# =========================
def validate_user_data():
    required_fields = ["name", "projekt", "device", "sensor", "port"]

    missing = [field for field in required_fields if not user_data.get(field)]
    if missing:
        return False, f"Fehlende Angaben: {', '.join(missing)}"

    if not isinstance(user_data.get("temperaturen"), list):
        return False, "Temperaturen müssen eine Liste sein."

    # ⚠️ WICHTIG: angepasst an DEIN echtes Format (7 Werte!)
    for entry in user_data["temperaturen"]:
        if not isinstance(entry, tuple) or len(entry) != 7:
            return False, "Jeder Eintrag muss 7 Werte enthalten."

    return True, "Alle Daten sind gültig."