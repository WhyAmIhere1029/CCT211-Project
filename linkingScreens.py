import tkinter as tk
from tkinter import *
import os

w1 = tk.Tk()
w2 = tk.Tk()
w3 = tk.Tk()
w4 = tk.Tk()

w1.title("Main window")
w2.title("Filters")
w3.title("TODO List")
w4.title("Tools")

w1.geometry("900x700+400+250")
w2.geometry("250x700+150+250")
w3.geometry("400x700+1310+250")
w4.geometry("1000x180+150+60")

def bye():
    for w in (w4, w3, w2, w1):
        try:
            if w.winfo_exists():
                w.destroy()
        except tk.TclError:
            pass
    
m = Menu(w1)
m.add_command(label="Exit", command=bye)
w1.config(menu=m)

lb = Listbox(w1)
lb.pack(pady=20, fill=BOTH, expand=True)

Label(w2, text="Filters").pack(pady=200)
Label(w3, text="Unsorted").pack(pady=200)
Label(w1, text="extra").pack(pady=20)

entry = Entry(w4)
entry.pack(side=LEFT, padx=10, pady=20)

def addtask():
    text = entry.get()
    if text == "":
        return
    lb.insert(END, text)
    entry.delete(0, END)

def deltask():
    sel = lb.curselection()
    if len(sel) == 0:
        return
    lb.delete(sel[0])

b = Button(w4, text="Add", command=addtask)
b.pack(side=LEFT, padx=5)

b2 = Button(w4, text="Delete", command=deltask)
b2.pack(side=LEFT, padx=5)

w1.protocol("WM_DELETE_WINDOW", bye)

w1.mainloop()