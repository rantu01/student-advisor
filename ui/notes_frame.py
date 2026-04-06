import tkinter as tk
from tkinter import ttk, messagebox


class NotesFrame(ttk.Frame):
    def __init__(self, parent, app, db):
        super().__init__(parent)
        self.app = app
        self.db = db

        frm = ttk.Frame(self, padding=8)
        frm.pack(fill='x')
        ttk.Label(frm, text='Student').grid(row=0, column=0)
        self.student_cmb = ttk.Combobox(frm, state='readonly')
        self.student_cmb.grid(row=0, column=1)
        ttk.Label(frm, text='Note').grid(row=1, column=0)
        self.e_note = ttk.Entry(frm, width=60)
        self.e_note.grid(row=1, column=1, columnspan=3)
        ttk.Button(frm, text='Add Note', command=self.add_note).grid(row=1, column=4, padx=6)

        self.tree = ttk.Treeview(self, columns=('date', 'note'), show='headings')
        self.tree.heading('date', text='Date')
        self.tree.heading('note', text='Note')
        self.tree.pack(fill='both', expand=True, padx=6, pady=6)

    def refresh(self):
        students = self.db.list_students()
        self.student_map = {f"{r['student_id']} - {r['name']}": r['id'] for r in students}
        self.student_cmb['values'] = list(self.student_map.keys())
        for r in self.tree.get_children():
            self.tree.delete(r)

    def add_note(self):
        key = self.student_cmb.get()
        note = self.e_note.get().strip()
        if not key or not note:
            messagebox.showerror('Error', 'Select student and enter a note')
            return
        sid = self.student_map[key]
        self.db.add_note(sid, note)
        messagebox.showinfo('Success', 'Note added')
        self.e_note.delete(0, 'end')
        self.show_notes(sid)

    def show_notes(self, sid):
        for r in self.tree.get_children():
            self.tree.delete(r)
        for row in self.db.get_notes_for_student(sid):
            self.tree.insert('', 'end', values=(row['date'], row['note']))

    def grid(self, *args, **kwargs):
        super().grid(*args, **kwargs)
        self.student_cmb.bind('<<ComboboxSelected>>', lambda e: self.show_notes(self.student_map.get(self.student_cmb.get())))
