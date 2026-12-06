import tkinter as tk
from tkinter import *
from tkinter import ttk
import os

#HELPFUL REFERENCES
#Lambda (https://www.geeksforgeeks.org/python/using-lambda-in-gui-programs-in-python/) googled how to run command= with parameters

#OPTIONAL STUFF
#-history list: shows all the history of what was added to the list (even things that were deleted)
#-Export list txt (I think this one is needed)
#-whiteboard (we use the drawing widget introduced in week 12)
# 


w1 = tk.Tk()
w2 = tk.Tk()
w3 = tk.Tk()
w4 = tk.Tk()

#ADJUST SIZE OF SUB WINDOWS HERE
w2GEO = "250x700+140+250"
w3GEO = "400x700+1310+250"
w4GEO = "1000x180+348+30"
w5GEO = "400x250+1310+990"

w1.title("Main window")
w2.title("Filters")
w3.title("TODO List")
w4.title("Tools")

w1.geometry("900x700+400+250")
w2.geometry(w2GEO)
w3.geometry(w3GEO)
w4.geometry(w4GEO)

stillExists = False

#Dict for re-opening windows
windows = {"w2": w2, "w3": w3, "w4": w4, "w1": w1}


#RE-OPEN SUB WINDOWS CODE
#ADD ANY CODE FOR THE WINDOWS HERE AFTER DECLARING IT IN THE MAIN CODE 
#(look at the bottom of code for comment)
def filterWindow(win):
    #filter should be a square checkbox that users can trigger and show certain tasks on the list
    Label(win, text="Filters").pack(pady=200)

def TODOWindow(win):
    #add this as a feature where it display all the inputted tasks in the order they were inputted in (to keep things simple)
    Label(win, text="Unsorted").pack(pady=200)

def toolsWindow(win):

    #we should add a drop down menu with preset filters so users can use the filters button to sort the list on the main screen
    entry = Entry(win)
    entry.pack(side=LEFT, padx=10, pady=20)

    b = Button(win, text="Add", command=lambda: addtask(entry))
    b.pack(side=LEFT, padx=5)

    b2 = Button(win, text="Delete", command=lambda: deltask(entry))
    b2.pack(side=LEFT, padx=5)

#whiteboard code (expanded and based off of lab 12)

lastx, lasty = 0, 0
colour = "black"

def xy(event):
    global lastx, lasty
    lastx, lasty = event.x, event.y

def setColour(newcolour):
    global colour
    colour = newcolour

def addLine(event):
    global lastx, lasty
    canvas.create_line((lastx, lasty, event.x, event.y), fill=colour)
    lastx, lasty = event.x, event.y

def drawTools():
    id = canvas.create_rectangle((10, 10, 30, 30), fill="black")
    canvas.tag_bind(id, "<Button-1>", lambda x: setColour("black"))
    id = canvas.create_rectangle((10, 35, 30, 55), fill="red")
    canvas.tag_bind(id, "<Button-1>", lambda x: setColour("red"))
    id = canvas.create_rectangle((10, 60, 30, 80), fill="orange")
    canvas.tag_bind(id, "<Button-1>", lambda x: setColour("orenge"))
    id = canvas.create_rectangle((10, 85, 30, 105), fill="yellow")
    canvas.tag_bind(id, "<Button-1>", lambda x: setColour("yellow"))
    id = canvas.create_rectangle((10, 110, 30, 130), fill="green")
    canvas.tag_bind(id, "<Button-1>", lambda x: setColour("green"))
    id = canvas.create_rectangle((10, 135, 30, 155), fill="blue")
    canvas.tag_bind(id, "<Button-1>", lambda x: setColour("blue"))
    id = canvas.create_rectangle((10, 160, 30, 180), fill="purple")
    canvas.tag_bind(id, "<Button-1>", lambda x: setColour("purple"))

def clearBoard():
    canvas.delete("all")
    drawTools()


def whiteboardWindow(win):
    global canvas

    toolbar = ttk.Frame(win)
    toolbar.pack(side=TOP, fill=X)
    ttk.Button(toolbar, text="Wipe", command=clearBoard).pack(side=LEFT)
    canvas = Canvas(win)
    canvas.pack(fill=BOTH, expand=True)

    canvas.bind("<Button-1>", xy)
    canvas.bind("<B1-Motion>", addLine)

    drawTools()

#main code for re-opening tabs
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

    #define's the tabs when opening / re-opening tools
    if name == "w2": 
        existingWin.geometry(w2GEO)
    if name == "w3": 
        existingWin.geometry(w3GEO)
    if name == "w4": 
        existingWin.geometry(w4GEO)
    if name == "w5":
        existingWin.geometry(w5GEO)

    Build(existingWin)

    windows[name] = existingWin

 

#ON START UP CODE (code that will run right when you press play)
#REMEMBER: if you're adding anything to w2 w3 and w4,
#add that same code for the specific window in the def (look at the top of code for comment)
#if we're making any other windows that DON'T open on start up, 
#define it where all the other windows are define (E.g: filterWindow() and just put all the code in there)

#closes the program via both exit and the X icon
def bye():
    for existingWin in list(windows.values()):
        try:
            existingWin.destroy()
        except Exception:
            pass
    windows.clear()

m = Menu(w1)
filemenu = Menu(m, tearoff = 0)

filemenu.add_command(label="Filters", command=lambda: openWindow("w2", "Filters", filterWindow))
filemenu.add_command(label="TODO List", command=lambda: openWindow("w3", "TODO List", TODOWindow))
filemenu.add_command(label="Tools", command=lambda: openWindow("w4", "Tools", toolsWindow))
filemenu.add_command(label="Whiteboard", command=lambda: openWindow("w5", "Whiteboard", whiteboardWindow))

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

w1.mainloop()