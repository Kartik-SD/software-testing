

import tkinter as tk
from tkinter import ttk, messagebox, font
import datetime
import random
import string


class Node:
    """Generic singly-linked-list node."""
    def __init__(self, data):
        self.data = data
        self.next = None


class LinkedList:
    """Singly linked list used to store Car / Booking records."""
    def __init__(self):
        self.head = None
        self._size = 0

    def append(self, data):
        new_node = Node(data)
        if not self.head:
            self.head = new_node
        else:
            cur = self.head
            while cur.next:
                cur = cur.next
            cur.next = new_node
        self._size += 1

    def delete(self, data):
        cur = self.head
        prev = None
        while cur:
            if cur.data == data:
                if prev:
                    prev.next = cur.next
                else:
                    self.head = cur.next
                self._size -= 1
                return True
            prev = cur
            cur = cur.next
        return False

    def to_list(self):
        result, cur = [], self.head
        while cur:
            result.append(cur.data)
            cur = cur.next
        return result

    def search(self, key_func):
        cur = self.head
        while cur:
            if key_func(cur.data):
                return cur.data
            cur = cur.next
        return None

    def __len__(self):
        return self._size


class Stack:
    """LIFO stack – used for undo-last-booking feature."""
    def __init__(self):
        self._data = []

    def push(self, item):
        self._data.append(item)

    def pop(self):
        return self._data.pop() if self._data else None

    def peek(self):
        return self._data[-1] if self._data else None

    def is_empty(self):
        return len(self._data) == 0


class Queue:
    """FIFO queue – used for waiting-list management."""
    def __init__(self):
        self._data = []

    def enqueue(self, item):
        self._data.append(item)

    def dequeue(self):
        return self._data.pop(0) if self._data else None

    def is_empty(self):
        return len(self._data) == 0

    def to_list(self):
        return list(self._data)


class HashMap:
    """Simple hash map for O(1) car lookup by ID."""
    def __init__(self, capacity=64):
        self.capacity = capacity
        self.buckets = [[] for _ in range(capacity)]

    def _hash(self, key):
        return hash(key) % self.capacity

    def put(self, key, value):
        idx = self._hash(key)
        for pair in self.buckets[idx]:
            if pair[0] == key:
                pair[1] = value
                return
        self.buckets[idx].append([key, value])

    def get(self, key):
        idx = self._hash(key)
        for pair in self.buckets[idx]:
            if pair[0] == key:
                return pair[1]
        return None

    def delete(self, key):
        idx = self._hash(key)
        self.buckets[idx] = [p for p in self.buckets[idx] if p[0] != key]

    def values(self):
        return [p[1] for bucket in self.buckets for p in bucket]


# ─────────────────────────────────────────────────────────────────────────────
#  OOP LAYER  ──  Car, Customer, Booking (encapsulation + inheritance)
# ─────────────────────────────────────────────────────────────────────────────

class Car:
    _id_counter = 1000

    CATEGORIES = {
        "Economy":  {"icon": "🚗", "multiplier": 1.0},
        "SUV":      {"icon": "🚙", "multiplier": 1.6},
        "Luxury":   {"icon": "🏎️", "multiplier": 2.5},
        "Van":      {"icon": "🚐", "multiplier": 1.8},
        "Electric": {"icon": "⚡", "multiplier": 2.0},
    }

    def __init__(self, brand, model, year, category, price_per_day, fuel, seats, plate):
        Car._id_counter += 1
        self.car_id   = f"CAR-{Car._id_counter}"
        self.brand    = brand
        self.model    = model
        self.year     = year
        self.category = category
        self.price_per_day = price_per_day
        self.fuel     = fuel
        self.seats    = seats
        self.plate    = plate
        self.available = True
        self.booked_by = None

    @property
    def display_name(self):
        icon = self.CATEGORIES.get(self.category, {}).get("icon", "🚗")
        return f"{icon} {self.brand} {self.model} ({self.year})"

    @property
    def status_text(self):
        return "Available ✅" if self.available else f"Booked ❌"

    def __repr__(self):
        return f"Car({self.car_id}, {self.brand} {self.model})"


class Customer:
    _id_counter = 200

    def __init__(self, name, phone, email, license_no, age):
        Customer._id_counter += 1
        self.customer_id = f"CUST-{Customer._id_counter}"
        self.name        = name
        self.phone       = phone
        self.email       = email
        self.license_no  = license_no
        self.age         = age
        self.bookings    = []

    def __repr__(self):
        return f"Customer({self.customer_id}, {self.name})"


class Booking:
    _id_counter = 5000

    STATUS_ACTIVE    = "Active"
    STATUS_COMPLETED = "Completed"
    STATUS_CANCELLED = "Cancelled"

    def __init__(self, customer: Customer, car: Car, days: int):
        Booking._id_counter += 1
        self.booking_id  = f"BK-{Booking._id_counter}"
        self.customer    = customer
        self.car         = car
        self.days        = days
        self.start_date  = datetime.date.today()
        self.end_date    = self.start_date + datetime.timedelta(days=days)
        self.total_cost  = round(car.price_per_day * days, 2)
        self.status      = self.STATUS_ACTIVE

    def cancel(self):
        self.status = self.STATUS_CANCELLED
        self.car.available = True
        self.car.booked_by = None

    def complete(self):
        self.status = self.STATUS_COMPLETED
        self.car.available = True
        self.car.booked_by = None

    def __repr__(self):
        return f"Booking({self.booking_id})"




