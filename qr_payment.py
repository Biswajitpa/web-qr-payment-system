import tkinter as tk
from tkinter import ttk, messagebox
import qrcode
import sqlite3
from PIL import Image, ImageTk
from datetime import datetime
import os

# ---------------- CONFIG ----------------
UPI_ID = "6372720426@ibl"          # CHANGE
PAYEE_NAME = "Satyabrata Sahoo"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "payments.db")
# ----------------------------------------

# ---------- DATABASE ----------
conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()
cur.execute("""
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    amount REAL,
    date TEXT,
    time TEXT
)
""")
conn.commit()

# ---------- MAIN WINDOW ----------
root = tk.Tk()
root.title("UPI QR Payment System")
root.geometry("900x560")
root.configure(bg="#eef2ff")
root.resizable(False, False)

# ---------- FUNCTIONS ----------
def fade_in(widget, alpha=0.0):
    if alpha < 1:
        widget.attributes("-alpha", alpha)
        root.after(30, fade_in, widget, alpha + 0.05)

def generate_qr():
    amount = amount_entry.get()

    if not amount or float(amount) <= 0:
        messagebox.showerror("Invalid Amount", "Enter a valid amount")
        return

    upi_link = f"upi://pay?pa={UPI_ID}&pn={PAYEE_NAME}&am={amount}&cu=INR"

    qr = qrcode.make(upi_link)
    qr.save("payment_qr.png")

    img = Image.open("payment_qr.png").resize((220, 220))
    img = ImageTk.PhotoImage(img)

    qr_label.config(image=img)
    qr_label.image = img

    receiver_label.config(
        text=f"Payment To: {PAYEE_NAME}\nAmount: ₹{amount}",
        fg="#1e293b"
    )

    save_transaction(amount)
    load_history()

def save_transaction(amount):
    now = datetime.now()
    cur.execute(
        "INSERT INTO transactions (amount, date, time) VALUES (?, ?, ?)",
        (amount, now.strftime("%d-%m-%Y"), now.strftime("%H:%M:%S"))
    )
    conn.commit()

def load_history():
    history.delete(*history.get_children())

    cur.execute("SELECT * FROM transactions ORDER BY id DESC")
    for row in cur.fetchall():
        history.insert("", tk.END, values=row)

# ---------- HEADER ----------
header = tk.Frame(root, bg="#4338ca", height=60)
header.pack(fill="x")

tk.Label(
    header,
    text="UPI QR Payment System",
    bg="#4338ca",
    fg="white",
    font=("Segoe UI", 18, "bold")
).pack(pady=12)

# ---------- MAIN AREA ----------
main = tk.Frame(root, bg="#eef2ff")
main.pack(fill="both", expand=True, padx=20, pady=15)

# LEFT CARD
left = tk.Frame(main, bg="white", width=360, height=420)
left.pack(side="left", padx=10)
left.pack_propagate(False)

tk.Label(left, text="Payment Details",
         bg="white", font=("Segoe UI", 15, "bold")).pack(pady=20)

tk.Label(left, text="Enter Amount (₹)", bg="white").pack()
amount_entry = tk.Entry(left, font=("Segoe UI", 15), justify="center")
amount_entry.pack(pady=10)

tk.Button(
    left, text="Generate QR",
    command=generate_qr,
    bg="#22c55e", fg="white",
    font=("Segoe UI", 12),
    relief="flat",
    padx=25, pady=10
).pack(pady=20)

receiver_label = tk.Label(
    left, text="", bg="white",
    font=("Segoe UI", 12)
)
receiver_label.pack(pady=10)

# RIGHT CARD
right = tk.Frame(main, bg="white", width=420, height=420)
right.pack(side="right", padx=10)
right.pack_propagate(False)

qr_label = tk.Label(right, bg="white")
qr_label.pack(pady=40)

tk.Label(right, text="Scan using GPay / PhonePe / Paytm",
         bg="white", font=("Segoe UI", 12)).pack()

# ---------- HISTORY ----------
history_frame = tk.Frame(root, bg="white")
history_frame.pack(fill="x", padx=20, pady=10)

tk.Label(
    history_frame,
    text="Transaction History",
    bg="white",
    font=("Segoe UI", 14, "bold")
).pack(anchor="w", padx=10, pady=5)

cols = ("ID", "Amount (₹)", "Date", "Time")
history = ttk.Treeview(history_frame, columns=cols, show="headings", height=5)

for col in cols:
    history.heading(col, text=col)
    history.column(col, anchor="center")

history.pack(fill="x", padx=10)
load_history()

fade_in(root)
root.mainloop()
