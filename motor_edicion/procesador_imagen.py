# -*- coding: utf-8 -*-
"""
procesador_imagen.py - Editor Inteligente Adaptativo
Usa analisis visual para colocar elementos donde mejor se vean.
"""

from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import json
from motor_edicion.analizador_imagen import AnalizadorImagen


class ProcesadorImagen:
    """Edita imagenes aplicando branding adaptativo basado en analisis visual."""
    
    def __init__(self, cliente_id: str, raiz: Path):
        self.cliente_id = cliente_id
        self.raiz = raiz
        self.config = self._cargar_config()
        self.output_dir = raiz / "output" / cliente_id
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.analizador = AnalizadorImagen()
    
    def _cargar_config(self) -> dict:
        """Carga configuracion completa del cliente."""
        config_path = self.raiz / "branding_kits" / self.cliente_id / "config.json"
        if not config_path.exists():
            raise FileNotFoundError(f"No existe config.json para: {self.cliente_id}")
        with open(config_path, "r", encoding="utf-8") as f:
            return json.load(f)
    
    def crear_post_cuadrado(self, imagen_path: Path, texto_superior: str = "", texto_inferior: str = "") -> Path:
        """Genera post 1080x1080 con edicion adaptativa."""
        # 1. Analizar imagen PRIMERO
        analisis = self.analizador.analizar(imagen_path)
        
        # 2. Abrir y redimensionar
        img = Image.open(imagen_path).convert("RGB")
        img.thumbnail((1080, 1080), Image.Resampling.LANCZOS)
        
        # 3. Crear lienzo
        lienzo = Image.new("RGB", (1080, 1080), self.config["colores"]["fondo"])
        x_img = (1080 - img.width) // 2
        y_img = (1080 - img.height) // 2
        lienzo.paste(img, (x_img, y_img))
        
        draw = ImageDraw.Draw(lienzo)
        
        # 4. Determinar color de texto segun brillo de zona segura
        brillo_zona = analisis["brillo_promedio"]
        color_texto = "#FFFFFF" if brillo_zona < 128 else "#000000"
        color_fondo_texto = (0, 0, 0, 180) if brillo_zona >= 128 else (255, 255, 255, 180)
        
        # 5. Texto superior adaptativo
        if texto_superior:
            fuente = self._cargar_fuente(60)
            bbox = draw.textbbox((0, 0), texto_superior, font=fuente)
            tw = bbox[2] - bbox[0]
            tx = (1080 - tw) // 2
            
            draw.rectangle([tx - 20, 30, tx + tw + 20, 110], fill=color_fondo_texto)
            draw.text((tx, 40), texto_superior, font=fuente, fill=color_texto)
        
        # 6. Texto inferior adaptativo
        if texto_inferior:
            fuente = self._cargar_fuente(50)
            bbox = draw.textbbox((0, 0), texto_inferior, font=fuente)
            tw = bbox[2] - bbox[0]
            tx = (1080 - tw) // 2
            
            draw.rectangle([tx - 20, 970, tx + tw + 20, 1050], fill=color_fondo_texto)
            draw.text((tx, 980), texto_inferior, font=fuente, fill=color_texto)
        
        # 7. Guardar
        output_path = self.output_dir / f"post_{Path(imagen_path).stem}.png"
        lienzo.save(output_path, quality=95)
        return output_path
    
    def crear_historia_vertical(self, imagen_path: Path, texto_central: str = "") -> Path:
        """Genera historia 1080x1920 con texto en zona segura detectada por IA."""
        # 1. Analizar imagen
        analisis = self.analizador.analizar(imagen_path)
        
        # 2. Preparar lienzo
        img = Image.open(imagen_path).convert("RGB")
        img.thumbnail((1080, 1920), Image.Resampling.LANCZOS)
        
        lienzo = Image.new("RGB", (1080, 1920), self.config["colores"]["fondo"])
        x_img = (1080 - img.width) // 2
        y_img = (1920 - img.height) // 2
        lienzo.paste(img, (x_img, y_img))
        
        # 3. Colocar texto en ZONA SEGURA detectada
        if texto_central:
            draw = ImageDraw.Draw(lienzo)
            fuente = self._cargar_fuente(70)
            bbox = draw.textbbox((0, 0), texto_central, font=fuente)
            tw = bbox[2] - bbox[0]
            th = bbox[3] - bbox[1]
            
            # Usar coordenadas de zona segura del analisis
            zx = analisis["zona_segura"]["centro_x"] - tw // 2
            zy = analisis["zona_segura"]["centro_y"] - th // 2
            
            # Ajustar si sale de limites seguros
            zx = max(20, min(zx, 1060 - tw))
            zy = max(200, min(zy, 1700 - th))
            
            # Color adaptativo
            brillo = analisis["brillo_promedio"]
            color_txt = "#FFF" if brillo < 128 else "#000"
            color_bg = (0, 0, 0, 180) if brillo >= 128 else (255, 255, 255, 180)
            
            draw.rectangle([zx - 30, zy - 20, zx + tw + 30, zy + th + 20], fill=color_bg)
            draw.text((zx, zy), texto_central, font=fuente, fill=color_txt)
        
        # 4. Guardar
        output_path = self.output_dir / f"historia_{Path(imagen_path).stem}.png"
        lienzo.save(output_path, quality=95)
        return output_path
    
    def _cargar_fuente(self, tamano: int) -> ImageFont.FreeTypeFont:
        """Carga fuente con fallback seguro."""
        try:
            fp = self.raiz / "branding_kits" / self.cliente_id / self.config["tipografia"]["cuerpo"]
            if fp.exists():
                return ImageFont.truetype(str(fp), tamano)
        except Exception:
            pass
        try:
            return ImageFont.truetype("arial.ttf", tamano)
        except Exception:
            return ImageFont.load_default()


class ErrorEdicion(Exception):
    pass
