import os
import sqlite3
import hashlib
from datetime import datetime


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode('utf-8')).hexdigest()


class Database:
    def __init__(self, db_path=None):
        if db_path is None:
            base = os.path.dirname(os.path.abspath(__file__))
            db_path = os.path.join(base, 'students.db')
        self.db_path = db_path
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        self.init_db()

    def init_db(self):
        c = self.conn.cursor()
        c.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE,
                password TEXT,
                role TEXT
            )
        ''')
        c.execute('''
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT UNIQUE,
                name TEXT,
                email TEXT,
                department TEXT,
                username TEXT
            )
        ''')
        # Ensure 'username' column exists for older databases
        cur = self.conn.cursor()
        cur.execute("PRAGMA table_info(students)")
        cols = [r[1] for r in cur.fetchall()]
        if 'username' not in cols:
            try:
                c.execute('ALTER TABLE students ADD COLUMN username TEXT')
            except Exception:
                pass
        c.execute('''
            CREATE TABLE IF NOT EXISTS courses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                course_id TEXT UNIQUE,
                name TEXT
            )
        ''')
        c.execute('''
            CREATE TABLE IF NOT EXISTS marks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                course_id INTEGER,
                marks REAL,
                FOREIGN KEY(student_id) REFERENCES students(id),
                FOREIGN KEY(course_id) REFERENCES courses(id)
            )
        ''')
        c.execute('''
            CREATE TABLE IF NOT EXISTS advisor_notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                note TEXT,
                date TEXT,
                FOREIGN KEY(student_id) REFERENCES students(id)
            )
        ''')
        c.execute('''
            CREATE TABLE IF NOT EXISTS daily_inputs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                date TEXT,
                mood TEXT,
                stress_level INTEGER,
                notes TEXT,
                FOREIGN KEY(student_id) REFERENCES students(id)
            )
        ''')
        self.conn.commit()

        # ensure default users
        if not self.get_user_by_username('admin'):
            self.create_user('admin', 'admin', 'admin')
        if not self.get_user_by_username('teacher'):
            self.create_user('teacher', 'teacher', 'teacher')

    # Users
    def create_user(self, username, password, role='teacher'):
        pw = hash_password(password)
        try:
            self.conn.execute('INSERT INTO users (username, password, role) VALUES (?, ?, ?)', (username, pw, role))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False

    def get_user_by_username(self, username):
        cur = self.conn.cursor()
        cur.execute('SELECT * FROM users WHERE username = ?', (username,))
        return cur.fetchone()

    def verify_user(self, username, password):
        user = self.get_user_by_username(username)
        if not user:
            return None
        if user['password'] == hash_password(password):
            return {'id': user['id'], 'username': user['username'], 'role': user['role']}
        return None

    # Students
    def add_student(self, student_id, name, email, department, username=None):
        try:
            self.conn.execute('INSERT INTO students (student_id, name, email, department, username) VALUES (?, ?, ?, ?, ?)',
                              (student_id, name, email, department, username))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False

    def update_student(self, sid, student_id, name, email, department, username=None):
        # update student fields; username may be updated separately
        if username is None:
            self.conn.execute('UPDATE students SET student_id=?, name=?, email=?, department=? WHERE id=?',
                              (student_id, name, email, department, sid))
        else:
            self.conn.execute('UPDATE students SET student_id=?, name=?, email=?, department=?, username=? WHERE id=?',
                              (student_id, name, email, department, username, sid))
        self.conn.commit()

    def delete_student(self, sid):
        self.conn.execute('DELETE FROM students WHERE id=?', (sid,))
        self.conn.commit()

    def search_students(self, query):
        q = f"%{query}%"
        cur = self.conn.cursor()
        cur.execute('SELECT * FROM students WHERE name LIKE ? OR student_id LIKE ? ORDER BY name', (q, q))
        return cur.fetchall()

    def list_students(self):
        cur = self.conn.cursor()
        cur.execute('SELECT * FROM students ORDER BY name')
        return cur.fetchall()

    def get_student(self, sid):
        cur = self.conn.cursor()
        cur.execute('SELECT * FROM students WHERE id=?', (sid,))
        return cur.fetchone()

    def get_student_by_student_id(self, student_id):
        cur = self.conn.cursor()
        cur.execute('SELECT * FROM students WHERE student_id=?', (student_id,))
        return cur.fetchone()

    def get_student_by_username(self, username):
        cur = self.conn.cursor()
        # try matching students.username first, then student_id fallback
        cur.execute('SELECT * FROM students WHERE username=? OR student_id=?', (username, username))
        return cur.fetchone()

    # User management helpers
    def update_user_credentials(self, old_username, new_username=None, new_password=None, new_role=None):
        user = self.get_user_by_username(old_username)
        if not user:
            return False
        cur = self.conn.cursor()
        # if changing username, ensure uniqueness
        if new_username and new_username != old_username:
            if self.get_user_by_username(new_username):
                return False
        fields = []
        params = []
        if new_username:
            fields.append('username=?')
            params.append(new_username)
        if new_password:
            fields.append('password=?')
            params.append(hash_password(new_password))
        if new_role:
            fields.append('role=?')
            params.append(new_role)
        if not fields:
            return True
        params.append(old_username)
        sql = f"UPDATE users SET {', '.join(fields)} WHERE username=?"
        cur.execute(sql, params)
        self.conn.commit()
        return True

    # Courses
    def add_course(self, course_id, name):
        try:
            self.conn.execute('INSERT INTO courses (course_id, name) VALUES (?, ?)', (course_id, name))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False

    def update_course(self, cid, course_id, name):
        self.conn.execute('UPDATE courses SET course_id=?, name=? WHERE id=?', (course_id, name, cid))
        self.conn.commit()

    def delete_course(self, cid):
        self.conn.execute('DELETE FROM courses WHERE id=?', (cid,))
        self.conn.commit()

    def list_courses(self):
        cur = self.conn.cursor()
        cur.execute('SELECT * FROM courses ORDER BY name')
        return cur.fetchall()

    def get_course(self, cid):
        cur = self.conn.cursor()
        cur.execute('SELECT * FROM courses WHERE id=?', (cid,))
        return cur.fetchone()

    # Marks
    def add_mark(self, student_id, course_id, marks):
        self.conn.execute('INSERT INTO marks (student_id, course_id, marks) VALUES (?, ?, ?)',
                          (student_id, course_id, marks))
        self.conn.commit()

    def list_marks_for_student(self, student_id):
        cur = self.conn.cursor()
        cur.execute('''
            SELECT m.id, c.course_id, c.name as course_name, m.marks
            FROM marks m JOIN courses c ON m.course_id = c.id
            WHERE m.student_id = ?
        ''', (student_id,))
        return cur.fetchall()

    def delete_mark(self, mark_id):
        self.conn.execute('DELETE FROM marks WHERE id=?', (mark_id,))
        self.conn.commit()

    # Advisor notes
    def add_note(self, student_id, note_text):
        date = datetime.now().isoformat()
        self.conn.execute('INSERT INTO advisor_notes (student_id, note, date) VALUES (?, ?, ?)',
                          (student_id, note_text, date))
        self.conn.commit()

    def get_notes_for_student(self, student_id):
        cur = self.conn.cursor()
        cur.execute('SELECT * FROM advisor_notes WHERE student_id = ? ORDER BY date DESC', (student_id,))
        return cur.fetchall()

    # Daily inputs for student self-report (mood, stress, notes)
    def add_daily_input(self, student_id, mood, stress_level, notes):
        date = datetime.now().isoformat()
        self.conn.execute('INSERT INTO daily_inputs (student_id, date, mood, stress_level, notes) VALUES (?, ?, ?, ?, ?)',
                          (student_id, date, mood, stress_level, notes))
        self.conn.commit()

    def list_daily_inputs_for_student(self, student_id):
        cur = self.conn.cursor()
        cur.execute('SELECT * FROM daily_inputs WHERE student_id = ? ORDER BY date DESC', (student_id,))
        return cur.fetchall()

    def update_daily_input(self, input_id, mood, stress_level, notes):
        self.conn.execute('UPDATE daily_inputs SET mood=?, stress_level=?, notes=? WHERE id=?',
                          (mood, stress_level, notes, input_id))
        self.conn.commit()

    def delete_daily_input(self, input_id):
        self.conn.execute('DELETE FROM daily_inputs WHERE id=?', (input_id,))
        self.conn.commit()

    # Reports
    def get_progress_report(self, student_id):
        marks = self.list_marks_for_student(student_id)
        notes = self.get_notes_for_student(student_id)
        avg = None
        if marks:
            values = [r['marks'] for r in marks]
            avg = sum(values) / len(values)
        return {'marks': marks, 'notes': notes, 'average': avg}


if __name__ == '__main__':
    db = Database()
    print('Database initialized at', db.db_path)
