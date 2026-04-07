# image_processor.py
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
    # TRANSFORMACIONES
    # ─────────────────────────────────────────

    def apply_brightness(self, value):
        """
        Ajusta el brillo sumando o restando un valor a cada píxel.
        value positivo = más claro / value negativo = más oscuro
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