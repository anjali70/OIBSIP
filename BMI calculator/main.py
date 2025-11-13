
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import sqlite3
from datetime import datetime
import math
import statistics
import os

# plotting
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


DB_FILE = os.path.join(os.path.dirname(__file__), "bmi_data.db")


# --- Database helper ---
class BMIStorage:
    def __init__(self, db_file=DB_FILE):
        self.db_file = db_file
        self.conn = sqlite3.connect(self.db_file)
        self._create_tables()

    def _create_tables(self):
        c = self.conn.cursor()
        c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER,
            gender TEXT
        );
        """)
        c.execute("""
        CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            timestamp TEXT NOT NULL,
            weight_kg REAL NOT NULL,
            height_m REAL NOT NULL,
            bmi REAL NOT NULL,
            unit_weight TEXT NOT NULL,
            unit_height TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        );
        """)
        self.conn.commit()

    def add_user(self, name, age=None, gender=None):
        c = self.conn.cursor()
        c.execute("INSERT INTO users (name, age, gender) VALUES (?, ?, ?)", (name, age, gender))
        self.conn.commit()
        return c.lastrowid

    def get_users(self):
        c = self.conn.cursor()
        c.execute("SELECT id, name, age, gender FROM users ORDER BY name")
        return c.fetchall()

    def add_record(self, user_id, timestamp, weight_kg, height_m, bmi, unit_weight, unit_height):
        c = self.conn.cursor()
        c.execute("""
            INSERT INTO records (user_id, timestamp, weight_kg, height_m, bmi, unit_weight, unit_height)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (user_id, timestamp, weight_kg, height_m, bmi, unit_weight, unit_height))
        self.conn.commit()

    def get_records_for_user(self, user_id):
        c = self.conn.cursor()
        c.execute("SELECT id, timestamp, weight_kg, height_m, bmi FROM records WHERE user_id = ? ORDER BY timestamp", (user_id,))
        return c.fetchall()

    def delete_user(self, user_id):
        c = self.conn.cursor()
        c.execute("DELETE FROM records WHERE user_id = ?", (user_id,))
        c.execute("DELETE FROM users WHERE id = ?", (user_id,))
        self.conn.commit()


# --- BMI helpers ---
def calculate_bmi(weight_kg, height_m):
    if height_m <= 0:
        raise ValueError("Height must be positive and non-zero.")
    return weight_kg / (height_m * height_m)


def categorize_bmi(bmi):
    # Standard WHO categories
    if bmi < 18.5:
        return "Underweight"
    elif bmi < 25:
        return "Normal (healthy)"
    elif bmi < 30:
        return "Overweight"
    else:
        return "Obese"


