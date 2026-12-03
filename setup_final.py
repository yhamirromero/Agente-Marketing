import json
from pathlib import Path

print("Generando proyecto limpio...")

for c in ["motor_edicion", "branding_kits/cliente_ejemplo", "templates", "input", "output"]:
    Path(c).mkdir(parents=True, exist_ok=True)

with open("requirements.txt", "w") as f:
    f.write("fastapi>=0.100.0\nuvicorn>=0.23.0\npython-multipart>=0.0.6\nPillow>=10.0.0\nrequests>=2.31.0\n")

with open("Procfile", "w") as f:
    f.write("web: uvicorn main:app --host 0.0.0.0 --port $PORT\n")

cfg = {"nombre_marca": "Pizzeria La Bella Airosa", "colores": {"primario": "#D62F2F", "secundario": "#F5B942", "texto": "#FFFFFF", "fondo": "#1A1A1A"}, "tipografia": {"titulo": "arialbd.ttf", "cuerpo": "arial.ttf"}, "posicion_logo": "superior_derecha", "estilo": "moderno_juvenil", "hashtag_marca": "#LaBellaAirosa"}
with open("branding_kits/cliente_ejemplo/config.json", "w") as f:
    json.dump(cfg, f, indent=2)

reel = {"formato": "reel_vertical", "ancho": 1080, "alto": 1920, "fps": 30, "duracion_seg_defecto": 8, "zoom": {"inicial": 1.0, "final": 1.10}, "logo": {"ancho_rel": 0.16, "posicion": "superior_derecha"}, "subtitulo": {"centro_y_rel": 0.80, "alpha_fondo": 180}}
with open("templates/reel_vertical.json", "w") as f:
    json.dump(reel, f, indent=2)

hist = {"formato": "historia_vertical", "ancho": 1080, "alto": 1920, "zona_segura": {"arriba_px": 200, "abajo_px": 300}, "logo": {"ancho_rel": 0.15}, "texto": {"central": {"tamano_rel": 0.075, "alpha_fondo": 180}}}
with open("templates/historia_vertical.json", "w") as f:
    json.dump(hist, f, indent=2)

post = {"formato": "post_cuadrado", "ancho": 1080, "alto": 1080, "logo": {"ancho_rel": 0.15, "posicion": "superior_derecha"}}
with open("templates/post_cuadrado.json", "w") as f:
    json.dump(post, f, indent=2)

init = '''# -*- coding: utf-8 -*-
"""motor_edicion - Nucleo del sistema"""
from pathlib import Path as _Path
__version__ = "1.0.0"
RAIZ_PROYECTO = _Path(__file__).resolve().parent.parent
try:
    from motor_edicion.procesador_imagen import ProcesadorImagen, ErrorEdicion
except Exception as _e:
    ProcesadorImagen = None
    ErrorEdicion = Exception
    print(f"[AVISO] procesador_imagen: {_e}")
try:
    from motor_edicion.procesador_video import ProcesadorVideo, ErrorVideo, ffmpeg_disponible
except Exception as _e:
    ProcesadorVideo = None
    ErrorVideo = Exception
    def ffmpeg_disponible():
        return False
    print(f"[AVISO] procesador_video: {_e}")
try:
    from motor_edicion.generador_carrusel import GeneradorCarrusel, ErrorCarrusel
except Exception as _e:
    GeneradorCarrusel = None
    ErrorCarrusel = Exception
    print(f"[AVISO] generador_carrusel: {_e}")
try:
    from motor_edicion.generador_copy import GeneradorCopy, ErrorCopy
except Exception as _e:
    GeneradorCopy = None
    ErrorCopy = Exception
    print(f"[AVISO] generador_copy: {_e}")
__all__ = ["ProcesadorImagen", "ErrorEdicion", "ProcesadorVideo", "ErrorVideo", "ffmpeg_disponible", "GeneradorCarrusel", "ErrorCarrusel", "GeneradorCopy", "ErrorCopy", "RAIZ_PROYECTO", "__version__"]
'''
with open("motor_edicion/__init__.py", "w") as f:
    f.write(init)

proc_img = '''# -*- coding: utf-8 -*-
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
'''
with open("motor_edicion/procesador_imagen.py", "w") as f:
    f.write(proc_img)

