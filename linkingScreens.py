# Arman Harutyunyan - 1009881647
# Daniel Huller - 1008912483
# CCT211 - Project 2: Persistent Form

import tkinter as tk
from tkinter import *
from tkinter import messagebox
from tkinter import filedialog
from tkinter import ttk
import sqlite3
import csv
from datetime import datetime

class Course:
    def __init__(self, cid, name):
        self.id = cid
        self.name = name

class CourseDB:
    def __init__(self, conn, cur):
        self.conn = conn
        self.cur = cur
        self.cur.execute("CREATE TABLE IF NOT EXISTS courses (id INTEGER PRIMARY KEY, name TEXT UNIQUE)")
        self.conn.commit()
    def all(self):
        self.cur.execute("SELECT id, name FROM courses ORDER BY name")
        courses = []
        for row in self.cur.fetchall():
            courses.append(Course(row[0], row[1]))
        return courses
    def add(self, name):
        if name == "":
            return False
        try:
            self.cur.execute("INSERT INTO courses (name) VALUES (?)", (name,))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            self.conn.rollback()
            return False
    def remove(self, cid):
        self.cur.execute("UPDATE tasks SET course_id = NULL WHERE course_id = ?", (cid,))
        self.cur.execute("DELETE FROM courses WHERE id = ?", (cid,))
        self.conn.commit()

# create the windows
w1 = tk.Tk()
w2 = tk.Toplevel(w1)
w3 = tk.Toplevel(w1)
w4 = tk.Toplevel(w1)
w1.title("Main window")
w2.title("Filters")
w3.title("TODO List")
w4.title("Tools")
# window sizes and positions
w1.geometry("900x700+400+250")
w2.geometry("250x700+150+250")
w3.geometry("400x700+1310+250")
w4.geometry("1150x180+150+60")

# database setup
data = sqlite3.connect("data.db")
cur = data.cursor()
cur.execute("CREATE TABLE IF NOT EXISTS tasks (id INTEGER PRIMARY KEY, name TEXT, due TEXT, status TEXT DEFAULT 'pending', course_id INTEGER)")

# check the old database
cur.execute("PRAGMA table_info(tasks)")
cols = []
for row in cur.fetchall():
    cols.append(row[1])
if "due" not in cols:
    cur.execute("ALTER TABLE tasks ADD COLUMN due TEXT")
if "status" not in cols:
    cur.execute("ALTER TABLE tasks ADD COLUMN status TEXT DEFAULT 'pending'")
if "course_id" not in cols:
    cur.execute("ALTER TABLE tasks ADD COLUMN course_id INTEGER")

data.commit()
courses_db = CourseDB(data, cur)
task_ids = []
course_ids = []
show_tasks = StringVar(w1)
show_tasks.set("all")
course_filter = StringVar(w1)
course_filter.set("All")
task_course = StringVar(w1)
task_course.set("(none)")
search_text = StringVar(w1)

# show the date and checkmark
def tasktext(name, due, status, course):
    if status == "done":
        name = "[✓] " + name
    if due:
        name += " [" + due + "]"
    if course:
        name += " (" + course + ")"
    return name

def bye():
    data.close()
    w1.destroy()

# reload the list
def loadtasks(event=None):
    lb.delete(0, END)
    upcoming.delete(0, END)
    task_ids.clear()
    choice = show_tasks.get()
    choice_course = course_filter.get()
    search = search_text.get().strip().lower()
    cur.execute(
        "SELECT t.id, t.name, t.due, t.status, c.name "
        "FROM tasks t LEFT JOIN courses c ON t.course_id = c.id "
        "ORDER BY t.id"
    )
    for row in cur.fetchall():
        if choice != "all" and choice != row[3]:
            continue
        if choice_course != "All" and choice_course != row[4]:
            continue
        if search not in row[1].lower():
            continue
        task_ids.append(row[0])
        lb.insert(END, tasktext(row[1], row[2], row[3], row[4]))
    cur.execute(
        "SELECT t.name, t.due, t.status, c.name "
        "FROM tasks t LEFT JOIN courses c ON t.course_id = c.id "
        "WHERE t.due != '' ORDER BY t.due"
    )
    for row in cur.fetchall():
        upcoming.insert(END, tasktext(row[0], row[1], row[2], row[3]))

