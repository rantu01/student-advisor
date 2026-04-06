import tkinter as tk
from tkinter import ttk, messagebox


class StudentFrame(ttk.Frame):
    def __init__(self, parent, app, db):
        super().__init__(parent)
        self.app = app
        self.db = db

        top = ttk.Frame(self)
        top.pack(fill='x')

        frm = ttk.Frame(top, padding=6)
        frm.pack(fill='x')
        ttk.Label(frm, text='Student ID').grid(row=0, column=0)
        self.e_id = ttk.Entry(frm)
        self.e_id.grid(row=0, column=1)
        ttk.Label(frm, text='Name').grid(row=0, column=2)
        self.e_name = ttk.Entry(frm)
        self.e_name.grid(row=0, column=3)
        ttk.Label(frm, text='Username').grid(row=0, column=4)
        self.e_username = ttk.Entry(frm)
        self.e_username.grid(row=0, column=5)
        ttk.Label(frm, text='Email').grid(row=1, column=0)
        self.e_email = ttk.Entry(frm)
        self.e_email.grid(row=1, column=1)
        ttk.Label(frm, text='Department').grid(row=1, column=2)
        self.e_dept = ttk.Entry(frm)
        self.e_dept.grid(row=1, column=3)
        ttk.Label(frm, text='Password (set/edit)').grid(row=1, column=4)
        self.e_password = ttk.Entry(frm, show='*')
        self.e_password.grid(row=1, column=5)

        btn_frame = ttk.Frame(frm)
        btn_frame.grid(row=2, column=0, columnspan=4, pady=6)
        ttk.Button(btn_frame, text='Add', command=self.add_student).pack(side='left', padx=4)
        ttk.Button(btn_frame, text='Update', command=self.update_student).pack(side='left', padx=4)
        ttk.Button(btn_frame, text='Delete', command=self.delete_student).pack(side='left', padx=4)

        searchfrm = ttk.Frame(self, padding=6)
        searchfrm.pack(fill='x')
        ttk.Label(searchfrm, text='Search').pack(side='left')
        self.search_var = tk.StringVar()
        ttk.Entry(searchfrm, textvariable=self.search_var).pack(side='left', padx=6)
        ttk.Button(searchfrm, text='Go', command=self.search).pack(side='left')
        ttk.Button(searchfrm, text='Refresh', command=self.refresh).pack(side='left', padx=6)

        # list
        self.tree = ttk.Treeview(self, columns=('sid', 'name', 'email', 'dept'), show='headings')
        for c, t in [('sid', 'Student ID'), ('name', 'Name'), ('email', 'Email'), ('dept', 'Department')]:
            self.tree.heading(c, text=t)
            self.tree.column(c, width=150)
        self.tree.pack(fill='both', expand=True, padx=6, pady=6)
        self.tree.bind('<<TreeviewSelect>>', self.on_select)

        self.selected_db_id = None

    def add_student(self):
        sid = self.e_id.get().strip()
        name = self.e_name.get().strip()
        email = self.e_email.get().strip()
        dept = self.e_dept.get().strip()
        username = self.e_username.get().strip()
        password = self.e_password.get().strip()
        if not sid or not name:
            messagebox.showerror('Error', 'Student ID and Name are required')
            return
        # if a username is provided, require a password to create user account
        if username and not password:
            messagebox.showerror('Error', 'Provide a password to create user account for the username')
            return
        # create student record first
        ok = self.db.add_student(sid, name, email, dept, username=username if username else None)
        if ok:
            messagebox.showinfo('Success', 'Student added')
            self.clear_inputs()
            self.refresh()
        else:
            messagebox.showerror('Error', 'Student ID must be unique')
            return
        # Now create associated user account if username supplied
        if username:
            uok = self.db.create_user(username, password, 'student')
            if not uok:
                # cleanup created student
                row = self.db.get_student_by_student_id(sid)
                if row:
                    self.db.delete_student(row['id'])
                messagebox.showerror('Error', 'Could not create user account (username may exist). Student creation rolled back.')
                return

    def update_student(self):
        if not self.selected_db_id:
            messagebox.showerror('Error', 'Select a student to update')
            return
        sid = self.e_id.get().strip()
        name = self.e_name.get().strip()
        email = self.e_email.get().strip()
        dept = self.e_dept.get().strip()
        username = self.e_username.get().strip()
        password = self.e_password.get().strip()
        # fetch current student to detect username change
        cur = self.db.get_student(self.selected_db_id)
        old_username = cur['username'] if cur and 'username' in cur.keys() else None
        # update student record (including username)
        self.db.update_student(self.selected_db_id, sid, name, email, dept, username=username if username else None)
        # handle user account changes
        if old_username and username and old_username != username:
            ok = self.db.update_user_credentials(old_username, new_username=username)
            if not ok:
                messagebox.showerror('Error', 'Could not change username (target username may exist)')
        elif (not old_username) and username:
            # create new user
            if not password:
                messagebox.showwarning('Warning', 'Set a password to create the new user account')
            else:
                self.db.create_user(username, password, 'student')
        # if password provided, update it
        if username and password:
            self.db.update_user_credentials(username, new_password=password)
        messagebox.showinfo('Success', 'Student updated')
        self.refresh()

    def delete_student(self):
        if not self.selected_db_id:
            messagebox.showerror('Error', 'Select a student to delete')
            return
        if messagebox.askyesno('Confirm', 'Delete selected student?'):
            self.db.delete_student(self.selected_db_id)
            messagebox.showinfo('Deleted', 'Student removed')
            self.clear_inputs()
            self.refresh()

    def clear_inputs(self):
        self.e_id.delete(0, 'end')
        self.e_name.delete(0, 'end')
        self.e_email.delete(0, 'end')
        self.e_dept.delete(0, 'end')
        self.e_username.delete(0, 'end')
        self.e_password.delete(0, 'end')
        self.selected_db_id = None

    def search(self):
        q = self.search_var.get().strip()
        rows = self.db.search_students(q) if q else self.db.list_students()
        self.populate(rows)

    def refresh(self):
        rows = self.db.list_students()
        self.populate(rows)

    def populate(self, rows):
        for r in self.tree.get_children():
            self.tree.delete(r)
        for r in rows:
            self.tree.insert('', 'end', iid=r['id'], values=(r['student_id'], r['name'], r['email'], r['department']))

    def on_select(self, ev):
        sel = self.tree.selection()
        if not sel:
            return
        iid = sel[0]
        row = self.db.get_student(iid)
        if row:
            self.selected_db_id = row['id']
            self.e_id.delete(0, 'end')
            self.e_id.insert(0, row['student_id'])
            self.e_name.delete(0, 'end')
            self.e_name.insert(0, row['name'])
            self.e_email.delete(0, 'end')
            self.e_email.insert(0, row['email'])
            self.e_dept.delete(0, 'end')
            self.e_dept.insert(0, row['department'])
            # populate username if present
            try:
                uname = row['username']
            except Exception:
                uname = None
            self.e_username.delete(0, 'end')
            if uname:
                self.e_username.insert(0, uname)
            else:
                self.e_username.insert(0, '')
            self.e_password.delete(0, 'end')
