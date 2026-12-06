
import tkinter as tk
from tkinter import *
from tkinter import messagebox
import sqlite3
from datetime import datetime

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
w4.geometry("1000x180+150+60")

# database setup
data = sqlite3.connect("data.db")
cur = data.cursor()
cur.execute("CREATE TABLE IF NOT EXISTS tasks (id INTEGER PRIMARY KEY, name TEXT, due TEXT, status TEXT DEFAULT 'pending')")

# check the old database
cur.execute("PRAGMA table_info(tasks)")
cols = []
for row in cur.fetchall():
    cols.append(row[1])

if "due" not in cols:
    cur.execute("ALTER TABLE tasks ADD COLUMN due TEXT")
if "status" not in cols:
    cur.execute("ALTER TABLE tasks ADD COLUMN status TEXT DEFAULT 'pending'")

data.commit()

task_ids = []
show_tasks = StringVar(w1)
show_tasks.set("all")

# show the date and checkmark
def tasktext(name, due, status):
    if due:
        name += " [" + due + "]"
    if status == "done":
        name = "[✓] " + name
    return name

def bye():
    data.close()
    w1.destroy()

# reload the list
def loadtasks():
    lb.delete(0, END)
    upcoming.delete(0, END)
    task_ids.clear()

    cur.execute("SELECT id, name, due, status FROM tasks ORDER BY id")
    rows = cur.fetchall()
    choice = show_tasks.get()

    for row in rows:
        if choice == "all" or choice == row[3]:
            task_ids.append(row[0])
            lb.insert(END, tasktext(row[1], row[2], row[3]))

    cur.execute("SELECT name, due, status FROM tasks WHERE due != '' ORDER BY due")
    for row in cur.fetchall():
        upcoming.insert(END, tasktext(row[0], row[1], row[2]))

def save_task():
    name = entry.get().strip()
    due = e2.get().strip()

    if name == "":
        messagebox.showerror("Error", "Task name cannot be empty", parent=w4)
        return

    if due:
        try:
            date = datetime.strptime(due, "%Y-%m-%d")
            due = date.strftime("%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Error", "Due date must be YYYY-MM-DD", parent=w4)
            return

    # save new task
    cur.execute("INSERT INTO tasks (name, due, status) VALUES (?, ?, ?)", (name, due, "pending"))
    data.commit()
    entry.delete(0, END)
    e2.delete(0, END)
    loadtasks()

def remove_task():
    sel = lb.curselection()
    if not sel:
        return

    selected = task_ids[sel[0]]

    if messagebox.askyesno("Confirm", "Delete this task?", parent=w4):
        # delete by id, not name
        cur.execute("DELETE FROM tasks WHERE id = ?", (selected,))
        data.commit()
        loadtasks()

def mark_task():
    sel = lb.curselection()
    if not sel:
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

# main menu
m = Menu(w1)
m.add_command(label="Exit", command=bye)
w1.config(menu=m)

lb = Listbox(w1, exportselection=False)
lb.pack(pady=20, fill=BOTH, expand=True)

# filter buttons
Label(w2, text="Filter:").pack(anchor="w", padx=10)

r1 = Radiobutton(w2, text="All", value="all", variable=show_tasks, command=loadtasks)
r2 = Radiobutton(w2, text="Pending", value="pending", variable=show_tasks, command=loadtasks)
r3 = Radiobutton(w2, text="Done", value="done", variable=show_tasks, command=loadtasks)

r1.pack(anchor="w")
r2.pack(anchor="w")
r3.pack(anchor="w")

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

# buttons
b = Button(w4, text="Add", command=save_task)
b.pack(side=LEFT, padx=5)

b2 = Button(w4, text="Delete", command=remove_task)
b2.pack(side=LEFT, padx=5)

b3 = Button(w4, text="Toggle", command=mark_task)
b3.pack(side=LEFT, padx=5)

# load saved tasks
loadtasks()

w1.protocol("WM_DELETE_WINDOW", bye)
w1.mainloop()