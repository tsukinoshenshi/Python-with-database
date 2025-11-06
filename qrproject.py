import tkinter as tk
from tkinter import ttk, messagebox, Toplevel
from PIL import Image, ImageTk
import qrcode
import mysql.connector
import os

# MySQL connection
def connect_db():
    return mysql.connector.connect(
        host="127.0.0.1",
        user="root",
        password="Agario@786",
        database="qr_data"
    )

# Save user data
def save_to_db(name, email, phone):
    db = connect_db()
    cursor = db.cursor()
    cursor.execute("INSERT INTO users (name, email, phone) VALUES (%s, %s, %s)", (name, email, phone))
    db.commit()
    cursor.close()
    db.close()

# Generate QR code
def generate_qr():
    name = name_entry.get()
    email = email_entry.get()
    phone = phone_entry.get()

    if not (name and email and phone):
        messagebox.showerror("Error", "All fields are required!")
        return

    data = f"""BEGIN:VCARD
VERSION:3.0
FN:{name}
EMAIL:{email}
TEL:{phone}
END:VCARD"""
    qr_img = qrcode.make(data)
    qr_path = f"{name}_qr.png"
    qr_img.save(qr_path)

    img = Image.open(qr_path).resize((200, 200))
    qr_display = ImageTk.PhotoImage(img)
    qr_label.config(image=qr_display)
    qr_label.image = qr_display

    save_to_db(name, email, phone)
    messagebox.showinfo("Success", "QR Code generated and data saved!")

# Admin login
def admin_login():
    def verify_pass():
        if pass_entry.get() == "admin123":
            admin_window()
            login_win.destroy()
        else:
            messagebox.showerror("Access Denied", "Incorrect passkey!")

    login_win = Toplevel(root)
    login_win.title("Admin Login")
    login_win.geometry("300x150")
    login_win.configure(bg="#f0f0f0")
    ttk.Label(login_win, text="Enter Admin Passkey").pack(pady=10)
    pass_entry = ttk.Entry(login_win, show="*")
    pass_entry.pack()
    ttk.Button(login_win, text="Login", command=verify_pass).pack(pady=10)

# Admin window with search and QR display
def admin_window():
    win = Toplevel(root)
    win.title("Registered Users")
    win.geometry("600x600")
    win.configure(bg="#e6f2ff")

    search_var = tk.StringVar()

    def filter_users():
        keyword = search_var.get().lower()
        for item in tree.get_children():
            tree.delete(item)
        db = connect_db()
        cursor = db.cursor()
        query = "SELECT name, email, phone FROM users WHERE LOWER(name) LIKE %s"
        cursor.execute(query, (f"%{keyword}%",))
        for row in cursor.fetchall():
            tree.insert("", tk.END, values=row)
        cursor.close()
        db.close()

    ttk.Label(win, text="Search by Name:").pack(pady=5)
    search_entry = ttk.Entry(win, textvariable=search_var)
    search_entry.pack(pady=5)
    ttk.Button(win, text="Search", command=filter_users).pack(pady=5)

    tree = ttk.Treeview(win, columns=("Name", "Email", "Phone"), show="headings", height=8)
    tree.heading("Name", text="Name")
    tree.heading("Email", text="Email")
    tree.heading("Phone", text="Phone")
    tree.pack(pady=10)

    qr_canvas = tk.Canvas(win, width=200, height=200, bg="#ffffff")
    qr_canvas.pack(pady=10)

    def show_qr(event):
        selected = tree.focus()
        if not selected:
            return
        values = tree.item(selected, "values")
        name = values[0]
        qr_path = f"{name}_qr.png"
        if os.path.exists(qr_path):
            img = Image.open(qr_path).resize((200, 200))
            qr_img = ImageTk.PhotoImage(img)
            qr_canvas.create_image(100, 100, image=qr_img)
            qr_canvas.image = qr_img
        else:
            qr_canvas.delete("all")
            qr_canvas.create_text(100, 100, text="QR not found", font=("Arial", 12))

    tree.bind("<<TreeviewSelect>>", show_qr)

    # Load all users initially
    db = connect_db()
    cursor = db.cursor()
    cursor.execute("SELECT name, email, phone FROM users")
    for row in cursor.fetchall():
        tree.insert("", tk.END, values=row)
    cursor.close()
    db.close()

# Exit app
def exit_app():
    root.quit()

# GUI setup
root = tk.Tk()
root.title("QR Code Generator")
root.geometry("400x550")
root.configure(bg="#dff0d8")

style = ttk.Style()
style.theme_use("clam")
style.configure("TLabel", font=("Arial", 12), background="#dff0d8")
style.configure("TButton", font=("Arial", 12), background="#5bc0de", foreground="white")
style.map("TButton", background=[("active", "#31b0d5")])
style.configure("TEntry", font=("Arial", 12))

# Menubar
menubar = tk.Menu(root)
admin_menu = tk.Menu(menubar, tearoff=0)
admin_menu.add_command(label="Login", command=admin_login)
menubar.add_cascade(label="Admin", menu=admin_menu)
menubar.add_command(label="Exit", command=exit_app)
root.config(menu=menubar)

# Form
ttk.Label(root, text="Name").pack(pady=5)
name_entry = ttk.Entry(root)
name_entry.pack(pady=5)

ttk.Label(root, text="Email").pack(pady=5)
email_entry = ttk.Entry(root)
email_entry.pack(pady=5)

ttk.Label(root, text="Phone").pack(pady=5)
phone_entry = ttk.Entry(root)
phone_entry.pack(pady=5)

ttk.Button(root, text="Generate QR", command=generate_qr).pack(pady=15)

qr_label = ttk.Label(root)
qr_label.pack(pady=10)

root.mainloop()