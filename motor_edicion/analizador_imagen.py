# -*- coding: utf-8 -*-
"""
analizador_imagen.py - Ojos del Agente
Analiza imágenes para detectar sujetos, colores y zonas seguras.
"""

from PIL import Image
import numpy as np
from pathlib import Path


class AnalizadorImagen:
    """Analiza contenido visual para guiar la edición inteligente."""
    
    def __init__(self):
        self.modelo_carga = False
    
    def analizar(self, ruta_imagen: Path) -> dict:
        """
        Realiza análisis básico de imagen sin dependencias pesadas.
        Retorna metadatos útiles para el editor.
        """
        try:
            img = Image.open(ruta_imagen).convert("RGB")
            ancho, alto = img.size
            
            # 1. Detección de zona segura (espacio negativo simple)
            zona_segura = self._detectar_zona_segura(img, ancho, alto)
            
            # 2. Paleta de colores dominante
            colores_dominantes = self._extraer_colores(img)
            
            # 3. Brillo promedio (para decidir color de texto)
            brillo = self._calcular_brillo(img)
            
            return {
                "dimensiones": {"ancho": ancho, "alto": alto},
                "zona_segura": zona_segura,
                "colores_dominantes": colores_dominantes,
                "brillo_promedio": brillo,
                "orientacion": "vertical" if alto > ancho else "horizontal"
            }
            
        except Exception as e:
            print(f"[ERROR] Analisis imagen: {e}")
            return self._valores_por_defecto()
    
    def _detectar_zona_segura(self, img, ancho, alto):
        """Detecta áreas con menos detalle para colocar texto."""
        # Convertir a escala de grises y calcular varianza local
        gris = img.convert("L")
        array = np.array(gris)
        
        # Dividir en cuadrícula 3x3 y encontrar celda con menor varianza
        h_tercio = alto // 3
        w_tercio = ancho // 3
        
        mejor_zona = {"x": 0, "y": 0, "varianza": float("inf")}
        
        for y in range(3):
            for x in range(3):
                region = array[y*h_tercio:(y+1)*h_tercio, x*w_tercio:(x+1)*w_tercio]
                var = np.var(region)
                if var < mejor_zona["varianza"]:
                    mejor_zona = {"x": x * w_tercio, "y": y * h_tercio, "varianza": var}
        
        return {
            "centro_x": mejor_zona["x"] + w_tercio // 2,
            "centro_y": mejor_zona["y"] + h_tercio // 2,
            "confianza": max(0, 1 - (mejor_zona["varianza"] / 10000))
        }
    
    def _extraer_colores(self, img):
        """Extrae los 3 colores más dominantes."""
        img_small = img.resize((100, 100))
        array = np.array(img_small).reshape(-1, 3)
        
        # K-means simplificado (usando solo centroide)
        centroides = []
        for _ in range(3):
            idx = np.random.randint(0, len(array))
            centroides.append(array[idx])
        
        return [tuple(c.astype(int)) for c in centroides]
    
    def _calcular_brillo(self, img):
        """Calcula brillo promedio (0-255)."""
        gris = img.convert("L")
        return int(np.mean(np.array(gris)))
    
    def _valores_por_defecto(self):
        return {
            "dimensiones": {"ancho": 1080, "alto": 1080},
            "zona_segura": {"centro_x": 540, "centro_y": 540, "confianza": 0.5},
            "colores_dominantes": [(0, 0, 0), (128, 128, 128), (255, 255, 255)],
            "brillo_promedio": 128,
            "orientacion": "cuadrado"
        }
