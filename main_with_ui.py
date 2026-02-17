import tkinter as tk
from tkinter import ttk, messagebox
import mysql.connector
from datetime import datetime

# -------------------- DB CONNECTION --------------------
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="mohdsavaaD@123$",
    database="hotel_db"
)
cursor = conn.cursor()

# -------------------- THEME --------------------
THEME = {
    "bg": "#0b1220",        # main background (dark navy)
    "card": "#111a2e",      # card background
    "muted": "#9aa4b2",     # muted text
    "text": "#e9eef5",      # main text
    "accent": "#4f8cff",    # primary blue
    "accent2": "#22c55e",   # green
    "danger": "#ef4444",    # red
    "warn": "#f59e0b",      # orange
    "border": "#223052"
}

FONT_H1 = ("Segoe UI", 18, "bold")
FONT_H2 = ("Segoe UI", 13, "bold")
FONT_TXT = ("Segoe UI", 11)


def normalize_status(s: str) -> str:
    if not s:
        return ""
    s = s.strip().lower()
    if s in ("available", "free"):
        return "available"
    if s in ("booked", "occupied"):
        return "booked"
    return s


def parse_date(date_str: str):
    return datetime.strptime(date_str, "%Y-%m-%d")


# -------------------- UI HELPERS --------------------
class CButton(tk.Button):
    """Color button with consistent style."""
    def __init__(self, parent, text, command, bg, fg=THEME["text"], **kw):
        super().__init__(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=fg,
            activebackground=bg,
            activeforeground=fg,
            relief="flat",
            bd=0,
            padx=14,
            pady=10,
            font=FONT_TXT,
            cursor="hand2",
            **kw
        )


def style_ttk():
    style = ttk.Style()
    style.theme_use("clam")

    style.configure(
        "Treeview",
        background=THEME["card"],
        fieldbackground=THEME["card"],
        foreground=THEME["text"],
        rowheight=30,
        bordercolor=THEME["border"],
        borderwidth=1
    )
    style.configure(
        "Treeview.Heading",
        background=THEME["bg"],
        foreground=THEME["text"],
        font=("Segoe UI", 11, "bold"),
        relief="flat"
    )
    style.map("Treeview", background=[("selected", "#1c2a4a")])
    style.configure("TNotebook", background=THEME["bg"], borderwidth=0)
    style.configure("TNotebook.Tab", background=THEME["card"], foreground=THEME["text"], padding=(12, 8))
    style.map("TNotebook.Tab", background=[("selected", THEME["accent"])], foreground=[("selected", "white")])


# -------------------- MAIN APP --------------------
class HotelApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Hotel Management System")
        self.geometry("1100x650")
        self.minsize(980, 600)
        self.configure(bg=THEME["bg"])

        style_ttk()
        self.current_user = None

        self.container = tk.Frame(self, bg=THEME["bg"])
        self.container.pack(fill="both", expand=True)

        self.frames = {}
        for F in (LoginPage, MainShell):
            frame = F(self.container, self)
            self.frames[F.__name__] = frame
            frame.place(relx=0, rely=0, relwidth=1, relheight=1)

        self.show("LoginPage")

    def show(self, name):
        self.frames[name].tkraise()


# -------------------- LOGIN PAGE --------------------
class LoginPage(tk.Frame):
    def __init__(self, parent, app: HotelApp):
        super().__init__(parent, bg=THEME["bg"])
        self.app = app

        card = tk.Frame(self, bg=THEME["card"], bd=1, highlightbackground=THEME["border"], highlightthickness=1)
        card.place(relx=0.5, rely=0.5, anchor="center", width=420, height=320)

        tk.Label(card, text="Admin Login", bg=THEME["card"], fg=THEME["text"], font=FONT_H1).pack(pady=(25, 10))
        tk.Label(card, text="Login to manage rooms & bookings", bg=THEME["card"], fg=THEME["muted"], font=FONT_TXT).pack()

        form = tk.Frame(card, bg=THEME["card"])
        form.pack(pady=20)

        tk.Label(form, text="Username", bg=THEME["card"], fg=THEME["muted"], font=FONT_TXT).grid(row=0, column=0, sticky="w", pady=(0, 6))
        self.username = tk.Entry(form, font=FONT_TXT, width=28, relief="flat")
        self.username.grid(row=1, column=0, pady=(0, 12))

        tk.Label(form, text="Password", bg=THEME["card"], fg=THEME["muted"], font=FONT_TXT).grid(row=2, column=0, sticky="w", pady=(0, 6))
        self.password = tk.Entry(form, font=FONT_TXT, width=28, relief="flat", show="*")
        self.password.grid(row=3, column=0, pady=(0, 10))

        btns = tk.Frame(card, bg=THEME["card"])
        btns.pack(pady=10)

        CButton(btns, "Login", self.login, bg=THEME["accent"]).grid(row=0, column=0, padx=6)
        CButton(btns, "Exit", self.app.destroy, bg="#2a3552").grid(row=0, column=1, padx=6)

    def login(self):
        u = self.username.get().strip()
        p = self.password.get().strip()
        if not u or not p:
            messagebox.showwarning("Missing", "Username and password are required.")
            return

        cursor.execute("SELECT * FROM admin WHERE username=%s AND password=%s", (u, p))
        if cursor.fetchone():
            self.app.current_user = u
            shell: MainShell = self.app.frames["MainShell"]
            shell.set_user(u)
            shell.show_page("Rooms")
            shell.refresh_rooms()
            self.app.show("MainShell")
        else:
            messagebox.showerror("Login Failed", "Invalid username or password.")


