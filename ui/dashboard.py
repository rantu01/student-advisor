import tkinter as tk
from tkinter import ttk, messagebox
from ui.student_frame import StudentFrame
from ui.course_frame import CourseFrame
from ui.marks_frame import MarksFrame
from ui.notes_frame import NotesFrame
from ui.report_frame import ReportFrame


class DashboardFrame(ttk.Frame):
    def __init__(self, parent, app, db):
        super().__init__(parent)
        self.app = app
        self.db = db
        self.user = None

        # --- Modern Styling ---
        self.style = ttk.Style()
        
        # Sidebar Colors (Dark Professional Theme)
        self.style.configure("Sidebar.TFrame", background="#2c3e50")
        self.style.configure("Sidebar.TLabel", background="#2c3e50", foreground="#ecf0f1", font=('Segoe UI', 14, 'bold'))
        
        # Navigation Button Style
        self.style.configure("Nav.TButton", font=('Segoe UI', 10), padding=10)
        self.style.map("Nav.TButton",
            background=[('active', '#34495e')],
            foreground=[('active', '#ffffff')]
        )

        # Content Area Style
        self.style.configure("Content.TFrame", background="#f4f7f6")

        # --- Layout ---
        # 1. Left Sidebar
        self.left = ttk.Frame(self, width=220, style="Sidebar.TFrame")
        self.left.pack(side='left', fill='y')
        self.left.pack_propagate(False) # Maintains the fixed width

        # Sidebar Header / Logo area
        ttk.Label(self.left, text='SYSTEM MENU', style='Sidebar.TLabel').pack(pady=(30, 20), padx=20)
        
        # Horizontal Divider
        ttk.Separator(self.left, orient='horizontal').pack(fill='x', padx=20, pady=(0, 20))

        # 2. Main Container (The Workspace)
        self.container = ttk.Frame(self, style="Content.TFrame", padding=20)
        self.container.pack(side='right', fill='both', expand=True)

        # --- Navigation Buttons ---
        # Using a list to easily create buttons with consistent styling
        nav_items = [
            ('Students', 'StudentFrame'),
            ('Courses', 'CourseFrame'),
            ('Marks', 'MarksFrame'),
            ('Advisor Notes', 'NotesFrame'),
            ('Progress Report', 'ReportFrame'),
        ]

        for text, frame_name in nav_items:
            btn = ttk.Button(
                self.left, 
                text=f"  {text}", 
                style="Nav.TButton",
                command=lambda n=frame_name: self.show_frame(n)
            )
            btn.pack(fill='x', padx=10, pady=2)

        # Logout Button (at the bottom)
        logout_container = ttk.Frame(self.left, style="Sidebar.TFrame")
        logout_container.pack(side='bottom', fill='x', pady=20)
        
        ttk.Separator(logout_container, orient='horizontal').pack(fill='x', padx=20, pady=10)
        ttk.Button(
            logout_container, 
            text='Logout', 
            command=self.logout, 
            style="Nav.TButton"
        ).pack(fill='x', padx=10)

        # --- Content Management ---
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        for F in (StudentFrame, CourseFrame, MarksFrame, NotesFrame, ReportFrame):
            frame = F(self.container, app, db)
            self.frames[F.__name__] = frame
            frame.grid(row=0, column=0, sticky='nsew')

        self.show_frame('StudentFrame')

    def set_user(self, user):
        self.user = user
        # Functional hook remains untouched

    def show_frame(self, name):
        f = self.frames.get(name)
        if f:
            f.refresh()
            f.tkraise()

    def logout(self):
        # Professional confirmation dialog remains
        if messagebox.askyesno('Logout', 'Are you sure you want to logout?'):
            self.app.logout()