import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime

DB_NAME = "expenses.db"

# -----------------------
# Database Setup
# -----------------------
def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL,
            description TEXT
        )
    """)
    conn.commit()
    conn.close()


# -----------------------
# Add Expense
# -----------------------
def add_expense():
    try:
        amount = float(amount_entry.get())
        category = category_entry.get()
        date = date_entry.get()
        description = desc_entry.get()

        if not date:
            date = datetime.today().strftime("%Y-%m-%d")

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO expenses (amount, category, date, description)
            VALUES (?, ?, ?, ?)
        """, (amount, category, date, description))
        conn.commit()
        conn.close()

        clear_fields()
        load_expenses()

    except ValueError:
        messagebox.showerror("Error", "Enter a valid amount.")


# -----------------------
# Load Expenses
# -----------------------
def load_expenses():
    for row in tree.get_children():
        tree.delete(row)

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM expenses ORDER BY date DESC")
    rows = cursor.fetchall()
    conn.close()

    for row in rows:
        tree.insert("", tk.END, values=row)


# -----------------------
# Delete Expense
# -----------------------
def delete_expense():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Warning", "Select an expense to delete.")
        return

    item = tree.item(selected[0])
    expense_id = item["values"][0]

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM expenses WHERE id=?", (expense_id,))
    conn.commit()
    conn.close()

    load_expenses()


# -----------------------
# Category Summary
# -----------------------
def show_summary():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT category, SUM(amount)
        FROM expenses
        GROUP BY category
    """)
    rows = cursor.fetchall()
    conn.close()

    summary_text = ""
    for category, total in rows:
        summary_text += f"{category}: ${total:.2f}\n"

    if not summary_text:
        summary_text = "No expenses recorded."

    messagebox.showinfo("Category Summary", summary_text)


# -----------------------
# Clear Fields
# -----------------------
def clear_fields():
    amount_entry.delete(0, tk.END)
    category_entry.delete(0, tk.END)
    date_entry.delete(0, tk.END)
    desc_entry.delete(0, tk.END)


# -----------------------
# Main Window
# -----------------------
init_db()
root = tk.Tk()
root.title("Personal Expense Tracker")
root.geometry("750x500")

# Input Frame
frame = tk.Frame(root)
frame.pack(pady=10)

tk.Label(frame, text="Amount").grid(row=0, column=0)
tk.Label(frame, text="Category").grid(row=0, column=1)
tk.Label(frame, text="Date (YYYY-MM-DD)").grid(row=0, column=2)
tk.Label(frame, text="Description").grid(row=0, column=3)

amount_entry = tk.Entry(frame)
category_entry = tk.Entry(frame)
date_entry = tk.Entry(frame)
desc_entry = tk.Entry(frame)

amount_entry.grid(row=1, column=0)
category_entry.grid(row=1, column=1)
date_entry.grid(row=1, column=2)
desc_entry.grid(row=1, column=3)

tk.Button(frame, text="Add Expense", command=add_expense).grid(row=1, column=4, padx=10)

# Table Frame
columns = ("ID", "Amount", "Category", "Date", "Description")
tree = ttk.Treeview(root, columns=columns, show="headings")

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, width=120)

tree.pack(fill="both", expand=True)

# Buttons Frame
btn_frame = tk.Frame(root)
btn_frame.pack(pady=10)

tk.Button(btn_frame, text="Delete Selected", command=delete_expense).pack(side=tk.LEFT, padx=10)
tk.Button(btn_frame, text="Category Summary", command=show_summary).pack(side=tk.LEFT, padx=10)
tk.Button(btn_frame, text="Refresh", command=load_expenses).pack(side=tk.LEFT, padx=10)

load_expenses()
root.mainloop()