# -------------------- MAIN SHELL (SIDEBAR + PAGES) --------------------
class MainShell(tk.Frame):
    def __init__(self, parent, app: HotelApp):
        super().__init__(parent, bg=THEME["bg"])
        self.app = app

        # Sidebar
        self.sidebar = tk.Frame(self, bg="#0e1730")
        self.sidebar.pack(side="left", fill="y")

        self.brand = tk.Label(self.sidebar, text="Hotel Admin", bg="#0e1730", fg=THEME["text"], font=FONT_H2)
        self.brand.pack(padx=16, pady=(18, 2), anchor="w")

        self.user_label = tk.Label(self.sidebar, text="@", bg="#0e1730", fg=THEME["muted"], font=FONT_TXT)
        self.user_label.pack(padx=16, pady=(0, 18), anchor="w")

        self.nav_btns = {}
        nav = [
            ("Rooms", self.go_rooms),
            ("Booking", self.go_booking),
            ("Customers", self.go_customers),
            ("Reports", self.go_reports),
        ]
        for name, cmd in nav:
            b = tk.Button(
                self.sidebar, text=name, command=cmd,
                bg="#0e1730", fg=THEME["text"],
                activebackground="#132044", activeforeground=THEME["text"],
                relief="flat", bd=0, padx=18, pady=12, anchor="w",
                font=FONT_TXT, cursor="hand2"
            )
            b.pack(fill="x", pady=2)
            self.nav_btns[name] = b

        tk.Frame(self.sidebar, bg="#1a2440", height=1).pack(fill="x", padx=12, pady=14)

        CButton(self.sidebar, "Logout", self.logout, bg=THEME["danger"]).pack(fill="x", padx=12, pady=(0, 12))

        # Main content
        self.content = tk.Frame(self, bg=THEME["bg"])
        self.content.pack(side="right", fill="both", expand=True)

        self.header = tk.Frame(self.content, bg=THEME["bg"])
        self.header.pack(fill="x", padx=18, pady=(18, 10))

        self.page_title = tk.Label(self.header, text="Rooms", bg=THEME["bg"], fg=THEME["text"], font=FONT_H1)
        self.page_title.pack(side="left")

        self.page_hint = tk.Label(self.header, text="Manage rooms easily", bg=THEME["bg"], fg=THEME["muted"], font=FONT_TXT)
        self.page_hint.pack(side="left", padx=14)

        # Pages container
        self.pages = tk.Frame(self.content, bg=THEME["bg"])
        self.pages.pack(fill="both", expand=True, padx=18, pady=10)

        self.page_frames = {
            "Rooms": RoomsPage(self.pages, self),
            "Booking": BookingPage(self.pages, self),
            "Customers": CustomersPage(self.pages, self),
            "Reports": ReportsPage(self.pages, self),
        }
        for f in self.page_frames.values():
            f.place(relx=0, rely=0, relwidth=1, relheight=1)

        self.show_page("Rooms")

    def set_user(self, username):
        self.user_label.config(text=f"@{username}")

    def set_active(self, name):
        for n, b in self.nav_btns.items():
            if n == name:
                b.configure(bg="#132044")
            else:
                b.configure(bg="#0e1730")

    def show_page(self, name):
        self.set_active(name)
        self.page_title.config(text=name)
        hints = {
            "Rooms": "View / update room prices",
            "Booking": "Book & checkout quickly",
            "Customers": "Search customer details",
            "Reports": "Monthly income summary",
        }
        self.page_hint.config(text=hints.get(name, ""))
        self.page_frames[name].tkraise()

    def logout(self):
        self.app.current_user = None
        self.app.show("LoginPage")

    # Navigation actions
    def go_rooms(self):
        self.show_page("Rooms")
        self.refresh_rooms()

    def go_booking(self):
        self.show_page("Booking")
        self.refresh_rooms()

    def go_customers(self):
        self.show_page("Customers")

    def go_reports(self):
        self.show_page("Reports")

    # Expose refresh methods
    def refresh_rooms(self):
        self.page_frames["Rooms"].refresh_all()
        self.page_frames["Booking"].refresh_available_rooms()


