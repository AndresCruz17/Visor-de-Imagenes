# ui.py
# Este módulo construye la interfaz gráfica del visor.
# Usa Tkinter, que ya viene incluido con Python.

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import ImageTk
from procesadorImagenes import ImageProcessor

class VisorApp:
    """
    Clase principal de la interfaz gráfica.
    Crea la ventana, organiza los paneles y conecta
    los controles con las funciones de ImageProcessor.
    """

    def __init__(self, root):
        self.root = root
        self.root.title("Visor de Imágenes")
        self.root.geometry("1100x650")
        self.root.configure(bg="#f0f0f0")

        self.processor = ImageProcessor()  # Conectamos con la lógica
        self.tk_image   = None             # Imagen lista para mostrar en Tkinter

        self._build_ui()

    # ─────────────────────────────────────────
    # CONSTRUCCIÓN DE LA INTERFAZ
    # ─────────────────────────────────────────

    def _build_ui(self):
        """Construye todos los paneles de la ventana."""
        self._build_top_bar()    # Barra superior: ruta + botones
        self._build_image_panel() # Panel izquierdo: área de imagen
        self._build_controls()    # Panel derecho: sliders y opciones

    def _build_top_bar(self):
        """Barra superior con campo de ruta y botones principales."""
        top = tk.Frame(self.root, bg="#dce3ec", pady=6)
        top.pack(side=tk.TOP, fill=tk.X)

        # Etiqueta
        tk.Label(top, text="Archivo de imagen:",
                bg="#dce3ec", font=("Arial", 9)).pack(side=tk.LEFT, padx=(10,4))

        # Campo de texto con la ruta
        self.path_var = tk.StringVar()
        tk.Entry(top, textvariable=self.path_var,
                width=55, font=("Arial", 9)).pack(side=tk.LEFT, padx=4)

        # Botones
        btn_style = {"font": ("Arial", 9), "width": 9, "relief": "flat",
                    "bg": "#4a90d9", "fg": "white", "cursor": "hand2"}

        tk.Button(top, text="Explorar",
                  command=self.explorar_imagen, **btn_style).pack(side=tk.LEFT, padx=3)
        tk.Button(top, text="Cargar",
                  command=self.cargar_imagen,   **btn_style).pack(side=tk.LEFT, padx=3)
        tk.Button(top, text="Guardar",
                  command=self.guardar_imagen,  **btn_style).pack(side=tk.LEFT, padx=3)
        tk.Button(top, text="Restaurar",
                command=self.restaurar_imagen,
                bg="#e07b39", fg="white",
                font=("Arial", 9), width=9,
                relief="flat", cursor="hand2").pack(side=tk.LEFT, padx=3)

    def _build_image_panel(self):
        """Panel izquierdo donde se muestra la imagen."""
        self.img_frame = tk.Frame(self.root, bg="#2b2b2b",
                                width=720, height=560)
        self.img_frame.pack(side=tk.LEFT, padx=10, pady=10, fill=tk.BOTH, expand=True)
        self.img_frame.pack_propagate(False)

        self.img_label = tk.Label(self.img_frame, bg="#2b2b2b",
                                text="[ Carga una imagen para comenzar ]",
                                fg="#888888", font=("Arial", 12))
        self.img_label.pack(expand=True)

    def _build_controls(self):
        """Panel derecho con todos los controles de ajuste."""
        right = tk.Frame(self.root, bg="#f0f0f0", width=300)
        right.pack(side=tk.RIGHT, fill=tk.Y, padx=10, pady=10)
        right.pack_propagate(False)

        # ── Sliders ──────────────────────────
        tk.Label(right, text="Ajustes", bg="#f0f0f0",
                font=("Arial", 10, "bold")).pack(anchor="w", pady=(0,4))

        self.brightness_var = tk.IntVar(value=0)
        self.contrast_var   = tk.IntVar(value=0)
        self.rotation_var   = tk.IntVar(value=0)
        self.zoom_var       = tk.DoubleVar(value=1.0)
        self.threshold_var  = tk.IntVar(value=128)
        self.blend_var      = tk.DoubleVar(value=0.5)

        sliders = [
            ("Brillo",          self.brightness_var, -100, 100),
            ("Contraste",       self.contrast_var,   -100, 100),
            ("Rotación (°)",    self.rotation_var,      0, 360),
            ("Zoom",            self.zoom_var,        0.5,   4.0),
            ("Umbral binarizar",self.threshold_var,     0, 255),
            ("Fusión (alpha)",  self.blend_var,       0.0,   1.0),
        ]

        for label, var, mn, mx in sliders:
            tk.Label(right, text=label, bg="#f0f0f0",
                    font=("Arial", 8)).pack(anchor="w")
            tk.Scale(right, variable=var, from_=mn, to=mx,
                    orient=tk.HORIZONTAL, length=270,
                    bg="#f0f0f0", highlightthickness=0,
                    resolution=1 if isinstance(var, tk.IntVar) else 0.05
                    ).pack(anchor="w")

        # ── Separador ────────────────────────
        ttk.Separator(right, orient="horizontal").pack(fill=tk.X, pady=8)

        # ── Canales RGB / CMY ─────────────────
        tk.Label(right, text="Canales RGB", bg="#f0f0f0",
                font=("Arial", 8, "bold")).pack(anchor="w")

        self.ch_r = tk.BooleanVar(value=True)
        self.ch_g = tk.BooleanVar(value=True)
        self.ch_b = tk.BooleanVar(value=True)

        for text, var in [("Rojo (R)", self.ch_r),
                        ("Verde (G)", self.ch_g),
                        ("Azul (B)",  self.ch_b)]:
            tk.Checkbutton(right, text=text, variable=var,
                        bg="#f0f0f0", font=("Arial", 8)).pack(anchor="w")

        tk.Label(right, text="Canales CMY", bg="#f0f0f0",
                font=("Arial", 8, "bold")).pack(anchor="w", pady=(6,0))

        self.ch_c = tk.BooleanVar(value=False)
        self.ch_m = tk.BooleanVar(value=False)
        self.ch_y = tk.BooleanVar(value=False)

        for text, var in [("Cian (C)",    self.ch_c),
                        ("Magenta (M)", self.ch_m),
                        ("Amarillo (Y)",self.ch_y)]:
            tk.Checkbutton(right, text=text, variable=var,
                        bg="#f0f0f0", font=("Arial", 8)).pack(anchor="w")

        # ── Botones de acción ─────────────────
        ttk.Separator(right, orient="horizontal").pack(fill=tk.X, pady=8)

        actions = [
            ("Actualizar",         self.actualizar,         "#4a90d9"),
            ("Histograma",         self.mostrar_histograma, "#5ba85a"),
            ("Binarizar",          self.binarizar,          "#9b59b6"),
            ("Negativo",           self.negativo,           "#c0392b"),
            ("Fusionar imágenes",  self.fusionar_imagenes,  "#e07b39"),
        ]

        for text, cmd, color in actions:
            tk.Button(right, text=text, command=cmd,
                    bg=color, fg="white", font=("Arial", 9),
                    relief="flat", cursor="hand2",
                    width=28).pack(pady=2)

    # ─────────────────────────────────────────
    # ACCIONES DE LOS BOTONES (por ahora vacías)
    # Las iremos completando en los próximos pasos
    # ─────────────────────────────────────────

    def explorar_imagen(self):
        path = filedialog.askopenfilename(
            filetypes=[("Imágenes", "*.jpg *.jpeg *.png *.bmp")])
        if path:
            self.path_var.set(path)

    def cargar_imagen(self):
        path = self.path_var.get()
        if not path:
            messagebox.showwarning("Atención", "Primero explora una imagen.")
            return
        self.processor.load_image(path)
        self._mostrar_imagen(self.processor.current_image)

    def guardar_imagen(self):
        pass  # Lo implementamos pronto

    def restaurar_imagen(self):
        img = self.processor.reset_image()
        if img:
            self._mostrar_imagen(img)

    def actualizar(self):
        """Aplica brillo y contraste según los valores actuales de los sliders."""
        if self.processor.original_image is None:
            messagebox.showwarning("Atención", "Primero carga una imagen.")
            return

        img = self.processor.apply_brightness_contrast(
            brightness = self.brightness_var.get(),
            contrast   = self.contrast_var.get()
        )
        self._mostrar_imagen(img)

    def mostrar_histograma(self):
        pass  # Lo implementamos pronto

    def binarizar(self):
        pass  # Lo implementamos pronto

    def negativo(self):
        pass  # Lo implementamos pronto

    def fusionar_imagenes(self):
        pass  # Lo implementamos pronto

    # ─────────────────────────────────────────
    # UTILIDAD: mostrar imagen en el panel
    # ─────────────────────────────────────────

    def _mostrar_imagen(self, pil_image):
        """Redimensiona la imagen para que quepa en el panel y la muestra."""
        max_w, max_h = 700, 540
        img = pil_image.copy()
        img.thumbnail((max_w, max_h))           # Mantiene proporción automáticamente

        self.tk_image = ImageTk.PhotoImage(img) # Tkinter necesita este formato especial
        self.img_label.configure(image=self.tk_image, text="")