import tkinter as tk
from tkinter import ttk, messagebox


class ReportFrame(ttk.Frame):
    def __init__(self, parent, app, db):
        super().__init__(parent)
        self.app = app
        self.db = db

        frm = ttk.Frame(self, padding=8)
        frm.pack(fill='x')
        ttk.Label(frm, text='Student').grid(row=0, column=0)
        self.student_cmb = ttk.Combobox(frm, state='readonly')
        self.student_cmb.grid(row=0, column=1)
        ttk.Button(frm, text='Show Report', command=self.show_report).grid(row=0, column=2, padx=6)

        self.txt = tk.Text(self, wrap='word')
        self.txt.pack(fill='both', expand=True, padx=6, pady=6)

    def refresh(self):
        students = self.db.list_students()
        self.student_map = {f"{r['student_id']} - {r['name']}": r['id'] for r in students}
        self.student_cmb['values'] = list(self.student_map.keys())
        self.txt.delete('1.0', 'end')

    def show_report(self):
        key = self.student_cmb.get()
        if not key:
            messagebox.showerror('Error', 'Select a student')
            return
        sid = self.student_map[key]
        rpt = self.db.get_progress_report(sid)
        self.txt.delete('1.0', 'end')
        self.txt.insert('end', f"Progress Report for {key}\n")
        self.txt.insert('end', '-'*60 + '\n')
        marks = rpt['marks']
        if marks:
            for m in marks:
                self.txt.insert('end', f"{m['course_id']} - {m['course_name']}: {m['marks']}\n")
            self.txt.insert('end', f"Average: {rpt['average']:.2f}\n")
        else:
            self.txt.insert('end', 'No marks recorded\n')
        self.txt.insert('end', '\nAdvisor Notes:\n')
        for n in rpt['notes']:
            self.txt.insert('end', f"{n['date']}: {n['note']}\n")
