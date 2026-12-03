# -*- coding: utf-8 -*-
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
