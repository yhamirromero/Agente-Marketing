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