class RentalService:
    """Central service — owns all data structures."""

    def __init__(self):
        self.cars      = LinkedList()
        self.customers = LinkedList()
        self.bookings  = LinkedList()
        self.car_map   = HashMap()
        self.undo_stack = Stack()
        self.waitlist   = Queue()
        self._seed_data()

  
    def _seed_data(self):
        sample_cars = [
            ("Toyota",   "Corolla",  2022, "Economy",  2200, "Petrol",  5, "PB-01-AA-1001"),
            ("Honda",    "City",     2023, "Economy",  2400, "Petrol",  5, "PB-02-BB-2002"),
            ("Hyundai",  "Creta",    2023, "SUV",      3500, "Diesel",  5, "PB-03-CC-3003"),
            ("Kia",      "Seltos",   2022, "SUV",      3800, "Petrol",  5, "PB-04-DD-4004"),
            ("Mercedes", "E-Class",  2023, "Luxury",   8000, "Petrol",  5, "PB-05-EE-5005"),
            ("BMW",      "5 Series", 2023, "Luxury",   9000, "Petrol",  5, "PB-06-FF-6006"),
            ("Toyota",   "Innova",   2022, "Van",      4500, "Diesel",  7, "PB-07-GG-7007"),
            ("Tata",     "Nexon EV", 2023, "Electric", 5000, "Electric",5, "PB-08-HH-8008"),
            ("MG",       "ZS EV",    2022, "Electric", 5500, "Electric",5, "PB-09-II-9009"),
            ("Mahindra", "Scorpio",  2023, "SUV",      4000, "Diesel",  7, "PB-10-JJ-0010"),
        ]
        for b,m,y,cat,ppd,fuel,seats,plate in sample_cars:
            car = Car(b,m,y,cat,ppd,fuel,seats,plate)
            self.cars.append(car)
            self.car_map.put(car.car_id, car)

    def add_car(self, brand, model, year, category, price, fuel, seats, plate):
        car = Car(brand, model, int(year), category, float(price), fuel, int(seats), plate)
        self.cars.append(car)
        self.car_map.put(car.car_id, car)
        return car

    def register_customer(self, name, phone, email, lic, age):
        cust = Customer(name, phone, email, lic, int(age))
        self.customers.append(cust)
        return cust

    def find_customer(self, phone):
        return self.customers.search(lambda c: c.phone == phone)

    def get_all_cars(self):
        return self.cars.to_list()

    def get_available_cars(self):
        return [c for c in self.cars.to_list() if c.available]

    def get_all_bookings(self):
        return self.bookings.to_list()

    def get_all_customers(self):
        return self.customers.to_list()

    def create_booking(self, customer: Customer, car: Car, days: int):
        if not car.available:
            return None, "Car is already booked."
        if days <= 0:
            return None, "Days must be > 0."
        booking = Booking(customer, car, days)
        car.available = False
        car.booked_by = customer.customer_id
        customer.bookings.append(booking.booking_id)
        self.bookings.append(booking)
        self.undo_stack.push(booking)
        return booking, "Success"

    def cancel_booking(self, booking_id):
        bk = self.bookings.search(lambda b: b.booking_id == booking_id)
        if bk and bk.status == Booking.STATUS_ACTIVE:
            bk.cancel()
            return True
        return False

    def return_car(self, booking_id):
        bk = self.bookings.search(lambda b: b.booking_id == booking_id)
        if bk and bk.status == Booking.STATUS_ACTIVE:
            bk.complete()
            return True
        return False

    def undo_last_booking(self):
        bk = self.undo_stack.pop()
        if bk and bk.status == Booking.STATUS_ACTIVE:
            bk.cancel()
            return bk
        return None

    def stats(self):
        all_bk = self.bookings.to_list()
        active    = sum(1 for b in all_bk if b.status == Booking.STATUS_ACTIVE)
        completed = sum(1 for b in all_bk if b.status == Booking.STATUS_COMPLETED)
        cancelled = sum(1 for b in all_bk if b.status == Booking.STATUS_CANCELLED)
        revenue   = sum(b.total_cost for b in all_bk if b.status != Booking.STATUS_CANCELLED)
        return {
            "total_cars":      len(self.cars),
            "available_cars":  len(self.get_available_cars()),
            "total_customers": len(self.customers),
            "active_bookings": active,
            "completed":       completed,
            "cancelled":       cancelled,
            "revenue":         revenue,
        }


C = {
    "bg":        "#0D0F14",
    "panel":     "#141720",
    "card":      "#1A1E2E",
    "card2":     "#1F2435",
    "accent":    "#E8C547",   # gold
    "accent2":   "#4FC3F7",   # sky blue
    "green":     "#4CAF50",
    "red":       "#F44336",
    "orange":    "#FF9800",
    "text":      "#EAEAEA",
    "muted":     "#7A8399",
    "border":    "#2A2F42",
    "hover":     "#252A3D",
    "sidebar":   "#10121A",
    "white":     "#FFFFFF",
}

FONTS = {
    "title":   ("Segoe UI", 28, "bold"),
    "heading": ("Segoe UI", 14, "bold"),
    "subhead": ("Segoe UI", 11, "bold"),
    "body":    ("Segoe UI", 10),
    "small":   ("Segoe UI", 9),
    "mono":    ("Consolas", 10),
    "brand":   ("Segoe UI", 22, "bold"),
    "tag":     ("Segoe UI", 8, "bold"),
}