# --- Main GUI ---
class BMIGui(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("BMI Calculator & Tracker")
        self.geometry("1000x650")
        self.resizable(True, True)

        self.storage = BMIStorage()

        self.create_widgets()
        self.refresh_user_list()

    def create_widgets(self):
        # Left frame: user list and profile actions
        left = ttk.Frame(self)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)

        ttk.Label(left, text="Users", font=(None, 12, 'bold')).pack(anchor=tk.W)
        self.user_list = tk.Listbox(left, width=25, height=20)
        self.user_list.pack(pady=5)
        self.user_list.bind("<<ListboxSelect>>", self.on_user_selected)

        btn_frame = ttk.Frame(left)
        btn_frame.pack(pady=5, fill=tk.X)
        ttk.Button(btn_frame, text="Add User", command=self.add_user).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Delete User", command=self.delete_user).pack(side=tk.LEFT, padx=2)

        # Center frame: BMI input and result
        center = ttk.Frame(self)
        center.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)

        form = ttk.LabelFrame(center, text="Enter measurement")
        form.pack(fill=tk.X, padx=5, pady=5)

        # name display
        self.selected_user_var = tk.StringVar(value="No user selected")
        ttk.Label(form, textvariable=self.selected_user_var, font=(None, 10, 'bold')).grid(row=0, column=0, columnspan=4, sticky=tk.W, pady=(0,6))

        ttk.Label(form, text="Weight:").grid(row=1, column=0, sticky=tk.E)
        self.weight_entry = ttk.Entry(form, width=12)
        self.weight_entry.grid(row=1, column=1, sticky=tk.W)

        self.weight_unit = tk.StringVar(value="kg")
        ttk.Combobox(form, textvariable=self.weight_unit, values=["kg", "lb"], width=5, state='readonly').grid(row=1, column=2, sticky=tk.W, padx=4)

        ttk.Label(form, text="Height:").grid(row=2, column=0, sticky=tk.E, pady=4)
        self.height_entry = ttk.Entry(form, width=12)
        self.height_entry.grid(row=2, column=1, sticky=tk.W)

        self.height_unit = tk.StringVar(value="cm")
        ttk.Combobox(form, textvariable=self.height_unit, values=["cm", "m", "in"], width=5, state='readonly').grid(row=2, column=2, sticky=tk.W, padx=4)

        ttk.Button(form, text="Calculate & Save", command=self.on_calculate).grid(row=3, column=0, columnspan=3, pady=8)

        # Result display
        result_frame = ttk.LabelFrame(center, text="Result")
        result_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.result_text = tk.Text(result_frame, height=6, wrap=tk.WORD)
        self.result_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Right frame: history, stats, plots
        right = ttk.Frame(self)
        right.pack(side=tk.RIGHT, fill=tk.BOTH, padx=10, pady=10, expand=True)

        history_frame = ttk.LabelFrame(right, text="History & Stats")
        history_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.history_tree = ttk.Treeview(history_frame, columns=("timestamp","weight","height","bmi"), show='headings', height=8)
        for col, w in ("timestamp",120), ("weight",70), ("height",70), ("bmi",70):
            self.history_tree.heading(col, text=col.title())
            self.history_tree.column(col, width=w, anchor=tk.CENTER)
        self.history_tree.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        stats_frame = ttk.Frame(history_frame)
        stats_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(stats_frame, text="Show Stats", command=self.show_stats).pack(side=tk.LEFT, padx=2)
        ttk.Button(stats_frame, text="Plot Trend", command=self.plot_trend).pack(side=tk.LEFT, padx=2)
        ttk.Button(stats_frame, text="Export CSV", command=self.export_csv).pack(side=tk.LEFT, padx=2)

        # Plot area
        plot_frame = ttk.LabelFrame(right, text="BMI Trend Chart")
        plot_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.fig = Figure(figsize=(5,3))
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig, master=plot_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def refresh_user_list(self):
        self.user_list.delete(0, tk.END)
        self.users = self.storage.get_users()
        for u in self.users:
            uid, name, age, gender = u
            display = f"{name} (age={age})" if age else name
            self.user_list.insert(tk.END, display)

    def on_user_selected(self, event):
        sel = self.user_list.curselection()
        if not sel:
            return
        idx = sel[0]
        self.current_user = self.users[idx]
        uid, name, age, gender = self.current_user
        self.selected_user_var.set(f"Selected: {name} (id={uid})")
        self.refresh_history()

    def add_user(self):
        name = simpledialog.askstring("New user", "Enter user name:", parent=self)
        if not name:
            return
        age = simpledialog.askinteger("Age", "Enter age (optional):", parent=self, minvalue=1, maxvalue=150)
        gender = simpledialog.askstring("Gender", "Enter gender (optional):", parent=self)
        self.storage.add_user(name.strip(), age, gender)
        self.refresh_user_list()

    def delete_user(self):
        sel = self.user_list.curselection()
        if not sel:
            messagebox.showwarning("No user", "Select a user to delete.")
            return
        idx = sel[0]
        uid = self.users[idx][0]
        if messagebox.askyesno("Confirm", "Delete user and all their records?"):
            self.storage.delete_user(uid)
            self.refresh_user_list()
            self.history_tree.delete(*self.history_tree.get_children())
            self.selected_user_var.set("No user selected")
            self.ax.clear()
            self.canvas.draw()

    def validate_inputs(self, weight_str, height_str):
        # Convert strings and validate ranges
        try:
            weight = float(weight_str)
            height = float(height_str)
        except Exception:
            raise ValueError("Weight and height must be numbers.")

        if weight <= 0 or weight > 1000:
            raise ValueError("Weight must be > 0 and < 1000.")
        if height <= 0:
            raise ValueError("Height must be positive and non-zero.")
        return weight, height

    def on_calculate(self):
        # require user selection
        try:
            current = getattr(self, 'current_user', None)
            if not current:
                messagebox.showwarning("No user", "Please select or add a user first.")
                return
            uid = current[0]

            weight_str = self.weight_entry.get().strip()
            height_str = self.height_entry.get().strip()
            if not weight_str or not height_str:
                messagebox.showerror("Missing", "Enter both weight and height.")
                return

            weight, height = self.validate_inputs(weight_str, height_str)

            # convert units to kg and meters
            w_unit = self.weight_unit.get()
            h_unit = self.height_unit.get()

            weight_kg = weight
            if w_unit == 'lb':
                weight_kg = weight * 0.45359237

            height_m = height
            if h_unit == 'cm':
                height_m = height / 100.0
            elif h_unit == 'in':
                height_m = height * 0.0254
            elif h_unit == 'm':
                height_m = height
            else:
                raise ValueError('Unknown height unit')

            bmi = calculate_bmi(weight_kg, height_m)
            bmi_rounded = round(bmi, 2)
            category = categorize_bmi(bmi)

            ts = datetime.utcnow().isoformat()
            self.storage.add_record(uid, ts, weight_kg, height_m, bmi_rounded, w_unit, h_unit)

            # display result
            report = f"Time (UTC): {ts}\nBMI: {bmi_rounded}\nCategory: {category}\nWeight (kg): {weight_kg:.2f}\nHeight (m): {height_m:.2f}\n"
            self.result_text.delete(1.0, tk.END)
            self.result_text.insert(tk.END, report)

            self.refresh_history()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def refresh_history(self):
        # clear tree
        for r in self.history_tree.get_children():
            self.history_tree.delete(r)
        current = getattr(self, 'current_user', None)
        if not current:
            return
        uid = current[0]
        recs = self.storage.get_records_for_user(uid)
        for r in recs:
            _id, ts, wkg, h_m, bmi = r
            tdisplay = ts.replace('T',' ')[:19]
            self.history_tree.insert('', tk.END, values=(tdisplay, f"{wkg:.1f}", f"{h_m:.2f}", f"{bmi:.2f}"))

    def show_stats(self):
        current = getattr(self, 'current_user', None)
        if not current:
            messagebox.showwarning("No user", "Select a user first.")
            return
        uid = current[0]
        recs = self.storage.get_records_for_user(uid)
        if not recs:
            messagebox.showinfo("No data", "No records for this user yet.")
            return
        bmis = [r[4] for r in recs]
        mean = statistics.mean(bmis)
        med = statistics.median(bmis)
        minimum = min(bmis)
        maximum = max(bmis)
        report = f"Records: {len(bmis)}\nMean BMI: {mean:.2f}\nMedian BMI: {med:.2f}\nMin: {minimum:.2f}\nMax: {maximum:.2f}\n"
        messagebox.showinfo("BMI Statistics", report)

    def plot_trend(self):
        current = getattr(self, 'current_user', None)
        if not current:
            messagebox.showwarning("No user", "Select a user first.")
            return
        uid = current[0]
        recs = self.storage.get_records_for_user(uid)
        if not recs:
            messagebox.showinfo("No data", "No records to plot.")
            return
        times = [datetime.fromisoformat(r[1]) for r in recs]
        bmis = [r[4] for r in recs]

        self.ax.clear()
        self.ax.plot(times, bmis, marker='o', linestyle='-')
        self.ax.set_title(f"BMI Trend for {current[1]}")
        self.ax.set_ylabel('BMI')
        self.ax.set_xlabel('Time (UTC)')
        self.ax.grid(True)
        self.fig.autofmt_xdate()
        self.canvas.draw()

    def export_csv(self):
        import csv, tkinter.filedialog as fd
        current = getattr(self, 'current_user', None)
        if not current:
            messagebox.showwarning("No user", "Select a user first.")
            return
        uid = current[0]
        recs = self.storage.get_records_for_user(uid)
        if not recs:
            messagebox.showinfo("No data", "No records to export.")
            return
        path = fd.asksaveasfilename(defaultextension='.csv', filetypes=[('CSV files','*.csv')], title='Save CSV')
        if not path:
            return
        with open(path, 'w', newline='') as f:
            w = csv.writer(f)
            w.writerow(['timestamp','weight_kg','height_m','bmi'])
            for r in recs:
                w.writerow([r[1], r[2], r[3], r[4]])
        messagebox.showinfo("Saved", f"CSV exported to {path}")


if __name__ == '__main__':
    app = BMIGui()
    app.mainloop()
