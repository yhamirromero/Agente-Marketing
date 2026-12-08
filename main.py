# -*- coding: utf-8 -*-
"""
main.py - Servidor web FastAPI para Agente de Marketing
Servidor completo con endpoints de generacion y descarga.
"""

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse
from pathlib import Path
import shutil
import sys

RAIZ = Path(__file__).resolve().parent
sys.path.insert(0, str(RAIZ))

# Importar modulos de edicion de forma tolerante
try:
    from motor_edicion import ProcesadorImagen, ProcesadorVideo
except ImportError as e:
    print(f"[AVISO] No se pudieron importar modulos: {e}")
    ProcesadorImagen = None
    ProcesadorVideo = None

app = FastAPI(title="Agente Marketing Pachuca", version="1.0")

@app.get("/")
def raiz():
    """Endpoint raiz - verifica que el servidor esta activo."""
    return {"mensaje": "Agente de Marketing activo", "version": "1.0"}

@app.get("/health")
def health():
    """Health check para monitoreo."""
    return {"status": "healthy"}

@app.post("/generar/")
async def generar_contenido(
    archivo: UploadFile = File(...),
    cliente: str = Form("cliente_ejemplo"),
    texto: str = Form(""),
    formatos: str = Form("post,historia")
):
    """
    Genera contenido de marketing personalizado.
    
    Recibe una imagen y genera post, historia y/o reel
    aplicando el branding del cliente especificado.
    """
    try:
        # Guardar archivo temporal en carpeta input
        ruta_temp = RAIZ / "input" / archivo.filename
        ruta_temp.parent.mkdir(exist_ok=True)
        with open(ruta_temp, "wb") as buffer:
            shutil.copyfileobj(archivo.file, buffer)
        
        resultados = []
        formatos_lista = [f.strip() for f in formatos.split(",")]
        
        # Generar post cuadrado 1080x1080
        if "post" in formatos_lista and ProcesadorImagen:
            try:
                proc = ProcesadorImagen(cliente, RAIZ)
                ruta = proc.crear_post_cuadrado(
                    ruta_temp, 
                    texto_superior=texto.upper()
                )
                resultados.append({
                    "tipo": "post", 
                    "ruta": str(ruta)
                })
            except Exception as e:
                print(f"[ERROR] Post: {e}")
        
        # Generar historia vertical 1080x1920
        if "historia" in formatos_lista and ProcesadorImagen:
            try:
                proc = ProcesadorImagen(cliente, RAIZ)
                ruta = proc.crear_historia_vertical(
                    ruta_temp, 
                    texto_central=texto
                )
                resultados.append({
                    "tipo": "historia", 
                    "ruta": str(ruta)
                })
            except Exception as e:
                print(f"[ERROR] Historia: {e}")
        
        # Generar reel vertical con FFmpeg
        if "reel" in formatos_lista and ProcesadorVideo:
            try:
                pv = ProcesadorVideo(cliente, RAIZ)
                ruta = pv.crear_reel_desde_imagen(
                    ruta_temp, 
                    texto=texto
                )
                if ruta:
                    resultados.append({
                        "tipo": "reel", 
                        "ruta": str(ruta)
                    })
            except Exception as e:
                print(f"[ERROR] Reel: {e}")
        
        # Limpiar archivo temporal de entrada
        ruta_temp.unlink(missing_ok=True)
        
        return {
            "status": "ok",
            "archivos_generados": len(resultados),
            "resultados": resultados
        }
        
    except Exception as e:
        raise HTTPException(status_code=
