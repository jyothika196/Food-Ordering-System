import tkinter as tk
from tkinter import messagebox, ttk
import mysql.connector
from PIL import Image, ImageTk
import os

# --- DATABASE CONNECTION ---
def get_db_connection():
    try:
        return mysql.connector.connect(
            host="localhost", user="root", password="jyothika", database="food_db"
        )
    except mysql.connector.Error as err:
        messagebox.showerror("Database Error", f"Cannot connect to MySQL: {err}")
        return None

class CulinariaApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Culinaria | Elite Dining Experience")
        self.root.geometry("1100x750")
        self.root.configure(bg="#ffffff")
        
        self.current_user_id = None
        self.current_username = ""
        self.cart = {}  # Format: {"Item Name": {"price": 100, "qty": 1}}
        self.img_cache = {} 
        self.base_dir = os.path.dirname(__file__)

        self.login_page()

    def clear(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def load_img(self, filename, w, h):
        path = os.path.join(self.base_dir, filename)
        try:
            if os.path.exists(path):
                img = Image.open(path).resize((w, h), Image.Resampling.LANCZOS)
                tk_img = ImageTk.PhotoImage(img)
                self.img_cache[filename] = tk_img 
                return tk_img
            return None
        except: return None

    # --- PLACEHOLDER & MASKING LOGIC ---
    def handle_focus_in(self, entry, text):
        if entry.get() == text:
            entry.delete(0, tk.END)
            entry.config(fg="black")
            if text == "Password":
                entry.config(show="*")

    def handle_focus_out(self, entry, text):
        if entry.get() == "":
            if text == "Password":
                entry.config(show="")
            entry.insert(0, text)
            entry.config(fg="gray")

    # --- SCREEN 1: LOGIN ---
    def login_page(self):
        self.clear()
        self.cart = {} 
        
        left = tk.Frame(self.root, width=550, height=750, bg="#1a1a1a")
        left.pack(side="left", fill="both")
        bg_img = self.load_img("burger_side.jpg", 550, 750)
        if bg_img: tk.Label(left, image=bg_img, bd=0).pack(fill="both", expand=True)

        right = tk.Frame(self.root, bg="white")
        right.pack(side="right", fill="both", expand=True)
        container = tk.Frame(right, bg="white")
        container.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(container, text="Culinaria", font=("Garamond", 45, "bold"), bg="white", fg="#1a1a1a").pack(pady=20)
        
        self.u_ent = tk.Entry(container, font=("Arial", 14), width=28, fg="gray", highlightthickness=1, bd=0, highlightbackground="#ddd")
        self.u_ent.insert(0, "Username")
        self.u_ent.bind("<FocusIn>", lambda e: self.handle_focus_in(self.u_ent, "Username"))
        self.u_ent.bind("<FocusOut>", lambda e: self.handle_focus_out(self.u_ent, "Username"))
        self.u_ent.pack(pady=10, ipady=12)

        self.p_ent = tk.Entry(container, font=("Arial", 14), width=28, fg="gray", highlightthickness=1, bd=0, highlightbackground="#ddd")
        self.p_ent.insert(0, "Password")
        self.p_ent.bind("<FocusIn>", lambda e: self.handle_focus_in(self.p_ent, "Password"))
        self.p_ent.bind("<FocusOut>", lambda e: self.handle_focus_out(self.p_ent, "Password"))
        self.p_ent.pack(pady=10, ipady=12)

        tk.Button(container, text="SIGN IN", bg="#1a1a1a", fg="white", font=("Arial", 11, "bold"), width=34, height=2, command=self.auth_logic).pack(pady=30)

    def auth_logic(self):
        u, p = self.u_ent.get(), self.p_ent.get()
        if u == "Username" or p == "Password":
            messagebox.showwarning("Login", "Please enter credentials.")
            return

        db = get_db_connection()
        if db:
            cursor = db.cursor()
            cursor.execute("SELECT user_id FROM users WHERE username=%s AND password=%s", (u, p))
            res = cursor.fetchone()
            if res:
                self.current_user_id, self.current_username = res[0], u
                self.dashboard_page()
            else: messagebox.showwarning("Error", "Invalid Credentials")
            db.close()

    # --- SCREEN 2: DASHBOARD ---
    def dashboard_page(self):
        self.clear()
        nav = tk.Frame(self.root, bg="#1a1a1a", height=80)
        nav.pack(fill="x")
        
        tk.Label(nav, text=f"Welcome, {self.current_username}", fg="#d4af37", bg="#1a1a1a", font=("Arial", 12, "bold")).pack(side="left", padx=20)
        
        cart_count = sum(item['qty'] for item in self.cart.values())
        tk.Button(nav, text=f"🛒 Cart ({cart_count})", bg="#d4af37", font=("Arial", 10, "bold"), command=self.show_final_bill).pack(side="right", padx=10, pady=20)
        tk.Button(nav, text="Logout", bg="#1a1a1a", fg="#ff4d4d", font=("Arial", 10, "bold"), bd=0, command=self.login_page).pack(side="right", padx=10)
        
        body = tk.Frame(self.root, bg="#f9f9f9")
        body.pack(fill="both", expand=True, padx=50, pady=20)
        tk.Label(body, text="Curated Establishments", font=("Garamond", 26, "bold"), bg="#f9f9f9").pack(anchor="w", pady=10)

        table_frame = tk.Frame(body)
        table_frame.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(table_frame, columns=("R", "C"), show="headings", height=10)
        self.tree.heading("R", text="ESTABLISHMENT"); self.tree.heading("C", text="CUISINE")
        self.tree.pack(side="left", fill="both", expand=True)

        db = get_db_connection()
        if db:
            cursor = db.cursor()
            cursor.execute("SELECT name, cuisine FROM restaurants")
            for row in cursor.fetchall(): self.tree.insert("", "end", values=row)
            db.close()

        tk.Button(body, text="EXPLORE MENU", bg="#d4af37", font=("Arial", 12, "bold"), width=25, height=2, command=self.menu_popup).pack(pady=20)

    # --- SCREEN 3: MENU (WITH +/- QUANTITY) ---
    def menu_popup(self):
        selected = self.tree.selection()
        if not selected: return
        res_name = self.tree.item(selected)['values'][0]
        
        self.menu_win = tk.Toplevel(self.root)
        self.menu_win.title(f"Menu | {res_name}")
        self.menu_win.geometry("700x800")
        self.menu_win.configure(bg="white")
        self.menu_win.grab_set()

        header = tk.Frame(self.menu_win, bg="#1a1a1a", pady=15)
        header.pack(fill="x")
        tk.Button(header, text="← BACK", bg="#333", fg="white", bd=0, command=self.back_to_dash).pack(side="left", padx=15)
        tk.Label(header, text=res_name.upper(), font=("Garamond", 20, "bold"), bg="#1a1a1a", fg="#d4af37").pack(side="left", expand=True)

        self.menu_cart_lbl = tk.Label(self.menu_win, text=f"Total items in cart: {sum(i['qty'] for i in self.cart.values())}", bg="white", pady=10)
        self.menu_cart_lbl.pack()

        item_container = tk.Frame(self.menu_win, bg="white")
        item_container.pack(fill="both", expand=True, padx=40)

        db = get_db_connection()
        if db:
            cursor = db.cursor()
            cursor.execute("SELECT m.item_name, m.price FROM menu_items m JOIN restaurants r ON m.restaurant_id = r.restaurant_id WHERE r.name = %s", (res_name,))
            for name, price in cursor.fetchall():
                f = tk.Frame(item_container, bg="white", pady=10)
                f.pack(fill="x")
                tk.Label(f, text=name, font=("Arial", 12), bg="white", width=25, anchor="w").pack(side="left")
                tk.Label(f, text=f"₹{price}", font=("Arial", 12, "bold"), bg="white", fg="green", width=10).pack(side="left")
                
                # +/- Controller
                btn_f = tk.Frame(f, bg="white")
                btn_f.pack(side="right")
                tk.Button(btn_f, text="-", width=3, command=lambda n=name, p=price: self.update_qty(n, p, -1)).pack(side="left")
                
                qty = self.cart.get(name, {}).get('qty', 0)
                lbl = tk.Label(btn_f, text=str(qty), font=("Arial", 10, "bold"), bg="white", width=4)
                lbl.pack(side="left")
                setattr(self, f"qty_lbl_{name.replace(' ', '_')}", lbl)
                
                tk.Button(btn_f, text="+", width=3, command=lambda n=name, p=price: self.update_qty(n, p, 1)).pack(side="left")
                tk.Frame(item_container, height=1, bg="#eee").pack(fill="x")
            db.close()

        tk.Button(self.menu_win, text="VIEW BILL & CHECKOUT", bg="#d4af37", font=("Arial", 12, "bold"), height=2, command=self.show_final_bill).pack(pady=20, fill="x", padx=100)

    def back_to_dash(self):
        self.menu_win.destroy()
        self.dashboard_page()

    def update_qty(self, name, price, delta):
        if name not in self.cart:
            if delta > 0: self.cart[name] = {'price': float(price), 'qty': delta}
        else:
            self.cart[name]['qty'] += delta
            if self.cart[name]['qty'] <= 0: del self.cart[name]

        new_qty = self.cart.get(name, {}).get('qty', 0)
        try:
            lbl = getattr(self, f"qty_lbl_{name.replace(' ', '_')}")
            lbl.config(text=str(new_qty))
        except: pass
        self.menu_cart_lbl.config(text=f"Total items in cart: {sum(i['qty'] for i in self.cart.values())}")

    # --- SCREEN 4: THE BILL & SQL UPDATE ---
    def show_final_bill(self):
        if not self.cart:
            messagebox.showwarning("Empty", "Your cart is empty!")
            return

        bill_win = tk.Toplevel(self.root)
        bill_win.title("Final Invoice")
        bill_win.geometry("450x650")
        bill_win.configure(bg="white")
        bill_win.grab_set()

        tk.Label(bill_win, text="CULINARIA FINAL BILL", font=("Courier", 18, "bold"), bg="white", pady=20).pack()
        
        bill_text = "ITEM                 QTY      PRICE\n"
        bill_text += "------------------------------------\n"
        subtotal = 0
        total_qty = 0
        for name, data in self.cart.items():
            line_total = data['price'] * data['qty']
            bill_text += f"{name[:15]:<15}  x{data['qty']:<3}  ₹{line_total:>8.2f}\n"
            subtotal += line_total
            total_qty += data['qty']
        
        gst = subtotal * 0.05
        total_amt = subtotal + gst + 20
        
        bill_text += "------------------------------------\n"
        bill_text += f"SUBTOTAL:             ₹{subtotal:>10.2f}\n"
        bill_text += f"GST (5%):             ₹{gst:>10.2f}\n"
        bill_text += f"SERVICE FEE:          ₹20.00\n"
        bill_text += "------------------------------------\n"
        bill_text += f"GRAND TOTAL:          ₹{total_amt:>10.2f}\n"
        bill_text += "------------------------------------"

        tk.Label(bill_win, text=bill_text, font=("Courier", 11), bg="white", justify="left").pack(pady=10)

        def finalize():
            db = get_db_connection()
            if db:
                try:
                    cursor = db.cursor()
                    # Updated query to handle your SQL table structure
                    query = "INSERT INTO orders (user_id, order_quantity, total_amount) VALUES (%s, %s, %s)"
                    values = (self.current_user_id, total_qty, float(total_amt))
                    
                    cursor.execute(query, values)
                    db.commit() 
                except mysql.connector.Error as err:
                    messagebox.showerror("Database Error", f"SQL Error: {err}")
                finally:
                    cursor.close()
                    db.close()
            
            bill_win.destroy()
            if hasattr(self, 'menu_win'): self.menu_win.destroy()
            self.cart = {}
            
            self.show_post_order_popup()

        tk.Button(bill_win, text="PAY NOW", bg="black", fg="#d4af37", font=("Arial", 12, "bold"), height=2, command=finalize).pack(pady=20)

    # --- CUSTOM POST-ORDER POPUP ---
    def show_post_order_popup(self):
        pop = tk.Toplevel(self.root)
        pop.title("Order Confirmed")
        pop.geometry("400x250")
        pop.configure(bg="white")
        pop.grab_set()

        tk.Label(pop, text="🎉", font=("Arial", 30), bg="white").pack(pady=(20, 5))
        tk.Label(pop, text="Order Placed Successfully!", font=("Arial", 14, "bold"), bg="white").pack()
        tk.Label(pop, text="Your SQL table has been updated.", font=("Arial", 10), bg="white", fg="gray").pack(pady=10)

        btn_frame = tk.Frame(pop, bg="white")
        btn_frame.pack(pady=20)

        tk.Button(btn_frame, text="CONTINUE SHOPPING", bg="#1a1a1a", fg="white", font=("Arial", 9, "bold"), padx=15, pady=8, command=lambda: [pop.destroy(), self.dashboard_page()]).pack(side="left", padx=10)
        tk.Button(btn_frame, text="LOGOUT", bg="#ff4d4d", fg="white", font=("Arial", 9, "bold"), padx=15, pady=8, command=lambda: [pop.destroy(), self.login_page()]).pack(side="left", padx=10)

if __name__ == "__main__":
    root = tk.Tk()
    app = CulinariaApp(root)
    root.mainloop()
