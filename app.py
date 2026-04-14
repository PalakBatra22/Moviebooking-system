"""
app.py - Movie Ticket Booking System GUI
Run: python app.py
Need: pip install customtkinter mysql-connector-python pillow
"""

import customtkinter as ctk
import mysql.connector
from tkinter import ttk, messagebox

# ── CONFIG — same password as before ───────────────────
DB_CONFIG = {
    "host":     "monorail.proxy.rlwy.net",
    "port":     52991,
    "user":     "root",
    "password": "yfPCOWCTDwawplmVzTveYjGmgzUUeWrR",
    "database": "railway"
}
# ────────────────────────────────────────────────────────

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


# ════════════════════════════════════════════════════════
#  MAIN APP
# ════════════════════════════════════════════════════════
class MovieBookingApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("🎬 Movie Ticket Booking System")
        self.geometry("1200x700")
        self.resizable(True, True)

        # sidebar
        self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        ctk.CTkLabel(self.sidebar, text="🎬 MovieBook",
                     font=ctk.CTkFont(size=20, weight="bold")).pack(pady=30)

        self.nav_buttons = {}
        pages = [("🏠  Dashboard", "dashboard"),
                 ("🎬  Movies",    "movies"),
                 ("🏟️  Theatres",  "theatres"),
                 ("🎟️  Bookings",  "bookings"),
                 ("👤  Customers", "customers")]

        for label, key in pages:
            btn = ctk.CTkButton(
                self.sidebar, text=label, width=180, height=40,
                fg_color="transparent", hover_color="#2d5a8e",
                anchor="w", font=ctk.CTkFont(size=13),
                command=lambda k=key: self.show_page(k)
            )
            btn.pack(pady=4, padx=10)
            self.nav_buttons[key] = btn

        # main content area
        self.content = ctk.CTkFrame(self, corner_radius=0, fg_color="#1a1a2e")
        self.content.pack(side="right", fill="both", expand=True)

        self.pages = {}
        self.show_page("dashboard")

    def show_page(self, key):
        for widget in self.content.winfo_children():
            widget.destroy()

        if key == "dashboard":
            DashboardPage(self.content)
        elif key == "movies":
            MoviesPage(self.content)
        elif key == "theatres":
            TheatresPage(self.content)
        elif key == "bookings":
            BookingsPage(self.content)
        elif key == "customers":
            CustomersPage(self.content)


