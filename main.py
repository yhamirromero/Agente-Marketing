from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse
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

app = FastAPI(title="Agente Marketing Pachuca", version="1.0")

@app.get("/")
def raiz():
    return {"mensaje": "Agente activo", "version": "1.0"}

@app.get("/health")
def health():
    return {"status": "healthy"}

@app.post("/generar/")
async def generar(
    archivo: UploadFile = File(...),
    cliente: str = Form("cliente_ejemplo"),
    texto: str = Form(""),
    formatos: str = Form("post,historia")
):
    try:
        ruta = RAIZ / "input" / archivo.filename
        ruta.parent.mkdir(exist_ok=True)
        with open(ruta, "wb") as b:
            shutil.copyfileobj(archivo.file, b)
        res = []
        fl = [x.strip() for x in formatos.split(",")]
        if "post" in fl and ProcesadorImagen:
            p = ProcesadorImagen(cliente, RAIZ)
            r = p.crear_post_cuadrado(ruta, texto.upper())
            res.append({"tipo": "post", "ruta": str(r)})
        if "historia" in fl and ProcesadorImagen:
            p = ProcesadorImagen(cliente, RAIZ)
            r = p.crear_historia_vertical(ruta, texto)
            res.append({"tipo": "historia", "ruta": str(r)})
        if "reel" in fl and ProcesadorVideo:
            pv = ProcesadorVideo(cliente, RAIZ)
            r = pv.crear_reel_desde_imagen(ruta, texto=texto)
            if r:
                res.append({"tipo": "reel", "ruta": str(r)})
        ruta.unlink(missing_ok=True)
        return {
            "status": "ok",
            "archivos_generados": len(res),
            "resultados": res
        }
    except Exception as e:
        detail = str(e)
        raise HTTPException(status_code=500, detail=detail)

@app.get("/download/{cliente}/{filename}")
def descargar(cliente: str, filename: str):
    fp = RAIZ / "output" / cliente / filename
    if not fp.exists():
        msg = "Archivo no encontrado"
        raise HTTPException(status_code=404, detail=msg)
    mt = "image/png" if filename.endswith(".png") else "video/mp4"
    return FileResponse(path=fp, filename=filename, media_type=mt)
