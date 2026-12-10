"""Genera los datos estáticos del tablero a partir del Excel del cliente."""

import json
import re
import shutil
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent
SOURCE_DIR = (
    Path.home()
    / "Dropbox"
    / "Macroandes"
    / "Inversora Macroandes"
)
EXCEL_PATH = SOURCE_DIR / "Tablero Control Cliente.xlsx"
ASSET_DIR = BASE_DIR / "documentos"
OUTPUT_PATH = BASE_DIR / "proyectos.js"
VALUACIONES_PATH = BASE_DIR / "valuaciones.js"
HTML_PATH = BASE_DIR / "index.html"


def clave_orden_archivo(nombre):
    return tuple(
        (0, int(parte)) if parte.isdigit() else (1, parte.casefold())
        for parte in re.split(r"(\d+)", nombre)
    )


def porcentaje(valor):
    if pd.isna(valor):
        return 0.0
    numero = float(valor)
    return round(numero * 100 if 0 <= numero <= 1 else numero, 1)


def actualizar_fecha_html(contenido, momento=None):
    fecha = (momento or datetime.now()).strftime("%d/%m/%Y %H:%M")
    actualizado, coincidencias = re.subn(
        r"(Seguimiento de avance y presupuesto \(Actualización de datos: )[^)]*(\)\.)",
        lambda match: f"{match.group(1)}{fecha}{match.group(2)}",
        contenido,
        count=1,
    )
    if coincidencias != 1:
        raise ValueError("No se encontró la fecha de actualización en index.html")
    return actualizado


def valor_excel_a_json(valor):
    if pd.isna(valor):
        return None
    if isinstance(valor, datetime):
        return valor.isoformat()
    if hasattr(valor, "item"):
        return valor.item()
    return valor


def serializar_valuaciones(tabla):
    columnas = [str(columna) for columna in tabla.columns]
    indice_proyecto = columnas.index("Proyecto")
    filas = []
    for fila in tabla.itertuples(index=False, name=None):
        valores = [valor_excel_a_json(valor) for valor in fila]
        if not valores[indice_proyecto] and not any(
            valor for indice, valor in enumerate(valores) if indice != indice_proyecto
        ):
            continue
        filas.append(valores)

    return {
        "columns": columnas,
        "rows": filas,
    }


def escribir_valuaciones(tabla):
    VALUACIONES_PATH.write_text(
        "window.MACROANDES_VALUACIONES = "
        + json.dumps(
            serializar_valuaciones(tabla),
            ensure_ascii=False,
            separators=(",", ":"),
            allow_nan=False,
        )
        + ";\n",
        encoding="utf-8",
    )


def generar():
    if not EXCEL_PATH.is_file():
        raise FileNotFoundError(f"No se encontró el tablero fuente: {EXCEL_PATH}")

    tabla = pd.read_excel(EXCEL_PATH, sheet_name="Tabla de Control")
    tabla_valuaciones = pd.read_excel(
        EXCEL_PATH, sheet_name="Valuaciones", dtype=object
    )
    requeridas_valuaciones = {
        "Proyecto",
        "Presupuesto",
        "Anticipo",
        "Avance",
        "Monto Ejecutado",
        "Monto Valuación",
    }
    faltantes_valuaciones = requeridas_valuaciones.difference(tabla_valuaciones.columns)
    if faltantes_valuaciones:
        raise ValueError(
            "Faltan columnas en 'Valuaciones': "
            + ", ".join(sorted(faltantes_valuaciones))
        )
    requeridas = {
        "Proyecto",
        "Archivos",
        "Estado",
        "Presupuesto",
        "Cronograma",
        "% Ejecución fisica",
        "% Ejecución financiera",
        "Monto desembolso",
        "Monto por pagar",
    }
    faltantes = requeridas.difference(tabla.columns)
    if faltantes:
        raise ValueError(f"Faltan columnas en 'Tabla de Control': {', '.join(sorted(faltantes))}")

    proyectos = []
    ASSET_DIR.mkdir(parents=True, exist_ok=True)

    for _, fila in tabla.iterrows():
        valor_carpeta = fila["Archivos"]
        carpeta_archivos = (
            "" if pd.isna(valor_carpeta) else str(valor_carpeta).strip()
        )
        adjuntos = []

        if carpeta_archivos:
            origen = (SOURCE_DIR / carpeta_archivos).resolve()
            try:
                origen.relative_to(SOURCE_DIR.resolve())
            except ValueError as error:
                raise ValueError(
                    f"La carpeta de adjuntos de '{fila['Proyecto']}' debe estar "
                    "dentro de la carpeta de Dropbox."
                ) from error

            if not origen.is_dir():
                print(
                    f"AVISO: no existe la carpeta de adjuntos '{origen}'; "
                    "el proyecto se generará sin archivos."
                )
            else:
                carpeta_salida = ASSET_DIR / carpeta_archivos
                carpeta_salida.mkdir(parents=True, exist_ok=True)
                for archivo in sorted(
                    origen.iterdir(), key=lambda item: clave_orden_archivo(item.name)
                ):
                    if not archivo.is_file() or archivo.suffix.lower() not in {
                        ".pdf",
                        ".jpg",
                        ".jpeg",
                        ".png",
                    }:
                        continue
                    destino = carpeta_salida / archivo.name
                    shutil.copy2(archivo, destino)
                    ruta_web = quote(
                        destino.relative_to(BASE_DIR).as_posix(), safe="/"
                    )
                    adjuntos.append(
                        {
                            "name": archivo.name,
                            "url": ruta_web,
                            "type": "image"
                            if archivo.suffix.lower() in {".jpg", ".jpeg", ".png"}
                            else "pdf",
                        }
                    )

        proyectos.append(
            {
                "name": str(fila["Proyecto"]).strip(),
                "folder": carpeta_archivos,
                "status": str(fila["Estado"]).strip(),
                "schedule": str(fila["Cronograma"]).strip(),
                "physical": porcentaje(fila["% Ejecución fisica"]),
                "financial": porcentaje(fila["% Ejecución financiera"]),
                "budget": float(fila["Presupuesto"]),
                "paid": float(fila["Monto desembolso"]),
                "due": float(fila["Monto por pagar"]),
                "files": adjuntos,
            }
        )

    OUTPUT_PATH.write_text(
        "window.MACROANDES_PROJECTS = "
        + json.dumps(proyectos, ensure_ascii=False, separators=(",", ":"))
        + ";\n",
        encoding="utf-8",
    )
    escribir_valuaciones(tabla_valuaciones)
    html_actualizado = actualizar_fecha_html(HTML_PATH.read_text(encoding="utf-8"))
    HTML_PATH.write_text(html_actualizado, encoding="utf-8")
    print(f"Tablero generado: {len(proyectos)} proyectos, {sum(len(p['files']) for p in proyectos)} adjuntos")


if __name__ == "__main__":
    generar()