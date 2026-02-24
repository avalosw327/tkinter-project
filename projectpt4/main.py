import tkinter as tk
from tkinter import ttk, messagebox


# ------------------------------------------------------------
# Part 3 (OOP) — Inventory System Classes (reused here)
# ------------------------------------------------------------
class Item:
    def __init__(self, name, quantity, price, category):
        self.name = name
        self.quantity = int(quantity)
        self.price = float(price)
        self.category = category

    def update_quantity(self, new_quantity):
        self.quantity = int(new_quantity)

    def update_price(self, new_price):
        self.price = float(new_price)

    def update_category(self, new_category):
        self.category = new_category

    def total_value(self):
        return self.quantity * self.price

    def __str__(self):
        return (
            f"{self.name} | Quantity: {self.quantity} | "
            f"Price: ${self.price:.2f} | Category: {self.category}"
        )


class Inventory:
    def __init__(self):
        # key = item name (lowercase), value = Item object
        self.items = {}

    def add_item(self, name, quantity, price, category):
        key = name.lower()
        if key in self.items:
            return False, "Item already exists. Use update instead."
        self.items[key] = Item(name, quantity, price, category)
        return True, "Item added successfully."

    def remove_item(self, name):
        key = name.lower()
        if key in self.items:
            del self.items[key]
            return True, "Item removed successfully."
        return False, "Item not found. Cannot remove."

    def get_item(self, name):
        return self.items.get(name.lower())

    def search_by_category(self, category):
        category_lower = category.lower()
        return [item for item in self.items.values() if item.category.lower() == category_lower]

    def display_inventory_text(self):
        if not self.items:
            return "Inventory is empty."
        lines = ["Current Inventory:"]
        for item in self.items.values():
            lines.append(str(item))
        return "\n".join(lines)

    def total_inventory_value(self):
        return sum(item.total_value() for item in self.items.values())


# ------------------------------------------------------------
# Inventory Seed Data (from your Parts 1–3)
# ------------------------------------------------------------
store_inventory = Inventory()
store_inventory.add_item("Milk", 20, 3.49, "Dairy")
store_inventory.add_item("Eggs", 30, 2.99, "Dairy")
store_inventory.add_item("Bread", 15, 2.49, "Bakery")
store_inventory.add_item("Cheese", 10, 4.99, "Dairy")
store_inventory.add_item("Yogurt", 25, 1.49, "Dairy")
store_inventory.add_item("Rice", 40, 6.99, "Grains")


