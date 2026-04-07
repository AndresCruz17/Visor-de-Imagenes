# main.py
# Punto de entrada de la aplicación.
# Su único trabajo es crear la ventana y lanzar el programa.

import tkinter as tk
from ui import VisorApp

if __name__ == "__main__":
    root = tk.Tk()          # Crea la ventana principal
    app  = VisorApp(root)   # Le pasa la ventana a nuestra clase
    root.mainloop()         # Inicia el "loop" que mantiene la ventana abierta