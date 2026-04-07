# procesadorImagenes.py
# Este módulo se encarga de toda la manipulación de imágenes.
# Lo separamos de la interfaz para mantener el código organizado.

import numpy as np
from PIL import Image

class ImageProcessor:
    """
    Clase que gestiona las operaciones sobre imágenes.
    Guarda la imagen original para poder restaurarla en cualquier momento.
    """

    def __init__(self):
        self.original_image = None   # Imagen tal como se cargó del disco
        self.current_image  = None   # Imagen con los ajustes aplicados

    # ─────────────────────────────────────────
    # CARGA Y GUARDADO
    # ─────────────────────────────────────────

    def load_image(self, path):
        """Carga una imagen desde una ruta y la convierte a RGB."""
        self.original_image = Image.open(path).convert("RGB")
        self.current_image  = self.original_image.copy()
        return self.current_image

    def save_image(self, path):
        """Guarda la imagen actual en el disco."""
        if self.current_image:
            self.current_image.save(path)

    def reset_image(self):
        """Restaura la imagen a su estado original."""
        if self.original_image:
            self.current_image = self.original_image.copy()
        return self.current_image

    def get_numpy_array(self):
        """Convierte la imagen actual a un array de NumPy (matriz de píxeles)."""
        if self.current_image:
            return np.array(self.current_image)
        return None

    # ─────────────────────────────────────────
    # TRANSFORMACIONES BÁSICAS
    # ─────────────────────────────────────────

    def apply_brightness(self, value):
        """
        Ajusta el brillo sumando o restando un valor a cada píxel.
        value positivo = más claro / value negativo = más oscuro.
        np.clip asegura que los valores se mantengan entre 0 y 255.
        """
        if self.original_image is None:
            return None

        img_array = np.array(self.original_image).astype(np.int16)
        img_array = img_array + value
        img_array = np.clip(img_array, 0, 255).astype(np.uint8)

        self.current_image = Image.fromarray(img_array)
        return self.current_image

    def apply_contrast(self, value):
        """
        Ajusta el contraste usando un factor multiplicador.
        value=0 no cambia nada. Positivo aumenta, negativo reduce.
        La fórmula: pixel = (pixel - 128) * factor + 128
        Esto escala los píxeles alejándolos o acercándolos al gris medio.
        """
        if self.original_image is None:
            return None

        factor = 1 + (value / 100)   # Convierte -100..100 a 0.0..2.0
        img_array = np.array(self.original_image).astype(np.float32)
        img_array = (img_array - 128) * factor + 128
        img_array = np.clip(img_array, 0, 255).astype(np.uint8)

        self.current_image = Image.fromarray(img_array)
        return self.current_image

    def apply_brightness_contrast(self, brightness, contrast):
        """
        Aplica brillo Y contraste juntos sobre la imagen original.
        Siempre parte de la original para no acumular errores.
        """
        if self.original_image is None:
            return None

        factor    = 1 + (contrast / 100)
        img_array = np.array(self.original_image).astype(np.float32)

        # Primero contraste, luego brillo
        img_array = (img_array - 128) * factor + 128
        img_array = img_array + brightness
        img_array = np.clip(img_array, 0, 255).astype(np.uint8)

        self.current_image = Image.fromarray(img_array)
        return self.current_image

    # ─────────────────────────────────────────
    # TRANSFORMACIONES GEOMÉTRICAS
    # ─────────────────────────────────────────

    def apply_rotation(self, angle):
        """
        Rota la imagen el número de grados indicado.
        expand=True ajusta el tamaño del canvas para que no se corte la imagen.
        """
        if self.original_image is None:
            return None

        # PIL rota en sentido antihorario; usamos expand para no recortar esquinas
        self.current_image = self.original_image.rotate(
            -angle,          # negativo = sentido horario (más intuitivo)
            expand=True,
            resample=Image.BICUBIC
        )
        return self.current_image

    def apply_zoom(self, factor):
        """
        Amplía o reduce la imagen usando un factor (1.0 = sin cambio).
        El resultado se recorta/centra para mantener el tamaño original.
        """
        if self.original_image is None:
            return None

        w, h   = self.original_image.size
        new_w  = int(w * factor)
        new_h  = int(h * factor)

        # Redimensionar con alta calidad
        resized = self.original_image.resize((new_w, new_h), Image.LANCZOS)

        if factor >= 1.0:
            # Recortar el centro para mantener el tamaño original
            left = (new_w - w) // 2
            top  = (new_h - h) // 2
            self.current_image = resized.crop((left, top, left + w, top + h))
        else:
            # Pegar sobre fondo negro centrado
            canvas = Image.new("RGB", (w, h), (0, 0, 0))
            paste_x = (w - new_w) // 2
            paste_y = (h - new_h) // 2
            canvas.paste(resized, (paste_x, paste_y))
            self.current_image = canvas

        return self.current_image

    def apply_all_transforms(self, brightness, contrast, rotation, zoom):
        """
        Aplica en orden: brillo → contraste → rotación → zoom,
        partiendo siempre de la imagen original para evitar errores acumulados.
        """
        if self.original_image is None:
            return None

        # 1. Brillo y contraste con NumPy
        factor    = 1 + (contrast / 100)
        img_array = np.array(self.original_image).astype(np.float32)
        img_array = (img_array - 128) * factor + 128
        img_array = img_array + brightness
        img_array = np.clip(img_array, 0, 255).astype(np.uint8)
        img = Image.fromarray(img_array)

        # 2. Rotación
        if rotation != 0:
            img = img.rotate(-rotation, expand=True, resample=Image.BICUBIC)

        # 3. Zoom
        if zoom != 1.0:
            w, h   = img.size
            new_w  = int(w * zoom)
            new_h  = int(h * zoom)
            resized = img.resize((new_w, new_h), Image.LANCZOS)

            if zoom >= 1.0:
                left = (new_w - w) // 2
                top  = (new_h - h) // 2
                img  = resized.crop((left, top, left + w, top + h))
            else:
                canvas  = Image.new("RGB", (w, h), (0, 0, 0))
                paste_x = (w - new_w) // 2
                paste_y = (h - new_h) // 2
                canvas.paste(resized, (paste_x, paste_y))
                img = canvas

        self.current_image = img
        return self.current_image

    # ─────────────────────────────────────────
    # FILTROS DE COLOR
    # ─────────────────────────────────────────

    def apply_channel_filter(self, r=True, g=True, b=True,
                              c=False, m=False, y=False):
        """
        Muestra solo los canales RGB o CMY seleccionados.
        - Canales RGB: pone en 0 los canales no marcados.
        - Canales CMY: convierte a CMY, aplica la selección y vuelve a RGB.
        Si hay canales CMY activos, tienen prioridad sobre los RGB.
        """
        if self.original_image is None:
            return None

        img_array = np.array(self.original_image).astype(np.float32)

        if c or m or y:
            # Convertir RGB → CMY  (valores en rango 0-255)
            cmy = 255 - img_array          # C = 255-R, M = 255-G, Y = 255-B

            # Apagar canales no seleccionados (ponerlos en 0 → blanco en CMY)
            if not c: cmy[:, :, 0] = 0
            if not m: cmy[:, :, 1] = 0
            if not y: cmy[:, :, 2] = 0

            # Volver a RGB
            result = np.clip(255 - cmy, 0, 255).astype(np.uint8)
        else:
            # Modo RGB puro
            result = img_array.copy()
            if not r: result[:, :, 0] = 0
            if not g: result[:, :, 1] = 0
            if not b: result[:, :, 2] = 0
            result = np.clip(result, 0, 255).astype(np.uint8)

        self.current_image = Image.fromarray(result)
        return self.current_image

    def apply_negative(self):
        """
        Invierte el valor de cada píxel: negativo = 255 - pixel.
        Equivale a una inversión fotográfica.
        """
        if self.original_image is None:
            return None

        img_array = np.array(self.original_image).astype(np.uint8)
        negative  = 255 - img_array

        self.current_image = Image.fromarray(negative)
        return self.current_image

    def apply_threshold(self, threshold=128):
        """
        Binariza la imagen: convierte cada píxel a blanco (255) o negro (0)
        según si su luminancia supera el umbral dado.
        Usa la fórmula estándar de luminancia perceptual (ITU-R BT.601).
        """
        if self.original_image is None:
            return None

        img_array = np.array(self.original_image).astype(np.float32)

        # Calcular luminancia perceptual
        luminance = (0.299 * img_array[:, :, 0] +
                     0.587 * img_array[:, :, 1] +
                     0.114 * img_array[:, :, 2])

        # Crear imagen binaria en escala de grises y convertir a RGB
        binary    = np.where(luminance >= threshold, 255, 0).astype(np.uint8)
        rgb_bin   = np.stack([binary, binary, binary], axis=-1)

        self.current_image = Image.fromarray(rgb_bin)
        return self.current_image

    def apply_blend(self, second_image_path, alpha=0.5):
        """
        Fusiona la imagen actual con una segunda imagen.
        alpha=0.0 → solo imagen original
        alpha=1.0 → solo segunda imagen
        Las dos imágenes se redimensionan a un tamaño común (la original).
        """
        if self.original_image is None:
            return None

        second = Image.open(second_image_path).convert("RGB")
        # Redimensionar la segunda imagen al tamaño de la original
        second = second.resize(self.original_image.size, Image.LANCZOS)

        arr1 = np.array(self.original_image).astype(np.float32)
        arr2 = np.array(second).astype(np.float32)

        # Mezcla lineal: resultado = (1 - alpha) * img1 + alpha * img2
        blended = (1 - alpha) * arr1 + alpha * arr2
        blended = np.clip(blended, 0, 255).astype(np.uint8)

        self.current_image = Image.fromarray(blended)
        return self.current_image

    # ─────────────────────────────────────────
    # ANÁLISIS
    # ─────────────────────────────────────────

    def get_histogram(self):
        """
        Calcula el histograma de los canales R, G y B.
        Devuelve un diccionario con arrays de 256 valores para cada canal.
        """
        if self.current_image is None:
            return None

        img_array = np.array(self.current_image)

        histogram = {
            "R": np.bincount(img_array[:, :, 0].flatten(), minlength=256),
            "G": np.bincount(img_array[:, :, 1].flatten(), minlength=256),
            "B": np.bincount(img_array[:, :, 2].flatten(), minlength=256),
        }
        return histogram
