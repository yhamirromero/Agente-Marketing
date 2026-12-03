# -*- coding: utf-8 -*-
"""procesador_imagen.py - Edicion de imagenes"""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import json

class ProcesadorImagen:
    def __init__(self, cliente_id, raiz):
        self.cliente_id = cliente_id
        self.raiz = raiz
        self.config = self._cargar_config()
        self.output_dir = raiz / "output" / cliente_id
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def _cargar_config(self):
        p = self.raiz / "branding_kits" / self.cliente_id / "config.json"
        if not p.exists():
            raise FileNotFoundError(f"No existe config.json para {self.cliente_id}")
        with open(p, "r") as f:
            return json.load(f)

    def _cargar_fuente(self, tamano):
        try:
            return ImageFont.truetype("arial.ttf", tamano)
        except Exception:
            return ImageFont.load_default()

    def crear_post_cuadrado(self, imagen_path, texto_superior="", texto_inferior=""):
        img = Image.open(imagen_path).convert("RGB")
        img.thumbnail((1080, 1080), Image.Resampling.LANCZOS)
        lienzo = Image.new("RGB", (1080, 1080), self.config["colores"]["fondo"])
        lienzo.paste(img, ((1080 - img.width) // 2, (1080 - img.height) // 2))
        draw = ImageDraw.Draw(lienzo)
        if texto_superior:
            f = self._cargar_fuente(60)
            bbox = draw.textbbox((0, 0), texto_superior, font=f)
            w = bbox[2] - bbox[0]
            x = (1080 - w) // 2
            draw.rectangle([x - 20, 30, x + w + 20, 110], fill=(0, 0, 0, 180))
            draw.text((x, 40), texto_superior, font=f, fill=self.config["colores"]["texto"])
        if texto_inferior:
            f = self._cargar_fuente(50)
            bbox = draw.textbbox((0, 0), texto_inferior, font=f)
            w = bbox[2] - bbox[0]
            x = (1080 - w) // 2
            draw.rectangle([x - 20, 970, x + w + 20, 1050], fill=(0, 0, 0, 180))
            draw.text((x, 980), texto_inferior, font=f, fill=self.config["colores"]["texto"])
        out = self.output_dir / f"post_{Path(imagen_path).stem}.png"
        lienzo.save(out, quality=95)
        return out

    def crear_historia_vertical(self, imagen_path, texto_central=""):
        img = Image.open(imagen_path).convert("RGB")
        img.thumbnail((1080, 1920), Image.Resampling.LANCZOS)
        lienzo = Image.new("RGB", (1080, 1920), self.config["colores"]["fondo"])
        lienzo.paste(img, ((1080 - img.width) // 2, (1920 - img.height) // 2))
        if texto_central:
            draw = ImageDraw.Draw(lienzo)
            f = self._cargar_fuente(70)
            bbox = draw.textbbox((0, 0), texto_central, font=f)
            w = bbox[2] - bbox[0]
            h = bbox[3] - bbox[1]
            x = (1080 - w) // 2
            y = 960 - h // 2
            draw.rectangle([x - 30, y - 20, x + w + 30, y + h + 20], fill=(0, 0, 0, 180))
            draw.text((x, y), texto_central, font=f, fill=self.config["colores"]["texto"])
        out = self.output_dir / f"historia_{Path(imagen_path).stem}.png"
        lienzo.save(out, quality=95)
        return out

class ErrorEdicion(Exception):
    pass