# -------------------- PAGES --------------------
class Card(tk.Frame):
    def __init__(self, parent, title=None):
        super().__init__(parent, bg=THEME["card"], highlightbackground=THEME["border"], highlightthickness=1)
        if title:
            tk.Label(self, text=title, bg=THEME["card"], fg=THEME["text"], font=FONT_H2).pack(anchor="w", padx=14, pady=(12, 8))


class RoomsPage(tk.Frame):
    def __init__(self, parent, shell: MainShell):
        super().__init__(parent, bg=THEME["bg"])
        self.shell = shell

        top = tk.Frame(self, bg=THEME["bg"])
        top.pack(fill="x", pady=8)

        CButton(top, "Refresh", self.refresh_all, bg=THEME["accent"]).pack(side="left", padx=6)
        CButton(top, "Available Only", self.refresh_available, bg="#2a3552").pack(side="left", padx=6)

        # Update card
        upd = Card(self, "Update Room Price")
        upd.pack(fill="x", pady=10)

        row = tk.Frame(upd, bg=THEME["card"])
        row.pack(fill="x", padx=14, pady=(0, 14))

        tk.Label(row, text="Room ID", bg=THEME["card"], fg=THEME["muted"], font=FONT_TXT).grid(row=0, column=0, sticky="w", padx=(0, 8))
        self.room_id = tk.Entry(row, width=12, font=FONT_TXT, relief="flat")
        self.room_id.grid(row=0, column=1, padx=(0, 18))

        tk.Label(row, text="New Price", bg=THEME["card"], fg=THEME["muted"], font=FONT_TXT).grid(row=0, column=2, sticky="w", padx=(0, 8))
        self.price = tk.Entry(row, width=12, font=FONT_TXT, relief="flat")
        self.price.grid(row=0, column=3, padx=(0, 18))

        CButton(row, "Update", self.update_price, bg=THEME["accent2"]).grid(row=0, column=4)

        # Rooms table card
        table_card = Card(self, "Rooms List")
        table_card.pack(fill="both", expand=True, pady=10)

        self.tree = ttk.Treeview(table_card, columns=("id", "type", "status", "price"), show="headings")
        for c, t, w in [
            ("id", "Room ID", 90),
            ("type", "Room Type", 180),
            ("status", "Status", 120),
            ("price", "Price/Day", 120),
        ]:
            self.tree.heading(c, text=t)
            self.tree.column(c, width=w, anchor="center")

        self.tree.pack(fill="both", expand=True, padx=14, pady=12)

    def refresh_all(self):
        self._fill("SELECT room_id, room_type, status, price_per_day FROM rooms")

    def refresh_available(self):
        self._fill("SELECT room_id, room_type, status, price_per_day FROM rooms WHERE LOWER(status)='available'")

    def _fill(self, query):
        for i in self.tree.get_children():
            self.tree.delete(i)
        cursor.execute(query)
        for rid, rtype, status, price in cursor.fetchall():
            self.tree.insert("", "end", values=(rid, rtype, normalize_status(status), price))

    def update_price(self):
        try:
            rid = self.room_id.get().strip()
            price = self.price.get().strip()
            if not rid or not price:
                messagebox.showwarning("Missing", "Room ID and price required.")
                return
            int(price)  # validation
            cursor.execute("UPDATE rooms SET price_per_day=%s WHERE room_id=%s", (price, rid))
            conn.commit()
            messagebox.showinfo("Done", "Room price updated.")
            self.room_id.delete(0, tk.END)
            self.price.delete(0, tk.END)
            self.refresh_all()
        except Exception as e:
            messagebox.showerror("Error", str(e))