proc_vid = '''# -*- coding: utf-8 -*-
"""procesador_video.py - Reels con FFmpeg"""
import subprocess
from pathlib import Path
import json

def ffmpeg_disponible():
    try:
        subprocess.run(["ffmpeg", "-version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        return True
    except Exception:
        return False

class ProcesadorVideo:
    def __init__(self, cliente_id, raiz):
        self.cliente_id = cliente_id
        self.raiz = raiz
        self.output_dir = raiz / "output" / cliente_id
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def crear_reel_desde_imagen(self, imagen_path, duracion_seg=8, texto=""):
        if not ffmpeg_disponible():
            print("[ERROR] FFmpeg no disponible")
            return None
        out = self.output_dir / f"reel_{Path(imagen_path).stem}.mp4"
        cmd = ["ffmpeg", "-y", "-loop", "1", "-t", str(duracion_seg), "-i", str(imagen_path), "-vf", f"scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,zoompan=z='min(zoom+0.002,1.2)':d={int(duracion_seg*30)}:s=1080x1920:fps=30", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-r", "30", str(out)]
        try:
            subprocess.run(cmd, check=True, capture_output=True, text=True)
            return out
        except subprocess.CalledProcessError as e:
            print(f"[ERROR] FFmpeg: {e.stderr}")
            return None

class ErrorVideo(Exception):
    pass
'''
with open("motor_edicion/procesador_video.py", "w") as f:
    f.write(proc_vid)

gen_car = '''# -*- coding: utf-8 -*-
"""generador_carrusel.py"""
class GeneradorCarrusel:
    def __init__(self, cliente_id, procesador_imagen, raiz):
        self.cliente_id = cliente_id
        self.proc = procesador_imagen
        self.raiz = raiz

    def crear_carrusel_desde_una_imagen(self, imagen_path, textos_por_slide):
        slides = []
        for i, texto in enumerate(textos_por_slide, 1):
            r = self.proc.crear_post_cuadrado(imagen_path, texto_superior=texto, texto_inferior=f"{i}/{len(textos_por_slide)}")
            slides.append(r)
        return slides

class ErrorCarrusel(Exception):
    pass
'''
with open("motor_edicion/generador_carrusel.py", "w") as f:
    f.write(gen_car)

gen_copy = '''# -*- coding: utf-8 -*-
"""generador_copy.py"""
class GeneradorCopy:
    def __init__(self, proveedor="local"):
        self.proveedor = proveedor

    def generar_copy_para_post(self, descripcion, tono="casual"):
        return f"{descripcion} No te lo pierdas. #Pachuca"

    def generar_copy_para_historia(self, promocion):
        return f"{promocion} Solo por tiempo limitado."

class ErrorCopy(Exception):
    pass
'''
with open("motor_edicion/generador_copy.py", "w") as f:
    f.write(gen_copy)

main = '''# -*- coding: utf-8 -*-
"""main.py - Servidor FastAPI"""
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from pathlib import Path
import shutil
import sys

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ))

try:
    from motor_edicion import ProcesadorImagen, ProcesadorVideo
except ImportError as e:
    print(f"[AVISO] modulos: {e}")
    ProcesadorImagen = None
    ProcesadorVideo = None

app = FastAPI(title="Agente Marketing Pachuca")

@app.get("/")
def raiz():
    return {"mensaje": "Agente de Marketing activo", "version": "1.0"}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.post("/generar/")
async def generar(archivo: UploadFile = File(...), cliente: str = Form("cliente_ejemplo"), texto: str = Form(""), formatos: str = Form("post,historia")):
    try:
        ruta = RAIZ / "input" / archivo.filename
        ruta.parent.mkdir(exist_ok=True)
        with open(ruta, "wb") as b:
            shutil.copyfileobj(archivo.file, b)
        res = []
        fl = [x.strip() for x in formatos.split(",")]
        if "post" in fl and ProcesadorImagen:
            p = ProcesadorImagen(cliente, RAIZ)
            r = p.crear_post_cuadrado(ruta, texto_superior=texto.upper())
            res.append({"tipo": "post", "ruta": str(r)})
        if "historia" in fl and ProcesadorImagen:
            p = ProcesadorImagen(cliente, RAIZ)
            r = p.crear_historia_vertical(ruta, texto_central=texto)
            res.append({"tipo": "historia", "ruta": str(r)})
        if "reel" in fl and ProcesadorVideo:
            pv = ProcesadorVideo(cliente, RAIZ)
            r = pv.crear_reel_desde_imagen(ruta, texto=texto)
            if r:
                res.append({"tipo": "reel", "ruta": str(r)})
        ruta.unlink(missing_ok=True)
        return {"status": "ok", "archivos_generados": len(res), "resultados": res}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
'''
with open("main.py", "w") as f:
    f.write(main)

print("PROYECTO LISTO")
