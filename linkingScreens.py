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

w1.geometry( "500x480+300+200" )
w2.geometry("150x500+140+200")
w3.geometry( "300x500+810+200" )
w4.geometry("660x75+140+90")

def bye():
    w4.destroy()
    w3.destroy()
    w2.destroy()
    w1.destroy()

m = Menu(w1)
m.add_command(label = "Exit", command = bye)
w1.config(menu = m)

Label(w1, text="Main").pack(pady=200)
Label(w2, text="Filters").pack(pady=200)
Label(w3, text="Unsorted").pack(pady=200)
Label(w4, text="tabs").pack(pady=20)
Label(w1, text="extra")

w1.protocol("WM_DELETE_WINDOW", bye)

w1.mainloop()