class BookingPage(tk.Frame):
    def __init__(self, parent, shell: MainShell):
        super().__init__(parent, bg=THEME["bg"])
        self.shell = shell

        grid = tk.Frame(self, bg=THEME["bg"])
        grid.pack(fill="both", expand=True)

        left = Card(grid, "Book a Room")
        right = Card(grid, "Checkout")
        left.place(relx=0.0, rely=0.0, relwidth=0.62, relheight=1.0)
        right.place(relx=0.64, rely=0.0, relwidth=0.36, relheight=1.0)

        # Left form
        form = tk.Frame(left, bg=THEME["card"])
        form.pack(fill="x", padx=14, pady=(0, 14))

        fields = [
            ("Customer Name", "name"),
            ("Phone", "phone"),
            ("ID Proof", "proof"),
            ("Room ID", "room"),
            ("Check-in (YYYY-MM-DD)", "in"),
            ("Checkout (YYYY-MM-DD)", "out"),
        ]
        self.e = {}
        r = 0
        for label, key in fields:
            tk.Label(form, text=label, bg=THEME["card"], fg=THEME["muted"], font=FONT_TXT).grid(row=r, column=0, sticky="w", pady=6)
            ent = tk.Entry(form, font=FONT_TXT, relief="flat", width=30)
            ent.grid(row=r, column=1, sticky="w", pady=6, padx=10)
            self.e[key] = ent
            r += 1

        CButton(form, "Book Now", self.book, bg=THEME["accent2"]).grid(row=r, column=0, columnspan=2, pady=14, sticky="w")

        # Available rooms list
        mini = tk.Frame(left, bg=THEME["card"])
        mini.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        tk.Label(mini, text="Available Rooms", bg=THEME["card"], fg=THEME["text"], font=FONT_H2).pack(anchor="w", pady=(0, 8))

        self.av_tree = ttk.Treeview(mini, columns=("id", "type", "price"), show="headings", height=8)
        for c, t, w in [("id", "Room", 90), ("type", "Type", 160), ("price", "Price", 90)]:
            self.av_tree.heading(c, text=t)
            self.av_tree.column(c, width=w, anchor="center")
        self.av_tree.pack(fill="both", expand=True)

        # Right checkout
        box = tk.Frame(right, bg=THEME["card"])
        box.pack(fill="x", padx=14, pady=14)

        tk.Label(box, text="Room ID", bg=THEME["card"], fg=THEME["muted"], font=FONT_TXT).grid(row=0, column=0, sticky="w")
        self.checkout_room = tk.Entry(box, font=FONT_TXT, relief="flat", width=18)
        self.checkout_room.grid(row=1, column=0, pady=8, sticky="w")

        CButton(box, "Checkout", self.checkout, bg=THEME["danger"]).grid(row=2, column=0, pady=10, sticky="w")

        tk.Label(
            right,
            text="Tip: Pick a room from Available Rooms list.",
            bg=THEME["card"], fg=THEME["muted"], font=FONT_TXT
        ).pack(anchor="w", padx=14, pady=(0, 14))

    def refresh_available_rooms(self):
        for i in self.av_tree.get_children():
            self.av_tree.delete(i)
        cursor.execute("SELECT room_id, room_type, price_per_day FROM rooms WHERE LOWER(status)='available'")
        for rid, rtype, price in cursor.fetchall():
            self.av_tree.insert("", "end", values=(rid, rtype, price))

    def book(self):
        try:
            name = self.e["name"].get().strip()
            phone = self.e["phone"].get().strip()
            proof = self.e["proof"].get().strip()
            room_id = self.e["room"].get().strip()
            checkin = self.e["in"].get().strip()
            checkout = self.e["out"].get().strip()

            if not all([name, phone, proof, room_id, checkin, checkout]):
                messagebox.showwarning("Missing", "All fields are required.")
                return

            cursor.execute("SELECT status, price_per_day FROM rooms WHERE room_id=%s", (room_id,))
            room = cursor.fetchone()
            if not room:
                messagebox.showerror("Error", "Invalid Room ID.")
                return
            status, price = room
            if normalize_status(status) == "booked":
                messagebox.showerror("Error", "Room already booked.")
                return

            try:
                d1 = parse_date(checkin)
                d2 = parse_date(checkout)
            except:
                messagebox.showerror("Error", "Date format must be YYYY-MM-DD.")
                return

            days = (d2 - d1).days
            if days <= 0:
                messagebox.showerror("Error", "Checkout must be after check-in (min 1 day).")
                return

            total = days * float(price)

            cursor.execute("INSERT INTO customers(name, phone, id_proof) VALUES(%s,%s,%s)", (name, phone, proof))
            conn.commit()
            cid = cursor.lastrowid

            cursor.execute(
                "INSERT INTO bookings VALUES(NULL, %s, %s, %s, %s, %s, %s)",
                (cid, room_id, checkin, checkout, days, total)
            )
            cursor.execute("UPDATE rooms SET status='booked' WHERE room_id=%s", (room_id,))
            conn.commit()

            messagebox.showinfo("Success", f"Booked!\nDays: {days}\nTotal: {total}")

            for ent in self.e.values():
                ent.delete(0, tk.END)

            self.shell.refresh_rooms()

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def checkout(self):
        try:
            rid = self.checkout_room.get().strip()
            if not rid:
                messagebox.showwarning("Missing", "Room ID required.")
                return

            cursor.execute("UPDATE rooms SET status='available' WHERE room_id=%s", (rid,))
            conn.commit()
            messagebox.showinfo("Done", "Checkout completed.")
            self.checkout_room.delete(0, tk.END)
            self.shell.refresh_rooms()
        except Exception as e:
            messagebox.showerror("Error", str(e))


