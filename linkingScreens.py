import tkinter as tk
from tkinter import *
import os

w1 = tk.Tk()
w2 = tk.Tk()
w3 = tk.Tk()
w4 = tk.Tk()

w2GEO = "250x700+140+250"
w3GEO = "400x700+1310+250"
w4GEO = "1000x180+348+30"

w1.title("Main window")
w2.title("Filters")
w3.title("TODO List")
w4.title("Tools")

w1.geometry("900x700+400+250")
w2.geometry(w2GEO)
w3.geometry(w3GEO)
w4.geometry(w4GEO)

stillExists = False

windows = {"w2": w2, "w3": w3, "w4": w4, "w1": w1}

def filterWindow(win):
    print('hi')

def TODOWindow(win):
    print('hi')

def toolsWindow(win):
    entry = Entry(win)
    entry.pack(side=LEFT, padx=10, pady=20)

    b = Button(win, text="Add", command=lambda: addtask(entry))
    b.pack(side=LEFT, padx=5)

    b2 = Button(win, text="Delete", command=lambda: deltask(entry))
    b2.pack(side=LEFT, padx=5)

def openWindow(name, title, Build):
    if stillExists:
        return
    existingWin = windows.get(name)
    if existingWin is not None:
        try:
            if existingWin.winfo_exists():
                existingWin.lift()
                existingWin.focus_force()
                return
        except Exception:
            pass

    existingWin = Toplevel(w1)
    existingWin.title(title)

    if name == "w2": 
        existingWin.geometry(w2GEO)
    if name == "w3": 
        existingWin.geometry(w3GEO)
    if name == "w4": 
        existingWin.geometry(w4GEO)

    Build(existingWin)

    windows[name] = exisitingWin

    try:
        existingWin = Toplevel(w1)
        existingWin.title(title)
        Label(existingWin, text=f"{title} window").pack(pad=5)
        windows[name] = existingWin
    except Exception as e:
        print("openWindow failed:", e)

def bye():
    for existingWin in list(windows.values()):
        try:
            existingWin.destroy()
        except Exception:
            pass
    windows.clear()
    

    
m = Menu(w1)
filemenu = Menu(m, tearoff = 0)

#Lambda (https://www.geeksforgeeks.org/python/using-lambda-in-gui-programs-in-python/) googled how to run command= with parameters
filemenu.add_command(label="Filters", command=lambda: openWindow("w2", "Filters", filterWindow))
filemenu.add_command(label="TODO List", command=lambda: openWindow("w3", "TODO List", TODOWindow))
filemenu.add_command(label="Tools", command=lambda: openWindow("w4", "Tools", toolsWindow))
m.add_cascade(label="Windows", menu=filemenu)
m.add_command(label="Exit", command=bye)

w1.config(menu=m)

lb = Listbox(w1)
lb.pack(pady=20, fill=BOTH, expand=True)

Label(w2, text="Filters").pack(pady=200)
Label(w3, text="Unsorted").pack(pady=200)
Label(w1, text="extra").pack(pady=20)

def addtask(EnterWidget):
    text = EnterWidget.get()
    if text == "":
        return
    lb.insert(END, text)
    EnterWidget.delete(0, END)

def deltask(EnterWidget):
    sel = EnterWidget.get()
    if EnterWidget == 0:
        return
    index = lb.get(0, END).index(sel)
    lb.delete(index)
    EnterWidget.delete(0, END)


entry = Entry(w4)
entry.pack(side=LEFT, padx=10, pady=20)

b = Button(w4, text="Add", command=lambda: addtask(entry))
b.pack(side=LEFT, padx=5)

b2 = Button(w4, text="Delete", command=lambda: deltask(entry))
b2.pack(side=LEFT, padx=5)

w1.protocol("WM_DELETE_WINDOW", bye)

w1.mainloop()s