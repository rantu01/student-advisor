import tkinter as tk
from tkinter import ttk, messagebox

class LoginFrame(ttk.Frame):
    def __init__(self, parent, app, db):
        super().__init__(parent)
        self.app = app
        self.db = db

        # --- Professional Styling ---
        self.style = ttk.Style()
        self.style.configure("Login.TFrame", background="#f0f2f5")  # Soft gray background
        self.style.configure("Card.TFrame", background="#ffffff", relief="flat")
        self.style.configure("Header.TLabel", font=('Segoe UI', 22, 'bold'), background="#ffffff", foreground="#1c1e21")
        self.style.configure("Sub.TLabel", font=('Segoe UI', 10), background="#ffffff", foreground="#606770")
        
        # Action Button Style
        self.style.configure("Action.TButton", font=('Segoe UI', 10, 'bold'), padding=10)
        self.style.map("Action.TButton", foreground=[('active', '#ffffff')], background=[('active', '#0056b3')])

        self.configure(style="Login.TFrame")

        # Center everything in the middle of the screen
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # The "Card" container
        card = ttk.Frame(self, padding=(30, 40), style="Card.TFrame")
        card.grid(row=0, column=0)

        # Header Section
        ttk.Label(card, text='Welcome Back', style='Header.TLabel').grid(row=0, column=0, columnspan=2, pady=(0, 5))
        ttk.Label(card, text='Login to manage your account', style='Sub.TLabel').grid(row=1, column=0, columnspan=2, pady=(0, 25))

        # Input Fields
        ttk.Label(card, text='Username', style='Sub.TLabel').grid(row=2, column=0, sticky='w', pady=(10, 2))
        self.username = ttk.Entry(card, font=('Segoe UI', 11))
        self.username.grid(row=3, column=0, columnspan=2, sticky='ew', pady=(0, 10), ipady=5)

        ttk.Label(card, text='Password', style='Sub.TLabel').grid(row=4, column=0, sticky='w', pady=(10, 2))
        self.password = ttk.Entry(card, show='•', font=('Segoe UI', 11))
        self.password.grid(row=5, column=0, columnspan=2, sticky='ew', pady=(0, 20), ipady=5)

        # Login Button
        btn = ttk.Button(card, text='LOG IN', style='Action.TButton', command=self.try_login)
        btn.grid(row=6, column=0, columnspan=2, sticky='ew', pady=(10, 5))

        # Separator Line (Visual Only)
        ttk.Separator(card, orient='horizontal').grid(row=7, column=0, columnspan=2, sticky='ew', pady=15)

        # Student self-register
        reg_btn = ttk.Button(card, text='Create Student Account', command=lambda: app.show_frame('StudentRegister'))
        reg_btn.grid(row=8, column=0, columnspan=2, sticky='ew')

        # Allow entry boxes to expand within the card
        card.columnconfigure(0, weight=1)

    def try_login(self):
        # Functionality remains 100% identical
        u = self.username.get().strip()
        p = self.password.get().strip()
        if not u or not p:
            messagebox.showerror('Error', 'Please enter username and password')
            return
        user = self.db.verify_user(u, p)
        if user:
            messagebox.showinfo('Success', f"Welcome {user['username']}")
            self.username.delete(0, 'end')
            self.password.delete(0, 'end')
            self.app.login_success(user)
        else:
            messagebox.showerror('Error', 'Invalid credentials')