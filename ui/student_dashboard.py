import tkinter as tk
from tkinter import ttk, messagebox

class StudentDashboard(ttk.Frame):
    def __init__(self, parent, app, db):
        super().__init__(parent)
        self.app = app
        self.db = db
        self.student_db_id = None

        # --- Modern Styling ---
        self.style = ttk.Style()
        self.style.configure("Dashboard.TFrame", background="#f8f9fa")
        self.style.configure("Header.TFrame", background="#ffffff", relief="flat")
        self.style.configure("Title.TLabel", font=('Segoe UI', 16, 'bold'), background="#ffffff", foreground="#212529")
        self.style.configure("Card.TLabelframe", background="#ffffff", font=('Segoe UI', 10, 'bold'))
        self.style.configure("Card.TLabelframe.Label", foreground="#495057")
        
        # Logout Button Style
        self.style.configure("Logout.TButton", font=('Segoe UI', 9))
        
        self.configure(style="Dashboard.TFrame")

        # 1. Top Navigation Bar
        top_bar = ttk.Frame(self, style="Header.TFrame", padding=(20, 10))
        top_bar.pack(fill='x', side='top', pady=(0, 10))
        
        ttk.Label(top_bar, text='Student Dashboard', style='Title.TLabel').pack(side='left')
        ttk.Button(top_bar, text='Logout', style="Logout.TButton", command=self.app.logout).pack(side='right')

        # Main Content Container (provides margins)
        main_container = ttk.Frame(self, style="Dashboard.TFrame", padding=20)
        main_container.pack(fill='both', expand=True)

        # 2. Daily Input Form (The "Card")
        frm = ttk.LabelFrame(main_container, text=' DAILY SELF-REPORT ', padding=15, style="Card.TLabelframe")
        frm.pack(fill='x', pady=(0, 20))

        # Grid layout for the form for alignment
        input_grid = ttk.Frame(frm)
        input_grid.pack(fill='x')

        ttk.Label(input_grid, text='Current Mood', font=('Segoe UI', 9)).grid(row=0, column=0, sticky='w', padx=5, pady=5)
        self.e_mood = ttk.Entry(input_grid, font=('Segoe UI', 10))
        self.e_mood.grid(row=0, column=1, sticky='ew', padx=5, pady=5)

        ttk.Label(input_grid, text='Stress Level (1-10)', font=('Segoe UI', 9)).grid(row=0, column=2, sticky='w', padx=(20, 5), pady=5)
        self.e_stress = ttk.Entry(input_grid, font=('Segoe UI', 10), width=10)
        self.e_stress.grid(row=0, column=3, sticky='w', padx=5, pady=5)

        ttk.Label(input_grid, text='Notes / Thoughts', font=('Segoe UI', 9)).grid(row=1, column=0, sticky='w', padx=5, pady=5)
        self.e_notes = ttk.Entry(input_grid, font=('Segoe UI', 10))
        self.e_notes.grid(row=1, column=1, columnspan=3, sticky='ew', padx=5, pady=5)

        # Submit button centered below inputs
        ttk.Button(frm, text='Submit Entry', command=self.submit_daily).pack(pady=(10, 0))

        input_grid.columnconfigure(1, weight=3)
        input_grid.columnconfigure(3, weight=1)

        # 3. Bottom Section: Split between History and Analysis
        bottom_row = ttk.Frame(main_container, style="Dashboard.TFrame")
        bottom_row.pack(fill='both', expand=True)

        # History Table (Left side)
        table_frame = ttk.LabelFrame(bottom_row, text=' RECENT ACTIVITY ', padding=10, style="Card.TLabelframe")
        table_frame.pack(side='left', fill='both', expand=True, padx=(0, 10))

        # Scrollbar for the treeview
        tree_scroll = ttk.Scrollbar(table_frame)
        tree_scroll.pack(side='right', fill='y')

        # include hidden id column so we can edit/delete specific records
        self.tree = ttk.Treeview(table_frame, columns=('id', 'date', 'mood', 'stress', 'notes'), 
                                 show='headings', height=8, yscrollcommand=tree_scroll.set)
        
        # configure columns (id is hidden)
        self.tree.heading('date', text='DATE')
        self.tree.column('date', width=120)
        self.tree.heading('mood', text='MOOD')
        self.tree.column('mood', width=100)
        self.tree.heading('stress', text='STRESS')
        self.tree.column('stress', width=80)
        self.tree.heading('notes', text='NOTES')
        self.tree.column('notes', width=250)
        # hide id column by setting width to 0 and stretch False
        self.tree.column('id', width=0, stretch=False)
        
        self.tree.pack(fill='both', expand=True)
        tree_scroll.config(command=self.tree.yview)

        # Edit / Delete buttons for selected entry
        btn_row = ttk.Frame(table_frame)
        btn_row.pack(fill='x', pady=(8, 0))
        ttk.Button(btn_row, text='Edit Selected', command=self.edit_selected).pack(side='left', padx=4)
        ttk.Button(btn_row, text='Delete Selected', command=self.delete_selected).pack(side='left', padx=4)
        # double-click to edit
        self.tree.bind('<Double-1>', lambda e: self.edit_selected())

        # Analysis Box (Right side)
        # Fixed: width is set here and pack_propagate(False) keeps it steady
        analysis_frame = ttk.LabelFrame(bottom_row, text=' INSIGHTS & METRICS ', padding=10, style="Card.TLabelframe", width=280)
        analysis_frame.pack(side='right', fill='both', padx=(10, 0))
        analysis_frame.pack_propagate(False) 

        self.analysis = tk.Text(analysis_frame, height=10, width=30, font=('Consolas', 10), 
                                relief='flat', bg="#fdfdfe", padx=10, pady=10)
        self.analysis.pack(fill='both', expand=True)

    # --- FUNCTIONALITY (Maintained 100%) ---
    def set_student(self, user):
        row = self.db.get_student_by_username(user['username'])
        if not row:
            messagebox.showerror('Error', 'Student record not found')
            self.app.logout()
            return
        self.student_db_id = row['id']
        self.refresh()

    def refresh(self):
        for r in self.tree.get_children():
            self.tree.delete(r)
        if not self.student_db_id:
            return
        rows = self.db.list_daily_inputs_for_student(self.student_db_id)
        for row in rows:
            # include id as first value (hidden) so we can reference the DB record
            self.tree.insert('', 'end', values=(row['id'], row['date'], row['mood'], row['stress_level'], row['notes']))
        self.do_analysis(rows)

    def submit_daily(self):
        if not self.student_db_id:
            messagebox.showerror('Error', 'Student not set')
            return
        mood = self.e_mood.get().strip()
        try:
            stress = int(self.e_stress.get().strip())
        except Exception:
            messagebox.showerror('Error', 'Stress must be an integer 1-10')
            return
        notes = self.e_notes.get().strip()
        self.db.add_daily_input(self.student_db_id, mood, stress, notes)
        messagebox.showinfo('Saved', 'Daily input saved')
        self.e_mood.delete(0, 'end')
        self.e_stress.delete(0, 'end')
        self.e_notes.delete(0, 'end')
        self.refresh()

    def do_analysis(self, rows):
        if not rows:
            self.analysis.delete('1.0', 'end')
            self.analysis.insert('end', 'No daily inputs yet.')
            return
        stresses = [r['stress_level'] for r in rows]
        avg = sum(stresses) / len(stresses)
        mood_counts = {}
        for r in rows:
            mood_counts[r['mood']] = mood_counts.get(r['mood'], 0) + 1
        
        self.analysis.delete('1.0', 'end')
        self.analysis.insert('end', f'--- SUMMARY ---\n\n')
        self.analysis.insert('end', f'Average Stress: {avg:.2f}\n\n')
        self.analysis.insert('end', 'Mood Frequency:\n')
        for m, c in mood_counts.items():
            self.analysis.insert('end', f' • {m.capitalize()}: {c}\n')

    def _get_selected_input(self):
        sel = self.tree.selection()
        if not sel:
            return None
        vals = self.tree.item(sel[0])['values']
        if not vals:
            return None
        # values: id, date, mood, stress, notes
        return {'id': vals[0], 'date': vals[1], 'mood': vals[2], 'stress': vals[3], 'notes': vals[4]}

    def edit_selected(self):
        rec = self._get_selected_input()
        if not rec:
            messagebox.showwarning('Select', 'Please select an entry to edit')
            return
        dlg = tk.Toplevel(self)
        dlg.title('Edit Entry')
        dlg.transient(self)
        dlg.grab_set()

        ttk.Label(dlg, text='Mood').grid(row=0, column=0, padx=8, pady=6, sticky='w')
        e_mood = ttk.Entry(dlg)
        e_mood.grid(row=0, column=1, padx=8, pady=6)
        e_mood.insert(0, rec['mood'])

        ttk.Label(dlg, text='Stress (1-10)').grid(row=1, column=0, padx=8, pady=6, sticky='w')
        e_stress = ttk.Entry(dlg, width=6)
        e_stress.grid(row=1, column=1, padx=8, pady=6, sticky='w')
        e_stress.insert(0, str(rec['stress']))

        ttk.Label(dlg, text='Notes').grid(row=2, column=0, padx=8, pady=6, sticky='nw')
        e_notes = tk.Text(dlg, width=40, height=6)
        e_notes.grid(row=2, column=1, padx=8, pady=6)
        e_notes.insert('1.0', rec['notes'])

        def save():
            mood = e_mood.get().strip()
            try:
                stress = int(e_stress.get().strip())
            except Exception:
                messagebox.showerror('Error', 'Stress must be an integer')
                return
            notes = e_notes.get('1.0', 'end').strip()
            self.db.update_daily_input(rec['id'], mood, stress, notes)
            messagebox.showinfo('Saved', 'Entry updated')
            dlg.destroy()
            self.refresh()

        ttk.Button(dlg, text='Save', command=save).grid(row=3, column=0, columnspan=2, pady=8)

    def delete_selected(self):
        rec = self._get_selected_input()
        if not rec:
            messagebox.showwarning('Select', 'Please select an entry to delete')
            return
        if not messagebox.askyesno('Confirm', 'Delete selected entry?'):
            return
        self.db.delete_daily_input(rec['id'])
        messagebox.showinfo('Deleted', 'Entry deleted')
        self.refresh()