class VeloceApp(tk.Tk):

    def __init__(self):
        super().__init__()
        self.service = RentalService()
        self.title("VELOCE — Premium Car Rental System")
        self.geometry("1280x760")
        self.minsize(1100, 680)
        self.configure(bg=C["bg"])
        self._style_ttk()
        self._build_ui()
        self.show_dashboard()

    def _style_ttk(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure("Treeview",
                     background=C["card"], foreground=C["text"],
                     fieldbackground=C["card"], rowheight=32,
                     borderwidth=0, font=FONTS["body"])
        s.configure("Treeview.Heading",
                     background=C["panel"], foreground=C["accent"],
                     font=FONTS["subhead"], relief="flat", borderwidth=0)
        s.map("Treeview",
              background=[("selected", C["hover"])],
              foreground=[("selected", C["accent"])])
        s.configure("TSeparator", background=C["border"])
        s.configure("TScrollbar",
                     background=C["panel"], troughcolor=C["bg"],
                     arrowcolor=C["muted"], bordercolor=C["border"])

    def _build_ui(self):
        # ── sidebar
        self.sidebar = tk.Frame(self, bg=C["sidebar"], width=220)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        self._build_sidebar()

        # ── main content
        self.content = tk.Frame(self, bg=C["bg"])
        self.content.pack(side="left", fill="both", expand=True)

        # ── header bar
        self.header = tk.Frame(self.content, bg=C["panel"], height=58)
        self.header.pack(fill="x")
        self.header.pack_propagate(False)
        self._build_header()

        # ── page container
        self.page_frame = tk.Frame(self.content, bg=C["bg"])
        self.page_frame.pack(fill="both", expand=True, padx=20, pady=16)

    def _build_sidebar(self):
        # brand
        brand_fr = tk.Frame(self.sidebar, bg=C["sidebar"], pady=20)
        brand_fr.pack(fill="x")
        tk.Label(brand_fr, text="⚡ VELOCE", bg=C["sidebar"],
                 fg=C["accent"], font=FONTS["brand"]).pack()
        tk.Label(brand_fr, text="Car Rental System", bg=C["sidebar"],
                 fg=C["muted"], font=FONTS["small"]).pack()

        tk.Frame(self.sidebar, bg=C["border"], height=1).pack(fill="x", padx=16)

        nav_items = [
            ("🏠", "Dashboard",  self.show_dashboard),
            ("🚗", "Fleet",      self.show_fleet),
            ("👤", "Customers",  self.show_customers),
            ("📋", "Book a Car", self.show_booking),
            ("📂", "Bookings",   self.show_bookings_list),
            ("📊", "Reports",    self.show_reports),
        ]

        self.nav_btns = []
        nav_container = tk.Frame(self.sidebar, bg=C["sidebar"])
        nav_container.pack(fill="x", pady=10)

        for icon, label, cmd in nav_items:
            btn_fr = tk.Frame(nav_container, bg=C["sidebar"], cursor="hand2")
            btn_fr.pack(fill="x", padx=10, pady=2)

            icon_lbl = tk.Label(btn_fr, text=icon, bg=C["sidebar"],
                                fg=C["muted"], font=("Segoe UI", 13), width=3, anchor="w")
            icon_lbl.pack(side="left", padx=(8, 4), pady=8)

            text_lbl = tk.Label(btn_fr, text=label, bg=C["sidebar"],
                                fg=C["muted"], font=FONTS["subhead"], anchor="w")
            text_lbl.pack(side="left", fill="x", expand=True)

            self.nav_btns.append((btn_fr, icon_lbl, text_lbl, cmd))

            def on_enter(e, f=btn_fr, i=icon_lbl, t=text_lbl):
                f.configure(bg=C["hover"])
                i.configure(bg=C["hover"])
                t.configure(bg=C["hover"])

            def on_leave(e, f=btn_fr, i=icon_lbl, t=text_lbl):
                f.configure(bg=C["sidebar"])
                i.configure(bg=C["sidebar"])
                t.configure(bg=C["sidebar"])

            for w in (btn_fr, icon_lbl, text_lbl):
                w.bind("<Enter>", on_enter)
                w.bind("<Leave>", on_leave)
                w.bind("<Button-1>", lambda e, c=cmd: c())

        # version tag
        tk.Label(self.sidebar, text="v1.0.0  |  Anti Gravity",
                 bg=C["sidebar"], fg=C["border"],
                 font=FONTS["small"]).pack(side="bottom", pady=10)

    def _highlight_nav(self, index):
        for i, (f, ic, t, _) in enumerate(self.nav_btns):
            if i == index:
                f.configure(bg=C["card2"])
                ic.configure(bg=C["card2"], fg=C["accent"])
                t.configure(bg=C["card2"], fg=C["accent"])
            else:
                f.configure(bg=C["sidebar"])
                ic.configure(bg=C["sidebar"], fg=C["muted"])
                t.configure(bg=C["sidebar"], fg=C["muted"])

    def _build_header(self):
        self.page_title_var = tk.StringVar(value="Dashboard")
        tk.Label(self.header, textvariable=self.page_title_var,
                 bg=C["panel"], fg=C["text"],
                 font=("Segoe UI", 15, "bold")).pack(side="left", padx=20, pady=14)

        today = datetime.date.today().strftime("%A, %d %B %Y")
        tk.Label(self.header, text=f"📅  {today}", bg=C["panel"],
                 fg=C["muted"], font=FONTS["body"]).pack(side="right", padx=20)

    def _clear_page(self):
        for w in self.page_frame.winfo_children():
            w.destroy()

    def _section_header(self, parent, text, sub=""):
        fr = tk.Frame(parent, bg=C["bg"])
        fr.pack(fill="x", pady=(0, 14))
        tk.Label(fr, text=text, bg=C["bg"], fg=C["text"],
                 font=FONTS["heading"]).pack(side="left")
        if sub:
            tk.Label(fr, text=sub, bg=C["bg"], fg=C["muted"],
                     font=FONTS["small"]).pack(side="left", padx=8)
        tk.Frame(fr, bg=C["accent"], height=2, width=40).pack(side="left", padx=8, pady=4)

    def _stat_card(self, parent, icon, label, value, accent=C["accent2"]):
        card = tk.Frame(parent, bg=C["card"], padx=18, pady=14,
                        highlightbackground=C["border"], highlightthickness=1)
        card.pack(side="left", fill="both", expand=True, padx=6)

        top = tk.Frame(card, bg=C["card"])
        top.pack(fill="x")
        tk.Label(top, text=icon, bg=C["card"], fg=accent,
                 font=("Segoe UI", 22)).pack(side="left")
        tk.Label(top, text=str(value), bg=C["card"], fg=C["white"],
                 font=("Segoe UI", 22, "bold")).pack(side="right")

        tk.Label(card, text=label, bg=C["card"], fg=C["muted"],
                 font=FONTS["small"]).pack(anchor="w", pady=(4, 0))

    def _btn(self, parent, text, cmd, color=C["accent"], fg=C["bg"], width=14):
        b = tk.Button(parent, text=text, command=cmd,
                      bg=color, fg=fg, font=FONTS["subhead"],
                      relief="flat", cursor="hand2",
                      activebackground=C["hover"], activeforeground=C["text"],
                      padx=12, pady=6, width=width)
        b.pack(side="left", padx=4)
        return b

    def _field(self, parent, label, row, col=0, width=22):
        tk.Label(parent, text=label, bg=C["card"], fg=C["muted"],
                 font=FONTS["small"]).grid(row=row*2, column=col, sticky="w", padx=12, pady=(10,2))
        var = tk.StringVar()
        e = tk.Entry(parent, textvariable=var,
                     bg=C["card2"], fg=C["text"], insertbackground=C["text"],
                     relief="flat", font=FONTS["body"], width=width,
                     highlightbackground=C["border"], highlightthickness=1)
        e.grid(row=row*2+1, column=col, sticky="ew", padx=12, pady=(0,4))
        return var

    def _dropdown(self, parent, label, options, row, col=0, width=20):
        tk.Label(parent, text=label, bg=C["card"], fg=C["muted"],
                 font=FONTS["small"]).grid(row=row*2, column=col, sticky="w", padx=12, pady=(10,2))
        var = tk.StringVar(value=options[0])
        cb = ttk.Combobox(parent, textvariable=var, values=options,
                          state="readonly", width=width, font=FONTS["body"])
        cb.grid(row=row*2+1, column=col, sticky="ew", padx=12, pady=(0,4))
        return var

    def show_dashboard(self):
        self._clear_page()
        self._highlight_nav(0)
        self.page_title_var.set("Dashboard")
        s = self.service.stats()

        # welcome banner
        banner = tk.Frame(self.page_frame, bg=C["card"], padx=24, pady=18,
                          highlightbackground=C["accent"], highlightthickness=1)
        banner.pack(fill="x", pady=(0, 16))
        tk.Label(banner, text="Welcome back to VELOCE  ⚡",
                 bg=C["card"], fg=C["accent"],
                 font=("Segoe UI", 18, "bold")).pack(anchor="w")
        tk.Label(banner, text="Manage your fleet, bookings and customers from one place.",
                 bg=C["card"], fg=C["muted"], font=FONTS["body"]).pack(anchor="w", pady=(4,0))

        # stat cards row 1
        row1 = tk.Frame(self.page_frame, bg=C["bg"])
        row1.pack(fill="x", pady=(0, 10))
        self._stat_card(row1, "🚗", "Total Cars",       s["total_cars"],      C["accent2"])
        self._stat_card(row1, "✅", "Available",         s["available_cars"],  C["green"])
        self._stat_card(row1, "👤", "Customers",         s["total_customers"], C["accent"])
        self._stat_card(row1, "📋", "Active Bookings",   s["active_bookings"], C["orange"])

        row2 = tk.Frame(self.page_frame, bg=C["bg"])
        row2.pack(fill="x", pady=(0, 18))
        self._stat_card(row2, "✔️", "Completed",   s["completed"],  C["green"])
        self._stat_card(row2, "❌", "Cancelled",   s["cancelled"],  C["red"])
        self._stat_card(row2, "💰", "Revenue (₹)", f"{s['revenue']:,.0f}", C["accent"])
        self._stat_card(row2, "🔒", "Booked Cars",
                        s["total_cars"] - s["available_cars"], C["red"])

        # quick actions
        self._section_header(self.page_frame, "Quick Actions")
        qa = tk.Frame(self.page_frame, bg=C["bg"])
        qa.pack(fill="x")
        self._btn(qa, "＋ Add Car",      self.show_fleet,    C["accent"],  C["bg"], 14)
        self._btn(qa, "＋ New Customer", self.show_customers,C["accent2"], C["bg"], 14)
        self._btn(qa, "📋 Book Now",     self.show_booking,  C["green"],   C["bg"], 14)
        self._btn(qa, "📂 All Bookings", self.show_bookings_list, C["orange"], C["bg"], 14)

        # recent bookings
        self._section_header(self.page_frame, "Recent Bookings", "(last 5)")
        cols = ("ID","Customer","Car","Days","Total","Status","Date")
        tree = ttk.Treeview(self.page_frame, columns=cols, show="headings", height=5)
        widths = [90, 140, 160, 50, 90, 100, 100]
        for c, w in zip(cols, widths):
            tree.heading(c, text=c)
            tree.column(c, width=w, anchor="center")
        tree.pack(fill="x", pady=(4,0))

        recent = list(reversed(self.service.get_all_bookings()))[:5]
        for bk in recent:
            color = C["green"] if bk.status == "Active" else \
                    C["red"] if bk.status == "Cancelled" else C["muted"]
            tree.insert("", "end",
                        values=(bk.booking_id, bk.customer.name,
                                f"{bk.car.brand} {bk.car.model}",
                                bk.days, f"₹{bk.total_cost:,.0f}",
                                bk.status, str(bk.start_date)),
                        tags=(bk.status,))
        tree.tag_configure("Active",    foreground=C["green"])
        tree.tag_configure("Completed", foreground=C["accent2"])
        tree.tag_configure("Cancelled", foreground=C["red"])

    def show_fleet(self):
        self._clear_page()
        self._highlight_nav(1)
        self.page_title_var.set("Fleet Management")

        # ── Add Car form ──
        form_card = tk.Frame(self.page_frame, bg=C["card"],
                             highlightbackground=C["border"], highlightthickness=1)
        form_card.pack(fill="x", pady=(0, 14))
        tk.Label(form_card, text="  ＋  Add New Vehicle",
                 bg=C["card"], fg=C["accent"], font=FONTS["heading"]).grid(
                     row=0, column=0, columnspan=6, sticky="w", padx=12, pady=(12,0))

        for i in range(8):
            form_card.columnconfigure(i, weight=1)

        brand_v  = self._field(form_card, "Brand",   0, 0, 14)
        model_v  = self._field(form_card, "Model",   0, 1, 14)
        year_v   = self._field(form_card, "Year",    0, 2, 8)
        cat_v    = self._dropdown(form_card, "Category",
                                  list(Car.CATEGORIES.keys()), 0, 3, 12)
        price_v  = self._field(form_card, "Price/Day (₹)", 0, 4, 10)
        fuel_v   = self._dropdown(form_card, "Fuel",
                                  ["Petrol","Diesel","Electric","CNG"], 0, 5, 10)
        seats_v  = self._field(form_card, "Seats", 0, 6, 6)
        plate_v  = self._field(form_card, "Plate No.", 0, 7, 14)

        def add_car():
            try:
                car = self.service.add_car(
                    brand_v.get().strip(), model_v.get().strip(),
                    year_v.get().strip(), cat_v.get(),
                    price_v.get().strip(), fuel_v.get(),
                    seats_v.get().strip(), plate_v.get().strip())
                messagebox.showinfo("Success", f"Car {car.car_id} added successfully!")
                for v in (brand_v, model_v, year_v, price_v, seats_v, plate_v):
                    v.set("")
                refresh_tree()
            except Exception as ex:
                messagebox.showerror("Error", str(ex))

        btn_row = tk.Frame(form_card, bg=C["card"])
        btn_row.grid(row=3, column=0, columnspan=8, sticky="w", padx=12, pady=10)
        self._btn(btn_row, "＋ Add Vehicle", add_car, C["accent"], C["bg"])

        # ── filter bar ──
        filter_fr = tk.Frame(self.page_frame, bg=C["bg"])
        filter_fr.pack(fill="x", pady=(0, 6))
        tk.Label(filter_fr, text="Filter:", bg=C["bg"],
                 fg=C["muted"], font=FONTS["body"]).pack(side="left")
        filter_var = tk.StringVar(value="All")
        options = ["All"] + list(Car.CATEGORIES.keys()) + ["Available","Booked"]
        for opt in options:
            rb = tk.Radiobutton(filter_fr, text=opt, variable=filter_var, value=opt,
                                bg=C["bg"], fg=C["muted"], selectcolor=C["card"],
                                activebackground=C["bg"], font=FONTS["small"],
                                command=lambda: refresh_tree())
            rb.pack(side="left", padx=4)

        cols = ("ID","Brand","Model","Year","Category","Fuel","Seats","Price/Day","Plate","Status")
        tree = ttk.Treeview(self.page_frame, columns=cols, show="headings", height=14)
        widths = [90,80,90,55,90,70,50,100,120,110]
        for c, w in zip(cols, widths):
            tree.heading(c, text=c)
            tree.column(c, width=w, anchor="center")

        sb = ttk.Scrollbar(self.page_frame, orient="vertical", command=tree.yview)
        tree.configure(yscroll=sb.set)
        tree.pack(fill="both", expand=True, pady=(4,0))
        sb.pack(side="right", fill="y")

        def refresh_tree():
            tree.delete(*tree.get_children())
            fv = filter_var.get()
            cars = self.service.get_all_cars()
            for car in cars:
                if fv == "Available" and not car.available: continue
                if fv == "Booked" and car.available: continue
                if fv not in ("All","Available","Booked") and car.category != fv: continue
                tag = "avail" if car.available else "booked"
                tree.insert("", "end",
                            values=(car.car_id, car.brand, car.model, car.year,
                                    car.category, car.fuel, car.seats,
                                    f"₹{car.price_per_day:,}", car.plate,
                                    car.status_text),
                            tags=(tag,))
            tree.tag_configure("avail",  foreground=C["green"])
            tree.tag_configure("booked", foreground=C["red"])

        refresh_tree()

    def show_customers(self):
        self._clear_page()
        self._highlight_nav(2)
        self.page_title_var.set("Customer Management")

        form_card = tk.Frame(self.page_frame, bg=C["card"],
                             highlightbackground=C["border"], highlightthickness=1)
        form_card.pack(fill="x", pady=(0, 14))
        tk.Label(form_card, text="  ＋  Register New Customer",
                 bg=C["card"], fg=C["accent2"], font=FONTS["heading"]).grid(
                     row=0, column=0, columnspan=5, sticky="w", padx=12, pady=(12,0))
        for i in range(5):
            form_card.columnconfigure(i, weight=1)

        name_v  = self._field(form_card, "Full Name",       0, 0)
        phone_v = self._field(form_card, "Phone Number",    0, 1)
        email_v = self._field(form_card, "Email",           0, 2)
        lic_v   = self._field(form_card, "License No.",     0, 3)
        age_v   = self._field(form_card, "Age",             0, 4, 8)

        def add_cust():
            try:
                if not all([name_v.get(), phone_v.get(), lic_v.get(), age_v.get()]):
                    messagebox.showwarning("Missing", "Please fill all required fields.")
                    return
                c = self.service.register_customer(
                    name_v.get().strip(), phone_v.get().strip(),
                    email_v.get().strip(), lic_v.get().strip(), age_v.get().strip())
                messagebox.showinfo("Registered", f"Customer {c.customer_id} registered!")
                for v in (name_v, phone_v, email_v, lic_v, age_v):
                    v.set("")
                refresh_tree()
            except Exception as ex:
                messagebox.showerror("Error", str(ex))

        btn_row = tk.Frame(form_card, bg=C["card"])
        btn_row.grid(row=3, column=0, columnspan=5, sticky="w", padx=12, pady=10)
        self._btn(btn_row, "＋ Register", add_cust, C["accent2"], C["bg"])

        cols = ("ID","Name","Phone","Email","License","Age","Bookings")
        tree = ttk.Treeview(self.page_frame, columns=cols, show="headings", height=16)
        widths = [100, 140, 110, 180, 120, 50, 70]
        for c, w in zip(cols, widths):
            tree.heading(c, text=c)
            tree.column(c, width=w, anchor="center")
        tree.pack(fill="both", expand=True)

        def refresh_tree():
            tree.delete(*tree.get_children())
            for c in self.service.get_all_customers():
                tree.insert("", "end", values=(
                    c.customer_id, c.name, c.phone, c.email,
                    c.license_no, c.age, len(c.bookings)))

        refresh_tree()

    def show_booking(self):
        self._clear_page()
        self._highlight_nav(3)
        self.page_title_var.set("Book a Car")

        outer = tk.Frame(self.page_frame, bg=C["bg"])
        outer.pack(fill="both", expand=True)

        # ── left: form ──
        left = tk.Frame(outer, bg=C["card"],
                        highlightbackground=C["border"], highlightthickness=1)
        left.pack(side="left", fill="both", padx=(0,12), pady=2, expand=False)
        left.configure(width=380)

        tk.Label(left, text="  New Booking", bg=C["card"],
                 fg=C["accent"], font=FONTS["heading"]).pack(anchor="w", padx=14, pady=(14,4))
        tk.Frame(left, bg=C["border"], height=1).pack(fill="x", padx=14)

        # customer search
        search_fr = tk.Frame(left, bg=C["card"])
        search_fr.pack(fill="x", padx=14, pady=(12,4))
        tk.Label(search_fr, text="Customer Phone", bg=C["card"],
                 fg=C["muted"], font=FONTS["small"]).pack(anchor="w")
        phone_var = tk.StringVar()
        ph_entry = tk.Entry(search_fr, textvariable=phone_var, bg=C["card2"],
                            fg=C["text"], insertbackground=C["text"],
                            relief="flat", font=FONTS["body"],
                            highlightbackground=C["border"], highlightthickness=1, width=28)
        ph_entry.pack(fill="x", pady=(2,4))

        cust_info_var = tk.StringVar(value="Enter phone & press Search")
        tk.Label(left, textvariable=cust_info_var, bg=C["card"],
                 fg=C["accent2"], font=FONTS["small"], wraplength=340, justify="left"
                 ).pack(anchor="w", padx=14)

        found_cust = [None]

        def search_cust():
            c = self.service.find_customer(phone_var.get().strip())
            if c:
                found_cust[0] = c
                cust_info_var.set(f"✅  {c.name}  |  ID: {c.customer_id}  |  Lic: {c.license_no}")
            else:
                found_cust[0] = None
                cust_info_var.set("❌  Customer not found. Register first.")

        self._btn(search_fr, "Search", search_cust, C["accent2"], C["bg"], 8)

        # car selector
        tk.Label(left, text="Select Car", bg=C["card"],
                 fg=C["muted"], font=FONTS["small"]).pack(anchor="w", padx=14, pady=(10,2))
        avail_cars = self.service.get_available_cars()
        car_labels  = [f"{c.car_id}  —  {c.brand} {c.model}  (₹{c.price_per_day}/day)" for c in avail_cars]
        car_var = tk.StringVar(value=car_labels[0] if car_labels else "No cars available")
        car_cb  = ttk.Combobox(left, textvariable=car_var, values=car_labels,
                               state="readonly", font=FONTS["body"], width=36)
        car_cb.pack(fill="x", padx=14, pady=(0,10))

        # days
        tk.Label(left, text="Number of Days", bg=C["card"],
                 fg=C["muted"], font=FONTS["small"]).pack(anchor="w", padx=14)
        days_var = tk.StringVar(value="1")
        tk.Entry(left, textvariable=days_var, bg=C["card2"], fg=C["text"],
                 insertbackground=C["text"], relief="flat", font=FONTS["body"],
                 highlightbackground=C["border"], highlightthickness=1, width=10
                 ).pack(anchor="w", padx=14, pady=(2,10))

        # cost preview
        cost_var = tk.StringVar(value="Estimated Cost: —")
        tk.Label(left, textvariable=cost_var, bg=C["card"],
                 fg=C["accent"], font=("Segoe UI", 13, "bold")).pack(anchor="w", padx=14)

        def update_cost(*_):
            try:
                idx = car_cb.current()
                if idx < 0: return
                car = avail_cars[idx]
                days = int(days_var.get())
                cost_var.set(f"Estimated Cost: ₹{car.price_per_day * days:,}")
            except: pass

        car_var.trace_add("write", update_cost)
        days_var.trace_add("write", update_cost)

        receipt_var = tk.StringVar(value="")

        def confirm_booking():
            if not found_cust[0]:
                messagebox.showwarning("No Customer", "Search and select a customer first.")
                return
            idx = car_cb.current()
            if idx < 0:
                messagebox.showwarning("No Car", "Select a car.")
                return
            try:
                days = int(days_var.get())
            except:
                messagebox.showerror("Error", "Enter valid number of days.")
                return
            car = avail_cars[idx]
            bk, msg = self.service.create_booking(found_cust[0], car, days)
            if bk:
                receipt_var.set(
                    f"╔══════════════════════════════╗\n"
                    f"  BOOKING CONFIRMED  ✅\n\n"
                    f"  ID       : {bk.booking_id}\n"
                    f"  Customer : {bk.customer.name}\n"
                    f"  Car      : {bk.car.brand} {bk.car.model}\n"
                    f"  Days     : {bk.days}\n"
                    f"  From     : {bk.start_date}\n"
                    f"  To       : {bk.end_date}\n"
                    f"  Total    : ₹{bk.total_cost:,}\n"
                    f"╚══════════════════════════════╝"
                )
                avail_cars.clear()
                avail_cars.extend(self.service.get_available_cars())
                car_cb["values"] = [f"{c.car_id}  —  {c.brand} {c.model}  (₹{c.price_per_day}/day)" for c in avail_cars]
                car_var.set(car_cb["values"][0] if car_cb["values"] else "No cars available")
            else:
                messagebox.showerror("Failed", msg)

        btn_fr = tk.Frame(left, bg=C["card"])
        btn_fr.pack(anchor="w", padx=14, pady=12)
        self._btn(btn_fr, "✔ Confirm Booking", confirm_booking, C["green"], C["white"], 18)

        # ── right: receipt ──
        right = tk.Frame(outer, bg=C["card"],
                         highlightbackground=C["border"], highlightthickness=1)
        right.pack(side="left", fill="both", expand=True, pady=2)
        tk.Label(right, text="  Receipt", bg=C["card"],
                 fg=C["accent"], font=FONTS["heading"]).pack(anchor="w", padx=14, pady=(14,4))
        tk.Frame(right, bg=C["border"], height=1).pack(fill="x", padx=14)
        tk.Label(right, textvariable=receipt_var, bg=C["card"],
                 fg=C["text"], font=("Consolas", 11), justify="left",
                 wraplength=360).pack(anchor="nw", padx=20, pady=20)

    # ── Bookings List ─────────────────────────────────────────────────────
    def show_bookings_list(self):
        self._clear_page()
        self._highlight_nav(4)
        self.page_title_var.set("All Bookings")

        # action bar
        act_fr = tk.Frame(self.page_frame, bg=C["bg"])
        act_fr.pack(fill="x", pady=(0, 10))

        bk_id_var = tk.StringVar()
        tk.Label(act_fr, text="Booking ID:", bg=C["bg"],
                 fg=C["muted"], font=FONTS["body"]).pack(side="left")
        tk.Entry(act_fr, textvariable=bk_id_var, bg=C["card2"], fg=C["text"],
                 insertbackground=C["text"], relief="flat", font=FONTS["body"],
                 width=14, highlightbackground=C["border"], highlightthickness=1
                 ).pack(side="left", padx=6)

        def return_car():
            ok = self.service.return_car(bk_id_var.get().strip())
            if ok: messagebox.showinfo("Returned", "Car returned. Booking completed ✅")
            else: messagebox.showerror("Error", "Booking not found or already closed.")
            refresh()

        def cancel_bk():
            ok = self.service.cancel_booking(bk_id_var.get().strip())
            if ok: messagebox.showinfo("Cancelled", "Booking cancelled.")
            else: messagebox.showerror("Error", "Booking not found or already closed.")
            refresh()

        def undo():
            bk = self.service.undo_last_booking()
            if bk: messagebox.showinfo("Undone", f"Last booking {bk.booking_id} cancelled.")
            else: messagebox.showinfo("Nothing", "No booking to undo.")
            refresh()

        self._btn(act_fr, "✔ Return Car", return_car, C["green"],  C["white"], 12)
        self._btn(act_fr, "✖ Cancel",     cancel_bk,  C["red"],    C["white"], 10)
        self._btn(act_fr, "↩ Undo Last",  undo,       C["orange"], C["white"], 10)

        # tree
        cols = ("ID","Customer","Phone","Car","Days","Cost","Status","Start","End")
        tree = ttk.Treeview(self.page_frame, columns=cols, show="headings", height=20)
        widths = [90, 130, 110, 150, 50, 90, 100, 100, 100]
        for c, w in zip(cols, widths):
            tree.heading(c, text=c)
            tree.column(c, width=w, anchor="center")

        sb = ttk.Scrollbar(self.page_frame, orient="vertical", command=tree.yview)
        tree.configure(yscroll=sb.set)
        tree.pack(fill="both", expand=True)
        sb.pack(side="right", fill="y")

        def refresh():
            tree.delete(*tree.get_children())
            for bk in reversed(self.service.get_all_bookings()):
                tag = bk.status
                tree.insert("", "end",
                            values=(bk.booking_id, bk.customer.name, bk.customer.phone,
                                    f"{bk.car.brand} {bk.car.model}",
                                    bk.days, f"₹{bk.total_cost:,}",
                                    bk.status, str(bk.start_date), str(bk.end_date)),
                            tags=(tag,))
            tree.tag_configure("Active",    foreground=C["green"])
            tree.tag_configure("Completed", foreground=C["accent2"])
            tree.tag_configure("Cancelled", foreground=C["red"])

        refresh()

    def show_reports(self):
        self._clear_page()
        self._highlight_nav(5)
        self.page_title_var.set("Reports & Analytics")
        s = self.service.stats()

        top = tk.Frame(self.page_frame, bg=C["bg"])
        top.pack(fill="x", pady=(0, 16))

        # revenue card
        rev_card = tk.Frame(top, bg=C["card"], padx=24, pady=18,
                            highlightbackground=C["accent"], highlightthickness=1)
        rev_card.pack(side="left", fill="both", expand=True, padx=(0,10))
        tk.Label(rev_card, text="💰  Total Revenue", bg=C["card"],
                 fg=C["muted"], font=FONTS["subhead"]).pack(anchor="w")
        tk.Label(rev_card, text=f"₹ {s['revenue']:,.2f}", bg=C["card"],
                 fg=C["accent"], font=("Segoe UI", 28, "bold")).pack(anchor="w")

        # utilization card
        total = s["total_cars"] or 1
        util  = round((total - s["available_cars"]) / total * 100, 1)
        util_card = tk.Frame(top, bg=C["card"], padx=24, pady=18,
                             highlightbackground=C["accent2"], highlightthickness=1)
        util_card.pack(side="left", fill="both", expand=True)
        tk.Label(util_card, text="📊  Fleet Utilization", bg=C["card"],
                 fg=C["muted"], font=FONTS["subhead"]).pack(anchor="w")
        tk.Label(util_card, text=f"{util}%", bg=C["card"],
                 fg=C["accent2"], font=("Segoe UI", 28, "bold")).pack(anchor="w")

        # progress bar (canvas based)
        canvas = tk.Canvas(util_card, bg=C["card"], height=10,
                           highlightthickness=0, bd=0)
        canvas.pack(fill="x", pady=(8,0))
        canvas.update_idletasks()
        w = canvas.winfo_width() or 300
        canvas.create_rectangle(0, 0, w, 10, fill=C["border"], outline="")
        canvas.create_rectangle(0, 0, w * util/100, 10, fill=C["accent2"], outline="")

        # booking breakdown
        self._section_header(self.page_frame, "Booking Breakdown")
        bk_fr = tk.Frame(self.page_frame, bg=C["bg"])
        bk_fr.pack(fill="x", pady=(0, 16))
        for label, val, color in [
            ("Active",    s["active_bookings"], C["green"]),
            ("Completed", s["completed"],       C["accent2"]),
            ("Cancelled", s["cancelled"],       C["red"]),
        ]:
            card = tk.Frame(bk_fr, bg=C["card"], padx=20, pady=14,
                            highlightbackground=C["border"], highlightthickness=1)
            card.pack(side="left", fill="both", expand=True, padx=5)
            tk.Label(card, text=str(val), bg=C["card"], fg=color,
                     font=("Segoe UI", 28, "bold")).pack(anchor="w")
            tk.Label(card, text=label,    bg=C["card"], fg=C["muted"],
                     font=FONTS["body"]).pack(anchor="w")

        # top customers table
        self._section_header(self.page_frame, "Top Customers", "(by bookings)")
        custs = sorted(self.service.get_all_customers(),
                       key=lambda c: len(c.bookings), reverse=True)[:8]
        cols = ("ID", "Name", "Phone", "Bookings")
        tree = ttk.Treeview(self.page_frame, columns=cols, show="headings", height=8)
        for c, w in zip(cols, [110, 160, 120, 80]):
            tree.heading(c, text=c); tree.column(c, width=w, anchor="center")
        tree.pack(fill="x")
        for c in custs:
            tree.insert("", "end",
                        values=(c.customer_id, c.name, c.phone, len(c.bookings)))

if __name__ == "__main__":
    app = VeloceApp()
    app.mainloop()