def save_task():
    name = entry.get().strip()
    due = e2.get().strip()
    if name == "":
        messagebox.showerror("Error", "Task name cannot be empty", parent=w4)
        return
    if due != "":
        try:
            date = datetime.strptime(due, "%Y-%m-%d")
            due = date.strftime("%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Error", "Due date must be YYYY-MM-DD", parent=w4)
            return
    i = course_picker.current()
    cid = None
    if i > 0:
        cid = course_ids[i - 1]
    # save new task
    cur.execute("INSERT INTO tasks (name, due, status, course_id) VALUES (?, ?, ?, ?)", (name, due, "pending", cid))
    data.commit()
    entry.delete(0, END)
    e2.delete(0, END)
    loadtasks()

def remove_task():
    sel = lb.curselection()
    if len(sel) == 0:
        return

    selected = task_ids[sel[0]]

    if messagebox.askyesno("Confirm", "Delete this task?", parent=w4):
        # delete by id, not name
        cur.execute("DELETE FROM tasks WHERE id = ?", (selected,))
        data.commit()
        loadtasks()

def mark_task():
    sel = lb.curselection()
    if len(sel) == 0:
        return

    selected = task_ids[sel[0]]
    cur.execute("SELECT status FROM tasks WHERE id = ?", (selected,))
    row = cur.fetchone()

    if row is None:
        return
    # change task status
    if row[0] == "done":
        status = "pending"
    else:
        status = "done"

    cur.execute("UPDATE tasks SET status = ? WHERE id = ?", (status, selected))
    data.commit()
    loadtasks()

def edit_task(event=None):
    sel = lb.curselection()
    if len(sel) == 0:
        return

    selected = task_ids[sel[0]]
    cur.execute("SELECT name, due, course_id FROM tasks WHERE id = ?", (selected,))
    row = cur.fetchone()
    if row is None:
        return

    d = tk.Toplevel(w1)
    d.title("Edit task")
    d.geometry("400x250")
    d.transient(w1)
    d.grab_set()

    Label(d, text="Task:").pack(anchor="w", padx=10, pady=(10, 0))
    e_name = Entry(d)
    e_name.pack(fill=X, padx=10)
    e_name.insert(0, row[0])

    Label(d, text="Due (YYYY-MM-DD):").pack(anchor="w", padx=10, pady=(10, 0))
    e_due = Entry(d)
    e_due.pack(fill=X, padx=10)
    if row[1]:
        e_due.insert(0, row[1])

    Label(d, text="Course:").pack(anchor="w", padx=10, pady=(10, 0))
    courses = courses_db.all()
    course_names = ["(none)"] + [c.name for c in courses]
    e_course = ttk.Combobox(d, values=course_names, state="readonly")
    e_course.pack(fill=X, padx=10)
    e_course.current(0)
    if row[2] is not None:
        for i, c in enumerate(courses):
            if c.id == row[2]:
                e_course.current(i + 1)
                break

    def save_edit():
        new_name = e_name.get().strip()
        new_due = e_due.get().strip()

        if new_name == "":
            messagebox.showerror("Error", "Task name cannot be empty", parent=d)
            return

        if new_due != "":
            try:
                date = datetime.strptime(new_due, "%Y-%m-%d")
                new_due = date.strftime("%Y-%m-%d")
            except ValueError:
                messagebox.showerror("Error", "Due date must be YYYY-MM-DD", parent=d)
                return

        new_cid = None
        ci = e_course.current()
        if ci > 0:
            new_cid = courses[ci - 1].id

        cur.execute(
            "UPDATE tasks SET name = ?, due = ?, course_id = ? WHERE id = ?",
            (new_name, new_due, new_cid, selected),
        )
        data.commit()
        d.destroy()
        loadtasks()

    Button(d, text="Save", command=save_edit).pack(side=LEFT, padx=10, pady=10)
    Button(d, text="Close", command=d.destroy).pack(side=LEFT, pady=10)

def refresh_course_combo():
    names = []
    course_ids.clear()
    course_list.delete(0, END)

    for course in courses_db.all():
        names.append(course.name)
        course_ids.append(course.id)
        course_list.insert(END, course.name)
    course_filter_combo["values"] = ["All"] + names
    course_picker["values"] = ["(none)"] + names
    if course_filter.get() not in names and course_filter.get() != "All":
        course_filter.set("All")
    if task_course.get() not in names:
        task_course.set("(none)")

