import tkinter as tk
from tkinter import ttk, messagebox


class CourseFrame(ttk.Frame):
    def __init__(self, parent, app, db):
        super().__init__(parent)
        self.app = app
        self.db = db

        frm = ttk.Frame(self, padding=8)
        frm.pack(fill='x')
        ttk.Label(frm, text='Course ID').grid(row=0, column=0)
        self.e_cid = ttk.Entry(frm)
        self.e_cid.grid(row=0, column=1)
        ttk.Label(frm, text='Name').grid(row=0, column=2)
        self.e_name = ttk.Entry(frm)
        self.e_name.grid(row=0, column=3)
        btnf = ttk.Frame(frm)
        btnf.grid(row=1, column=0, columnspan=4, pady=6)
        ttk.Button(btnf, text='Add', command=self.add_course).pack(side='left', padx=4)
        ttk.Button(btnf, text='Update', command=self.update_course).pack(side='left', padx=4)
        ttk.Button(btnf, text='Delete', command=self.delete_course).pack(side='left', padx=4)

        self.tree = ttk.Treeview(self, columns=('cid', 'name'), show='headings')
        self.tree.heading('cid', text='Course ID')
        self.tree.heading('name', text='Name')
        self.tree.pack(fill='both', expand=True, padx=6, pady=6)
        self.tree.bind('<<TreeviewSelect>>', self.on_select)
        self.selected_db_id = None

    def add_course(self):
        cid = self.e_cid.get().strip()
        name = self.e_name.get().strip()
        if not cid or not name:
            messagebox.showerror('Error', 'Course ID and Name required')
            return
        ok = self.db.add_course(cid, name)
        if ok:
            messagebox.showinfo('Success', 'Course added')
            self.refresh()
            self.e_cid.delete(0, 'end')
            self.e_name.delete(0, 'end')
        else:
            messagebox.showerror('Error', 'Course ID must be unique')

    def update_course(self):
        if not self.selected_db_id:
            messagebox.showerror('Error', 'Select a course to update')
            return
        cid = self.e_cid.get().strip()
        name = self.e_name.get().strip()
        self.db.update_course(self.selected_db_id, cid, name)
        messagebox.showinfo('Success', 'Course updated')
        self.refresh()

    def delete_course(self):
        if not self.selected_db_id:
            messagebox.showerror('Error', 'Select a course to delete')
            return
        if messagebox.askyesno('Confirm', 'Delete selected course?'):
            self.db.delete_course(self.selected_db_id)
            messagebox.showinfo('Deleted', 'Course removed')
            self.refresh()

    def refresh(self):
        for r in self.tree.get_children():
            self.tree.delete(r)
        for row in self.db.list_courses():
            self.tree.insert('', 'end', iid=row['id'], values=(row['course_id'], row['name']))

    def on_select(self, ev):
        sel = self.tree.selection()
        if not sel:
            return
        iid = sel[0]
        row = self.db.get_course(iid)
        if row:
            self.selected_db_id = row['id']
            self.e_cid.delete(0, 'end')
            self.e_cid.insert(0, row['course_id'])
            self.e_name.delete(0, 'end')
            self.e_name.insert(0, row['name'])
