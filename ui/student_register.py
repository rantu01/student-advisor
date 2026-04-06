import tkinter as tk
from tkinter import ttk, messagebox

class StudentRegister(ttk.Frame):
    def __init__(self, parent, app, db):
        super().__init__(parent)
        self.app = app
        self.db = db

        # --- Modern Styling ---
        self.style = ttk.Style()
        self.style.configure("Reg.TFrame", background="#f0f2f5")
        self.style.configure("RegCard.TFrame", background="#ffffff", relief="flat")
        self.style.configure("Header.TLabel", font=('Segoe UI', 18, 'bold'), background="#ffffff", foreground="#1c1e21")
        self.style.configure("Sub.TLabel", font=('Segoe UI', 9), background="#ffffff", foreground="#606770")
        
        # Primary Button Style
        self.style.configure("Register.TButton", font=('Segoe UI', 10, 'bold'), padding=8)
        # Secondary Button Style
        self.style.configure("Back.TButton", font=('Segoe UI', 9))

        self.configure(style="Reg.TFrame")

        # Center the registration card
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Main Card Container
        card = ttk.Frame(self, padding=(30, 30), style="RegCard.TFrame")
        card.grid(row=0, column=0)

        # Header Section
        ttk.Label(card, text='Create Account', style='Header.TLabel').grid(row=0, column=0, columnspan=2, pady=(0, 5))
        ttk.Label(card, text='Join the Student Advising System', style='Sub.TLabel').grid(row=1, column=0, columnspan=2, pady=(0, 20))

        # --- Input Fields Group ---
        # Helper to create consistent labels
        def create_label(text, row, col):
            lbl = ttk.Label(card, text=text, style='Sub.TLabel')
            lbl.grid(row=row, column=col, sticky='w', pady=(8, 2), padx=5)

        # Row 2: Student ID & Username
        create_label('Student ID *', 2, 0)
        self.e_id = ttk.Entry(card, font=('Segoe UI', 10))
        self.e_id.grid(row=3, column=0, sticky='ew', padx=5, pady=(0, 10))

        create_label('Username', 2, 1)
        self.e_username = ttk.Entry(card, font=('Segoe UI', 10))
        self.e_username.grid(row=3, column=1, sticky='ew', padx=5, pady=(0, 10))

        # Row 4: Full Name & Email
        create_label('Full Name *', 4, 0)
        self.e_name = ttk.Entry(card, font=('Segoe UI', 10))
        self.e_name.grid(row=5, column=0, sticky='ew', padx=5, pady=(0, 10))

        create_label('Email Address', 4, 1)
        self.e_email = ttk.Entry(card, font=('Segoe UI', 10))
        self.e_email.grid(row=5, column=1, sticky='ew', padx=5, pady=(0, 10))

        # Row 6: Department & Password
        create_label('Department', 6, 0)
        self.e_dept = ttk.Entry(card, font=('Segoe UI', 10))
        self.e_dept.grid(row=7, column=0, sticky='ew', padx=5, pady=(0, 10))

        create_label('Choose Password *', 6, 1)
        self.e_pass = ttk.Entry(card, show='•', font=('Segoe UI', 10))
        self.e_pass.grid(row=7, column=1, sticky='ew', padx=5, pady=(0, 10))

        # --- Action Buttons ---
        btn_container = ttk.Frame(card, style="RegCard.TFrame")
        btn_container.grid(row=8, column=0, columnspan=2, pady=(20, 0), sticky='ew')
        btn_container.columnconfigure(0, weight=1)

        # Main Register Button
        reg_btn = ttk.Button(btn_container, text='REGISTER NOW', style='Register.TButton', command=self.register)
        reg_btn.pack(fill='x', pady=5)

        # Back Button
        back_btn = ttk.Button(btn_container, text='← Back to Login', style='Back.TButton', 
                              command=lambda: app.show_frame('LoginFrame'))
        back_btn.pack(fill='x', pady=5)

    def register(self):
        # --- Logic remains 100% same ---
        student_id = self.e_id.get().strip()
        username = self.e_username.get().strip()
        name = self.e_name.get().strip()
        email = self.e_email.get().strip()
        dept = self.e_dept.get().strip()
        password = self.e_pass.get().strip()

        if not student_id or not name or not password:
            messagebox.showerror('Error', 'Student ID, Name and Password required')
            return

        # Create student record
        ok = self.db.add_student(student_id, name, email, dept, username=username if username else None)
        if not ok:
            messagebox.showerror('Error', 'Student ID already exists')
            return

        # Default username logic
        acct_username = username if username else student_id
        uok = self.db.create_user(acct_username, password, 'student')
        
        if not uok:
            messagebox.showerror('Error', 'Could not create user account (username may exist)')
            return

        messagebox.showinfo('Success', 'Registration complete. Use your username to login.')
        
        # Clear fields
        for entry in [self.e_id, self.e_username, self.e_name, self.e_email, self.e_dept, self.e_pass]:
            entry.delete(0, 'end')

        # Go to login
        self.app.show_frame('LoginFrame')