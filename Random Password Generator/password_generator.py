
import tkinter as tk
from tkinter import ttk, messagebox
import secrets
import string
import sys

# ---------- Utility / Security functions ----------

def build_charset(include_lower, include_upper, include_digits, include_symbols, exclude_chars):
    """Return a dictionary of character sets and a combined allowed set after exclusions."""
    sets = {}
    if include_lower:
        sets["lower"] = ''.join(ch for ch in string.ascii_lowercase if ch not in exclude_chars)
    if include_upper:
        sets["upper"] = ''.join(ch for ch in string.ascii_uppercase if ch not in exclude_chars)
    if include_digits:
        sets["digits"] = ''.join(ch for ch in string.digits if ch not in exclude_chars)
    if include_symbols:
        # Use a safe symbol list; exclude space
        symbol_chars = '!@#$%^&*()-_=+[]{}|;:,.<>?/~`'
        sets["symbols"] = ''.join(ch for ch in symbol_chars if ch not in exclude_chars)
    allowed = ''.join(sets.values())
    return sets, allowed

def estimate_strength(password):
    """Simple entropy-based strength estimator (bits of entropy approximation)."""
    # Determine unique char pool size
    pool = set(password)
    # crude estimate: pool size approximated by categories present
    pool_size = 0
    categories = [
        (string.ascii_lowercase, any(c in string.ascii_lowercase for c in password)),
        (string.ascii_uppercase, any(c in string.ascii_uppercase for c in password)),
        (string.digits, any(c.isdigit() for c in password)),
    ]
    # symbols: check for characters not alnum
    has_symbols = any(not c.isalnum() for c in password)
    size = 0
    if any(c.islower() for c in password):
        size += 26
    if any(c.isupper() for c in password):
        size += 26
    if any(c.isdigit() for c in password):
        size += 10
    if has_symbols:
        size += 32  # rough symbol count
    if size == 0:
        size = len(pool) if len(pool) else 1
    # bits = log2(size^len) = len * log2(size)
    import math
    bits = len(password) * math.log2(size)
    bits = round(bits, 1)
    if bits < 28:
        label = "Very weak"
    elif bits < 50:
        label = "Weak"
    elif bits < 80:
        label = "Fair"
    elif bits < 128:
        label = "Strong"
    else:
        label = "Very strong"
    return bits, label

def secure_shuffle(seq):
    """Cryptographically secure shuffle returning a new string/list."""
    seq = list(seq)
    for i in range(len(seq)-1, 0, -1):
        j = secrets.randbelow(i+1)
        seq[i], seq[j] = seq[j], seq[i]
    return seq

def generate_password(length, sets, allowed, enforce_rules):
    """Generate a password with given constraints using secrets for cryptographic randomness."""
    if not allowed:
        raise ValueError("Character set is empty — nothing to choose from.")
    if length <= 0:
        raise ValueError("Password length must be positive.")

    required_chars = []
    # If enforce_rules: ensure at least one from each selected set
    if enforce_rules:
        for name, charset in sets.items():
            if not charset:
                # should not occur because build_charset would remove empty sets
                continue
            required_chars.append(secrets.choice(charset))

    # If required characters > length, impossible
    if len(required_chars) > length:
        raise ValueError(f"Password length ({length}) is too short for the "
                         f"selected rules (needs at least {len(required_chars)}).")

    remaining = length - len(required_chars)
    password_chars = required_chars.copy()
    for _ in range(remaining):
        password_chars.append(secrets.choice(allowed))

    # Shuffle securely
    password_chars = secure_shuffle(password_chars)
    return ''.join(password_chars)

# ---------- GUI Application ----------

