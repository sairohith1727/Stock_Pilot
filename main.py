import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import csv
from datetime import datetime

DB_NAME = "stockpilot.db"


class StockPilotApp:
    def __init__(self, root):
        self.root = root
        self.root.title("StockPilot | Inventory Manager")
        self.root.geometry("1240x780")
        self.root.minsize(1050, 680)
        self.root.configure(bg="#f4f6fb")

        self.connection = sqlite3.connect(DB_NAME)
        self.connection.row_factory = sqlite3.Row
        self.create_tables()

        self.setup_style()
        self.build_layout()
        self.refresh_dashboard()

    def create_tables(self):
        self.connection.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                price REAL NOT NULL,
                quantity INTEGER NOT NULL,
                minimum_stock INTEGER NOT NULL DEFAULT 5,
                updated_at TEXT NOT NULL
            )
        """)
        self.connection.execute("""
            CREATE TABLE IF NOT EXISTS sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER,
                product_name TEXT NOT NULL,
                quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL,
                total REAL NOT NULL,
                sold_at TEXT NOT NULL
            )
        """)
        self.connection.commit()

    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            rowheight=36,
            font=("Segoe UI", 10),
            background="#ffffff",
            fieldbackground="#ffffff",
            foreground="#26324b",
            borderwidth=0
        )
        style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 9, "bold"),
            background="#edf1f8",
            foreground="#52617b",
            padding=(10, 12),
            relief="flat"
        )
        style.map(
            "Treeview",
            background=[("selected", "#e4eaff")],
            foreground=[("selected", "#243b83")]
        )
        style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=(12, 9))
        style.configure("TEntry", padding=9)
        style.configure("TCombobox", padding=8)

    def build_layout(self):
        # Dark vertical navigation gives the application a more distinctive desktop look.
        self.shell = tk.Frame(self.root, bg="#f4f6fb")
        self.shell.pack(fill="both", expand=True)

        self.sidebar = tk.Frame(self.shell, bg="#111c3a", width=230)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        brand = tk.Frame(self.sidebar, bg="#111c3a")
        brand.pack(fill="x", padx=22, pady=(28, 34))

        tk.Label(
            brand, text="SP", bg="#5b6df5", fg="white",
            font=("Segoe UI", 15, "bold"), width=3, height=1
        ).pack(anchor="w", pady=(0, 12))

        tk.Label(
            brand, text="StockPilot", bg="#111c3a", fg="white",
            font=("Segoe UI", 19, "bold")
        ).pack(anchor="w")

        tk.Label(
            brand, text="INVENTORY CONTROL", bg="#111c3a", fg="#8290b5",
            font=("Segoe UI", 8, "bold")
        ).pack(anchor="w", pady=(4, 0))

        tk.Label(
            self.sidebar, text="MAIN MENU", bg="#111c3a", fg="#8290b5",
            font=("Segoe UI", 8, "bold")
        ).pack(anchor="w", padx=24, pady=(0, 10))

        self.nav_buttons = []
        self.add_nav_button("▦", "Overview", self.show_dashboard)
        self.add_nav_button("□", "Products", self.show_products)
        self.add_nav_button("＋", "Record Sale", self.show_sale)
        self.add_nav_button("≡", "Sales History", self.show_sales)

        spacer = tk.Frame(self.sidebar, bg="#111c3a")
        spacer.pack(fill="both", expand=True)

        bottom_note = tk.Frame(self.sidebar, bg="#1b294d", padx=14, pady=14)
        bottom_note.pack(fill="x", padx=14, pady=18)
        tk.Label(
            bottom_note, text="STOCKPILOT DESK", bg="#1b294d", fg="#c8d2f0",
            font=("Segoe UI", 8, "bold")
        ).pack(anchor="w")
        tk.Label(
            bottom_note, text="Keep every item\nunder control.", bg="#1b294d",
            fg="white", justify="left", font=("Segoe UI", 10)
        ).pack(anchor="w", pady=(6, 0))

        self.main_area = tk.Frame(self.shell, bg="#f4f6fb")
        self.main_area.pack(side="left", fill="both", expand=True)

        topbar = tk.Frame(self.main_area, bg="white", height=70)
        topbar.pack(fill="x")
        topbar.pack_propagate(False)

        tk.Label(
            topbar, text="Inventory workspace", bg="white", fg="#1d2b4f",
            font=("Segoe UI", 11, "bold")
        ).pack(side="left", padx=30)

        status = tk.Frame(topbar, bg="#e9f8f1", padx=12, pady=7)
        status.pack(side="right", padx=28, pady=18)
        tk.Label(
            status, text="●  LOCAL DATABASE", bg="#e9f8f1", fg="#16845b",
            font=("Segoe UI", 8, "bold")
        ).pack()

        self.content = tk.Frame(self.main_area, bg="#f4f6fb")
        self.content.pack(fill="both", expand=True, padx=30, pady=25)

        self.page_title = tk.Label(
            self.content, text="", bg="#f4f6fb", fg="#172554",
            font=("Segoe UI", 24, "bold")
        )
        self.page_title.pack(anchor="w", pady=(0, 4))

        self.page_subtitle = tk.Label(
            self.content, text="", bg="#f4f6fb", fg="#7b879e",
            font=("Segoe UI", 10)
        )
        self.page_subtitle.pack(anchor="w", pady=(0, 20))

        self.page_area = tk.Frame(self.content, bg="#f4f6fb")
        self.page_area.pack(fill="both", expand=True)

        self.show_dashboard()

    def add_nav_button(self, icon, text, command):
        button = tk.Button(
            self.sidebar,
            text=f"  {icon}     {text}",
            command=command,
            anchor="w",
            relief="flat",
            bd=0,
            bg="#111c3a",
            fg="#c3cce3",
            activebackground="#273968",
            activeforeground="white",
            font=("Segoe UI", 10, "bold"),
            padx=18,
            pady=14,
            cursor="hand2"
        )
        button.pack(fill="x", padx=12, pady=3)
        self.nav_buttons.append((button, text))

    def set_active_nav(self, title):
        for button, name in self.nav_buttons:
            if name == title:
                button.configure(bg="#344a91", fg="white")
            else:
                button.configure(bg="#111c3a", fg="#c3cce3")

    def clear_page(self, title):
        for widget in self.page_area.winfo_children():
            widget.destroy()

        subtitles = {
            "Overview": "A quick snapshot of products, stock levels, and daily sales.",
            "Products": "Organise your catalogue, update quantities, and watch stock levels.",
            "Record a Sale": "Create a sale and let StockPilot update the inventory automatically.",
            "Sales History": "Review recorded transactions and export your sales report."
        }

        self.page_title.config(text=title)
        self.page_subtitle.config(text=subtitles.get(title, "Manage your inventory workspace."))

        nav_title = "Record Sale" if title == "Record a Sale" else title
        self.set_active_nav(nav_title)

    def card(self, parent, title, value, subtitle):
        accent_colors = {
            "Products": "#5b6df5",
            "Stock units": "#13a889",
            "Low stock": "#e49a35",
            "Today's sales": "#8b5cf6"
        }
        accent = accent_colors.get(title, "#5b6df5")

        frame = tk.Frame(
            parent, bg="white", highlightbackground="#e5e9f2",
            highlightthickness=1, padx=19, pady=17
        )
        tk.Frame(frame, bg=accent, height=4).pack(fill="x", side="top", pady=(0, 15))
        tk.Label(
            frame, text=title.upper(), bg="white", fg="#8792a8",
            font=("Segoe UI", 8, "bold")
        ).pack(anchor="w")
        tk.Label(
            frame, text=value, bg="white", fg="#172554",
            font=("Segoe UI", 25, "bold")
        ).pack(anchor="w", pady=(8, 1))
        tk.Label(
            frame, text=subtitle, bg="white", fg="#8993a7",
            font=("Segoe UI", 9)
        ).pack(anchor="w")
        return frame

    def fetch_products(self):
        return self.connection.execute(
            "SELECT * FROM products ORDER BY name COLLATE NOCASE"
        ).fetchall()

    def refresh_dashboard(self):
        self.show_dashboard()

    def show_dashboard(self):
        self.clear_page("Overview")

        products = self.fetch_products()
        total_products = len(products)
        units = sum(row["quantity"] for row in products)
        low_stock = sum(1 for row in products if row["quantity"] <= row["minimum_stock"])
        today = datetime.now().strftime("%Y-%m-%d")
        sales_today = self.connection.execute(
            "SELECT COALESCE(SUM(total), 0) AS amount FROM sales WHERE substr(sold_at, 1, 10) = ?",
            (today,)
        ).fetchone()["amount"]

        stats = tk.Frame(self.page_area, bg="#f3f5fb")
        stats.pack(fill="x")
        stats.columnconfigure((0, 1, 2, 3), weight=1)

        values = [
            ("Products", str(total_products), "Different items"),
            ("Stock units", str(units), "Units available"),
            ("Low stock", str(low_stock), "Needs attention"),
            ("Today's sales", f"₹{sales_today:,.2f}", "Recorded today")
        ]
        for index, item in enumerate(values):
            self.card(stats, *item).grid(
                row=0, column=index, sticky="nsew",
                padx=(0 if index == 0 else 10, 0), pady=4, ipady=4
            )

        section = tk.Frame(
            self.page_area, bg="white", highlightbackground="#e5e9f2",
            highlightthickness=1, padx=20, pady=19
        )
        section.pack(fill="both", expand=True, pady=(18, 0))

        top = tk.Frame(section, bg="white")
        top.pack(fill="x")
        tk.Label(top, text="Low-stock watchlist", bg="white", fg="#172554",
                 font=("Segoe UI", 14, "bold")).pack(side="left")
        tk.Label(top, text="Items at or below minimum stock", bg="white",
                 fg="#7b849e", font=("Segoe UI", 9)).pack(side="left", padx=12)

        columns = ("name", "category", "quantity", "minimum")
        table = ttk.Treeview(section, columns=columns, show="headings", height=9)
        for col, heading, width in [
            ("name", "Product", 260), ("category", "Category", 190),
            ("quantity", "Available", 130), ("minimum", "Minimum level", 150)
        ]:
            table.heading(col, text=heading)
            table.column(col, width=width, anchor="w")
        table.pack(fill="both", expand=True, pady=(14, 0))

        low_items = [row for row in products if row["quantity"] <= row["minimum_stock"]]
        for row in low_items:
            table.insert("", "end", values=(row["name"], row["category"],
                                             row["quantity"], row["minimum_stock"]))
        if not low_items:
            table.insert("", "end", values=("All products are sufficiently stocked", "", "", ""))

    def show_products(self):
        self.clear_page("Products")

        toolbar = tk.Frame(self.page_area, bg="#f3f5fb")
        toolbar.pack(fill="x", pady=(0, 12))

        tk.Button(toolbar, text="+ Add Product", command=self.open_product_form,
                  bg="#4f46e5", fg="white", activebackground="#3730a3",
                  activeforeground="white", relief="flat", padx=14, pady=9,
                  font=("Segoe UI", 10, "bold")).pack(side="left")

        self.search_var = tk.StringVar()
        search = ttk.Entry(toolbar, textvariable=self.search_var, width=30)
        search.pack(side="right", ipady=5)
        search.insert(0, "")
        tk.Label(toolbar, text="Search:", bg="#f3f5fb", fg="#536079").pack(side="right", padx=8)
        self.search_var.trace_add("write", lambda *_: self.load_product_table())

        table_frame = tk.Frame(self.page_area, bg="white", highlightbackground="#e3e7f1",
                               highlightthickness=1, padx=12, pady=12)
        table_frame.pack(fill="both", expand=True)

        columns = ("id", "name", "category", "price", "quantity", "minimum")
        self.product_table = ttk.Treeview(table_frame, columns=columns, show="headings")
        headings = [
            ("id", "ID", 55), ("name", "Product name", 230),
            ("category", "Category", 150), ("price", "Price (₹)", 110),
            ("quantity", "Quantity", 100), ("minimum", "Min. stock", 100)
        ]
        for col, heading, width in headings:
            self.product_table.heading(col, text=heading)
            self.product_table.column(col, width=width, anchor="w")
        self.product_table.pack(fill="both", expand=True)

        actions = tk.Frame(table_frame, bg="white")
        actions.pack(fill="x", pady=(12, 0))
        tk.Button(actions, text="Edit Selected", command=self.edit_selected_product).pack(side="left")
        tk.Button(actions, text="Delete Selected", command=self.delete_selected_product).pack(side="left", padx=8)
        tk.Button(actions, text="Export CSV", command=self.export_products).pack(side="right")

        self.load_product_table()

    def load_product_table(self):
        if not hasattr(self, "product_table") or not self.product_table.winfo_exists():
            return
        for item in self.product_table.get_children():
            self.product_table.delete(item)

        search_text = self.search_var.get().strip().lower()
        for row in self.fetch_products():
            if search_text and search_text not in row["name"].lower() and search_text not in row["category"].lower():
                continue
            self.product_table.insert("", "end", values=(
                row["id"], row["name"], row["category"],
                f'{row["price"]:.2f}', row["quantity"], row["minimum_stock"]
            ))

    def open_product_form(self, product=None):
        window = tk.Toplevel(self.root)
        window.title("Product details")
        window.geometry("440x650")
        window.minsize(440, 650)
        window.resizable(False, False)
        window.configure(bg="white")
        window.transient(self.root)
        window.grab_set()

        self.root.update_idletasks()
        center_x = self.root.winfo_rootx() + (self.root.winfo_width() - 440) // 2
        center_y = self.root.winfo_rooty() + (self.root.winfo_height() - 650) // 2
        window.geometry(f"+{max(0, center_x)}+{max(0, center_y)}")

        tk.Label(window, text="Add product" if product is None else "Edit product",
                 bg="white", fg="#172554", font=("Segoe UI", 17, "bold")).pack(anchor="w", padx=24, pady=(22, 16))

        fields = [
            ("Product name", "name", ""),
            ("Category", "category", ""),
            ("Price (₹)", "price", "0"),
            ("Quantity", "quantity", "0"),
            ("Minimum stock alert", "minimum", "5")
        ]
        entries = {}
        for label, key, default in fields:
            tk.Label(window, text=label, bg="white", fg="#536079",
                     font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=24)
            entry = ttk.Entry(window)
            entry.pack(fill="x", padx=24, pady=(4, 11), ipady=4)
            entry.insert(0, str(product[key if key != "minimum" else "minimum_stock"]) if product else default)
            entries[key] = entry

        def save():
            name = entries["name"].get().strip()
            category = entries["category"].get().strip()
            try:
                price = float(entries["price"].get())
                quantity = int(entries["quantity"].get())
                minimum = int(entries["minimum"].get())
                if not name or not category or price < 0 or quantity < 0 or minimum < 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Invalid details", "Enter a name, category, and valid non-negative numbers.")
                return

            updated = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            if product:
                self.connection.execute("""
                    UPDATE products
                    SET name=?, category=?, price=?, quantity=?, minimum_stock=?, updated_at=?
                    WHERE id=?
                """, (name, category, price, quantity, minimum, updated, product["id"]))
            else:
                self.connection.execute("""
                    INSERT INTO products (name, category, price, quantity, minimum_stock, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (name, category, price, quantity, minimum, updated))
            self.connection.commit()
            window.destroy()
            self.load_product_table()
            messagebox.showinfo("Saved", "Product details saved successfully.")

        tk.Button(
            window,
            text="Save Product",
            command=save,
            bg="#4f46e5",
            fg="white",
            activebackground="#3730a3",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            font=("Segoe UI", 11, "bold"),
            pady=12
        ).pack(fill="x", padx=24, pady=(12, 20))

    def selected_product(self):
        selected = self.product_table.selection()
        if not selected:
            messagebox.showwarning("Select product", "Please select a product first.")
            return None
        product_id = self.product_table.item(selected[0], "values")[0]
        return self.connection.execute("SELECT * FROM products WHERE id=?", (product_id,)).fetchone()

    def edit_selected_product(self):
        product = self.selected_product()
        if product:
            self.open_product_form(product)

    def delete_selected_product(self):
        product = self.selected_product()
        if product and messagebox.askyesno("Confirm delete", f'Delete "{product["name"]}"?'):
            self.connection.execute("DELETE FROM products WHERE id=?", (product["id"],))
            self.connection.commit()
            self.load_product_table()
            messagebox.showinfo("Deleted", "Product deleted.")

    def show_sale(self):
        self.clear_page("Record a Sale")

        panel = tk.Frame(self.page_area, bg="white", highlightbackground="#e3e7f1",
                         highlightthickness=1, padx=28, pady=24)
        panel.pack(anchor="nw", fill="x")

        tk.Label(panel, text="Create a sales record", bg="white", fg="#172554",
                 font=("Segoe UI", 15, "bold")).pack(anchor="w")
        tk.Label(panel, text="Select an item and quantity. Stock will update automatically.",
                 bg="white", fg="#7b849e").pack(anchor="w", pady=(4, 20))

        products = self.fetch_products()
        self.sale_products = {f'{row["name"]}  |  {row["quantity"]} available': row for row in products}

        tk.Label(panel, text="Product", bg="white", fg="#536079").pack(anchor="w")
        self.sale_product_var = tk.StringVar()
        product_box = ttk.Combobox(panel, textvariable=self.sale_product_var,
                                   values=list(self.sale_products.keys()), state="readonly", width=48)
        product_box.pack(anchor="w", pady=(5, 16), ipady=5)

        tk.Label(panel, text="Quantity to sell", bg="white", fg="#536079").pack(anchor="w")
        self.sale_quantity = ttk.Entry(panel, width=20)
        self.sale_quantity.pack(anchor="w", pady=(5, 18), ipady=5)
        self.sale_quantity.insert(0, "1")

        self.sale_total_label = tk.Label(panel, text="Estimated total: ₹0.00",
                                         bg="white", fg="#4f46e5",
                                         font=("Segoe UI", 13, "bold"))
        self.sale_total_label.pack(anchor="w", pady=(0, 16))

        def update_total(*_):
            selected = self.sale_products.get(self.sale_product_var.get())
            try:
                qty = int(self.sale_quantity.get())
                total = selected["price"] * qty if selected and qty > 0 else 0
            except ValueError:
                total = 0
            self.sale_total_label.config(text=f"Estimated total: ₹{total:,.2f}")

        product_box.bind("<<ComboboxSelected>>", update_total)
        self.sale_quantity.bind("<KeyRelease>", update_total)

        def record_sale():
            product = self.sale_products.get(self.sale_product_var.get())
            try:
                quantity = int(self.sale_quantity.get())
                if not product or quantity <= 0:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Check sale details", "Choose a product and enter a quantity greater than zero.")
                return

            if quantity > product["quantity"]:
                messagebox.showerror("Not enough stock", f'Only {product["quantity"]} units are available.')
                return

            total = product["price"] * quantity
            sold_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            self.connection.execute(
                "UPDATE products SET quantity=?, updated_at=? WHERE id=?",
                (product["quantity"] - quantity, sold_at, product["id"])
            )
            self.connection.execute("""
                INSERT INTO sales (product_id, product_name, quantity, unit_price, total, sold_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (product["id"], product["name"], quantity, product["price"], total, sold_at))
            self.connection.commit()

            messagebox.showinfo("Sale recorded", f"Sale saved successfully.\nTotal: ₹{total:,.2f}")
            self.show_sale()

        tk.Button(panel, text="Record Sale", command=record_sale, bg="#4f46e5",
                  fg="white", relief="flat", font=("Segoe UI", 10, "bold"),
                  padx=20, pady=10).pack(anchor="w")

        if not products:
            tk.Label(panel, text="Add products first from the Products page.",
                     bg="white", fg="#b45309").pack(anchor="w", pady=(14, 0))

    def show_sales(self):
        self.clear_page("Sales History")

        top = tk.Frame(self.page_area, bg="#f3f5fb")
        top.pack(fill="x", pady=(0, 12))
        tk.Button(top, text="Export Sales CSV", command=self.export_sales).pack(side="right")

        frame = tk.Frame(self.page_area, bg="white", highlightbackground="#e3e7f1",
                         highlightthickness=1, padx=12, pady=12)
        frame.pack(fill="both", expand=True)

        columns = ("id", "product", "quantity", "unit_price", "total", "date")
        table = ttk.Treeview(frame, columns=columns, show="headings")
        headings = [
            ("id", "Sale ID", 70), ("product", "Product", 230),
            ("quantity", "Quantity", 100), ("unit_price", "Unit price", 120),
            ("total", "Total", 120), ("date", "Date and time", 190)
        ]
        for col, heading, width in headings:
            table.heading(col, text=heading)
            table.column(col, width=width, anchor="w")
        table.pack(fill="both", expand=True)

        rows = self.connection.execute("SELECT * FROM sales ORDER BY id DESC").fetchall()
        for row in rows:
            table.insert("", "end", values=(
                row["id"], row["product_name"], row["quantity"],
                f'₹{row["unit_price"]:.2f}', f'₹{row["total"]:.2f}', row["sold_at"]
            ))
        if not rows:
            table.insert("", "end", values=("", "No sales recorded yet", "", "", "", ""))

    def export_products(self):
        rows = self.fetch_products()
        path = filedialog.asksaveasfilename(defaultextension=".csv",
                                            filetypes=[("CSV files", "*.csv")],
                                            initialfile="stockpilot_products.csv")
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8-sig") as file:
            writer = csv.writer(file)
            writer.writerow(["ID", "Product", "Category", "Price", "Quantity", "Minimum Stock"])
            for row in rows:
                writer.writerow([row["id"], row["name"], row["category"], row["price"],
                                 row["quantity"], row["minimum_stock"]])
        messagebox.showinfo("Export complete", "Product list exported to CSV.")

    def export_sales(self):
        rows = self.connection.execute("SELECT * FROM sales ORDER BY id DESC").fetchall()
        path = filedialog.asksaveasfilename(defaultextension=".csv",
                                            filetypes=[("CSV files", "*.csv")],
                                            initialfile="stockpilot_sales.csv")
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8-sig") as file:
            writer = csv.writer(file)
            writer.writerow(["Sale ID", "Product", "Quantity", "Unit Price", "Total", "Date"])
            for row in rows:
                writer.writerow([row["id"], row["product_name"], row["quantity"],
                                 row["unit_price"], row["total"], row["sold_at"]])
        messagebox.showinfo("Export complete", "Sales history exported to CSV.")

    def close(self):
        self.connection.close()
        self.root.destroy()


if __name__ == "__main__":
    app_root = tk.Tk()
    app = StockPilotApp(app_root)
    app_root.protocol("WM_DELETE_WINDOW", app.close)
    app_root.mainloop()
