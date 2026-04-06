# Student Advising System

A lightweight Tkinter-based student advising app for tracking marks, advisor notes, and daily student self-reports (mood, stress, notes).

**Prerequisites**
- Python 3.10+ installed
- Git (optional)

**Setup (Windows)**
1. Open a terminal in the project root (where `main.py` is).
2. Create a virtual environment:

```powershell
python -m venv .venv
```

3. Activate the virtual environment:

PowerShell:
```powershell
.\.venv\Scripts\Activate.ps1
```
Command Prompt:
```cmd
.venv\Scripts\activate
```

4. Install dependencies:

```powershell
pip install -r requirements.txt
```

**Run the application**

```powershell
python main.py
```

The SQLite database `students.db` will be created automatically in the project folder on first run.

**Default users**
- `admin` / `admin` (admin)
- `teacher` / `teacher` (teacher)

To use the Student Dashboard as a student, register a student record (via the UI) and ensure the `username` field matches the login username.

**Daily Self-Report (Edit/Delete)**
- Open the Student Dashboard.
- Recent daily entries are shown in the "RECENT ACTIVITY" table.
- Select a row and click "Edit Selected" to update mood, stress, or notes.
- Select a row and click "Delete Selected" to remove the entry. You can also double-click a row to open the edit dialog.

**Notes for development**
- `db.py` contains the database helpers; `students.db` is excluded from git via `.gitignore` to avoid committing local data.
- To reset the database remove `students.db` and restart the app.

If you want, I can run the app now to verify the edit/delete flow visually.
Offline Student Advising and Academic Progress Tracking System

This simple Tkinter + SQLite app provides:
- Login (admin/teacher)
- Student management
- Course management
- Marks entry
- Advisor notes
- Progress reports

Default users:
- admin / admin (role: admin)
- teacher / teacher (role: teacher)

Run:

```bash
python main.py
```

Database file `students.db` will be created next to the code.
