# ui.py
# Este módulo construye la interfaz gráfica del visor.
# Usa Tkinter, que ya viene incluido con Python.

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import ImageTk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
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
        self._build_top_bar()
        self._build_image_panel()
        self._build_controls()

    def _build_top_bar(self):
        """Barra superior con campo de ruta y botones principales."""
        top = tk.Frame(self.root, bg="#dce3ec", pady=6)
        top.pack(side=tk.TOP, fill=tk.X)

        tk.Label(top, text="Archivo de imagen:",
                bg="#dce3ec", font=("Arial", 9)).pack(side=tk.LEFT, padx=(10,4))

        self.path_var = tk.StringVar()
        tk.Entry(top, textvariable=self.path_var,
                width=55, font=("Arial", 9)).pack(side=tk.LEFT, padx=4)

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
    # ACCIONES DE LOS BOTONES
    # ─────────────────────────────────────────

    def explorar_imagen(self):
        """Abre el diálogo del sistema para seleccionar un archivo de imagen."""
        path = filedialog.askopenfilename(
            filetypes=[("Imágenes", "*.jpg *.jpeg *.png *.bmp")])
        if path:
            self.path_var.set(path)

    def cargar_imagen(self):
        """Carga la imagen cuya ruta está en el campo de texto."""
        path = self.path_var.get()
        if not path:
            messagebox.showwarning("Atención", "Primero explora una imagen.")
            return
        try:
            self.processor.load_image(path)
            # Reiniciar todos los sliders al cargar una nueva imagen
            self.brightness_var.set(0)
            self.contrast_var.set(0)
            self.rotation_var.set(0)
            self.zoom_var.set(1.0)
            self.threshold_var.set(128)
            self.blend_var.set(0.5)
            self._mostrar_imagen(self.processor.current_image)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar la imagen:\n{e}")

    def guardar_imagen(self):
        """
        Abre un diálogo para elegir dónde guardar la imagen actual.
        Soporta JPG, PNG y BMP.
        """
        if self.processor.current_image is None:
            messagebox.showwarning("Atención", "No hay imagen para guardar.")
            return

        path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[
                ("PNG",  "*.png"),
                ("JPEG", "*.jpg *.jpeg"),
                ("BMP",  "*.bmp"),
            ]
        )
        if path:
            try:
                self.processor.save_image(path)
                messagebox.showinfo("Guardado", f"Imagen guardada en:\n{path}")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo guardar:\n{e}")

    def restaurar_imagen(self):
        """Descarta todos los cambios y vuelve a la imagen original."""
        img = self.processor.reset_image()
        if img:
            # Reiniciar sliders visualmente
            self.brightness_var.set(0)
            self.contrast_var.set(0)
            self.rotation_var.set(0)
            self.zoom_var.set(1.0)
            self.threshold_var.set(128)
            self.blend_var.set(0.5)
            self._mostrar_imagen(img)

    def actualizar(self):
        """
        Lee los valores de TODOS los sliders y aplica las transformaciones
        en orden: brillo → contraste → rotación → zoom.
        También aplica el filtro de canales RGB/CMY si hay cambios.
        Siempre parte de la imagen original para evitar degradación.
        """
        if self.processor.original_image is None:
            messagebox.showwarning("Atención", "Primero carga una imagen.")
            return

        # 1. Brillo + contraste + rotación + zoom en una sola pasada
        img = self.processor.apply_all_transforms(
            brightness = self.brightness_var.get(),
            contrast   = self.contrast_var.get(),
            rotation   = self.rotation_var.get(),
            zoom       = self.zoom_var.get()
        )

        # 2. Filtro de canales (si alguno está desactivado o CMY activo)
        usar_cmy = self.ch_c.get() or self.ch_m.get() or self.ch_y.get()
        canales_rgb_completos = (self.ch_r.get() and self.ch_g.get() and self.ch_b.get())

        if usar_cmy or not canales_rgb_completos:
            # Guardamos el resultado del paso anterior como "original temporal"
            temp_original = self.processor.original_image
            self.processor.original_image = self.processor.current_image

            img = self.processor.apply_channel_filter(
                r=self.ch_r.get(), g=self.ch_g.get(), b=self.ch_b.get(),
                c=self.ch_c.get(), m=self.ch_m.get(), y=self.ch_y.get()
            )
            # Restaurar la original real
            self.processor.original_image = temp_original

        self._mostrar_imagen(img)

    def mostrar_histograma(self):
        """
        Calcula y muestra el histograma RGB de la imagen actual
        en una ventana emergente usando Matplotlib.
        """
        if self.processor.current_image is None:
            messagebox.showwarning("Atención", "Primero carga una imagen.")
            return

        histograma = self.processor.get_histogram()
        if histograma is None:
            return

        # Crear ventana emergente
        ventana = tk.Toplevel(self.root)
        ventana.title("Histograma RGB")
        ventana.geometry("700x420")
        ventana.configure(bg="#1e1e1e")

        # Crear figura de Matplotlib
        fig, ax = plt.subplots(figsize=(6.8, 3.8), facecolor="#1e1e1e")
        ax.set_facecolor("#2b2b2b")

        colores = {"R": "#e74c3c", "G": "#2ecc71", "B": "#3498db"}
        x = range(256)

        for canal, color in colores.items():
            ax.plot(x, histograma[canal], color=color,
                    linewidth=1.2, label=canal, alpha=0.85)

        ax.set_xlim(0, 255)
        ax.set_title("Distribución de intensidad por canal",
                     color="white", fontsize=11)
        ax.set_xlabel("Intensidad (0–255)", color="#aaaaaa", fontsize=9)
        ax.set_ylabel("Número de píxeles",  color="#aaaaaa", fontsize=9)
        ax.tick_params(colors="#aaaaaa")
        ax.legend(facecolor="#333333", labelcolor="white", fontsize=9)

        for spine in ax.spines.values():
            spine.set_edgecolor("#555555")

        fig.tight_layout()

        # Incrustar la figura en la ventana de Tkinter
        canvas = FigureCanvasTkAgg(fig, master=ventana)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # Botón para cerrar
        tk.Button(ventana, text="Cerrar", command=ventana.destroy,
                  bg="#e74c3c", fg="white", relief="flat",
                  font=("Arial", 9), cursor="hand2").pack(pady=6)

    def binarizar(self):
        """
        Convierte la imagen a blanco y negro usando el umbral del slider.
        Cada píxel cuya luminancia supere el umbral → blanco, si no → negro.
        """
        if self.processor.original_image is None:
            messagebox.showwarning("Atención", "Primero carga una imagen.")
            return

        img = self.processor.apply_threshold(self.threshold_var.get())
        self._mostrar_imagen(img)

    def negativo(self):
        """Invierte todos los colores de la imagen (efecto negativo fotográfico)."""
        if self.processor.original_image is None:
            messagebox.showwarning("Atención", "Primero carga una imagen.")
            return

        img = self.processor.apply_negative()
        self._mostrar_imagen(img)

    def fusionar_imagenes(self):
        """
        Pide al usuario una segunda imagen y la fusiona con la actual
        usando el valor de alpha del slider de Fusión.
        alpha=0 → solo imagen original / alpha=1 → solo segunda imagen.
        """
        if self.processor.original_image is None:
            messagebox.showwarning("Atención", "Primero carga una imagen base.")
            return

        second_path = filedialog.askopenfilename(
            title="Selecciona la segunda imagen",
            filetypes=[("Imágenes", "*.jpg *.jpeg *.png *.bmp")]
        )
        if not second_path:
            return   # El usuario canceló

        try:
            alpha = self.blend_var.get()
            img   = self.processor.apply_blend(second_path, alpha)
            self._mostrar_imagen(img)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo fusionar:\n{e}")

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
