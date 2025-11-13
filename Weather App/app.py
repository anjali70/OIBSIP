import requests
import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime
from PIL import Image, ImageTk

# ================== CONFIG ==================
API_KEY = "YOUR_VISUAL_CROSSING_KEY"  # 🔹 Replace this
BASE_URL = "https://weather.visualcrossing.com/VisualCrossingWebServices/rest/services/timeline/"
# ============================================

# --- MAIN WINDOW ---
root = tk.Tk()
root.title("Weather App (Visual Crossing)")
root.geometry("550x650")
root.resizable(False, False)
root.configure(bg="#E3F2FD")

# --- HEADER ---
title_label = tk.Label(root, text="🌦 Weather App", font=("Arial", 20, "bold"), bg="#E3F2FD", fg="#1E88E5")
title_label.pack(pady=15)

# --- INPUT FRAME ---
frame = tk.Frame(root, bg="#E3F2FD")
frame.pack()

tk.Label(frame, text="Enter City:", font=("Arial", 12), bg="#E3F2FD").grid(row=0, column=0, padx=5)
city_entry = tk.Entry(frame, font=("Arial", 12), width=25)
city_entry.grid(row=0, column=1, padx=5)

unit_var = tk.StringVar(value="Celsius")
unit_menu = ttk.Combobox(frame, textvariable=unit_var, values=["Celsius", "Fahrenheit"], width=10, state="readonly")
unit_menu.grid(row=0, column=2, padx=5)

# --- CURRENT WEATHER DISPLAY ---
location_label = tk.Label(root, text="", font=("Arial", 16, "bold"), bg="#E3F2FD", fg="#1565C0")
location_label.pack(pady=10)

temp_label = tk.Label(root, text="", font=("Arial", 40, "bold"), bg="#E3F2FD", fg="#0D47A1")
temp_label.pack()

condition_label = tk.Label(root, text="", font=("Arial", 14), bg="#E3F2FD", fg="#1976D2")
condition_label.pack()

wind_label = tk.Label(root, text="", font=("Arial", 12), bg="#E3F2FD")
wind_label.pack()

humidity_label = tk.Label(root, text="", font=("Arial", 12), bg="#E3F2FD")
humidity_label.pack(pady=5)

# --- FORECAST TABLE ---
forecast_label = tk.Label(root, text="7-Day Forecast", font=("Arial", 14, "bold"), bg="#E3F2FD", fg="#0D47A1")
forecast_label.pack(pady=10)

forecast_tree = ttk.Treeview(root, columns=("Date", "Temp", "Condition"), show="headings", height=7)
forecast_tree.heading("Date", text="Date")
forecast_tree.heading("Temp", text="Temp (High/Low)")
forecast_tree.heading("Condition", text="Condition")
forecast_tree.pack(pady=10)

# --- FUNCTION DEFINITION ---
def get_weather():
    city = city_entry.get().strip()
    if not city:
        messagebox.showwarning("Input Error", "Please enter a city name.")
        return

    units = "metric" if unit_var.get() == "Celsius" else "us"
    url = f"{BASE_URL}{city}?unitGroup={units}&key={""}&contentType=json"

    try:
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()

        # --- Current Weather ---
        current = data["currentConditions"]
        location_label.config(text=f"{data['resolvedAddress']}")
        temp_label.config(text=f"{current['temp']}°{unit_var.get()[0]}")
        condition_label.config(text=f"{current['conditions']}")
        wind_label.config(text=f"Wind: {current['windspeed']} km/h")
        humidity_label.config(text=f"Humidity: {current['humidity']}%")

        # --- Forecast ---
        forecast_tree.delete(*forecast_tree.get_children())
        for day in data["days"][:7]:
            date = datetime.strptime(day["datetime"], "%Y-%m-%d").strftime("%a %d %b")
            forecast_tree.insert("", "end", values=(date, f"{day['tempmax']}°/{day['tempmin']}°", day["conditions"]))

    except requests.exceptions.RequestException as e:
        messagebox.showerror("Network Error", f"Could not fetch data:\n{e}")
    except KeyError:
        messagebox.showerror("Error", "City not found or API limit exceeded.")

# --- BUTTON (AFTER FUNCTION DEFINITION) ---
tk.Button(frame, text="Get Weather", command=get_weather, bg="#64B5F6", fg="white", font=("Arial", 11, "bold")).grid(row=0, column=3, padx=5)

# --- MAINLOOP ---
root.mainloop()