# ════════════════════════════════════════════════════════
#  DASHBOARD
# ════════════════════════════════════════════════════════
class DashboardPage(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(self, text="Dashboard",
                     font=ctk.CTkFont(size=26, weight="bold")).pack(anchor="w", pady=(0,20))

        # fetch stats
        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("SELECT COUNT(*) FROM movies")
            total_movies = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM customers")
            total_customers = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM bookings WHERE status='Confirmed'")
            total_bookings = cursor.fetchone()[0]

            cursor.execute("SELECT IFNULL(SUM(total_amount),0) FROM bookings WHERE status='Confirmed'")
            total_revenue = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM shows")
            total_shows = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM theatres")
            total_theatres = cursor.fetchone()[0]

            cursor.close()
            conn.close()
        except Exception as e:
            messagebox.showerror("DB Error", str(e))
            return

        # stat cards
        cards_frame = ctk.CTkFrame(self, fg_color="transparent")
        cards_frame.pack(fill="x")

        stats = [
            ("🎬 Total Movies",    total_movies,             "#e94560"),
            ("👤 Customers",       total_customers,          "#0f3460"),
            ("🎟️ Confirmed Bookings", total_bookings,        "#533483"),
            ("💰 Total Revenue",   f"₹{total_revenue:,.0f}", "#1a7a4a"),
            ("📽️ Total Shows",     total_shows,              "#c84b31"),
            ("🏟️ Theatres",        total_theatres,           "#1a5276"),
        ]

        for i, (title, value, color) in enumerate(stats):
            card = ctk.CTkFrame(cards_frame, fg_color=color, corner_radius=12, width=160, height=100)
            card.grid(row=0, column=i, padx=8, pady=8, sticky="ew")
            card.pack_propagate(False)
            ctk.CTkLabel(card, text=str(value),
                         font=ctk.CTkFont(size=24, weight="bold")).pack(pady=(18,2))
            ctk.CTkLabel(card, text=title,
                         font=ctk.CTkFont(size=11)).pack()

        for i in range(len(stats)):
            cards_frame.columnconfigure(i, weight=1)

        # recent bookings table
        ctk.CTkLabel(self, text="Recent Bookings",
                     font=ctk.CTkFont(size=16, weight="bold")).pack(anchor="w", pady=(25,8))

        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT b.booking_id, c.name, m.title, s.show_date,
                       b.seats_booked, b.total_amount, b.status
                FROM bookings b
                JOIN customers c ON b.customer_id = c.customer_id
                JOIN shows s     ON b.show_id = s.show_id
                JOIN movies m    ON s.movie_id = m.movie_id
                ORDER BY b.booking_id DESC LIMIT 10
            """)
            rows = cursor.fetchall()
            cursor.close()
            conn.close()
        except Exception as e:
            messagebox.showerror("DB Error", str(e))
            return

        cols = ("ID", "Customer", "Movie", "Date", "Seats", "Amount", "Status")
        make_table(self, cols, rows)


# ════════════════════════════════════════════════════════
#  MOVIES PAGE
# ════════════════════════════════════════════════════════
class MoviesPage(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(self, text="Movies",
                     font=ctk.CTkFont(size=26, weight="bold")).pack(anchor="w", pady=(0,10))

        # search bar
        search_frame = ctk.CTkFrame(self, fg_color="transparent")
        search_frame.pack(fill="x", pady=(0,10))

        self.search_var = ctk.StringVar()
        ctk.CTkEntry(search_frame, textvariable=self.search_var,
                     placeholder_text="Search by title or genre...",
                     width=300).pack(side="left", padx=(0,10))
        ctk.CTkButton(search_frame, text="Search", width=100,
                      command=self.load_movies).pack(side="left")
        ctk.CTkButton(search_frame, text="+ Add Movie", width=120,
                      fg_color="#1a7a4a", hover_color="#145c38",
                      command=self.add_movie_dialog).pack(side="right")

        self.table_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.table_frame.pack(fill="both", expand=True)
        self.load_movies()

    def load_movies(self):
        for w in self.table_frame.winfo_children():
            w.destroy()
        q = self.search_var.get()
        try:
            conn = get_connection()
            cursor = conn.cursor()
            if q:
                cursor.execute("""
                    SELECT movie_id, title, genre, language, duration_mins, release_date, rating
                    FROM movies WHERE title LIKE %s OR genre LIKE %s
                """, (f"%{q}%", f"%{q}%"))
            else:
                cursor.execute("""
                    SELECT movie_id, title, genre, language, duration_mins, release_date, rating
                    FROM movies ORDER BY movie_id DESC
                """)
            rows = cursor.fetchall()
            cursor.close()
            conn.close()
        except Exception as e:
            messagebox.showerror("DB Error", str(e))
            return

        cols = ("ID", "Title", "Genre", "Language", "Duration(min)", "Release Date", "Rating")
        make_table(self.table_frame, cols, rows)

    def add_movie_dialog(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Add New Movie")
        dialog.geometry("400x450")

        fields = ["Title", "Genre", "Language", "Duration (mins)", "Release Date (YYYY-MM-DD)", "Rating (0-10)"]
        entries = {}

        for f in fields:
            ctk.CTkLabel(dialog, text=f).pack(anchor="w", padx=20, pady=(10,0))
            e = ctk.CTkEntry(dialog, width=350)
            e.pack(padx=20)
            entries[f] = e

        def save():
            try:
                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO movies (title, genre, language, duration_mins, release_date, rating)
                    VALUES (%s,%s,%s,%s,%s,%s)
                """, (
                    entries["Title"].get(),
                    entries["Genre"].get(),
                    entries["Language"].get(),
                    int(entries["Duration (mins)"].get()),
                    entries["Release Date (YYYY-MM-DD)"].get(),
                    float(entries["Rating (0-10)"].get())
                ))
                conn.commit()
                cursor.close()
                conn.close()
                messagebox.showinfo("Success", "Movie added successfully!")
                dialog.destroy()
                self.load_movies()
            except Exception as e:
                messagebox.showerror("Error", str(e))

        ctk.CTkButton(dialog, text="Save Movie", command=save,
                      fg_color="#1a7a4a").pack(pady=20)