def add_course():
    name = new_course_entry.get().strip()

    if name == "All" or name == "(none)":
        messagebox.showerror("Error", "Choose another course name", parent=w2)
        return

    if courses_db.add(name):
        new_course_entry.delete(0, END)
        refresh_course_combo()
    else:
        messagebox.showerror("Error", "Course already exists or is empty", parent=w2)

def export_csv():
    path = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
        parent=w4,
    )
    if not path:
        return
    cur.execute(
        "SELECT t.name, t.due, t.status, c.name "
        "FROM tasks t LEFT JOIN courses c ON t.course_id = c.id "
        "ORDER BY t.id"
    )
    rows = cur.fetchall()
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["Name", "Due", "Status", "Course"])
        for row in rows:
            writer.writerow([row[0], row[1] or "", row[2], row[3] or ""])
    messagebox.showinfo("Exported", "Saved to " + path, parent=w4)

def delete_course():
    sel = course_list.curselection()
    if len(sel) == 0:
        return
    selected = course_ids[sel[0]]
    if messagebox.askyesno("Confirm", "Delete this course?", parent=w2):
        courses_db.remove(selected)
        refresh_course_combo()
        loadtasks()

# main menu
m = Menu(w1)
m.add_command(label="Exit", command=bye)
w1.config(menu=m)
lb = Listbox(w1, exportselection=False)
lb.pack(pady=20, fill=BOTH, expand=True)
lb.bind("<Double-Button-1>", edit_task)

# filter buttons
Label(w2, text="Search:").pack(anchor="w", padx=10, pady=(10, 0))
search_box = Entry(w2, textvariable=search_text)
search_box.pack(fill=X, padx=10, pady=(0, 10))
search_box.bind("<KeyRelease>", loadtasks)

Label(w2, text="Filter:").pack(anchor="w", padx=10)
r1 = Radiobutton(w2, text="All", value="all", variable=show_tasks, command=loadtasks)
r1.pack(anchor="w")
r2 = Radiobutton(w2, text="Pending", value="pending", variable=show_tasks, command=loadtasks)
r2.pack(anchor="w")
r3 = Radiobutton(w2, text="Done", value="done", variable=show_tasks, command=loadtasks)
r3.pack(anchor="w")
ttk.Separator(w2, orient="horizontal").pack(fill=X, pady=10)

Label(w2, text="Course filter:").pack(anchor="w", padx=10)
course_filter_combo = ttk.Combobox(w2, textvariable=course_filter, state="readonly")
course_filter_combo.pack(anchor="w", padx=10, pady=5)
course_filter_combo.bind("<<ComboboxSelected>>", loadtasks)
Label(w2, text="New course:").pack(anchor="w", padx=10, pady=(15, 0))
new_course_entry = Entry(w2)
new_course_entry.pack(anchor="w", padx=10)
Button(w2, text="Add course", command=add_course).pack(anchor="w", padx=10, pady=5)

course_list = Listbox(w2, exportselection=False)
course_list.pack(fill=BOTH, expand=True, padx=10, pady=5)

Button(w2, text="Delete course", command=delete_course).pack(anchor="w", padx=10, pady=5)
Label(w3, text="Upcoming:").pack(pady=10)
upcoming = Listbox(w3, exportselection=False)
upcoming.pack(fill=BOTH, expand=True, padx=5, pady=5)

# tools window
Label(w4, text="Task:").pack(side=LEFT)
entry = Entry(w4)
entry.pack(side=LEFT, padx=10, pady=20)

Label(w4, text="Due (YYYY-MM-DD):").pack(side=LEFT)
e2 = Entry(w4)
e2.pack(side=LEFT, padx=10, pady=20)
Label(w4, text="Course:").pack(side=LEFT)
course_picker = ttk.Combobox(w4, textvariable=task_course, state="readonly", width=12)
course_picker.pack(side=LEFT, padx=10)
# buttons
b = Button(w4, text="Add", command=save_task)
b.pack(side=LEFT, padx=5)

b2 = Button(w4, text="Delete", command=remove_task)
b2.pack(side=LEFT, padx=5)
b3 = Button(w4, text="Toggle", command=mark_task)
b3.pack(side=LEFT, padx=5)
b4 = Button(w4, text="Export", command=export_csv)
b4.pack(side=LEFT, padx=5)
# load saved tasks
refresh_course_combo()
loadtasks()
w1.protocol("WM_DELETE_WINDOW", bye)
w1.mainloop()