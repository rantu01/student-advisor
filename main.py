import tkinter as tk
from tkinter import ttk, messagebox
from db import Database
from ui.login import LoginFrame
from ui.dashboard import DashboardFrame
from ui.student_register import StudentRegister
from ui.student_dashboard import StudentDashboard


class App(tk.Tk):
    def __init__(self, db):
        super().__init__()
        self.title('Offline Student Advising and Academic Progress Tracking System')
        self.geometry('900x600')
        self.db = db
        self.current_user = None

        container = ttk.Frame(self)
        container.pack(fill='both', expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        for F in (LoginFrame, DashboardFrame):
            frame = F(container, self, self.db)
            self.frames[F.__name__] = frame
            frame.grid(row=0, column=0, sticky='nsew')
        # student register and student dashboard
        sr = StudentRegister(container, self, self.db)
        self.frames['StudentRegister'] = sr
        sr.grid(row=0, column=0, sticky='nsew')
        sdb = StudentDashboard(container, self, self.db)
        self.frames['StudentDashboard'] = sdb
        sdb.grid(row=0, column=0, sticky='nsew')

        self.show_frame('LoginFrame')

    def show_frame(self, name):
        frame = self.frames.get(name)
        if frame:
            frame.tkraise()

    def login_success(self, user):
        self.current_user = user
        # route based on role
        if user.get('role') == 'student':
            sdb = self.frames.get('StudentDashboard')
            sdb.set_student(user)
            self.show_frame('StudentDashboard')
            return
        dash = self.frames.get('DashboardFrame')
        dash.set_user(user)
        self.show_frame('DashboardFrame')

    def logout(self):
        self.current_user = None
        self.show_frame('LoginFrame')


if __name__ == '__main__':
    db = Database()
    app = App(db)
    app.mainloop()