# ════════════════════════════════════════════════════════
#  THEATRES PAGE
# ════════════════════════════════════════════════════════
class TheatresPage(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(self, text="Theatres",
                     font=ctk.CTkFont(size=26, weight="bold")).pack(anchor="w", pady=(0,10))

        ctk.CTkButton(self, text="+ Add Theatre", width=140,
                      fg_color="#1a7a4a", hover_color="#145c38",
                      command=self.add_theatre_dialog).pack(anchor="e", pady=(0,10))

        self.table_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.table_frame.pack(fill="both", expand=True)
        self.load_theatres()

    def load_theatres(self):
        for w in self.table_frame.winfo_children():
            w.destroy()
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT theatre_id, name, city, total_seats FROM theatres ORDER BY city")
            rows = cursor.fetchall()
            cursor.close()
            conn.close()
        except Exception as e:
            messagebox.showerror("DB Error", str(e))
            return
        cols = ("ID", "Name", "City", "Total Seats")
        make_table(self.table_frame, cols, rows)

    def add_theatre_dialog(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Add New Theatre")
        dialog.geometry("400x280")

        fields = ["Theatre Name", "City", "Total Seats"]
        entries = {}
        for f in fields:
            ctk.CTkLabel(dialog, text=f).pack(anchor="w", padx=20, pady=(10,0))
            e = ctk.CTkEntry(dialog, width=350)
            e.pack(padx=20)
            entries[f] = e

        def save():
            try:
                conn = get_connection()
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO theatres (name, city, total_seats) VALUES (%s,%s,%s)",
                    (entries["Theatre Name"].get(), entries["City"].get(),
                     int(entries["Total Seats"].get()))
                )
                conn.commit()
                cursor.close()
                conn.close()
                messagebox.showinfo("Success", "Theatre added!")
                dialog.destroy()
                self.load_theatres()
            except Exception as e:
                messagebox.showerror("Error", str(e))

        ctk.CTkButton(dialog, text="Save Theatre", command=save,
                      fg_color="#1a7a4a").pack(pady=20)


# ════════════════════════════════════════════════════════
#  BOOKINGS PAGE
# ════════════════════════════════════════════════════════
class BookingsPage(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(self, text="Bookings",
                     font=ctk.CTkFont(size=26, weight="bold")).pack(anchor="w", pady=(0,10))

        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", pady=(0,10))

        self.filter_var = ctk.StringVar(value="All")
        ctk.CTkLabel(top, text="Filter by status:").pack(side="left", padx=(0,8))
        ctk.CTkOptionMenu(top, variable=self.filter_var,
                          values=["All","Confirmed","Cancelled","Pending"],
                          command=lambda _: self.load_bookings(),
                          width=140).pack(side="left")
        ctk.CTkButton(top, text="+ New Booking", width=140,
                      fg_color="#533483", hover_color="#3d2760",
                      command=self.new_booking_dialog).pack(side="right")

        self.table_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.table_frame.pack(fill="both", expand=True)
        self.load_bookings()

    def load_bookings(self):
        for w in self.table_frame.winfo_children():
            w.destroy()
        status = self.filter_var.get()
        try:
            conn = get_connection()
            cursor = conn.cursor()
            if status == "All":
                cursor.execute("""
                    SELECT b.booking_id, c.name, m.title, s.show_date,
                           b.seats_booked, b.total_amount, b.status
                    FROM bookings b
                    JOIN customers c ON b.customer_id = c.customer_id
                    JOIN shows s     ON b.show_id = s.show_id
                    JOIN movies m    ON s.movie_id = m.movie_id
                    ORDER BY b.booking_id DESC LIMIT 200
                """)
            else:
                cursor.execute("""
                    SELECT b.booking_id, c.name, m.title, s.show_date,
                           b.seats_booked, b.total_amount, b.status
                    FROM bookings b
                    JOIN customers c ON b.customer_id = c.customer_id
                    JOIN shows s     ON b.show_id = s.show_id
                    JOIN movies m    ON s.movie_id = m.movie_id
                    WHERE b.status = %s
                    ORDER BY b.booking_id DESC LIMIT 200
                """, (status,))
            rows = cursor.fetchall()
            cursor.close()
            conn.close()
        except Exception as e:
            messagebox.showerror("DB Error", str(e))
            return

        cols = ("Booking ID", "Customer", "Movie", "Show Date", "Seats", "Amount", "Status")
        make_table(self.table_frame, cols, rows)

    def new_booking_dialog(self):
        dialog = ctk.CTkToplevel(self)
        dialog.title("New Booking")
        dialog.geometry("420x320")

        fields = ["Customer ID", "Show ID", "Seats to Book"]
        entries = {}
        for f in fields:
            ctk.CTkLabel(dialog, text=f).pack(anchor="w", padx=20, pady=(10,0))
            e = ctk.CTkEntry(dialog, width=370)
            e.pack(padx=20)
            entries[f] = e

        ctk.CTkLabel(dialog, text="Status").pack(anchor="w", padx=20, pady=(10,0))
        status_var = ctk.StringVar(value="Confirmed")
        ctk.CTkOptionMenu(dialog, variable=status_var,
                          values=["Confirmed","Pending","Cancelled"],
                          width=370).pack(padx=20)

        def save():
            try:
                conn = get_connection()
                cursor = conn.cursor()
                show_id = int(entries["Show ID"].get())
                seats   = int(entries["Seats to Book"].get())
                cursor.execute("SELECT ticket_price FROM shows WHERE show_id=%s", (show_id,))
                row = cursor.fetchone()
                if not row:
                    messagebox.showerror("Error", "Show ID not found!")
                    return
                total = seats * float(row[0])
                from datetime import date
                cursor.execute("""
                    INSERT INTO bookings (customer_id, show_id, seats_booked, total_amount, booking_date, status)
                    VALUES (%s,%s,%s,%s,%s,%s)
                """, (int(entries["Customer ID"].get()), show_id, seats,
                      total, date.today(), status_var.get()))
                conn.commit()
                cursor.close()
                conn.close()
                messagebox.showinfo("Success", f"Booking confirmed! Total: ₹{total:.2f}")
                dialog.destroy()
                self.load_bookings()
            except Exception as e:
                messagebox.showerror("Error", str(e))

        ctk.CTkButton(dialog, text="Confirm Booking", command=save,
                      fg_color="#533483").pack(pady=20)


# ════════════════════════════════════════════════════════
#  CUSTOMERS PAGE
# ════════════════════════════════════════════════════════
class CustomersPage(ctk.CTkFrame):
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self.pack(fill="both", expand=True, padx=20, pady=20)

        ctk.CTkLabel(self, text="Customers",
                     font=ctk.CTkFont(size=26, weight="bold")).pack(anchor="w", pady=(0,10))

        search_frame = ctk.CTkFrame(self, fg_color="transparent")
        search_frame.pack(fill="x", pady=(0,10))

        self.search_var = ctk.StringVar()
        ctk.CTkEntry(search_frame, textvariable=self.search_var,
                     placeholder_text="Search by name or city...",
                     width=300).pack(side="left", padx=(0,10))
        ctk.CTkButton(search_frame, text="Search", width=100,
                      command=self.load_customers).pack(side="left")

        self.table_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.table_frame.pack(fill="both", expand=True)
        self.load_customers()

    def load_customers(self):
        for w in self.table_frame.winfo_children():
            w.destroy()
        q = self.search_var.get()
        try:
            conn = get_connection()
            cursor = conn.cursor()
            if q:
                cursor.execute("""
                    SELECT customer_id, name, email, phone, city, joined_date
                    FROM customers WHERE name LIKE %s OR city LIKE %s
                """, (f"%{q}%", f"%{q}%"))
            else:
                cursor.execute("""
                    SELECT customer_id, name, email, phone, city, joined_date
                    FROM customers ORDER BY customer_id DESC LIMIT 200
                """)
            rows = cursor.fetchall()
            cursor.close()
            conn.close()
        except Exception as e:
            messagebox.showerror("DB Error", str(e))
            return

        cols = ("ID", "Name", "Email", "Phone", "City", "Joined Date")
        make_table(self.table_frame, cols, rows)


# ════════════════════════════════════════════════════════
#  HELPER — Reusable Table with Scrollbar
# ════════════════════════════════════════════════════════
def make_table(parent, columns, rows):
    style = ttk.Style()
    style.theme_use("clam")
    style.configure("Treeview",
                    background="#2b2b2b", foreground="white",
                    rowheight=28, fieldbackground="#2b2b2b",
                    font=("Segoe UI", 11))
    style.configure("Treeview.Heading",
                    background="#1f538d", foreground="white",
                    font=("Segoe UI", 11, "bold"))
    style.map("Treeview", background=[("selected", "#1f538d")])

    frame = ctk.CTkFrame(parent, fg_color="transparent")
    frame.pack(fill="both", expand=True)

    tree = ttk.Treeview(frame, columns=columns, show="headings", height=18)
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=130, anchor="center")

    vsb = ttk.Scrollbar(frame, orient="vertical",   command=tree.yview)
    hsb = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

    tree.grid(row=0, column=0, sticky="nsew")
    vsb.grid(row=0, column=1, sticky="ns")
    hsb.grid(row=1, column=0, sticky="ew")
    frame.rowconfigure(0, weight=1)
    frame.columnconfigure(0, weight=1)

    for row in rows:
        tree.insert("", "end", values=row)


# ════════════════════════════════════════════════════════
#  ENTRY POINT
# ════════════════════════════════════════════════════════
if __name__ == "__main__":
    app = MovieBookingApp()
    app.mainloop()

    