# ------------------------------------------------------------
# Part 4 (Tkinter GUI) — Nosh & Nibbles Cart App
# ------------------------------------------------------------
class NoshAndNibblesGUI(tk.Tk):
    """
    GUI supports:
      - Adding items to a shopping cart
      - Specifying quantity and category
      - Displaying list of items in cart
      - Clearing cart
      - Showing total number of items
      - Menu: New Order, Exit
      - Error handling for invalid input / missing fields / stock
    """

    def __init__(self, inventory: Inventory):
        super().__init__()
        self.inventory = inventory

        self.title("Nosh & Nibbles — Inventory & Checkout")
        self.minsize(900, 520)

        # Cart structure:
        # key = item_name_lower
        # value = {"name": str, "category": str, "qty": int, "price": float}
        self.cart = {}

        self._build_menu()
        self._build_ui()
        self._refresh_inventory_tree()
        self._refresh_cart_tree()
        self._update_totals()

    # ---------------- UI BUILD ----------------
    def _build_menu(self):
        menubar = tk.Menu(self)

        file_menu = tk.Menu(menubar, tearoff=False)
        file_menu.add_command(label="New Order", command=self.new_order)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.destroy)
        menubar.add_cascade(label="File", menu=file_menu)

        self.config(menu=menubar)

    def _build_ui(self):
        wrapper = ttk.Frame(self, padding=12)
        wrapper.grid(row=0, column=0, sticky="nsew")
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        wrapper.columnconfigure(0, weight=1)
        wrapper.columnconfigure(1, weight=1)
        wrapper.rowconfigure(1, weight=1)

        # Title
        title = ttk.Label(
            wrapper,
            text="Nosh & Nibbles — Cart & Checkout",
            font=("Helvetica", 16, "bold"),
        )
        title.grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 10))

        # Left: Inventory panel
        inv_frame = ttk.LabelFrame(wrapper, text="Store Inventory", padding=10)
        inv_frame.grid(row=1, column=0, sticky="nsew", padx=(0, 10))
        inv_frame.columnconfigure(0, weight=1)
        inv_frame.rowconfigure(0, weight=1)

        self.inv_tree = ttk.Treeview(
            inv_frame,
            columns=("category", "qty", "price"),
            show="headings",
            height=12,
        )
        self.inv_tree.heading("category", text="Category")
        self.inv_tree.heading("qty", text="In Stock")
        self.inv_tree.heading("price", text="Price")
        self.inv_tree.column("category", width=160, anchor="w")
        self.inv_tree.column("qty", width=80, anchor="center")
        self.inv_tree.column("price", width=80, anchor="e")

        # Add item name column
        self.inv_tree.configure(columns=("item", "category", "qty", "price"))
        self.inv_tree.heading("item", text="Item")
        self.inv_tree.column("item", width=180, anchor="w")

        self.inv_tree.grid(row=0, column=0, sticky="nsew")

        inv_scroll = ttk.Scrollbar(inv_frame, orient="vertical", command=self.inv_tree.yview)
        self.inv_tree.configure(yscrollcommand=inv_scroll.set)
        inv_scroll.grid(row=0, column=1, sticky="ns")

        # Right: Cart panel
        cart_frame = ttk.LabelFrame(wrapper, text="Shopping Cart", padding=10)
        cart_frame.grid(row=1, column=1, sticky="nsew")
        cart_frame.columnconfigure(0, weight=1)
        cart_frame.rowconfigure(0, weight=1)

        self.cart_tree = ttk.Treeview(
            cart_frame,
            columns=("category", "qty", "price", "line_total"),
            show="headings",
            height=12,
        )
        self.cart_tree.configure(columns=("item", "category", "qty", "price", "line_total"))
        self.cart_tree.heading("item", text="Item")
        self.cart_tree.heading("category", text="Category")
        self.cart_tree.heading("qty", text="Qty")
        self.cart_tree.heading("price", text="Price")
        self.cart_tree.heading("line_total", text="Line Total")

        self.cart_tree.column("item", width=180, anchor="w")
        self.cart_tree.column("category", width=120, anchor="w")
        self.cart_tree.column("qty", width=60, anchor="center")
        self.cart_tree.column("price", width=80, anchor="e")
        self.cart_tree.column("line_total", width=100, anchor="e")

        self.cart_tree.grid(row=0, column=0, sticky="nsew")

        cart_scroll = ttk.Scrollbar(cart_frame, orient="vertical", command=self.cart_tree.yview)
        self.cart_tree.configure(yscrollcommand=cart_scroll.set)
        cart_scroll.grid(row=0, column=1, sticky="ns")

        # Bottom controls
        controls = ttk.Frame(wrapper, padding=(0, 12, 0, 0))
        controls.grid(row=2, column=0, columnspan=2, sticky="ew")
        controls.columnconfigure(1, weight=1)

        # Inputs
        ttk.Label(controls, text="Item Name:").grid(row=0, column=0, sticky="w")
        self.item_var = tk.StringVar()
        self.item_entry = ttk.Entry(controls, textvariable=self.item_var, width=22)
        self.item_entry.grid(row=0, column=1, sticky="w", padx=(6, 18))

        ttk.Label(controls, text="Category:").grid(row=0, column=2, sticky="w")
        self.category_var = tk.StringVar(value="Dairy")
        self.category_combo = ttk.Combobox(
            controls,
            textvariable=self.category_var,
            values=self._all_categories(),
            state="readonly",
            width=16,
        )
        self.category_combo.grid(row=0, column=3, sticky="w", padx=(6, 18))

        ttk.Label(controls, text="Quantity:").grid(row=0, column=4, sticky="w")
        self.qty_var = tk.StringVar(value="1")
        self.qty_entry = ttk.Entry(controls, textvariable=self.qty_var, width=8)
        self.qty_entry.grid(row=0, column=5, sticky="w", padx=(6, 18))

        # Buttons
        self.add_btn = ttk.Button(controls, text="Add to Cart", command=self.add_to_cart)
        self.add_btn.grid(row=0, column=6, sticky="w", padx=(0, 8))

        self.clear_btn = ttk.Button(controls, text="Clear Cart", command=self.clear_cart)
        self.clear_btn.grid(row=0, column=7, sticky="w", padx=(0, 8))

        self.remove_btn = ttk.Button(controls, text="Remove Selected", command=self.remove_selected)
        self.remove_btn.grid(row=0, column=8, sticky="w")

        # Totals row
        totals = ttk.Frame(wrapper, padding=(0, 10, 0, 0))
        totals.grid(row=3, column=0, columnspan=2, sticky="ew")
        totals.columnconfigure(0, weight=1)

        self.total_items_var = tk.StringVar(value="Total Items: 0")
        self.total_cost_var = tk.StringVar(value="Cart Total: $0.00")
        ttk.Label(totals, textvariable=self.total_items_var, font=("Helvetica", 11, "bold")).grid(
            row=0, column=0, sticky="w"
        )
        ttk.Label(totals, textvariable=self.total_cost_var, font=("Helvetica", 11, "bold")).grid(
            row=0, column=1, sticky="e"
        )

        # Helpful shortcuts
        self.bind("<Return>", lambda _e: self.add_to_cart())
        self.item_entry.focus()

    def _all_categories(self):
        # Collect categories from inventory (unique, sorted)
        cats = sorted({item.category for item in self.inventory.items.values()})
        return cats if cats else ["Other"]

    # ---------------- REFRESH UI ----------------
    def _refresh_inventory_tree(self):
        for row in self.inv_tree.get_children():
            self.inv_tree.delete(row)

        for item in self.inventory.items.values():
            self.inv_tree.insert(
                "",
                "end",
                values=(item.name, item.category, item.quantity, f"${item.price:.2f}"),
            )

    def _refresh_cart_tree(self):
        for row in self.cart_tree.get_children():
            self.cart_tree.delete(row)

        for entry in self.cart.values():
            line_total = entry["qty"] * entry["price"]
            self.cart_tree.insert(
                "",
                "end",
                values=(
                    entry["name"],
                    entry["category"],
                    entry["qty"],
                    f"${entry['price']:.2f}",
                    f"${line_total:.2f}",
                ),
            )

    def _update_totals(self):
        total_items = sum(entry["qty"] for entry in self.cart.values())
        total_cost = sum(entry["qty"] * entry["price"] for entry in self.cart.values())
        self.total_items_var.set(f"Total Items: {total_items}")
        self.total_cost_var.set(f"Cart Total: ${total_cost:.2f}")

    # ---------------- CART FEATURES ----------------
    def add_to_cart(self):
        name = self.item_var.get().strip()
        category = self.category_var.get().strip()
        qty_text = self.qty_var.get().strip()

        # Validate name
        if not name:
            messagebox.showerror("Missing Item Name", "Please enter an item name.")
            self.item_entry.focus()
            return

        # Validate quantity
        try:
            qty = int(qty_text)
            if qty <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Invalid Quantity", "Quantity must be a whole number greater than 0.")
            self.qty_entry.focus()
            return

        # Confirm item exists in inventory
        inv_item = self.inventory.get_item(name)
        if not inv_item:
            messagebox.showerror(
                "Item Not Found",
                f"'{name}' is not in inventory.\n"
                f"Check spelling or add it to inventory in a future version.",
            )
            return

        # Category check (keeps assignment requirement aligned)
        # If user selected a different category than inventory, we normalize to inventory.
        category = inv_item.category

        # Stock check
        if qty > inv_item.quantity:
            messagebox.showerror(
                "Not Enough Stock",
                f"Only {inv_item.quantity} '{inv_item.name}' available in stock.",
            )
            return

        # Deduct from inventory immediately (simple checkout flow)
        inv_item.quantity -= qty

        # Add/update cart
        key = inv_item.name.lower()
        if key in self.cart:
            self.cart[key]["qty"] += qty
        else:
            self.cart[key] = {
                "name": inv_item.name,
                "category": category,
                "qty": qty,
                "price": inv_item.price,
            }

        # Refresh UI
        self._refresh_inventory_tree()
        self._refresh_cart_tree()
        self._update_totals()

        # Reset inputs
        self.item_var.set("")
        self.qty_var.set("1")
        self.item_entry.focus()

    def remove_selected(self):
        selected = self.cart_tree.selection()
        if not selected:
            messagebox.showinfo("Nothing Selected", "Select an item in the cart to remove.")
            return

        # Remove selected rows from cart; restore inventory stock
        for item_id in selected:
            values = self.cart_tree.item(item_id, "values")
            # values = (name, category, qty, price, line_total)
            name = values[0]
            qty = int(values[2])

            # Restore inventory
            inv_item = self.inventory.get_item(name)
            if inv_item:
                inv_item.quantity += qty

            # Remove from cart dict
            self.cart.pop(name.lower(), None)

        self._refresh_inventory_tree()
        self._refresh_cart_tree()
        self._update_totals()

    def clear_cart(self):
        if not self.cart:
            messagebox.showinfo("Cart Empty", "There is nothing to clear.")
            return

        if not messagebox.askyesno("Clear Cart", "Clear the entire cart?"):
            return

        # Restore inventory for all cart items
        for entry in self.cart.values():
            inv_item = self.inventory.get_item(entry["name"])
            if inv_item:
                inv_item.quantity += entry["qty"]

        self.cart.clear()
        self._refresh_inventory_tree()
        self._refresh_cart_tree()
        self._update_totals()

    def new_order(self):
        if self.cart:
            if not messagebox.askyesno("New Order", "Start a new order? This clears the current cart."):
                return

        # Restore inventory and reset
        for entry in self.cart.values():
            inv_item = self.inventory.get_item(entry["name"])
            if inv_item:
                inv_item.quantity += entry["qty"]

        self.cart.clear()
        self._refresh_inventory_tree()
        self._refresh_cart_tree()
        self._update_totals()

        self.item_var.set("")
        self.category_var.set(self._all_categories()[0])
        self.qty_var.set("1")
        self.item_entry.focus()


if __name__ == "__main__":
    # Console output evidence (for screenshot requirement)
    print("Launching Nosh & Nibbles Tkinter Application...")
    print(store_inventory.display_inventory_text())
    print("GUI running. Close the window or use File > Exit to quit.\n")

    app = NoshAndNibblesGUI(store_inventory)
    app.mainloop()