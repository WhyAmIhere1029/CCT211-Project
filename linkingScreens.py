
import tkinter as tk
from tkinter import *
import sqlite3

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

ids = []
filter_var = StringVar(w1)
filter_var.set("all")

# show the date and checkmark
def tasktext(name, due, status):
    if due:
        name = name + " [" + due + "]"
    if status == "done":
        name = "[✓] " + name
    return name

def bye():
    data.close()
    w1.destroy()

# reload the list
def refresh():
    lb.delete(0, END)
    ids.clear()
    val = filter_var.get()

    if val == "all":
        cur.execute("SELECT id, name, due, status FROM tasks ORDER BY id")
    else:
        cur.execute("SELECT id, name, due, status FROM tasks WHERE status = ? ORDER BY id", (val,))

    for row in cur.fetchall():
        ids.append(row[0])
        lb.insert(END, tasktext(row[1], row[2], row[3]))

def addtask():
    text = entry.get().strip()
    due = e2.get().strip()

    if text == "":
        return

    # save new task
    cur.execute("INSERT INTO tasks (name, due, status) VALUES (?, ?, ?)", (text, due, "pending"))
    data.commit()

    entry.delete(0, END)
    e2.delete(0, END)
    refresh()

def deltask():
    sel = lb.curselection()
    if len(sel) == 0:
        return

    i = sel[0]

    # delete by id, not name
    cur.execute("DELETE FROM tasks WHERE id = ?", (ids[i],))
    data.commit()
    refresh()

def toggle():
    sel = lb.curselection()
    if len(sel) == 0:
        return

    i = sel[0]
    cur.execute("SELECT status FROM tasks WHERE id = ?", (ids[i],))
    row = cur.fetchone()

    if row is None:
        return

    status = row[0]

    # change task status
    if status == "done":
        status = "pending"
    else:
        status = "done"

    cur.execute("UPDATE tasks SET status = ? WHERE id = ?", (status, ids[i]))
    data.commit()
    refresh()

# main menu
m = Menu(w1)
m.add_command(label="Exit", command=bye)
w1.config(menu=m)

lb = Listbox(w1, exportselection=False)
lb.pack(pady=20, fill=BOTH, expand=True)

# filter buttons
Label(w2, text="Filter:").pack(anchor="w", padx=10)

r1 = Radiobutton(w2, text="All", value="all", variable=filter_var, command=refresh)
r1.pack(anchor="w")

r2 = Radiobutton(w2, text="Pending", value="pending", variable=filter_var, command=refresh)
r2.pack(anchor="w")

r3 = Radiobutton(w2, text="Done", value="done", variable=filter_var, command=refresh)
r3.pack(anchor="w")

# placeholder for now
Label(w3, text="Unsorted").pack(pady=200)

# tools window
entry = Entry(w4)
entry.pack(side=LEFT, padx=10, pady=20)

Label(w4, text="Due (YYYY-MM-DD):").pack(side=LEFT)
e2 = Entry(w4)
e2.pack(side=LEFT, padx=10, pady=20)

# buttons
b = Button(w4, text="Add", command=addtask)
b.pack(side=LEFT, padx=5)

b2 = Button(w4, text="Delete", command=deltask)
b2.pack(side=LEFT, padx=5)

b3 = Button(w4, text="Toggle", command=toggle)
b3.pack(side=LEFT, padx=5)

# load saved tasks
refresh()

w1.protocol("WM_DELETE_WINDOW", bye)
w1.mainloop()