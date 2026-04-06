import tkinter as tk
from tkinter import ttk, messagebox


class MarksFrame(ttk.Frame):
    def __init__(self, parent, app, db):
        super().__init__(parent)
        self.app = app
        self.db = db

        frm = ttk.Frame(self, padding=8)
        frm.pack(fill='x')

        ttk.Label(frm, text='Student').grid(row=0, column=0)
        self.student_cmb = ttk.Combobox(frm, state='readonly')
        self.student_cmb.grid(row=0, column=1)
        ttk.Label(frm, text='Course').grid(row=0, column=2)
        self.course_cmb = ttk.Combobox(frm, state='readonly')
        self.course_cmb.grid(row=0, column=3)
        ttk.Label(frm, text='Marks').grid(row=1, column=0)
        self.e_marks = ttk.Entry(frm)
        self.e_marks.grid(row=1, column=1)
        ttk.Button(frm, text='Add Mark', command=self.add_mark).grid(row=1, column=2, padx=6)

        self.tree = ttk.Treeview(self, columns=('course', 'marks'), show='headings')
        self.tree.heading('course', text='Course')
        self.tree.heading('marks', text='Marks')
        self.tree.pack(fill='both', expand=True, padx=6, pady=6)
        ttk.Button(self, text='Delete Selected Mark', command=self.delete_mark).pack(pady=4)

    def refresh(self):
        # populate combos
        students = self.db.list_students()
        self.student_map = {f"{r['student_id']} - {r['name']}": r['id'] for r in students}
        self.student_cmb['values'] = list(self.student_map.keys())
        courses = self.db.list_courses()
        self.course_map = {f"{r['course_id']} - {r['name']}": r['id'] for r in courses}
        self.course_cmb['values'] = list(self.course_map.keys())
        # clear tree
        for r in self.tree.get_children():
            self.tree.delete(r)

    def add_mark(self):
        s_key = self.student_cmb.get()
        c_key = self.course_cmb.get()
        try:
            m = float(self.e_marks.get())
        except ValueError:
            messagebox.showerror('Error', 'Enter numeric marks')
            return
        if not s_key or not c_key:
            messagebox.showerror('Error', 'Select student and course')
            return
        sid = self.student_map[s_key]
        cid = self.course_map[c_key]
        self.db.add_mark(sid, cid, m)
        messagebox.showinfo('Success', 'Mark added')
        self.e_marks.delete(0, 'end')
        self.show_marks_for_student(sid)

    def show_marks_for_student(self, sid):
        for r in self.tree.get_children():
            self.tree.delete(r)
        for row in self.db.list_marks_for_student(sid):
            self.tree.insert('', 'end', iid=row['id'], values=(f"{row['course_id']} - {row['course_name']}", row['marks']))

    def delete_mark(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showerror('Error', 'Select a mark to delete')
            return
        mid = sel[0]
        if messagebox.askyesno('Confirm', 'Delete selected mark?'):
            self.db.delete_mark(mid)
            messagebox.showinfo('Deleted', 'Mark removed')
            self.refresh()

    def on_student_change(self, *args):
        key = self.student_cmb.get()
        if key:
            sid = self.student_map.get(key)
            if sid:
                self.show_marks_for_student(sid)

    def grid(self, *args, **kwargs):
        super().grid(*args, **kwargs)
        # bind combobox selection to show marks
        self.student_cmb.bind('<<ComboboxSelected>>', lambda e: self.on_student_change())

