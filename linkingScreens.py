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
cur.execute("CREATE TABLE IF NOT EXISTS tasks (id INTEGER PRIMARY KEY, name TEXT, due TEXT)")

ids = []

def bye():
    data.close()
    w1.destroy()

def addtask():
    text = entry.get().strip()
    due = e2.get().strip()

    if text == "":
        return

    # save task to database
    cur.execute("INSERT INTO tasks (name, due) VALUES (?, ?)", (text, due))
    data.commit()
    ids.append(cur.lastrowid)

    # show the date if there is one
    if due != "":
        text = text + " [" + due + "]"

    lb.insert(END, text)
    entry.delete(0, END)
    e2.delete(0, END)

def deltask():
    sel = lb.curselection()
    if len(sel) == 0:
        return

    i = sel[0]

    # delete by id, not name
    cur.execute("DELETE FROM tasks WHERE id = ?", (ids[i],))
    data.commit()
    ids.pop(i)
    lb.delete(i)

# main menu
m = Menu(w1)
m.add_command(label="Exit", command=bye)
w1.config(menu=m)

lb = Listbox(w1, exportselection=False)
lb.pack(pady=20, fill=BOTH, expand=True)

# load saved tasks
cur.execute("SELECT id, name, due FROM tasks ORDER BY id")
for row in cur.fetchall():
    ids.append(row[0])
    text = row[1]
    due = row[2]

    if due:
        text = text + " [" + due + "]"

    lb.insert(END, text)

# placeholders for now
Label(w2, text="Filters").pack(pady=200)
Label(w3, text="Unsorted").pack(pady=200)

# tools window
entry = Entry(w4)
entry.pack(side=LEFT, padx=10, pady=20)

Label(w4, text="Due (YYYY-MM-DD):").pack(side=LEFT)
e2 = Entry(w4)
e2.pack(side=LEFT, padx=10, pady=20)

# buttons for adding and deleting tasks
b = Button(w4, text="Add", command=addtask)
b.pack(side=LEFT, padx=5)

b2 = Button(w4, text="Delete", command=deltask)
b2.pack(side=LEFT, padx=5)

w1.protocol("WM_DELETE_WINDOW", bye)
w1.mainloop()