class CustomersPage(tk.Frame):
    def __init__(self, parent, shell: MainShell):
        super().__init__(parent, bg=THEME["bg"])
        self.shell = shell

        card = Card(self, "Search Customer")
        card.pack(fill="x", pady=10)

        row = tk.Frame(card, bg=THEME["card"])
        row.pack(fill="x", padx=14, pady=(0, 14))

        tk.Label(row, text="Name contains", bg=THEME["card"], fg=THEME["muted"], font=FONT_TXT).pack(side="left", padx=(0, 8))
        self.q = tk.Entry(row, font=FONT_TXT, relief="flat", width=28)
        self.q.pack(side="left", padx=(0, 10))

        CButton(row, "Search", self.search, bg=THEME["accent"]).pack(side="left", padx=6)

        table = Card(self, "Results")
        table.pack(fill="both", expand=True, pady=10)

        self.tree = ttk.Treeview(table, columns=("id", "name", "phone", "proof"), show="headings")
        for c, t, w in [("id", "ID", 90), ("name", "Name", 230), ("phone", "Phone", 170), ("proof", "ID Proof", 170)]:
            self.tree.heading(c, text=t)
            self.tree.column(c, width=w, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=14, pady=12)

    def search(self):
        try:
            name = self.q.get().strip()
            for i in self.tree.get_children():
                self.tree.delete(i)

            cursor.execute(
                "SELECT customer_id, name, phone, id_proof FROM customers WHERE name LIKE %s",
                (f"%{name}%",)
            )
            rows = cursor.fetchall()
            if not rows:
                messagebox.showinfo("No Results", "No customer found.")
                return

            for r in rows:
                self.tree.insert("", "end", values=r)

        except Exception as e:
            messagebox.showerror("Error", str(e))


class ReportsPage(tk.Frame):
    def __init__(self, parent, shell: MainShell):
        super().__init__(parent, bg=THEME["bg"])
        self.shell = shell

        card = Card(self, "Monthly Income Report")
        card.pack(fill="x", pady=10)

        row = tk.Frame(card, bg=THEME["card"])
        row.pack(fill="x", padx=14, pady=(0, 14))

        tk.Label(row, text="Month (YYYY-MM)", bg=THEME["card"], fg=THEME["muted"], font=FONT_TXT).pack(side="left", padx=(0, 8))
        self.month = tk.Entry(row, font=FONT_TXT, relief="flat", width=18)
        self.month.pack(side="left", padx=(0, 10))

        CButton(row, "Generate", self.generate, bg=THEME["accent2"]).pack(side="left")

        out_card = Card(self, "Output")
        out_card.pack(fill="both", expand=True, pady=10)

        self.out = tk.Text(out_card, height=12, font=("Consolas", 11), bg=THEME["card"], fg=THEME["text"], relief="flat")
        self.out.pack(fill="both", expand=True, padx=14, pady=12)

    def generate(self):
        try:
            month = self.month.get().strip()
            if not month or len(month) != 7 or month[4] != "-":
                messagebox.showerror("Invalid", "Enter month like YYYY-MM (example: 2026-02).")
                return

            cursor.execute(
                "SELECT COUNT(*) AS Total_Bookings, SUM(total_amount) AS total_income "
                "FROM bookings WHERE checkin LIKE %s",
                (month + "%",)
            )
            total_bookings, total_income = cursor.fetchone()

            self.out.delete("1.0", tk.END)
            if total_bookings == 0:
                self.out.insert(tk.END, f"No bookings found for {month}\n")
            else:
                self.out.insert(tk.END, "MONTHLY INCOME REPORT\n")
                self.out.insert(tk.END, f"Month: {month}\n")
                self.out.insert(tk.END, f"Total Bookings: {total_bookings}\n")
                self.out.insert(tk.END, f"Total Income: {total_income}\n")

        except Exception as e:
            messagebox.showerror("Error", str(e))


# -------------------- RUN --------------------
if __name__ == "__main__":
    app = HotelApp()
    app.mainloop()