class PasswordGeneratorApp(ttk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        master.title("Advanced Password Generator")
        master.resizable(False, False)
        self.grid(padx=12, pady=12)

        # Defaults
        self.default_length = 16

        # UI variables
        self.length_var = tk.IntVar(value=self.default_length)
        self.lower_var = tk.BooleanVar(value=True)
        self.upper_var = tk.BooleanVar(value=True)
        self.digits_var = tk.BooleanVar(value=True)
        self.symbols_var = tk.BooleanVar(value=True)
        self.enforce_rules_var = tk.BooleanVar(value=True)
        self.exclude_var = tk.StringVar(value="")
        self.password_var = tk.StringVar(value="")
        self.status_var = tk.StringVar(value="Ready")
        self.history = []

        self._build_ui()
        self._bind_shortcuts()

    def _build_ui(self):
        # Header
        ttk.Label(self, text="Advanced Password Generator", font=("Segoe UI", 14, "bold")).grid(row=0, column=0, columnspan=3, pady=(0,10))

        # Length control
        ttk.Label(self, text="Length:").grid(row=1, column=0, sticky="w")
        length_spin = ttk.Spinbox(self, from_=4, to=128, textvariable=self.length_var, width=6)
        length_spin.grid(row=1, column=1, sticky="w")
        ttk.Label(self, text="(4–128)").grid(row=1, column=2, sticky="w")

        # Character set checkboxes
        ttk.Label(self, text="Character sets:").grid(row=2, column=0, sticky="w", pady=(8,0))
        cb_frame = ttk.Frame(self)
        cb_frame.grid(row=2, column=1, columnspan=2, sticky="w", pady=(8,0))
        ttk.Checkbutton(cb_frame, text="lowercase (a..z)", variable=self.lower_var).grid(row=0, column=0, sticky="w")
        ttk.Checkbutton(cb_frame, text="UPPERCASE (A..Z)", variable=self.upper_var).grid(row=0, column=1, sticky="w", padx=(8,0))
        ttk.Checkbutton(cb_frame, text="digits (0..9)", variable=self.digits_var).grid(row=1, column=0, sticky="w")
        ttk.Checkbutton(cb_frame, text="symbols (!@#$…)", variable=self.symbols_var).grid(row=1, column=1, sticky="w", padx=(8,0))

        # Exclude characters
        ttk.Label(self, text="Exclude characters (optional):").grid(row=3, column=0, sticky="w", pady=(8,0))
        ttk.Entry(self, textvariable=self.exclude_var, width=30).grid(row=3, column=1, columnspan=2, sticky="w", pady=(8,0))
        ttk.Label(self, text="(e.g. O0Il to avoid ambiguous chars)").grid(row=4, column=1, columnspan=2, sticky="w")

        # Enforce rules
        ttk.Checkbutton(self, text="Enforce security rules (guarantee at least one of each selected type)", variable=self.enforce_rules_var).grid(row=5, column=0, columnspan=3, sticky="w", pady=(8,0))

        # Generate & copy
        gen_btn = ttk.Button(self, text="Generate Password", command=self.on_generate)
        gen_btn.grid(row=6, column=0, pady=(10,0), sticky="we")
        copy_btn = ttk.Button(self, text="Copy to Clipboard", command=self.copy_to_clipboard)
        copy_btn.grid(row=6, column=1, pady=(10,0), sticky="we")
        save_btn = ttk.Button(self, text="Save Selected to File", command=self.save_selected_password)
        save_btn.grid(row=6, column=2, pady=(10,0), sticky="we")

        # Password display
        ttk.Label(self, text="Generated password:").grid(row=7, column=0, sticky="w", pady=(12,0))
        pwd_entry = ttk.Entry(self, textvariable=self.password_var, width=60, font=("Consolas", 10))
        pwd_entry.grid(row=8, column=0, columnspan=3, sticky="we", pady=(4,0))

        # Strength
        self.strength_label = ttk.Label(self, text="Strength: —")
        self.strength_label.grid(row=9, column=0, columnspan=3, sticky="w", pady=(8,0))

        # History (listbox)
        ttk.Label(self, text="History (double-click to copy):").grid(row=10, column=0, sticky="w", pady=(10,0))
        self.history_listbox = tk.Listbox(self, height=6, width=60)
        self.history_listbox.grid(row=11, column=0, columnspan=3, sticky="we", pady=(4,0))
        self.history_listbox.bind("<Double-Button-1>", self.on_history_double_click)

        # Status
        self.status_bar = ttk.Label(self, textvariable=self.status_var, relief="sunken", anchor="w")
        self.status_bar.grid(row=12, column=0, columnspan=3, sticky="we", pady=(8,0))

        # Footer: small help text
        help_text = "Tip: Use 'Exclude characters' to remove ambiguous chars (like O, 0, I, l). Use length ≥12 & mix types for best security."
        ttk.Label(self, text=help_text, font=("Segoe UI", 8), foreground="gray").grid(row=13, column=0, columnspan=3, sticky="w", pady=(8,0))

    def _bind_shortcuts(self):
        self.master.bind("<Control-g>", lambda e: self.on_generate())
        self.master.bind("<Control-c>", lambda e: self.copy_to_clipboard())

    def on_generate(self):
        try:
            length = int(self.length_var.get())
        except Exception:
            messagebox.showerror("Invalid length", "Please enter a valid integer for length.")
            return

        include_lower = self.lower_var.get()
        include_upper = self.upper_var.get()
        include_digits = self.digits_var.get()
        include_symbols = self.symbols_var.get()
        enforce_rules = self.enforce_rules_var.get()
        exclude = self.exclude_var.get() or ""
        exclude_set = set(exclude)

        # build charsets
        sets, allowed = build_charset(include_lower, include_upper, include_digits, include_symbols, exclude_set)

        if not sets:
            messagebox.showerror("No character sets selected", "Please select at least one character set (lower/upper/digits/symbols).")
            return

        # Validate minimal length
        min_required = len(sets) if enforce_rules else 1
        if length < min_required:
            messagebox.showerror("Length too short", f"With enforcement on, password length must be at least {min_required} to include one of each selected type.")
            return

        # If any selected set has become empty due to exclusions, error
        for name, charset in sets.items():
            if not charset:
                messagebox.showerror("Character exclusion error", f"All characters for '{name}' were excluded. Remove some excludes or disable that category.")
                return

        try:
            pwd = generate_password(length, sets, allowed, enforce_rules)
        except ValueError as e:
            messagebox.showerror("Error generating password", str(e))
            return

        self.password_var.set(pwd)
        bits, label = estimate_strength(pwd)
        self.strength_label.config(text=f"Strength: {label} ({bits} bits of entropy approx.)")
        self._add_history(pwd)
        self.status_var.set("Password generated")

    def copy_to_clipboard(self):
        pwd = self.password_var.get()
        if not pwd:
            self.status_var.set("Nothing to copy")
            return
        try:
            # Use Tk's clipboard to avoid extra dependency
            self.master.clipboard_clear()
            self.master.clipboard_append(pwd)
            # On some platforms, ensure clipboard stays after program exit:
            self.master.update()  # now it should be in the system clipboard
            self.status_var.set("Copied to clipboard")
        except Exception as e:
            messagebox.showerror("Clipboard error", f"Could not copy to clipboard: {e}")

    def _add_history(self, pwd):
        # Keep most recent 20
        self.history.insert(0, pwd)
        if len(self.history) > 20:
            self.history.pop()
        self._refresh_history_listbox()

    def _refresh_history_listbox(self):
        self.history_listbox.delete(0, tk.END)
        for i, p in enumerate(self.history):
            display = p if len(p) <= 40 else p[:37] + "..."
            self.history_listbox.insert(tk.END, f"{i+1}. {display}")

    def on_history_double_click(self, event):
        sel = self.history_listbox.curselection()
        if not sel:
            return
        index = sel[0]
        pwd = self.history[index]
        # Copy that password into main display and clipboard
        self.password_var.set(pwd)
        self.copy_to_clipboard()
        self.status_var.set(f"Copied history #{index+1} to clipboard")

    def save_selected_password(self):
        pwd = self.password_var.get()
        if not pwd:
            messagebox.showinfo("No password", "Generate a password first.")
            return
        try:
            # show a simple file save dialog
            from tkinter import filedialog
            path = filedialog.asksaveasfilename(title="Save password to file", defaultextension=".txt", filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
            if not path:
                return
            # write with minimal risk: not storing metadata
            with open(path, "w", encoding="utf-8") as f:
                f.write(pwd + "\n")
            self.status_var.set(f"Saved to {path}")
            messagebox.showinfo("Saved", f"Password saved to:\n{path}\n(Consider storing securely.)")
        except Exception as e:
            messagebox.showerror("Save error", f"Could not save file: {e}")

def main():
    root = tk.Tk()
    app = PasswordGeneratorApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
