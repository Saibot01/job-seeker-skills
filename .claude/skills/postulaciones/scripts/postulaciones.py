#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Postulaciones por correo: seguimiento en Excel, envío por Gmail y dashboard.

Uso:  python postulaciones.py [--raiz CARPETA] <comando> [opciones]
Ayuda de un comando:  python postulaciones.py <comando> -h

La carpeta de trabajo (--raiz) es, por defecto, datos/postulaciones dentro de la carpeta
desde la que se ejecuta. También se puede fijar con la variable POSTULACIONES_RAIZ.

Comandos
  iniciar          Crea la carpeta de trabajo, el Excel, config.json y las plantillas.
  estado           Resumen: enviados, límite del día, pendientes y acciones.
  alta             Registra postulaciones (una o un lote JSON) y frena duplicados.
  verificar        Dice si una dirección ya se contactó o está bloqueada.
  revisar          Valida y muestra cómo quedará un correo, sin conectarse.
  enviar           Crea el borrador en Gmail o envía, y lo anota en el Excel.
  registrar-envio  Anota una postulación hecha por portal, formulario u otro medio.
  sincronizar      Lee Gmail: confirma borradores enviados, respuestas y rebotes.
  etapa            Cambia la etapa de una postulación.
  puntaje          Anota el puntaje de 1 a 5 de una oferta y ajusta el encaje.
  salario          Pasa un salario publicado a neto y lo compara con la pretensión.
  anular-borrador  Deshace un borrador que se borró en Gmail sin enviar.
  seguimientos     Lista seguimientos vencidos y postulaciones para cerrar.
  no-contactar     Bloquea una dirección o un dominio.
  probar-conexion  Prueba el acceso a Gmail sin enviar nada.
  dashboard        Genera dashboard/dashboard.html.
"""
from __future__ import annotations

import argparse
import copy
import datetime as dt
import imaplib
import json
import os
import random
import re
import shutil
import smtplib
import sys
import time
import unicodedata
from email.header import decode_header, make_header
from email.message import EmailMessage
from email.parser import BytesHeaderParser
from email.utils import formataddr, formatdate, make_msgid, parseaddr
from pathlib import Path

try:
    from openpyxl import Workbook, load_workbook
    from openpyxl.formatting.rule import CellIsRule
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    from openpyxl.workbook.properties import CalcProperties
    from openpyxl.worksheet.datavalidation import DataValidation
except ImportError:  # pragma: no cover
    print("Falta la librería openpyxl. Instálala con:  pip install openpyxl")
    sys.exit(2)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

SCRIPTS = Path(__file__).resolve().parent
SKILL = SCRIPTS.parent
PLANTILLAS_SKILL = SKILL / "plantillas"
RAIZ_POR_DEFECTO = os.environ.get("POSTULACIONES_RAIZ") or str(Path.cwd() / "datos" / "postulaciones")

# --------------------------------------------------------------------------- #
# Modelo
# --------------------------------------------------------------------------- #

# (nombre de columna, ancho, tipo)  tipo: texto | fecha | entero
COLUMNAS = [
    ("ID", 9, "texto"),
    ("Fecha de alta", 12, "fecha"),
    ("Tipo", 11, "texto"),
    ("Empresa", 24, "texto"),
    ("Dominio", 18, "texto"),
    ("Puesto", 30, "texto"),
    ("País", 11, "texto"),
    ("Modalidad", 11, "texto"),
    ("Idioma", 8, "texto"),
    ("Fuente", 17, "texto"),
    ("Archivo de origen", 28, "texto"),
    ("Enlace de la oferta", 28, "texto"),
    ("Contacto", 18, "texto"),
    ("Correo", 28, "texto"),
    ("CV enviado", 24, "texto"),
    ("Asunto", 36, "texto"),
    ("Estado del correo", 16, "texto"),
    ("Fecha de envío", 12, "fecha"),
    ("Message-ID", 22, "texto"),
    ("Seguimientos", 12, "entero"),
    ("Último seguimiento", 13, "fecha"),
    ("Próximo seguimiento", 13, "fecha"),
    ("Respuesta", 10, "texto"),
    ("Fecha de respuesta", 13, "fecha"),
    ("Días hasta respuesta", 12, "entero"),
    ("Etapa", 18, "texto"),
    ("Fecha de etapa", 12, "fecha"),
    ("Etapa máxima", 18, "texto"),
    ("Encaje", 9, "texto"),
    ("Notas", 40, "texto"),
    ("Puntaje", 9, "decimal"),
]
# Columnas agregadas después de crear el Excel: si faltan, Libro las suma al final sin tocar las demás.
# Van siempre al final de COLUMNAS para que las letras (LETRA) de las columnas viejas no cambien.
COLUMNAS_AGREGADAS = ["Puntaje"]
NOMBRES = [c[0] for c in COLUMNAS]
TIPO_COL = {c[0]: c[2] for c in COLUMNAS}
LETRA = {c[0]: get_column_letter(i + 1) for i, c in enumerate(COLUMNAS)}

ETAPAS_PROGRESO = [
    "Por enviar", "Enviado", "Respuesta recibida", "Entrevista RR. HH.", "Prueba técnica",
    "Entrevista técnica", "Entrevista final", "Oferta recibida", "Aceptada",
]
ETAPAS_CIERRE = ["Rechazada", "Sin respuesta", "Descartada", "En pausa"]
ETAPAS = ETAPAS_PROGRESO + ETAPAS_CIERRE
RANGO = {e: i for i, e in enumerate(ETAPAS_PROGRESO)}
ETAPAS_EN_PROCESO = ["Entrevista RR. HH.", "Prueba técnica", "Entrevista técnica", "Entrevista final"]

ESTADOS_CORREO = ["Sin enviar", "Borrador en Gmail", "Enviado", "Por otro medio", "Rebotado", "Descartado"]
TIPOS = ["Oferta", "Espontánea"]
# Se reemplaza con "idiomas" de config.json al arrancar (se modifica en el lugar: LISTAS apunta a esta lista).
IDIOMAS = ["ES", "EN", "PT"]
FUENTES = ["Captura de oferta", "Lista de empresas", "LinkedIn", "Portal de empleo", "Referido", "Otro"]
MODALIDADES = ["Remoto", "Híbrido", "Presencial", "No indicada"]
ENCAJES = ["Alto", "Medio", "Bajo"]
RESPUESTAS = ["Sí", "No"]
# Puntaje de 1 a 5: desde 4,0 es encaje Alto; desde 3,0, Medio; debajo, Bajo.
PUNTAJE_ALTO, PUNTAJE_MEDIO = 4.0, 3.0

LISTAS = {
    "Tipo": TIPOS, "Idioma": IDIOMAS, "Fuente": FUENTES, "Modalidad": MODALIDADES,
    "Estado del correo": ESTADOS_CORREO, "Etapa": ETAPAS, "Encaje": ENCAJES, "Respuesta": RESPUESTAS,
}

# Eventos del historial
EV_ALTA = "Alta"
EV_BORRADOR = "Borrador creado"
EV_ENVIADO = "Correo enviado"
EV_CONFIRMADO = "Envío confirmado"
EV_SEG_BORRADOR = "Borrador de seguimiento creado"
EV_SEG_ENVIADO = "Seguimiento enviado"
EV_SEG_CONFIRMADO = "Seguimiento confirmado"
EV_OTRO_MEDIO = "Postulación por otro medio"
EV_RESPUESTA = "Respuesta detectada"
EV_AUTO = "Respuesta automática"
EV_MENSAJE = "Nuevo mensaje"
EV_REBOTE = "Rebote"
EV_ETAPA = "Cambio de etapa"
EV_BLOQUEO = "Envío bloqueado"
EV_PUNTAJE = "Cambio de puntaje"
# Eventos que consumen el límite diario (un borrador cuenta al crearse, no al confirmarse)
EV_CUENTAN_LIMITE = {EV_BORRADOR, EV_ENVIADO, EV_SEG_BORRADOR, EV_SEG_ENVIADO}

CONFIG_POR_DEFECTO = {
    "remitente_nombre": "",
    "remitente_correo": "",
    "modo_envio": "borrador",
    "limite_diario": 15,
    "pausa_entre_envios_seg": [25, 60],
    "dias_habiles_para_seguimiento": 7,
    "max_seguimientos": 1,
    "dias_habiles_para_cerrar": 15,
    "dias_bloqueo_dominio": 60,
    "idiomas": ["ES", "EN", "PT"],
    "cv": {},
    "firma": {},
    # Palabras que nunca pueden salir en un correo ni en el CV adjunto (NDA, clientes confidenciales...).
    # Se comparan en minúsculas y como fragmento: "confidencial" también bloquea "confidenciales".
    "terminos_prohibidos": [],
    "rutas_prohibidas": ["_anteriores", "_backup"],
    "dominios_publicos": ["gmail.com", "hotmail.com", "outlook.com", "yahoo.com", "icloud.com"],
    # Pretensión por período. "minima_neta" es el piso privado para negociar: nunca va en un correo.
    "pretension": {"moneda": "USD", "periodo": "mes", "neta": None, "minima_neta": None},
    # Fracción que se descuenta del bruto para llegar al neto (aportes, cargas). 0 si no aplica.
    "descuento_bruto_a_neto": 0.0,
    "separador_miles": ".",
}
# Valores de config.ejemplo.json que indican que la configuración todavía no se completó.
VALORES_DE_EJEMPLO = {"", "Nombre Apellido", "tu.correo@gmail.com"}

RE_CORREO = re.compile(r"^[A-Za-z0-9._%+'-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
# Sin IGNORECASE a propósito: "todo" es una palabra normal en español.
RE_MARCADOR = re.compile(r"\{[^{}\n]{0,80}\}|\[[^\[\]\n]{0,80}\]|\bPENDIENTE\b|\bXXX\b|\bTODO\b")


class Alto(Exception):
    """Error que se muestra al usuario sin traza."""


# --------------------------------------------------------------------------- #
# Utilidades
# --------------------------------------------------------------------------- #

def hoy() -> dt.date:
    return dt.date.today()


def ahora() -> dt.datetime:
    return dt.datetime.now().replace(microsecond=0)


def fmt_fecha(d) -> str:
    if not d:
        return ""
    if isinstance(d, dt.datetime):
        return d.strftime("%d/%m/%Y %H:%M")
    return d.strftime("%d/%m/%Y")


def leer_fecha(txt: str | None) -> dt.date | None:
    if not txt:
        return None
    for f in ("%d/%m/%Y", "%Y-%m-%d", "%d-%m-%Y"):
        try:
            return dt.datetime.strptime(txt.strip(), f).date()
        except ValueError:
            pass
    raise Alto(f"Fecha no válida: {txt!r}. Usa DD/MM/AAAA.")


def como_fecha(v) -> dt.date | None:
    if v is None or v == "":
        return None
    if isinstance(v, dt.datetime):
        return v.date()
    if isinstance(v, dt.date):
        return v
    try:
        return leer_fecha(str(v))
    except Alto:
        return None


def sumar_habiles(d: dt.date, n: int) -> dt.date:
    while n > 0:
        d += dt.timedelta(days=1)
        if d.weekday() < 5:
            n -= 1
    return d


def habiles_entre(a: dt.date, b: dt.date) -> int:
    """Días hábiles después de `a` hasta `b` inclusive."""
    if not a or not b or b <= a:
        return 0
    n, d = 0, a
    while d < b:
        d += dt.timedelta(days=1)
        if d.weekday() < 5:
            n += 1
    return n


def sin_acentos(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")


def norm(s) -> str:
    return re.sub(r"\s+", " ", sin_acentos(str(s or "")).lower()).strip()


def norm_correo(c) -> str:
    return str(c or "").strip().lower()


def dominio_de(c: str) -> str:
    c = norm_correo(c)
    return c.split("@", 1)[1] if "@" in c else ""


def leer_puntaje(valor) -> float | None:
    """Acepta 4, 4.2, "4,2" o "4.2/5". Devuelve None si viene vacío."""
    if valor is None or str(valor).strip() == "":
        return None
    txt = str(valor).strip().split("/")[0].strip().replace(",", ".")
    try:
        p = round(float(txt), 1)
    except ValueError:
        raise Alto(f"puntaje no válido: {valor!r}. Usa un número de 1 a 5, por ejemplo 4.2.")
    if not 1.0 <= p <= 5.0:
        raise Alto(f"puntaje fuera de rango: {valor!r}. Va de 1 a 5.")
    return p


def encaje_de(puntaje: float) -> str:
    if puntaje >= PUNTAJE_ALTO:
        return "Alto"
    return "Medio" if puntaje >= PUNTAJE_MEDIO else "Bajo"


MULTIPLICADORES = {"k": 1_000, "mil": 1_000, "m": 1_000_000, "mm": 1_000_000, "millon": 1_000_000,
                   "millones": 1_000_000}


def leer_monto(txt: str) -> int:
    """Montos con o sin moneda: 3000, 3.000, 3,000, USD 3.000, $2.5k, 12,5M, 12 millones."""
    t = sin_acentos(str(txt)).strip().lower().replace(" ", "")
    m = re.fullmatch(r"[^\d]*?(\d[\d.,]*)([a-z]*)[^\da-z]*", t)
    sufijo = m.group(2) if m else ""
    if not m or (sufijo and sufijo not in MULTIPLICADORES):
        raise Alto(f"Monto no válido: {txt!r}. Ejemplos: 3000, 3.000, 2.5k, 12,5M o 12 millones.")
    numero = m.group(1).rstrip(".,")
    if sufijo:
        return int(round(float(numero.replace(",", ".")) * MULTIPLICADORES[sufijo]))
    return int(numero.replace(".", "").replace(",", ""))


def monto(n: float, cfg: dict) -> str:
    """Formatea un monto con la moneda y el separador de miles de config.json."""
    sep = cfg.get("separador_miles") or "."
    moneda = (cfg.get("pretension") or {}).get("moneda") or ""
    cifra = f"{int(round(n)):,}".replace(",", sep)
    return f"{moneda} {cifra}".strip()


def elegir(valor: str, opciones: list[str], campo: str, vacio_ok=True) -> str:
    if valor is None or str(valor).strip() == "":
        if vacio_ok:
            return ""
        raise Alto(f"Falta {campo}.")
    n = norm(valor)
    for o in opciones:
        if norm(o) == n:
            return o
    raise Alto(f"{campo} no válido: {valor!r}. Opciones: {', '.join(opciones)}.")


def mezclar(base: dict, extra: dict) -> dict:
    out = copy.deepcopy(base)
    for k, v in (extra or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = mezclar(out[k], v)
        else:
            out[k] = v
    return out


def decodificar(h) -> str:
    if not h:
        return ""
    try:
        return str(make_header(decode_header(h)))
    except Exception:
        return str(h)


def asunto_base(s: str) -> str:
    s = norm(s)
    while True:
        nuevo = re.sub(r"^(re|rv|fw|fwd|res|enc)\s*:\s*", "", s)
        if nuevo == s:
            return s
        s = nuevo


# --------------------------------------------------------------------------- #
# Rutas y configuración
# --------------------------------------------------------------------------- #

class Rutas:
    def __init__(self, raiz: Path):
        self.raiz = raiz.resolve()
        self.config = self.raiz / "config" / "config.json"
        self.env = self.raiz / "config" / ".env"
        self.excel = self.raiz / "seguimiento" / "postulaciones.xlsx"
        self.respaldos = self.raiz / "seguimiento" / "respaldos"
        self.borradores_json = self.raiz / "seguimiento" / "borradores-pendientes.json"
        self.sincro_json = self.raiz / "seguimiento" / "sincronizacion.json"
        self.sin_registrar = self.raiz / "seguimiento" / "envios-sin-registrar.log"
        self.pendientes = self.raiz / "correos" / "pendientes"
        self.enviados = self.raiz / "correos" / "enviados"
        self.simulados = self.raiz / "correos" / "simulados"
        self.ofertas = self.raiz / "entrada" / "ofertas"
        self.procesadas = self.ofertas / "procesadas"
        self.entrevistas = self.raiz / "entrevistas"
        self.dashboard = self.raiz / "dashboard" / "dashboard.html"
        self.plantilla_dashboard = SCRIPTS / "dashboard_plantilla.html"

    def rel(self, p: Path) -> str:
        try:
            return p.resolve().relative_to(self.raiz).as_posix()
        except ValueError:
            return str(p)

    def resolver(self, p: str) -> Path:
        q = Path(p)
        return q if q.is_absolute() else (self.raiz / q)


def cargar_config(r: Rutas) -> dict:
    extra = {}
    if r.config.exists():
        try:
            extra = json.loads(r.config.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            raise Alto(f"config.json tiene un error de formato: {e}")
    return mezclar(CONFIG_POR_DEFECTO, extra)


def credenciales(r: Rutas) -> tuple[str, str]:
    vals = {}
    if r.env.exists():
        for linea in r.env.read_text(encoding="utf-8").splitlines():
            linea = linea.strip()
            if not linea or linea.startswith("#") or "=" not in linea:
                continue
            k, v = linea.split("=", 1)
            vals[k.strip()] = v.strip().strip('"').strip("'")
    usuario = os.environ.get("GMAIL_USUARIO") or vals.get("GMAIL_USUARIO", "")
    clave = (os.environ.get("GMAIL_APP_PASSWORD") or vals.get("GMAIL_APP_PASSWORD", "")).replace(" ", "")
    if not usuario or not clave:
        raise Alto(
            "Faltan las credenciales de Gmail. Copia config/.env.ejemplo como config/.env y "
            "complétalo con tu correo y tu contraseña de aplicación (ver README, sección Configurar Gmail)."
        )
    return usuario, clave


def leer_json(p: Path, defecto):
    if p.exists():
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass
    return defecto


def escribir_json(p: Path, datos):
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(datos, ensure_ascii=False, indent=2, default=str), encoding="utf-8")


# --------------------------------------------------------------------------- #
# Excel
# --------------------------------------------------------------------------- #

ARIAL = Font(name="Arial", size=10)
ARIAL_B = Font(name="Arial", size=10, bold=True)
ENCABEZADO = Font(name="Arial", size=10, bold=True, color="FFFFFF")
RELLENO_ENC = PatternFill("solid", start_color="1C4587", end_color="1C4587")
AJUSTE = Alignment(vertical="top", wrap_text=False)
FILAS_FORMATO = 3000


def _encabezar(ws, nombres, anchos):
    for i, (n, w) in enumerate(zip(nombres, anchos), start=1):
        c = ws.cell(row=1, column=i, value=n)
        c.font, c.fill = ENCABEZADO, RELLENO_ENC
        c.alignment = Alignment(vertical="center", horizontal="center", wrap_text=True)
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.row_dimensions[1].height = 30
    ws.freeze_panes = "B2"


def _validacion_puntaje(letra: str) -> DataValidation:
    dv = DataValidation(type="decimal", operator="between", formula1="1", formula2="5", allow_blank=True,
                        showErrorMessage=True, errorTitle="Puntaje no válido",
                        error="El puntaje va de 1 a 5, con un decimal (ej. 4.2).")
    dv.add(f"{letra}2:{letra}{FILAS_FORMATO}")
    return dv


def crear_excel(destino: Path):
    wb = Workbook()
    wb.calculation = CalcProperties(fullCalcOnLoad=True)

    ws = wb.active
    ws.title = "Postulaciones"
    _encabezar(ws, NOMBRES, [c[1] for c in COLUMNAS])
    ws.auto_filter.ref = f"A1:{LETRA[NOMBRES[-1]]}1"

    # Listas
    wl = wb.create_sheet("Listas")
    for j, (campo, valores) in enumerate(LISTAS.items(), start=1):
        h = wl.cell(row=1, column=j, value=campo)
        h.font = ARIAL_B
        for i, v in enumerate(valores, start=2):
            wl.cell(row=i, column=j, value=v).font = ARIAL
        wl.column_dimensions[get_column_letter(j)].width = 20
        col = get_column_letter(j)
        dv = DataValidation(type="list", formula1=f"=Listas!${col}$2:${col}${len(valores) + 1}",
                            allow_blank=True, showErrorMessage=True,
                            errorTitle="Valor no válido", error=f"Elige un valor de la lista {campo}.")
        dv.add(f"{LETRA[campo]}2:{LETRA[campo]}{FILAS_FORMATO}")
        ws.add_data_validation(dv)
    ws.add_data_validation(_validacion_puntaje(LETRA["Puntaje"]))

    # Colores de etapa (texto + color, nunca solo color)
    rango = f"{LETRA['Etapa']}2:{LETRA['Etapa']}{FILAS_FORMATO}"
    def regla(valor, fondo, letra=None):
        return CellIsRule(operator="equal", formula=[f'"{valor}"'],
                          fill=PatternFill("solid", start_color=fondo, end_color=fondo),
                          font=Font(color=letra) if letra else None)
    for v in ("Oferta recibida", "Aceptada"):
        ws.conditional_formatting.add(rango, regla(v, "E6F4EA", "0B5E0B"))
    for v in ETAPAS_EN_PROCESO:
        ws.conditional_formatting.add(rango, regla(v, "E8F0FE"))
    ws.conditional_formatting.add(rango, regla("Respuesta recibida", "FEF3D6"))
    ws.conditional_formatting.add(rango, regla("Rechazada", "FCE8E6", "8C1D18"))
    for v in ("Sin respuesta", "Descartada", "En pausa"):
        ws.conditional_formatting.add(rango, regla(v, "F1F1EF", "6B6A66"))

    # Historial
    wh = wb.create_sheet("Historial")
    _encabezar(wh, ["Fecha y hora", "ID", "Evento", "Detalle"], [17, 9, 28, 90])
    wh.freeze_panes = "A2"

    # No contactar
    wn = wb.create_sheet("No contactar")
    _encabezar(wn, ["Correo o dominio", "Motivo", "Fecha"], [32, 50, 12])
    wn.freeze_panes = "A2"

    _crear_resumen(wb.create_sheet("Resumen", 1))
    _crear_instrucciones(wb.create_sheet("Instrucciones"))
    wb.move_sheet("Listas", offset=len(wb.sheetnames))

    destino.parent.mkdir(parents=True, exist_ok=True)
    wb.save(destino)


def _crear_resumen(ws):
    P = "Postulaciones!"
    col = lambda campo: f"{P}${LETRA[campo]}:${LETRA[campo]}"
    ws.column_dimensions["A"].width = 40
    for c in "BCD":
        ws.column_dimensions[c].width = 16
    ws["A1"] = "Resumen de postulaciones"
    ws["A1"].font = Font(name="Arial", size=14, bold=True)
    ws["A2"] = "Se calcula solo con la hoja Postulaciones. No escribas en esta hoja."
    ws["A2"].font = Font(name="Arial", size=9, italic=True, color="52514E")

    def encabezado(fila, textos):
        for j, t in enumerate(textos):
            c = ws.cell(row=fila, column=1 + j, value=t)
            c.font, c.fill = ENCABEZADO, RELLENO_ENC

    encabezado(4, ["Indicador", "Valor"])
    indicadores = [
        ("Postulaciones registradas", f"=COUNTA({col('ID')})-1", None),
        ("Postulaciones enviadas (correo u otro medio)", f"=COUNT({col('Fecha de envío')})", None),
        ("Correos iniciales enviados", f'=COUNTIF({col("Estado del correo")},"Enviado")+COUNTIF({col("Estado del correo")},"Rebotado")', None),
        ("Seguimientos enviados", f"=SUM({col('Seguimientos')})", None),
        ("Total de correos enviados", "=B7+B8", None),
        ("Enviadas hoy", f"=COUNTIF({col('Fecha de envío')},TODAY())", None),
        ("Enviadas en los últimos 7 días", f'=COUNTIF({col("Fecha de envío")},">="&(TODAY()-6))', None),
        ("Con respuesta", f'=COUNTIF({col("Respuesta")},"Sí")', None),
        ("Tasa de respuesta", "=IFERROR(B12/B6,0)", "0.0%"),
        ("Días promedio hasta la respuesta", f'=IFERROR(AVERAGE({col("Días hasta respuesta")}),"-")', "0.0"),
        ("Rebotados", f'=COUNTIF({col("Estado del correo")},"Rebotado")', None),
        ("Sin enviar", f'=COUNTIF({col("Estado del correo")},"Sin enviar")', None),
    ]
    for i, (txt, f, formato) in enumerate(indicadores, start=5):
        ws.cell(row=i, column=1, value=txt).font = ARIAL
        c = ws.cell(row=i, column=2, value=f)
        c.font = ARIAL
        if formato:
            c.number_format = formato

    fila = 5 + len(indicadores) + 1
    encabezado(fila, ["Por etapa actual", "Cantidad"])
    for e in ETAPAS:
        fila += 1
        ws.cell(row=fila, column=1, value=e).font = ARIAL
        ws.cell(row=fila, column=2, value=f"=COUNTIF({col('Etapa')},A{fila})").font = ARIAL

    for titulo, campo, valores in (("Por tipo", "Tipo", TIPOS), ("Por idioma", "Idioma", IDIOMAS),
                                   ("Por encaje", "Encaje", ENCAJES)):
        fila += 2
        encabezado(fila, [titulo, "Enviadas", "Con respuesta", "Tasa"])
        for v in valores:
            fila += 1
            ws.cell(row=fila, column=1, value=v).font = ARIAL
            ws.cell(row=fila, column=2, value=f'=COUNTIFS({col(campo)},A{fila},{col("Fecha de envío")},"<>")').font = ARIAL
            ws.cell(row=fila, column=3, value=f'=COUNTIFS({col(campo)},A{fila},{col("Respuesta")},"Sí")').font = ARIAL
            t = ws.cell(row=fila, column=4, value=f"=IFERROR(C{fila}/B{fila},0)")
            t.font, t.number_format = ARIAL, "0.0%"


def _crear_instrucciones(ws):
    ws.column_dimensions["A"].width = 110
    lineas = [
        ("Cómo usar este Excel", Font(name="Arial", size=14, bold=True)),
        ("", ARIAL),
        ("Hojas", ARIAL_B),
        ("Postulaciones: una fila por postulación. La escriben el agente y el script postulaciones.py.", ARIAL),
        ("Resumen: totales y tasas con fórmulas. No escribas en ella.", ARIAL),
        ("Historial: cada evento (alta, envío, respuesta, cambio de etapa) con fecha y hora. No borres filas.", ARIAL),
        ("No contactar: direcciones o dominios (ej. empresa.com) a los que nunca se debe escribir.", ARIAL),
        ("Listas: valores permitidos de los desplegables.", ARIAL),
        ("", ARIAL),
        ("Qué puedes editar a mano en Postulaciones", ARIAL_B),
        ("Etapa, Fecha de etapa, Contacto, Modalidad, Encaje, Enlace de la oferta y Notas. Usa los desplegables.", ARIAL),
        ("Puntaje: de 1 a 5, con la evaluación de la oferta. Mejor cámbialo con el comando puntaje, "
         "que también ajusta Encaje (desde 4.0 Alto, desde 3.0 Medio, debajo Bajo).", ARIAL),
        ("Mejor no tocar: Estado del correo, Fecha de envío, Message-ID, Seguimientos y Próximo seguimiento. "
         "Los escribe el script; si los cambias, el control de duplicados puede fallar.", ARIAL),
        ("Para cambiar la etapa con historial, usa el comando etapa del script: postulaciones.py etapa P-0001 \"Entrevista técnica\"", ARIAL),
        ("", ARIAL),
        ("Importante", ARIAL_B),
        ("Cierra este Excel antes de que el agente o el script lo actualicen. Si está abierto, el script se detiene sin cambiar nada.", ARIAL),
        ("Antes de cada cambio se guarda una copia en seguimiento/respaldos/.", ARIAL),
        ("", ARIAL),
        ("Fila de ejemplo (solo muestra el formato; no está en la hoja Postulaciones ni se cuenta en el Resumen)", ARIAL_B),
    ]
    for i, (t, f) in enumerate(lineas, start=1):
        c = ws.cell(row=i, column=1, value=t)
        c.font = f
        c.alignment = Alignment(wrap_text=True, vertical="top")
    ejemplo = {
        "ID": "P-0001", "Fecha de alta": "02/03/2026", "Tipo": "Oferta", "Empresa": "Empresa Ejemplo S.A.",
        "Dominio": "empresaejemplo.com", "Puesto": "Desarrollador Backend", "País": "Remoto",
        "Modalidad": "Remoto", "Idioma": "ES", "Fuente": "Captura de oferta",
        "Archivo de origen": "entrada/ofertas/procesadas/P-0001_oferta.png",
        "Enlace de la oferta": "https://www.linkedin.com/jobs/view/...", "Contacto": "Equipo de RR. HH.",
        "Correo": "rrhh@empresaejemplo.com", "CV enviado": "CV-Nombre-Apellido-ES.pdf",
        "Asunto": "Postulación: Desarrollador Backend · Nombre Apellido", "Estado del correo": "Enviado",
        "Fecha de envío": "03/03/2026", "Message-ID": "<...@gmail.com>", "Seguimientos": "0",
        "Último seguimiento": "", "Próximo seguimiento": "12/03/2026", "Respuesta": "No",
        "Fecha de respuesta": "", "Días hasta respuesta": "", "Etapa": "Enviado", "Fecha de etapa": "03/03/2026",
        "Etapa máxima": "Enviado", "Encaje": "Alto", "Notas": "Piden Docker y PostgreSQL.", "Puntaje": "4.2",
    }
    fila = len(lineas) + 1
    for j, n in enumerate(NOMBRES, start=1):
        h = ws.cell(row=fila, column=j, value=n)
        h.font, h.fill = ENCABEZADO, RELLENO_ENC
        v = ws.cell(row=fila + 1, column=j, value=ejemplo.get(n, ""))
        v.font = Font(name="Arial", size=10, italic=True, color="52514E")
        if j > 1:
            ws.column_dimensions[get_column_letter(j)].width = max(12, min(30, len(str(ejemplo.get(n, ""))) + 2))


class Libro:
    """Acceso al Excel de seguimiento. Las columnas se buscan por nombre."""

    def __init__(self, r: Rutas, solo_lectura=False):
        self.r = r
        self.solo_lectura = solo_lectura
        if not r.excel.exists():
            crear_excel(r.excel)
            print(f"Se creó el Excel de seguimiento: {r.rel(r.excel)}")
        if not solo_lectura:
            self.comprobar_cerrado()
        self.wb = load_workbook(r.excel)
        self.ws = self.wb["Postulaciones"]
        self.wh = self.wb["Historial"]
        self.wn = self.wb["No contactar"]
        self.col = {}
        for c in self.ws[1]:
            if c.value:
                self.col[str(c.value).strip()] = c.column
        faltan = [n for n in NOMBRES if n not in self.col]
        viejas = [n for n in faltan if n not in COLUMNAS_AGREGADAS]
        if viejas:
            raise Alto(f"Al Excel le faltan columnas: {', '.join(viejas)}. No borres ni renombres encabezados.")
        self.columnas_nuevas = [n for n in faltan if n in COLUMNAS_AGREGADAS]
        for n in self.columnas_nuevas:
            self._agregar_columna(n)
        self._respaldado = False

    def _agregar_columna(self, nombre: str):
        """Suma una columna nueva al final del encabezado. Se guarda con el próximo cambio."""
        j = max(self.col.values()) + 1
        c = self.ws.cell(row=1, column=j, value=nombre)
        c.font, c.fill = ENCABEZADO, RELLENO_ENC
        c.alignment = Alignment(vertical="center", horizontal="center", wrap_text=True)
        self.ws.column_dimensions[get_column_letter(j)].width = dict((x[0], x[1]) for x in COLUMNAS)[nombre]
        if nombre == "Puntaje":
            self.ws.add_data_validation(_validacion_puntaje(get_column_letter(j)))
        self.col[nombre] = j

    def comprobar_cerrado(self):
        x = self.r.excel
        if not x.exists():
            return
        candidatos = [x.parent / ("~$" + x.name), x.parent / ("~$" + x.name[2:])]
        try:
            with open(x, "r+b"):
                pass
        except PermissionError:
            raise Alto("El Excel postulaciones.xlsx está abierto. Ciérralo y vuelve a ejecutar el comando.")
        if any(c.exists() for c in candidatos):
            raise Alto("Parece que postulaciones.xlsx está abierto en Excel (hay un archivo ~$). "
                       "Ciérralo y vuelve a ejecutar. Si no está abierto, borra el archivo ~$ de la carpeta seguimiento.")

    # --- filas ---
    def filas(self) -> list[dict]:
        out = []
        for i in range(2, self.ws.max_row + 1):
            id_ = self.ws.cell(row=i, column=self.col["ID"]).value
            if not id_:
                continue
            d = {"_fila": i}
            for n in NOMBRES:
                v = self.ws.cell(row=i, column=self.col[n]).value
                if TIPO_COL[n] == "fecha":
                    v = como_fecha(v)
                elif TIPO_COL[n] == "entero":
                    try:
                        v = int(v) if v not in (None, "") else None
                    except (TypeError, ValueError):
                        v = None
                elif TIPO_COL[n] == "decimal":
                    try:
                        v = round(float(str(v).replace(",", ".")), 1) if v not in (None, "") else None
                    except (TypeError, ValueError):
                        v = None
                elif v is None:
                    v = ""
                else:
                    v = str(v).strip()
                d[n] = v
            out.append(d)
        return out

    def buscar(self, id_: str) -> dict:
        id_ = id_.strip().upper()
        for f in self.filas():
            if f["ID"].upper() == id_:
                return f
        raise Alto(f"No existe la postulación {id_} en el Excel.")

    def poner(self, fila: dict, campo: str, valor):
        c = self.ws.cell(row=fila["_fila"], column=self.col[campo])
        if TIPO_COL[campo] == "fecha" and valor:
            c.value = valor if isinstance(valor, dt.date) else leer_fecha(str(valor))
            c.number_format = "DD/MM/YYYY"
        elif TIPO_COL[campo] == "decimal" and valor not in (None, ""):
            c.value = float(valor)
            c.number_format = "0.0"
        else:
            c.value = valor if valor != "" else None
        c.font = ARIAL
        c.alignment = AJUSTE
        if campo in ("Enlace de la oferta",) and valor and str(valor).startswith("http"):
            c.hyperlink = str(valor)
            c.font = Font(name="Arial", size=10, color="1C5CAB", underline="single")
        if campo == "Archivo de origen" and valor:
            c.hyperlink = "../" + str(valor)
            c.font = Font(name="Arial", size=10, color="1C5CAB", underline="single")
        fila[campo] = valor

    def siguiente_id(self) -> str:
        mayor = 0
        for f in self.filas():
            m = re.match(r"P-(\d+)$", f["ID"])
            if m:
                mayor = max(mayor, int(m.group(1)))
        return f"P-{mayor + 1:04d}"

    def nueva(self, datos: dict) -> dict:
        i = self.ws.max_row + 1
        # reutiliza filas vacías al final
        while i > 2 and not self.ws.cell(row=i - 1, column=self.col["ID"]).value:
            i -= 1
        fila = {"_fila": i}
        for n in NOMBRES:
            if n in datos:
                self.poner(fila, n, datos[n])
            else:
                fila[n] = None if TIPO_COL[n] != "texto" else ""
        return fila

    # --- historial y bloqueos ---
    def historial(self, id_: str, evento: str, detalle: str = ""):
        i = self.wh.max_row + 1
        c = self.wh.cell(row=i, column=1, value=ahora())
        c.number_format = "DD/MM/YYYY HH:MM"
        for j, v in enumerate([id_, evento, detalle], start=2):
            self.wh.cell(row=i, column=j, value=v)
        for j in range(1, 5):
            self.wh.cell(row=i, column=j).font = ARIAL

    def eventos(self) -> list[dict]:
        out = []
        for i in range(2, self.wh.max_row + 1):
            f = self.wh.cell(row=i, column=1).value
            if not f:
                continue
            if isinstance(f, str):
                try:
                    f = dt.datetime.strptime(f, "%d/%m/%Y %H:%M")
                except ValueError:
                    continue
            out.append({"fecha": f, "id": self.wh.cell(row=i, column=2).value or "",
                        "evento": self.wh.cell(row=i, column=3).value or "",
                        "detalle": self.wh.cell(row=i, column=4).value or ""})
        return out

    def no_contactar(self) -> list[str]:
        out = []
        for i in range(2, self.wn.max_row + 1):
            v = self.wn.cell(row=i, column=1).value
            if v:
                out.append(norm_correo(v).lstrip("@"))
        return out

    def agregar_no_contactar(self, valor: str, motivo: str):
        i = self.wn.max_row + 1
        for j, v in enumerate([norm_correo(valor), motivo, hoy()], start=1):
            c = self.wn.cell(row=i, column=j, value=v)
            c.font = ARIAL
            if j == 3:
                c.number_format = "DD/MM/YYYY"

    def guardar(self):
        if self.solo_lectura:
            raise Alto("Libro abierto en solo lectura.")
        self.comprobar_cerrado()
        if not self._respaldado and self.r.excel.exists():
            self.r.respaldos.mkdir(parents=True, exist_ok=True)
            destino = self.r.respaldos / f"postulaciones-{ahora():%Y%m%d-%H%M%S}.xlsx"
            shutil.copy2(self.r.excel, destino)
            viejos = sorted(self.r.respaldos.glob("postulaciones-*.xlsx"))
            for v in viejos[:-40]:
                v.unlink(missing_ok=True)
            self._respaldado = True
        ultima = max(self.ws.max_row, 1)
        self.ws.auto_filter.ref = f"A1:{LETRA[NOMBRES[-1]]}{ultima}"
        self.wb.save(self.r.excel)


# --------------------------------------------------------------------------- #
# Reglas: duplicados, seguimiento, límite
# --------------------------------------------------------------------------- #

def bloqueado_no_contactar(libro: Libro, correo: str) -> str | None:
    c, d = norm_correo(correo), dominio_de(correo)
    for x in libro.no_contactar():
        if x == c or (d and (x == d or d.endswith("." + x))):
            return x
    return None


ESTADOS_CONTACTADO = {"Borrador en Gmail", "Enviado", "Rebotado"}


def conflictos_envio(libro: Libro, cfg: dict, fila: dict, para: str) -> tuple[list, list, list]:
    """Devuelve (bloqueos_duros, bloqueos_forzables, avisos) para un envío inicial."""
    duros, forzables, avisos = [], [], []
    nc = bloqueado_no_contactar(libro, para)
    if nc:
        duros.append(f"{para} está en No contactar ({nc}).")
    if fila["Estado del correo"] in ESTADOS_CONTACTADO | {"Por otro medio"}:
        duros.append(f"{fila['ID']} ya está como \"{fila['Estado del correo']}\". Para volver a escribir, usa un seguimiento.")
    if fila["Etapa"] in ETAPAS_CIERRE:
        duros.append(f"{fila['ID']} está cerrada (etapa {fila['Etapa']}).")
    if fila["Estado del correo"] == "Descartado":
        duros.append(f"{fila['ID']} está marcada como Descartado.")
    c, d = norm_correo(para), dominio_de(para)
    publico = d in {x.lower() for x in cfg["dominios_publicos"]}
    limite_dom = hoy() - dt.timedelta(days=int(cfg["dias_bloqueo_dominio"]))
    for o in libro.filas():
        if o["ID"] == fila["ID"]:
            continue
        contactado = o["Estado del correo"] in ESTADOS_CONTACTADO
        if norm_correo(o["Correo"]) == c and contactado:
            forzables.append(f"Ya se escribió a {para} en {o['ID']} ({o['Puesto'] or o['Tipo']}, "
                             f"{fmt_fecha(o['Fecha de envío']) or 'borrador'}).")
        elif d and not publico and dominio_de(o["Correo"]) == d and contactado:
            f = o["Fecha de envío"] or o["Fecha de alta"]
            if f and f >= limite_dom:
                forzables.append(f"Se escribió a otra dirección de {d} hace menos de {cfg['dias_bloqueo_dominio']} días "
                                 f"({o['ID']}, {o['Correo']}).")
        elif norm(o["Empresa"]) and norm(o["Empresa"]) == norm(fila["Empresa"]) and contactado:
            avisos.append(f"Ya hubo contacto con {o['Empresa']} en {o['ID']} ({o['Correo']}).")
    if norm_correo(fila["Correo"]) and norm_correo(fila["Correo"]) != c:
        forzables.append(f"La dirección del correo ({para}) no coincide con la del Excel ({fila['Correo']}).")
    return duros, forzables, avisos


def conflictos_alta(libro: Libro, cfg: dict, d: dict, filas: list[dict]) -> tuple[str | None, list]:
    """(motivo para omitir o None, avisos)."""
    avisos = []
    correo = norm_correo(d.get("Correo"))
    if correo:
        nc = bloqueado_no_contactar(libro, correo)
        if nc:
            return f"está en No contactar ({nc})", avisos
    dom = dominio_de(correo)
    publico = dom in {x.lower() for x in cfg["dominios_publicos"]}
    puesto = norm(d.get("Puesto"))
    for o in filas:
        mismo_correo = correo and norm_correo(o["Correo"]) == correo
        if mismo_correo and (norm(o["Puesto"]) == puesto or d.get("Tipo") == "Espontánea"
                             and o["Tipo"] == "Espontánea"):
            return f"ya existe como {o['ID']} ({o['Empresa']}, {o['Puesto'] or o['Tipo']})", avisos
        if not correo and norm(o["Empresa"]) == norm(d.get("Empresa")) and norm(o["Puesto"]) == puesto:
            return f"ya existe como {o['ID']} (misma empresa y puesto)", avisos
        if mismo_correo:
            avisos.append(f"misma dirección que {o['ID']} ({o['Puesto'] or o['Tipo']}); el envío pedirá --forzar")
        elif dom and not publico and dominio_de(o["Correo"]) == dom:
            avisos.append(f"mismo dominio que {o['ID']} ({o['Correo']})")
        elif norm(o["Empresa"]) and norm(o["Empresa"]) == norm(d.get("Empresa")):
            avisos.append(f"misma empresa que {o['ID']}")
    return None, avisos


def proximo_seguimiento(fila: dict, cfg: dict) -> dt.date | None:
    if fila["Respuesta"] == "Sí" or fila["Etapa"] in ETAPAS_CIERRE or fila["Estado del correo"] != "Enviado":
        return None
    if RANGO.get(fila["Etapa"], 0) >= 2:
        return None
    if (fila["Seguimientos"] or 0) >= int(cfg["max_seguimientos"]):
        return None
    base = fila["Último seguimiento"] or fila["Fecha de envío"]
    return sumar_habiles(base, int(cfg["dias_habiles_para_seguimiento"])) if base else None


def subir_etapa_maxima(libro: Libro, fila: dict, etapa: str):
    actual = fila["Etapa máxima"]
    if etapa in RANGO and RANGO[etapa] >= RANGO.get(actual, -1):
        libro.poner(fila, "Etapa máxima", etapa)


def usados_hoy(libro: Libro) -> int:
    h = hoy()
    return sum(1 for e in libro.eventos() if e["evento"] in EV_CUENTAN_LIMITE and e["fecha"].date() == h
               and "[PRUEBA]" not in str(e["detalle"]))


# --------------------------------------------------------------------------- #
# Correos (.md con encabezado)
# --------------------------------------------------------------------------- #

def leer_correo(p: Path) -> tuple[dict, str]:
    texto = p.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    if not texto.startswith("---\n"):
        raise Alto(f"{p.name}: debe empezar con un encabezado entre líneas '---'.")
    fin = texto.find("\n---", 4)
    if fin < 0:
        raise Alto(f"{p.name}: falta la línea '---' que cierra el encabezado.")
    meta = {}
    for linea in texto[4:fin].splitlines():
        if not linea.strip() or linea.strip().startswith("#"):
            continue
        if ":" not in linea:
            raise Alto(f"{p.name}: línea de encabezado sin ':': {linea!r}")
        k, v = linea.split(":", 1)
        meta[k.strip().lower()] = v.strip()
    cuerpo = texto[fin + 4:].lstrip("\n").rstrip() + "\n"
    return meta, cuerpo


def resolver_objetivo(r: Rutas, obj: str) -> Path:
    p = Path(obj)
    if p.suffix.lower() == ".md":
        q = p if p.is_absolute() else (Path.cwd() / p)
        if q.exists():
            return q
        q = r.pendientes / p.name
        if q.exists():
            return q
        raise Alto(f"No encuentro el archivo {obj}.")
    obj = obj.upper()
    exacto = r.pendientes / f"{obj}.md"
    candidatos = sorted(r.pendientes.glob(f"{obj}*.md"))
    if exacto.exists() and len(candidatos) == 1:
        return exacto
    if len(candidatos) == 1:
        return candidatos[0]
    if not candidatos:
        raise Alto(f"No hay correo pendiente para {obj} en correos/pendientes/.")
    raise Alto(f"Hay varios correos para {obj}: {', '.join(c.name for c in candidatos)}. Indica el archivo.")


_cache_pdf: dict = {}


def revisar_pdf(ruta: Path, cfg: dict) -> tuple[list, list, dict]:
    bloqueos, avisos, info = [], [], {}
    texto_ruta = ruta.as_posix().lower()
    for frag in cfg["rutas_prohibidas"]:
        if frag.lower() in texto_ruta:
            bloqueos.append(f"El CV sale de una carpeta prohibida ({frag}): tiene texto viejo.")
    if not ruta.exists():
        bloqueos.append(f"No existe el CV: {ruta}")
        return bloqueos, avisos, info
    info["kb"] = round(ruta.stat().st_size / 1024)
    if ruta.stat().st_size > 10 * 1024 * 1024:
        bloqueos.append("El CV pesa más de 10 MB.")
    clave = (str(ruta), ruta.stat().st_mtime)
    if clave not in _cache_pdf:
        texto, paginas = None, None
        try:
            from pypdf import PdfReader
            lector = PdfReader(str(ruta))
            paginas = len(lector.pages)
            texto = "\n".join((pg.extract_text() or "") for pg in lector.pages)
        except Exception:
            try:
                import fitz  # PyMuPDF
                doc = fitz.open(str(ruta))
                paginas = doc.page_count
                texto = "\n".join(pg.get_text() for pg in doc)
            except Exception:
                pass
        _cache_pdf[clave] = (texto, paginas)
    texto, paginas = _cache_pdf[clave]
    info["paginas"] = paginas
    if not cfg["terminos_prohibidos"]:
        return bloqueos, avisos, info
    if texto is None:
        avisos.append("No se pudo leer el texto del CV para controlar los términos prohibidos (instala pypdf).")
    else:
        bajo = texto.lower()
        malos = [t for t in cfg["terminos_prohibidos"] if t.lower() in bajo]
        if malos:
            bloqueos.append(f"El CV contiene términos prohibidos: {', '.join(malos)}.")
    return bloqueos, avisos, info


def preparar(r: Rutas, cfg: dict, libro: Libro, archivo: Path, forzar=False) -> dict:
    """Lee y valida un correo. Devuelve un dict con todo lo necesario para enviarlo."""
    meta, cuerpo = leer_correo(archivo)
    duros, forzables, avisos = [], [], []
    id_ = (meta.get("id") or archivo.stem.split("-seg")[0]).upper()
    try:
        fila = libro.buscar(id_)
    except Alto as e:
        raise Alto(f"{archivo.name}: {e}")
    tipo = norm(meta.get("tipo") or ("seguimiento" if "seguimiento" in archivo.stem.lower() else "inicial"))
    if tipo not in ("inicial", "seguimiento"):
        raise Alto(f"{archivo.name}: tipo debe ser 'inicial' o 'seguimiento'.")
    idioma = (meta.get("idioma") or fila["Idioma"] or IDIOMAS[0]).upper()
    if idioma not in IDIOMAS:
        duros.append(f"Idioma no válido: {idioma}.")
    para = norm_correo(meta.get("para") or fila["Correo"])
    cc = [norm_correo(x) for x in re.split(r"[,;]", meta.get("cc", "")) if x.strip()]
    asunto = meta.get("asunto", "").strip()
    en_respuesta_a = None

    if not para or not RE_CORREO.match(para):
        duros.append(f"Dirección de destino no válida: {para!r}.")
    for x in cc:
        if not RE_CORREO.match(x):
            duros.append(f"Dirección en copia no válida: {x!r}.")

    if tipo == "inicial":
        d, f, a = conflictos_envio(libro, cfg, fila, para)
        duros += d
        forzables += f
        avisos += a
        cv = (meta.get("cv") or idioma).upper()
    else:
        cv = (meta.get("cv") or "NO").upper()
        if fila["Estado del correo"] != "Enviado":
            duros.append(f"El seguimiento necesita el correo inicial enviado (estado actual: {fila['Estado del correo']}).")
        en_respuesta_a = fila["Message-ID"] or None
        if not en_respuesta_a:
            avisos.append("No hay Message-ID del correo inicial: el seguimiento no quedará en el mismo hilo.")
        if not asunto:
            asunto = "Re: " + fila["Asunto"] if fila["Asunto"] else ""
        if fila["Respuesta"] == "Sí":
            forzables.append("La empresa ya respondió: un seguimiento automático no corresponde.")
        if (fila["Seguimientos"] or 0) >= int(cfg["max_seguimientos"]):
            forzables.append(f"Ya se enviaron {fila['Seguimientos']} seguimiento(s); el máximo es {cfg['max_seguimientos']}.")
        base = fila["Último seguimiento"] or fila["Fecha de envío"]
        if base and habiles_entre(base, hoy()) < int(cfg["dias_habiles_para_seguimiento"]):
            forzables.append(f"Pasaron {habiles_entre(base, hoy())} días hábiles desde el último contacto; "
                             f"el mínimo es {cfg['dias_habiles_para_seguimiento']}.")
        pend = leer_json(r.borradores_json, [])
        if any(p["id"] == id_ and p["tipo"] == "seguimiento" for p in pend):
            duros.append("Ya hay un borrador de seguimiento en Gmail sin enviar para esta postulación.")
        nc = bloqueado_no_contactar(libro, para)
        if nc:
            duros.append(f"{para} está en No contactar ({nc}).")

    if not asunto:
        duros.append("Falta el asunto.")
    elif len(asunto) > 140:
        avisos.append(f"Asunto largo ({len(asunto)} caracteres).")

    # Adjunto
    adjunto = None
    if cv not in ("NO", "NINGUNO", ""):
        if cv not in cfg["cv"]:
            duros.append(f"No hay CV configurado para '{cv}' en config.json.")
        else:
            ruta = r.resolver(cfg["cv"][cv]["archivo"]).resolve()
            b, a, info = revisar_pdf(ruta, cfg)
            duros += b
            avisos += a
            adjunto = {"ruta": ruta, "nombre": cfg["cv"][cv].get("nombre_adjunto") or ruta.name, **info}
    elif tipo == "inicial":
        avisos.append("El correo inicial va sin CV adjunto.")

    # Remitente y firma
    if (str(cfg.get("remitente_nombre") or "").strip() in VALORES_DE_EJEMPLO
            or str(cfg.get("remitente_correo") or "").strip() in VALORES_DE_EJEMPLO):
        duros.append("Completa remitente_nombre y remitente_correo en config/config.json.")
    con_firma = norm(meta.get("firma", "si")) not in ("no", "false")
    firma = cfg["firma"].get(idioma, "") if con_firma else ""
    if con_firma and not firma.strip():
        avisos.append(f"No hay firma para {idioma} en config.json: el correo sale sin firma.")
    elif "Nombre Apellido" in firma:
        duros.append(f"La firma {idioma} de config.json todavía tiene los datos de ejemplo.")

    # Cuerpo
    completo = cuerpo.rstrip() + ("\n" + firma.strip() + "\n" if firma else "\n")
    revisable = (asunto + "\n" + cuerpo).lower()
    malos = [t for t in cfg["terminos_prohibidos"] if t.lower() in revisable]
    if malos:
        duros.append(f"El texto contiene términos prohibidos: {', '.join(malos)}.")
    marcas = sorted(set(m.group(0) for m in RE_MARCADOR.finditer(asunto + "\n" + cuerpo)))
    if marcas:
        duros.append(f"Quedan marcadores sin completar: {', '.join(marcas[:5])}.")
    palabras = len(re.findall(r"\w+", cuerpo))
    if tipo == "inicial" and not (60 <= palabras <= 260):
        avisos.append(f"El cuerpo tiene {palabras} palabras (lo habitual: 90 a 200).")
    empresa = norm(fila["Empresa"])
    if tipo == "inicial" and empresa:
        nucleo = re.sub(r"\b(s\.?a\.?e?c?a?|s\.?r\.?l\.?|ltda|inc|llc|sa|srl)\b\.?", "", empresa).strip(" .,")
        if nucleo and nucleo not in norm(asunto + " " + cuerpo):
            avisos.append(f"El correo no menciona a la empresa ({fila['Empresa']}). ¿Está personalizado?")
    if tipo == "inicial" and fila["Idioma"] and fila["Idioma"] != idioma:
        avisos.append(f"El idioma del correo ({idioma}) no coincide con el del Excel ({fila['Idioma']}).")

    bloqueos = duros + ([] if forzar else forzables)
    if forzar:
        avisos += [f"(forzado) {x}" for x in forzables]
    return {
        "archivo": archivo, "id": id_, "fila": fila, "tipo": tipo, "idioma": idioma, "para": para, "cc": cc,
        "asunto": asunto, "cuerpo": completo, "adjunto": adjunto, "en_respuesta_a": en_respuesta_a,
        "bloqueos": bloqueos, "avisos": avisos, "palabras": palabras,
    }


def construir_mensaje(cfg: dict, p: dict, prueba=False) -> EmailMessage:
    m = EmailMessage()
    m["From"] = formataddr((cfg["remitente_nombre"], cfg["remitente_correo"]))
    m["To"] = cfg["remitente_correo"] if prueba else p["para"]
    if p["cc"] and not prueba:
        m["Cc"] = ", ".join(p["cc"])
    m["Subject"] = ("[PRUEBA] " if prueba else "") + p["asunto"]
    m["Date"] = formatdate(localtime=True)
    m["Message-ID"] = make_msgid(idstring="postulacion", domain=cfg["remitente_correo"].split("@")[-1])
    if p["en_respuesta_a"] and not prueba:
        m["In-Reply-To"] = p["en_respuesta_a"]
        m["References"] = p["en_respuesta_a"]
    m.set_content(p["cuerpo"])
    if p["adjunto"]:
        m.add_attachment(p["adjunto"]["ruta"].read_bytes(), maintype="application", subtype="pdf",
                         filename=p["adjunto"]["nombre"])
    return m


def mostrar(cfg: dict, p: dict, modo: str):
    linea = "-" * 72
    print(linea)
    print(f"{p['id']} · {'Seguimiento' if p['tipo'] == 'seguimiento' else 'Inicial'} · {p['fila']['Empresa']}"
          f" · modo {modo} · {p['archivo'].name}")
    print(f"De:      {cfg['remitente_nombre']} <{cfg['remitente_correo']}>")
    print(f"Para:    {p['para']}" + (f"   Cc: {', '.join(p['cc'])}" if p['cc'] else ""))
    print(f"Asunto:  {p['asunto']}")
    if p["adjunto"]:
        a = p["adjunto"]
        pags = f", {a['paginas']} páginas" if a.get("paginas") else ""
        print(f"Adjunto: {a['nombre']} ({a.get('kb', '?')} KB{pags})  <- {a['ruta']}")
    else:
        print("Adjunto: ninguno")
    if p["en_respuesta_a"]:
        print(f"Hilo:    responde a {p['en_respuesta_a']}")
    print(linea)
    print(p["cuerpo"].rstrip())
    print(linea)
    for a in p["avisos"]:
        print(f"  AVISO    {a}")
    for b in p["bloqueos"]:
        print(f"  BLOQUEO  {b}")
    if not p["avisos"] and not p["bloqueos"]:
        print("  OK       Sin duplicados, sin términos prohibidos, sin marcadores, CV verificado.")
    print(f"Resultado: {'BLOQUEADO' if p['bloqueos'] else 'LISTO'}")


# --------------------------------------------------------------------------- #
# Gmail
# --------------------------------------------------------------------------- #

def _citar(nombre: str) -> str:
    return '"' + nombre.replace("\\", "\\\\").replace('"', '\\"') + '"'


class Gmail:
    def __init__(self, usuario: str, clave: str):
        try:
            self.m = imaplib.IMAP4_SSL("imap.gmail.com", 993, timeout=60)
            self.m.login(usuario, clave)
        except imaplib.IMAP4.error as e:
            raise Alto(f"Gmail rechazó el inicio de sesión ({e}). Revisa la contraseña de aplicación en config/.env.")
        except OSError as e:
            raise Alto(f"No se pudo conectar con Gmail: {e}")
        self.usuario = usuario
        self._carpetas = None
        self._abierta = None

    def carpetas(self) -> dict:
        if self._carpetas is None:
            self._carpetas = {}
            typ, datos = self.m.list()
            for linea in datos or []:
                s = linea.decode("utf-8", "replace") if isinstance(linea, bytes) else str(linea)
                mt = re.match(r'\((?P<f>[^)]*)\) (?:"[^"]*"|NIL) (?P<n>.+)$', s)
                if not mt:
                    continue
                nombre = mt.group("n").strip()
                if nombre.startswith('"') and nombre.endswith('"'):
                    nombre = nombre[1:-1].replace('\\"', '"').replace("\\\\", "\\")
                for flag in mt.group("f").split():
                    self._carpetas[flag] = nombre
        return self._carpetas

    def carpeta(self, flag: str) -> str:
        c = self.carpetas().get(flag)
        if not c:
            raise Alto(f"No encontré la carpeta {flag} en Gmail.")
        return c

    def crear_borrador(self, msg: EmailMessage):
        typ, datos = self.m.append(_citar(self.carpeta("\\Drafts")), "(\\Draft)",
                                   imaplib.Time2Internaldate(time.time()), msg.as_bytes())
        if typ != "OK":
            raise Alto(f"Gmail no aceptó el borrador: {datos}")

    def buscar(self, consulta: str, maximo=20) -> list[dict]:
        if '"' in consulta:
            raise Alto("Consulta de búsqueda con comillas no soportada.")
        if self._abierta != "\\All":
            typ, _ = self.m.select(_citar(self.carpeta("\\All")), readonly=True)
            if typ != "OK":
                raise Alto("No se pudo abrir la carpeta Todos de Gmail.")
            self._abierta = "\\All"
        typ, datos = self.m.search(None, "X-GM-RAW", f'"{consulta}"')
        if typ != "OK" or not datos or not datos[0]:
            return []
        ids = datos[0].split()[-maximo:]
        typ, datos = self.m.fetch(b",".join(ids), "(INTERNALDATE BODY.PEEK[HEADER.FIELDS (FROM TO SUBJECT DATE "
                                                  "MESSAGE-ID AUTO-SUBMITTED X-AUTOREPLY PRECEDENCE)])")
        out = []
        for item in datos or []:
            if not isinstance(item, tuple):
                continue
            t = imaplib.Internaldate2tuple(item[0])
            h = BytesHeaderParser().parsebytes(item[1])
            out.append({
                "fecha": dt.datetime.fromtimestamp(time.mktime(t)) if t else None,
                "de": decodificar(h.get("From")), "para": decodificar(h.get("To")),
                "asunto": decodificar(h.get("Subject")), "message_id": (h.get("Message-ID") or "").strip(),
                "auto": bool(h.get("Auto-Submitted", "").lower().startswith("auto-")
                             or h.get("X-Autoreply") or h.get("Precedence", "").lower() in ("auto_reply", "bulk", "junk")),
            })
        out.sort(key=lambda x: x["fecha"] or dt.datetime.min)
        return out

    def cerrar(self):
        try:
            self.m.logout()
        except Exception:
            pass


class SMTP:
    def __init__(self, usuario: str, clave: str):
        try:
            self.s = smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=60)
            self.s.login(usuario, clave)
        except smtplib.SMTPAuthenticationError:
            raise Alto("Gmail rechazó el inicio de sesión por SMTP. Revisa la contraseña de aplicación.")
        except OSError as e:
            raise Alto(f"No se pudo conectar con el servidor de envío de Gmail: {e}")

    def enviar(self, msg: EmailMessage):
        self.s.send_message(msg)

    def cerrar(self):
        try:
            self.s.quit()
        except Exception:
            pass


ASUNTOS_AUTO = re.compile(r"^(respuesta autom|automatic reply|auto.?reply|out of (the )?office|fuera de la oficina|"
                          r"resposta autom|ausente|ausencia|vacaciones|f[ée]rias)", re.IGNORECASE)


# --------------------------------------------------------------------------- #
# Comandos
# --------------------------------------------------------------------------- #

COPIAS_INICIALES = [
    # (archivo en plantillas/ de la skill, destino dentro de la carpeta de trabajo)
    ("config.ejemplo.json", "config/config.json"),
    ("env.ejemplo", "config/.env.ejemplo"),
    ("perfil-busqueda.md", "perfil-busqueda.md"),
    ("presentacion.md", "plantillas/presentacion.md"),
    ("correos.md", "plantillas/correos.md"),
    ("evaluacion.md", "plantillas/evaluacion.md"),
    ("entrevista.md", "plantillas/entrevista.md"),
    ("prompt-claude-en-chrome.md", "plantillas/prompt-claude-en-chrome.md"),
    ("banco-de-historias.md", "entrevistas/banco-de-historias.md"),
]


def cmd_iniciar(r: Rutas, cfg: dict, a):
    for p in (r.pendientes, r.enviados, r.procesadas, r.raiz / "entrada" / "empresas", r.raiz / "entrada" / "lotes",
              r.raiz / "entrada" / "busquedas", r.entrevistas, r.respaldos, r.dashboard.parent):
        p.mkdir(parents=True, exist_ok=True)
    print(f"Carpeta de trabajo: {r.raiz}")
    for origen, destino in COPIAS_INICIALES:
        src, dst = PLANTILLAS_SKILL / origen, r.raiz / destino
        if dst.exists():
            print(f"  ya existe  {destino} (no se tocó)")
        elif not src.exists():
            print(f"  aviso      falta la plantilla {origen} en la skill")
        else:
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            print(f"  creado     {destino}")
    if r.excel.exists():
        print(f"  ya existe  {r.rel(r.excel)} (no se tocó)")
    else:
        crear_excel(r.excel)
        print(f"  creado     {r.rel(r.excel)}")
    print("\nSiguiente paso: completar config/config.json y perfil-busqueda.md con la configuración inicial.")


def cmd_alta(r: Rutas, cfg: dict, a):
    if a.lote:
        datos = json.loads(Path(a.lote).read_text(encoding="utf-8-sig"))
        if isinstance(datos, dict):
            datos = datos.get("postulaciones", [])
    else:
        datos = [{k: getattr(a, k) for k in ("tipo", "empresa", "puesto", "pais", "modalidad", "idioma", "fuente",
                                             "origen", "enlace", "contacto", "correo", "encaje", "puntaje",
                                             "notas")}]
    libro = Libro(r)
    filas = libro.filas()
    creadas, omitidas, movidos = [], [], {}
    for n, d in enumerate(datos, start=1):
        try:
            reg = {
                "Tipo": elegir(d.get("tipo") or "Oferta", TIPOS, "tipo", vacio_ok=False),
                "Empresa": (d.get("empresa") or "").strip(),
                "Puesto": (d.get("puesto") or "").strip(),
                "País": (d.get("pais") or d.get("país") or "").strip(),
                "Modalidad": elegir(d.get("modalidad"), MODALIDADES, "modalidad"),
                "Idioma": elegir(d.get("idioma") or IDIOMAS[0], IDIOMAS, "idioma"),
                "Fuente": (d.get("fuente") or "").strip(),
                "Enlace de la oferta": (d.get("enlace") or "").strip(),
                "Contacto": (d.get("contacto") or "").strip(),
                "Correo": norm_correo(d.get("correo")),
                "Encaje": elegir(d.get("encaje"), ENCAJES, "encaje"),
                "Notas": (d.get("notas") or "").strip(),
            }
            if not reg["Empresa"]:
                raise Alto("falta la empresa")
            avisos_puntaje = []
            puntaje = leer_puntaje(d.get("puntaje"))
            if puntaje is not None:
                calculado = encaje_de(puntaje)
                if reg["Encaje"] and reg["Encaje"] != calculado:
                    avisos_puntaje.append(f"encaje {reg['Encaje']} no coincide con el puntaje {puntaje}: "
                                          f"se anotó {calculado}")
                reg["Puntaje"], reg["Encaje"] = puntaje, calculado
            elif reg["Tipo"] == "Oferta":
                avisos_puntaje.append("oferta sin puntaje: evalúala y anótalo con el comando puntaje")
            if reg["Correo"] and not RE_CORREO.match(reg["Correo"]):
                raise Alto(f"correo no válido: {reg['Correo']}")
            if reg["Fuente"]:
                try:
                    reg["Fuente"] = elegir(reg["Fuente"], FUENTES, "fuente")
                except Alto:
                    pass  # se acepta texto libre
        except Alto as e:
            omitidas.append((n, d.get("empresa", "?"), str(e)))
            continue
        motivo, avisos = conflictos_alta(libro, cfg, reg, filas)
        if motivo:
            omitidas.append((n, reg["Empresa"], motivo))
            continue
        avisos = list(avisos) + avisos_puntaje
        id_ = libro.siguiente_id()
        reg.update({"ID": id_, "Fecha de alta": hoy(), "Dominio": dominio_de(reg["Correo"]),
                    "Estado del correo": "Sin enviar", "Seguimientos": 0, "Respuesta": "No",
                    "Etapa": "Por enviar", "Fecha de etapa": hoy(), "Etapa máxima": "Por enviar"})
        origen = d.get("archivo_origen") or d.get("origen")
        if origen:
            reg["Archivo de origen"] = mover_origen(r, origen, id_, movidos)
        fila = libro.nueva(reg)
        filas.append(fila)
        libro.historial(id_, EV_ALTA, f"{reg['Tipo']} · {reg['Empresa']} · {reg['Puesto'] or '-'} · "
                                       f"{reg['Correo'] or 'sin correo'}"
                                       + (f" · puntaje {reg['Puntaje']}" if reg.get("Puntaje") else ""))
        creadas.append((id_, reg, avisos))
    if creadas:
        libro.guardar()
    for id_, reg, avisos in creadas:
        print(f"ALTA     {id_}  {reg['Empresa']} · {reg['Puesto'] or reg['Tipo']} · {reg['Correo'] or 'sin correo'}"
              f" · {reg['Idioma']}" + (f" · {reg['Puntaje']}/5 ({reg['Encaje']})" if reg.get("Puntaje") else ""))
        for x in avisos:
            print(f"         aviso: {x}")
    for n, emp, motivo in omitidas:
        print(f"OMITIDA  #{n} {emp}: {motivo}")
    print(f"\n{len(creadas)} registradas, {len(omitidas)} omitidas.")


def mover_origen(r: Rutas, origen: str, id_: str, movidos: dict) -> str:
    if origen in movidos:
        return movidos[origen]
    p = r.resolver(origen)
    if p.exists():
        try:
            dentro = p.resolve().is_relative_to(r.ofertas.resolve()) and not p.resolve().is_relative_to(r.procesadas.resolve())
        except AttributeError:
            dentro = False
        if dentro:
            r.procesadas.mkdir(parents=True, exist_ok=True)
            destino = r.procesadas / f"{id_}_{p.name}"
            shutil.move(str(p), destino)
            movidos[origen] = r.rel(destino)
            return movidos[origen]
        movidos[origen] = r.rel(p)
        return movidos[origen]
    previas = list(r.procesadas.glob(f"P-*_{Path(origen).name}"))
    movidos[origen] = r.rel(previas[0]) if previas else origen
    return movidos[origen]


def cmd_verificar(r: Rutas, cfg: dict, a):
    libro = Libro(r, solo_lectura=True)
    filas = libro.filas()
    for correo in a.correos:
        correo = norm_correo(correo)
        print(f"{correo}:")
        nc = bloqueado_no_contactar(libro, correo)
        if nc:
            print(f"  BLOQUEADO  está en No contactar ({nc})")
        hits = [f for f in filas if norm_correo(f["Correo"]) == correo]
        dom = dominio_de(correo)
        publico = dom in {x.lower() for x in cfg["dominios_publicos"]}
        doms = [f for f in filas if dom and not publico and dominio_de(f["Correo"]) == dom and f not in hits]
        for f in hits:
            print(f"  MISMA DIRECCIÓN  {f['ID']} · {f['Empresa']} · {f['Puesto'] or f['Tipo']} · "
                  f"{f['Estado del correo']} {fmt_fecha(f['Fecha de envío'])} · {f['Etapa']}")
        for f in doms:
            print(f"  MISMO DOMINIO    {f['ID']} · {f['Correo']} · {f['Estado del correo']} {fmt_fecha(f['Fecha de envío'])}")
        if not nc and not hits and not doms:
            print("  Libre: no hay contactos previos.")


def cmd_revisar(r: Rutas, cfg: dict, a):
    libro = Libro(r, solo_lectura=True)
    archivos = [resolver_objetivo(r, o) for o in a.objetivos] if a.objetivos else sorted(r.pendientes.glob("*.md"))
    if not archivos:
        print("No hay correos en correos/pendientes/.")
        return
    malos = 0
    for f in archivos:
        try:
            p = preparar(r, cfg, libro, f, forzar=a.forzar)
        except Alto as e:
            print(f"ERROR  {f.name}: {e}")
            malos += 1
            continue
        mostrar(cfg, p, a.modo or cfg["modo_envio"])
        malos += bool(p["bloqueos"])
    usados = usados_hoy(libro)
    print(f"\nLímite diario: {usados} de {cfg['limite_diario']} usados hoy.")
    if malos:
        sys.exit(1)


def cmd_enviar(r: Rutas, cfg: dict, a):
    modo = a.modo or cfg["modo_envio"]
    if modo not in ("borrador", "envio"):
        raise Alto("modo debe ser 'borrador' o 'envio'.")
    libro = Libro(r, solo_lectura=a.simular)
    archivos = [resolver_objetivo(r, o) for o in a.objetivos]
    preparados, vistos = [], set()
    for f in archivos:
        if f in vistos:
            continue
        vistos.add(f)
        p = preparar(r, cfg, libro, f, forzar=a.forzar)
        mostrar(cfg, p, "PRUEBA a tu propio correo" if a.prueba else modo)
        preparados.append(p)
    # duplicados dentro del mismo lote
    destinos = {}
    for p in preparados:
        if p["tipo"] == "inicial" and not p["bloqueos"]:
            if p["para"] in destinos and not a.forzar:
                p["bloqueos"].append(f"En este mismo lote ya va un correo a {p['para']} ({destinos[p['para']]}).")
            destinos.setdefault(p["para"], p["id"])
    listos = [p for p in preparados if not p["bloqueos"]]
    bloqueados = [p for p in preparados if p["bloqueos"]]
    restante = max(0, int(cfg["limite_diario"]) - usados_hoy(libro))
    fuera = []
    if not a.prueba and not a.simular and len(listos) > restante:
        fuera, listos = listos[restante:], listos[:restante]
    print("\nPlan:")
    for p in listos:
        print(f"  {'PRUEBA' if a.prueba else modo.upper():8} {p['id']} -> {p['para']}  ({p['archivo'].name})")
    for p in bloqueados:
        print(f"  BLOQUEADO {p['id']}: {p['bloqueos'][0]}")
    for p in fuera:
        print(f"  ESPERA   {p['id']}: supera el límite diario de {cfg['limite_diario']}")
    if not listos:
        print("Nada para procesar.")
        sys.exit(1 if bloqueados else 0)

    if a.simular:
        r.simulados.mkdir(parents=True, exist_ok=True)
        for p in listos:
            destino = r.simulados / f"{p['archivo'].stem}.eml"
            destino.write_bytes(construir_mensaje(cfg, p, prueba=a.prueba).as_bytes())
            print(f"  SIMULADO {p['id']}: {r.rel(destino)} (no se conectó a Gmail ni se cambió el Excel)")
        return
    if not a.confirmo:
        print("\nNo se envió nada. Cuando el usuario apruebe estos IDs, repite el comando con --confirmo.")
        return
    if a.prueba and len(listos) > 3:
        raise Alto("Una prueba admite hasta 3 correos.")

    usuario, clave = credenciales(r)
    gmail = smtp = None
    try:
        if modo == "borrador":
            gmail = Gmail(usuario, clave)
        else:
            smtp = SMTP(usuario, clave)
        pend = leer_json(r.borradores_json, [])
        for n, p in enumerate(listos):
            msg = construir_mensaje(cfg, p, prueba=a.prueba)
            if modo == "borrador":
                gmail.crear_borrador(msg)
            else:
                if n > 0:
                    espera = random.uniform(*cfg["pausa_entre_envios_seg"])
                    print(f"  ...pausa de {espera:.0f} s")
                    time.sleep(espera)
                smtp.enviar(msg)
            accion = "Borrador creado en Gmail" if modo == "borrador" else "Enviado"
            print(f"  {accion}: {p['id']} -> {msg['To']}")
            if a.prueba:
                continue
            try:
                registrar_salida(r, cfg, libro, p, msg, modo, pend)
                escribir_json(r.borradores_json, pend)
                libro.guardar()
            except Exception as e:  # el correo ya salió: hay que dejar constancia sí o sí
                r.sin_registrar.parent.mkdir(parents=True, exist_ok=True)
                with open(r.sin_registrar, "a", encoding="utf-8") as fh:
                    fh.write(f"{ahora()} {modo} {p['id']} {msg['To']} {msg['Message-ID']} {msg['Subject']}\n")
                raise Alto(f"El correo {p['id']} salió, pero no se pudo anotar en el Excel ({e}). Quedó en "
                           f"{r.rel(r.sin_registrar)}. Anótalo antes de seguir para evitar duplicados.")
            try:
                r.enviados.mkdir(parents=True, exist_ok=True)
                p["archivo"].replace(r.enviados / p["archivo"].name)
            except OSError as e:
                print(f"  aviso: quedó anotado, pero no se pudo mover {p['archivo'].name} a correos/enviados ({e}).")
    finally:
        if gmail:
            gmail.cerrar()
        if smtp:
            smtp.cerrar()
    if modo == "borrador" and not a.prueba:
        print("\nLos borradores están en Gmail. Revísalos y envíalos desde ahí; después ejecuta 'sincronizar' "
              "para que el Excel registre la fecha real de envío.")


def registrar_salida(r: Rutas, cfg: dict, libro: Libro, p: dict, msg: EmailMessage, modo: str, pend: list):
    fila = libro.buscar(p["id"])
    det = f"Para: {msg['To']} · Asunto: {p['asunto']} · CV: {p['adjunto']['nombre'] if p['adjunto'] else 'sin CV'}"
    if p["tipo"] == "inicial":
        libro.poner(fila, "Asunto", p["asunto"])
        libro.poner(fila, "CV enviado", p["adjunto"]["nombre"] if p["adjunto"] else "Sin CV")
        libro.poner(fila, "Message-ID", msg["Message-ID"])
        if not fila["Correo"]:
            libro.poner(fila, "Correo", p["para"])
            libro.poner(fila, "Dominio", dominio_de(p["para"]))
        if modo == "envio":
            marcar_enviado(libro, cfg, fila, hoy())
            libro.historial(p["id"], EV_ENVIADO, det)
        else:
            libro.poner(fila, "Estado del correo", "Borrador en Gmail")
            pend.append({"id": p["id"], "tipo": "inicial", "para": p["para"], "asunto": p["asunto"],
                         "creado": hoy().isoformat()})
            libro.historial(p["id"], EV_BORRADOR, det)
    else:
        if modo == "envio":
            marcar_seguimiento(libro, cfg, fila, hoy())
            libro.historial(p["id"], EV_SEG_ENVIADO, det)
        else:
            pend.append({"id": p["id"], "tipo": "seguimiento", "para": p["para"], "asunto": p["asunto"],
                         "creado": hoy().isoformat()})
            libro.historial(p["id"], EV_SEG_BORRADOR, det)


def marcar_enviado(libro: Libro, cfg: dict, fila: dict, fecha: dt.date, message_id: str | None = None):
    libro.poner(fila, "Estado del correo", "Enviado")
    libro.poner(fila, "Fecha de envío", fecha)
    if message_id:
        libro.poner(fila, "Message-ID", message_id)
    if fila["Etapa"] == "Por enviar":
        libro.poner(fila, "Etapa", "Enviado")
        libro.poner(fila, "Fecha de etapa", fecha)
    subir_etapa_maxima(libro, fila, "Enviado")
    libro.poner(fila, "Próximo seguimiento", proximo_seguimiento(fila, cfg))


def marcar_seguimiento(libro: Libro, cfg: dict, fila: dict, fecha: dt.date):
    libro.poner(fila, "Seguimientos", (fila["Seguimientos"] or 0) + 1)
    libro.poner(fila, "Último seguimiento", fecha)
    libro.poner(fila, "Próximo seguimiento", proximo_seguimiento(fila, cfg))


def cmd_registrar_envio(r: Rutas, cfg: dict, a):
    libro = Libro(r)
    fila = libro.buscar(a.id)
    if fila["Estado del correo"] in ESTADOS_CONTACTADO | {"Por otro medio"}:
        raise Alto(f"{fila['ID']} ya figura como {fila['Estado del correo']}.")
    fecha = leer_fecha(a.fecha) if a.fecha else hoy()
    libro.poner(fila, "Estado del correo", "Por otro medio")
    libro.poner(fila, "Fecha de envío", fecha)
    if a.cv:
        libro.poner(fila, "CV enviado", a.cv)
    if fila["Etapa"] == "Por enviar":
        libro.poner(fila, "Etapa", "Enviado")
        libro.poner(fila, "Fecha de etapa", fecha)
    subir_etapa_maxima(libro, fila, "Enviado")
    libro.historial(fila["ID"], EV_OTRO_MEDIO, f"Medio: {a.medio or 'no indicado'} · Fecha: {fmt_fecha(fecha)}"
                                                f" · CV: {a.cv or '-'}")
    libro.guardar()
    print(f"{fila['ID']} registrada como enviada por {a.medio or 'otro medio'} el {fmt_fecha(fecha)}.")


def cmd_anular_borrador(r: Rutas, cfg: dict, a):
    """Para cuando el usuario borró en Gmail un borrador que no quiere enviar."""
    libro = Libro(r)
    fila = libro.buscar(a.id)
    pend = leer_json(r.borradores_json, [])
    mios = [p for p in pend if p["id"] == fila["ID"]]
    if not mios:
        raise Alto(f"{fila['ID']} no tiene borradores pendientes de enviar.")
    escribir_json(r.borradores_json, [p for p in pend if p["id"] != fila["ID"]])
    if any(p["tipo"] == "inicial" for p in mios) and fila["Estado del correo"] == "Borrador en Gmail":
        libro.poner(fila, "Estado del correo", "Sin enviar")
        libro.poner(fila, "Message-ID", None)
    r.pendientes.mkdir(parents=True, exist_ok=True)
    for p in r.enviados.glob(f"{fila['ID']}*.md"):
        if not (r.pendientes / p.name).exists():
            p.replace(r.pendientes / p.name)
            print(f"  {p.name} volvió a correos/pendientes/")
    libro.historial(fila["ID"], "Borrador anulado", a.motivo or "")
    libro.guardar()
    print(f"{fila['ID']}: borrador anulado. Bórralo también en Gmail si sigue ahí.")


def cmd_etapa(r: Rutas, cfg: dict, a):
    libro = Libro(r)
    fila = libro.buscar(a.id)
    etapa = elegir(a.etapa, ETAPAS, "etapa", vacio_ok=False)
    fecha = leer_fecha(a.fecha) if a.fecha else hoy()
    anterior = fila["Etapa"]
    if a.anular_respuesta:
        libro.poner(fila, "Respuesta", "No")
        libro.poner(fila, "Fecha de respuesta", None)
        libro.poner(fila, "Días hasta respuesta", None)
        libro.poner(fila, "Etapa máxima", "Enviado" if fila["Fecha de envío"] else "Por enviar")
    libro.poner(fila, "Etapa", etapa)
    libro.poner(fila, "Fecha de etapa", fecha)
    subir_etapa_maxima(libro, fila, etapa)
    es_respuesta = RANGO.get(etapa, 0) >= 2 or etapa == "Rechazada"
    if es_respuesta and fila["Respuesta"] != "Sí":
        libro.poner(fila, "Respuesta", "Sí")
        libro.poner(fila, "Fecha de respuesta", fecha)
        if fila["Fecha de envío"]:
            libro.poner(fila, "Días hasta respuesta", (fecha - fila["Fecha de envío"]).days)
    libro.poner(fila, "Próximo seguimiento", proximo_seguimiento(fila, cfg))
    if a.nota:
        previa = fila["Notas"] or ""
        libro.poner(fila, "Notas", (previa + "\n" if previa else "") + f"{fmt_fecha(fecha)}: {a.nota}")
    libro.historial(fila["ID"], EV_ETAPA, f"{anterior} -> {etapa}" + (f" · {a.nota}" if a.nota else "")
                    + (" · respuesta anulada" if a.anular_respuesta else ""))
    libro.guardar()
    print(f"{fila['ID']} ({fila['Empresa']}): {anterior} -> {etapa}")
    if etapa in ETAPAS_EN_PROCESO:
        guia = guia_entrevista(r, fila["ID"])
        if guia:
            print(f"Guía de entrevista: {r.rel(guia)}. Actualízala para esta instancia ({etapa}).")
        else:
            print(f"Siguiente paso: preparar la entrevista (flujo F del agente) en "
                  f"entrevistas/{fila['ID']}-{slug(fila['Empresa'])}.md")


def slug(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", norm(s)).strip("-")[:40] or "empresa"


def guia_entrevista(r: Rutas, id_: str) -> Path | None:
    if not r.entrevistas.exists():
        return None
    return next(iter(sorted(r.entrevistas.glob(f"{id_}-*.md"))), None)


def cmd_puntaje(r: Rutas, cfg: dict, a):
    libro = Libro(r)
    fila = libro.buscar(a.id)
    p = leer_puntaje(a.valor)
    if p is None:
        raise Alto("Falta el puntaje.")
    antes = (fila.get("Puntaje"), fila["Encaje"])
    libro.poner(fila, "Puntaje", p)
    libro.poner(fila, "Encaje", encaje_de(p))
    if a.nota:
        previa = fila["Notas"] or ""
        libro.poner(fila, "Notas", (previa + "\n" if previa else "") + f"{fmt_fecha(hoy())}: {a.nota}")
    libro.historial(fila["ID"], EV_PUNTAJE, f"{antes[0] or '-'} ({antes[1] or '-'}) -> {p} ({encaje_de(p)})"
                    + (f" · {a.nota}" if a.nota else ""))
    libro.guardar()
    print(f"{fila['ID']} ({fila['Empresa']}): puntaje {p}/5, encaje {encaje_de(p)}.")


def cmd_salario(r: Rutas, cfg: dict, a):
    """Interpreta un salario publicado como bruto o como neto y lo compara con la pretensión."""
    montos = [leer_monto(x) for x in a.montos]
    if len(montos) > 2:
        raise Alto("Pasa un monto o un rango (mínimo y máximo).")
    desc = float(cfg.get("descuento_bruto_a_neto") or 0)
    if not 0 <= desc < 1:
        raise Alto("descuento_bruto_a_neto debe ser una fracción entre 0 y 1 (ej.: 0.11 para un 11 %).")
    pret = cfg.get("pretension") or {}
    neta, minima = pret.get("neta"), pret.get("minima_neta")
    periodo = pret.get("periodo") or "mes"
    fmt = lambda n: monto(n, cfg)

    def comparar(neto: float) -> str:
        if not neta:
            return ""
        dif = round(neto - neta)
        if dif == 0:
            return "  → igual a tu pretensión"
        txt = f"{fmt(abs(dif))} {'más' if dif > 0 else 'menos'} que tu pretensión"
        if minima and dif < 0:
            txt += ", " + ("igual o arriba de tu piso" if neto >= minima else f"{fmt(minima - neto)} debajo de tu piso")
        return f"  → {txt}"

    publicado = " a ".join(fmt(m) for m in montos)
    print(f"Salario publicado: {publicado} por {periodo}")
    if (a.bruto or not a.neto) and desc:
        print(f"Si es bruto (descuento de {desc * 100:g} % según config.json):")
        for m in montos:
            print(f"  {fmt(m)} bruto ≈ {fmt(m * (1 - desc))} neto{comparar(m * (1 - desc))}")
    elif a.bruto:
        print("Es bruto, pero descuento_bruto_a_neto es 0 en config.json: no se puede estimar el neto.")
    if a.neto or not a.bruto:
        print("Si es neto:")
        for m in montos:
            print(f"  {fmt(m)} neto{comparar(m)}")
    if neta:
        bruto = f", ≈ {fmt(neta / (1 - desc))} brutos" if desc else ""
        print(f"Tu pretensión: {fmt(neta)} netos por {periodo}{bruto}.")
    else:
        print("Sin pretensión en config.json (pretension.neta): no hay comparación.")
    if not (a.bruto or a.neto):
        print("Preguntar a RR. HH.: ¿es bruto o neto? ¿Hay parte variable? ¿Relación de dependencia o contrato?")
    print("Es una estimación: no incluye impuestos a la renta, bonos ni pagos extra. "
          "El piso es solo para ti: nunca va en un correo.")


def cmd_no_contactar(r: Rutas, cfg: dict, a):
    libro = Libro(r)
    valor = norm_correo(a.valor).lstrip("@")
    if valor in libro.no_contactar():
        print(f"{valor} ya estaba en No contactar.")
        return
    libro.agregar_no_contactar(valor, a.motivo or "")
    libro.historial("-", "No contactar", f"{valor} · {a.motivo or ''}")
    libro.guardar()
    print(f"{valor} agregado a No contactar.")
    for f in libro.filas():
        if f["Estado del correo"] == "Sin enviar" and bloqueado_no_contactar(libro, f["Correo"]):
            print(f"  aviso: {f['ID']} ({f['Correo']}) queda bloqueada para envío.")


def acciones_pendientes(r: Rutas, cfg: dict, filas: list[dict]) -> list[dict]:
    out, h = [], hoy()
    for f in filas:
        if f["Etapa"] == "Respuesta recibida":
            out.append({"tipo": "Respuesta por clasificar", "id": f["ID"], "empresa": f["Empresa"],
                        "detalle": f"respondió el {fmt_fecha(f['Fecha de respuesta'])}"})
        if f["Estado del correo"] == "Rebotado" and f["Etapa"] not in ETAPAS_CIERRE:
            out.append({"tipo": "Correo rebotado", "id": f["ID"], "empresa": f["Empresa"],
                        "detalle": f"{f['Correo']} no existe o no recibe; busca otra dirección"})
        prox = f["Próximo seguimiento"]
        if prox and prox <= h and f["Respuesta"] != "Sí" and f["Estado del correo"] == "Enviado":
            out.append({"tipo": "Seguimiento vencido", "id": f["ID"], "empresa": f["Empresa"],
                        "detalle": f"tocaba el {fmt_fecha(prox)}"})
        if f["Etapa"] in ETAPAS_EN_PROCESO and not guia_entrevista(r, f["ID"]):
            out.append({"tipo": "Preparar entrevista", "id": f["ID"], "empresa": f["Empresa"],
                        "detalle": f"{f['Etapa']}: falta entrevistas/{f['ID']}-{slug(f['Empresa'])}.md"})
        ultimo = f["Último seguimiento"] or f["Fecha de envío"]
        if (f["Estado del correo"] == "Enviado" and f["Respuesta"] != "Sí" and f["Etapa"] == "Enviado"
                and (f["Seguimientos"] or 0) >= int(cfg["max_seguimientos"]) and ultimo
                and habiles_entre(ultimo, h) >= int(cfg["dias_habiles_para_cerrar"])):
            out.append({"tipo": "Cerrar sin respuesta", "id": f["ID"], "empresa": f["Empresa"],
                        "detalle": f"{habiles_entre(ultimo, h)} días hábiles sin respuesta"})
    for p in leer_json(r.borradores_json, []):
        emp = next((f["Empresa"] for f in filas if f["ID"] == p["id"]), "")
        out.append({"tipo": "Borrador sin enviar", "id": p["id"], "empresa": emp,
                    "detalle": f"{p['tipo']} creado el {fmt_fecha(como_fecha(p['creado']))}; envíalo desde Gmail"})
    pendientes = sorted(r.pendientes.glob("*.md"))
    if pendientes:
        out.append({"tipo": "Correos por aprobar", "id": "", "empresa": "",
                    "detalle": f"{len(pendientes)} en correos/pendientes/"})
    sin = [f for f in filas if f["Estado del correo"] == "Sin enviar" and f["Etapa"] == "Por enviar"]
    if sin:
        out.append({"tipo": "Postulaciones por enviar", "id": "", "empresa": "",
                    "detalle": f"{len(sin)} registradas sin enviar"})
    return out


def cmd_seguimientos(r: Rutas, cfg: dict, a):
    libro = Libro(r, solo_lectura=True)
    acc = [x for x in acciones_pendientes(r, cfg, libro.filas())
           if x["tipo"] in ("Seguimiento vencido", "Cerrar sin respuesta", "Borrador sin enviar")]
    if not acc:
        print("No hay seguimientos vencidos ni postulaciones para cerrar.")
    for x in acc:
        print(f"{x['tipo']:22} {x['id']:7} {x['empresa'][:28]:28} {x['detalle']}")


def cmd_estado(r: Rutas, cfg: dict, a):
    libro = Libro(r, solo_lectura=True)
    filas = libro.filas()
    env = [f for f in filas if f["Fecha de envío"]]
    correos = sum(1 for f in filas if f["Estado del correo"] in ("Enviado", "Rebotado")) + \
        sum(f["Seguimientos"] or 0 for f in filas)
    resp = sum(1 for f in filas if f["Respuesta"] == "Sí")
    print(f"Postulaciones registradas: {len(filas)}")
    print(f"Enviadas (correo u otro medio): {len(env)}   Correos enviados (con seguimientos): {correos}")
    print(f"Con respuesta: {resp}" + (f"  ({resp / len(env):.0%})" if env else ""))
    print(f"Límite diario: {usados_hoy(libro)} de {cfg['limite_diario']} usados hoy · modo {cfg['modo_envio']}")
    por_etapa = {}
    for f in filas:
        por_etapa[f["Etapa"]] = por_etapa.get(f["Etapa"], 0) + 1
    if por_etapa:
        print("Por etapa: " + " · ".join(f"{e} {por_etapa[e]}" for e in ETAPAS if e in por_etapa))
    acc = acciones_pendientes(r, cfg, filas)
    if acc:
        print("\nRequiere acción:")
        for x in acc:
            print(f"  {x['tipo']:24} {x['id']:7} {x['empresa'][:26]:26} {x['detalle']}")
    nuevas = [p for p in r.ofertas.iterdir() if p.is_file() and not p.name.startswith(".")] \
        if r.ofertas.exists() else []
    if nuevas:
        print(f"\nCapturas nuevas en entrada/ofertas: {len(nuevas)}")
    listas = [p for p in (r.raiz / "entrada" / "empresas").glob("*") if p.is_file()]
    if listas:
        print(f"Listas en entrada/empresas: {', '.join(p.name for p in listas)}")


def cmd_probar(r: Rutas, cfg: dict, a):
    usuario, clave = credenciales(r)
    g = Gmail(usuario, clave)
    try:
        c = g.carpetas()
        print(f"IMAP OK como {usuario}.")
        for flag, nombre in (("\\Drafts", "Borradores"), ("\\Sent", "Enviados"), ("\\All", "Todos")):
            print(f"  {nombre}: {c.get(flag, 'NO ENCONTRADA')}")
    finally:
        g.cerrar()
    s = SMTP(usuario, clave)
    s.cerrar()
    print("SMTP OK. No se envió nada.")


def cmd_sincronizar(r: Rutas, cfg: dict, a):
    libro = Libro(r)
    usuario, clave = credenciales(r)
    g = Gmail(usuario, clave)
    estado = leer_json(r.sincro_json, {"mensajes_procesados": []})
    procesados = set(estado.get("mensajes_procesados", []))
    resumen = {"confirmados": 0, "respuestas": 0, "mensajes": 0, "auto": 0, "rebotes": 0}
    dias = int(a.dias)
    try:
        # 1. Borradores enviados desde Gmail
        pend = leer_json(r.borradores_json, [])
        quedan = []
        for p in pend:
            creado = como_fecha(p["creado"]) or hoy()
            desde = (creado - dt.timedelta(days=1)).strftime("%Y/%m/%d")
            hits = g.buscar(f"in:sent to:{p['para']} after:{desde}")
            match = next((h for h in hits if asunto_base(h["asunto"]) == asunto_base(p["asunto"])), None)
            if not match:
                quedan.append(p)
                continue
            fila = libro.buscar(p["id"])
            fecha = match["fecha"].date() if match["fecha"] else hoy()
            if p["tipo"] == "inicial":
                marcar_enviado(libro, cfg, fila, fecha, match["message_id"] or None)
                libro.historial(p["id"], EV_CONFIRMADO, f"Enviado desde Gmail el {fmt_fecha(match['fecha'])} · "
                                                         f"Para: {p['para']}")
            else:
                marcar_seguimiento(libro, cfg, fila, fecha)
                libro.historial(p["id"], EV_SEG_CONFIRMADO, f"Enviado desde Gmail el {fmt_fecha(match['fecha'])}")
            procesados.add(match["message_id"])
            resumen["confirmados"] += 1
            print(f"CONFIRMADO  {p['id']} enviado el {fmt_fecha(match['fecha'])}")
        escribir_json(r.borradores_json, quedan)
        for p in quedan:
            print(f"BORRADOR    {p['id']} sigue sin enviar en Gmail (creado {fmt_fecha(como_fecha(p['creado']))})")

        # 2. Respuestas, mensajes nuevos y rebotes
        limite = hoy() - dt.timedelta(days=dias)
        publicos = {x.lower() for x in cfg["dominios_publicos"]}
        for fila in libro.filas():
            if not fila["Correo"] or not fila["Fecha de envío"] or fila["Fecha de envío"] < limite:
                continue
            if fila["Estado del correo"] not in ("Enviado", "Por otro medio", "Rebotado"):
                continue
            correo, dom = fila["Correo"], dominio_de(fila["Correo"])
            desde = fila["Fecha de envío"].strftime("%Y/%m/%d")
            remitentes = f"from:({correo} OR {dom})" if dom and dom not in publicos else f"from:{correo}"
            for h in g.buscar(f"{remitentes} after:{desde} -from:me -from:mailer-daemon"):
                if h["message_id"] in procesados:
                    continue
                procesados.add(h["message_id"])
                det = f"De: {h['de']} · Asunto: {h['asunto']} · {fmt_fecha(h['fecha'])}"
                if h["auto"] or ASUNTOS_AUTO.search(h["asunto"] or ""):
                    libro.historial(fila["ID"], EV_AUTO, det)
                    resumen["auto"] += 1
                    print(f"AUTOMÁTICA  {fila['ID']} {fila['Empresa']}: {h['asunto']}")
                    continue
                if fila["Respuesta"] != "Sí":
                    f_resp = h["fecha"].date() if h["fecha"] else hoy()
                    libro.poner(fila, "Respuesta", "Sí")
                    libro.poner(fila, "Fecha de respuesta", f_resp)
                    libro.poner(fila, "Días hasta respuesta", (f_resp - fila["Fecha de envío"]).days)
                    if RANGO.get(fila["Etapa"], 0) < 2 and fila["Etapa"] not in ETAPAS_CIERRE:
                        libro.poner(fila, "Etapa", "Respuesta recibida")
                        libro.poner(fila, "Fecha de etapa", f_resp)
                        subir_etapa_maxima(libro, fila, "Respuesta recibida")
                    libro.poner(fila, "Próximo seguimiento", None)
                    libro.historial(fila["ID"], EV_RESPUESTA, det)
                    resumen["respuestas"] += 1
                    print(f"RESPUESTA   {fila['ID']} {fila['Empresa']}: {h['asunto']} ({h['de']})")
                else:
                    libro.historial(fila["ID"], EV_MENSAJE, det)
                    resumen["mensajes"] += 1
                    print(f"MENSAJE     {fila['ID']} {fila['Empresa']}: {h['asunto']}")
            if fila["Estado del correo"] == "Enviado" and fila["Fecha de envío"] >= hoy() - dt.timedelta(days=10):
                for h in g.buscar(f"from:(mailer-daemon OR postmaster) after:{desde} {correo}", maximo=5):
                    if h["message_id"] in procesados:
                        continue
                    procesados.add(h["message_id"])
                    libro.poner(fila, "Estado del correo", "Rebotado")
                    libro.poner(fila, "Próximo seguimiento", None)
                    libro.historial(fila["ID"], EV_REBOTE, f"{h['asunto']} · {fmt_fecha(h['fecha'])}")
                    resumen["rebotes"] += 1
                    print(f"REBOTE      {fila['ID']} {correo}")
                    break
    finally:
        g.cerrar()
    estado["mensajes_procesados"] = sorted(x for x in procesados if x)
    estado["ultima"] = ahora().isoformat()
    escribir_json(r.sincro_json, estado)
    if any(resumen.values()):
        libro.guardar()
    print(f"\nSincronizado: {resumen['confirmados']} envíos confirmados, {resumen['respuestas']} respuestas nuevas, "
          f"{resumen['mensajes']} mensajes en hilos con respuesta, {resumen['auto']} automáticas, "
          f"{resumen['rebotes']} rebotes.")


# --------------------------------------------------------------------------- #
# Dashboard
# --------------------------------------------------------------------------- #

MESES = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def datos_dashboard(r: Rutas, cfg: dict, libro: Libro) -> dict:
    filas = libro.filas()
    eventos = libro.eventos()
    h = hoy()
    env = [f for f in filas if f["Fecha de envío"]]
    seg_total = sum(f["Seguimientos"] or 0 for f in filas)
    ini_correo = sum(1 for f in filas if f["Estado del correo"] in ("Enviado", "Rebotado"))
    resp = [f for f in env if f["Respuesta"] == "Sí"]
    rango_max = lambda f: RANGO.get(f["Etapa máxima"], RANGO.get(f["Etapa"], 0))
    en_proceso = [f for f in filas if f["Etapa"] in ETAPAS_EN_PROCESO]
    ofertas = [f for f in filas if rango_max(f) >= RANGO["Oferta recibida"]]
    aceptadas = [f for f in filas if f["Etapa"] == "Aceptada"]
    ult7 = [f for f in env if f["Fecha de envío"] >= h - dt.timedelta(days=6)]
    acciones = acciones_pendientes(r, cfg, filas)

    embudo = [
        {"etapa": "Enviadas", "n": len(env)},
        {"etapa": "Con respuesta", "n": len(resp)},
        {"etapa": "Entrevista", "n": sum(1 for f in env if rango_max(f) >= RANGO["Entrevista RR. HH."])},
        {"etapa": "Prueba o entrevista técnica", "n": sum(1 for f in env if rango_max(f) >= RANGO["Prueba técnica"])},
        {"etapa": "Oferta", "n": sum(1 for f in env if rango_max(f) >= RANGO["Oferta recibida"])},
    ]

    lunes = h - dt.timedelta(days=h.weekday())
    semanas = []
    for k in range(11, -1, -1):
        ini = lunes - dt.timedelta(weeks=k)
        fin = ini + dt.timedelta(days=6)
        semanas.append({
            "etiqueta": f"{ini.day} {MESES[ini.month - 1]}",
            "rango": f"{fmt_fecha(ini)} al {fmt_fecha(fin)}",
            "iniciales": sum(1 for f in env if ini <= f["Fecha de envío"] <= fin),
            "seguimientos": sum(1 for e in eventos if e["evento"] in (EV_SEG_ENVIADO, EV_SEG_CONFIRMADO)
                                and ini <= e["fecha"].date() <= fin),
        })

    canales = []
    for grupo, campo, valores in (("Por tipo", "Tipo", TIPOS), ("Por idioma", "Idioma", IDIOMAS),
                                  ("Por encaje", "Encaje", ENCAJES)):
        for v in valores:
            e = [f for f in env if f[campo] == v]
            if e:
                canales.append({"grupo": grupo, "nombre": v, "enviadas": len(e),
                                "respuestas": sum(1 for f in e if f["Respuesta"] == "Sí")})

    tabla = []
    for f in filas:
        tabla.append({
            "id": f["ID"], "empresa": f["Empresa"], "puesto": f["Puesto"],
            "tipo": f["Tipo"], "idioma": f["Idioma"], "correo": f["Correo"], "estado": f["Estado del correo"],
            "enviado": f["Fecha de envío"].isoformat() if f["Fecha de envío"] else "",
            "dias": (h - f["Fecha de envío"]).days if f["Fecha de envío"] else None,
            "etapa": f["Etapa"], "respuesta": f["Respuesta"], "seguimientos": f["Seguimientos"] or 0,
            "proximo": f["Próximo seguimiento"].isoformat() if f["Próximo seguimiento"] else "",
            "encaje": f["Encaje"], "puntaje": f["Puntaje"],
        })
    tabla.sort(key=lambda x: (x["enviado"] or "9999", x["id"]), reverse=True)

    return {
        "generado": fmt_fecha(ahora()),
        "hoy": h.isoformat(),
        "kpis": {
            "correos": ini_correo + seg_total, "iniciales": ini_correo, "seguimientos": seg_total,
            "postulaciones": len(env), "ult7": len(ult7), "registradas": len(filas),
            "respuestas": len(resp), "tasa": (len(resp) / len(env)) if env else None,
            "en_proceso": len(en_proceso), "ofertas": len(ofertas), "aceptadas": len(aceptadas),
            "acciones": len(acciones),
            "usados_hoy": usados_hoy(libro), "limite": int(cfg["limite_diario"]),
        },
        "embudo": embudo, "semanas": semanas, "canales": canales, "acciones": acciones,
        "filas": tabla, "etapas": ETAPAS,
    }


def cmd_dashboard(r: Rutas, cfg: dict, a):
    libro = Libro(r, solo_lectura=True)
    datos = datos_dashboard(r, cfg, libro)
    plantilla = r.plantilla_dashboard.read_text(encoding="utf-8")
    js = json.dumps(datos, ensure_ascii=False, default=str).replace("</", "<\\/")
    html = plantilla.replace("/*__DATOS__*/null", js)
    r.dashboard.parent.mkdir(parents=True, exist_ok=True)
    r.dashboard.write_text(html, encoding="utf-8")
    print(f"Dashboard actualizado: {r.rel(r.dashboard)} ({datos['kpis']['registradas']} postulaciones)")
    if a.abrir:
        try:
            os.startfile(str(r.dashboard))  # type: ignore[attr-defined]
        except AttributeError:
            import webbrowser
            webbrowser.open(r.dashboard.as_uri())


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #

def main(argv=None):
    ap = argparse.ArgumentParser(prog="postulaciones.py", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--raiz", default=RAIZ_POR_DEFECTO,
                    help="Carpeta de trabajo de las postulaciones (por defecto: ./datos/postulaciones "
                         "o la variable POSTULACIONES_RAIZ).")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("iniciar", help="Crea la carpeta de trabajo, el Excel, config.json y las plantillas.")
    sub.add_parser("estado", help="Resumen y acciones pendientes.")

    s = sub.add_parser("alta", help="Registra postulaciones.")
    s.add_argument("--lote", help="Archivo JSON con una lista de postulaciones.")
    s.add_argument("--tipo", default="Oferta", help="Oferta | Espontánea")
    for campo in ("empresa", "puesto", "pais", "modalidad", "idioma", "fuente", "origen", "enlace", "contacto",
                  "correo", "encaje", "puntaje", "notas"):
        s.add_argument(f"--{campo}", default="")

    s = sub.add_parser("puntaje", help="Anota o corrige el puntaje (1 a 5) y ajusta el encaje.")
    s.add_argument("id")
    s.add_argument("valor", help="Ej.: 4.2")
    s.add_argument("--nota", help="Motivo, ej.: 'Rails es el stack central; falta en el CV'.")

    s = sub.add_parser("salario", help="Salario publicado: neto si es bruto y comparación con la pretensión.")
    s.add_argument("montos", nargs="+", help="Un monto o un rango, ej.: 3000, 'USD 3.000' o 2.5k 3.5k")
    g = s.add_mutually_exclusive_group()
    g.add_argument("--bruto", action="store_true", help="La oferta dice que es bruto.")
    g.add_argument("--neto", action="store_true", help="La oferta dice que es neto.")

    s = sub.add_parser("verificar", help="Comprueba si una dirección ya se contactó.")
    s.add_argument("correos", nargs="+")

    for nombre in ("revisar", "enviar"):
        s = sub.add_parser(nombre, help="Valida y muestra correos." if nombre == "revisar" else "Envía o crea borradores.")
        s.add_argument("objetivos", nargs="*" if nombre == "revisar" else "+",
                       help="IDs (P-0001) o archivos .md de correos/pendientes.")
        s.add_argument("--modo", choices=["borrador", "envio"])
        s.add_argument("--forzar", action="store_true",
                       help="Permite escribir de nuevo a una dirección o dominio ya contactado (solo con OK del usuario).")
        if nombre == "enviar":
            s.add_argument("--confirmo", action="store_true", help="Ejecuta de verdad (sin esto solo muestra el plan).")
            s.add_argument("--simular", action="store_true", help="Genera .eml en correos/simulados sin conectarse.")
            s.add_argument("--prueba", action="store_true", help="Manda el correo a tu propia dirección, sin anotar nada.")

    s = sub.add_parser("registrar-envio", help="Anota una postulación hecha por otro medio.")
    s.add_argument("id")
    s.add_argument("--fecha", help="DD/MM/AAAA (por defecto, hoy).")
    s.add_argument("--medio", help="Ej.: Portal de la empresa, LinkedIn Easy Apply, formulario.")
    s.add_argument("--cv", help="CV usado, ej.: CV-Nombre-Apellido-ES-ATS.pdf")

    s = sub.add_parser("sincronizar", help="Lee Gmail y actualiza envíos, respuestas y rebotes.")
    s.add_argument("--dias", default=120, help="Revisa postulaciones enviadas en los últimos N días (120).")

    s = sub.add_parser("etapa", help="Cambia la etapa.")
    s.add_argument("id")
    s.add_argument("etapa", help=" | ".join(ETAPAS))
    s.add_argument("--fecha")
    s.add_argument("--nota")
    s.add_argument("--anular-respuesta", action="store_true",
                   help="Corrige una respuesta detectada por error (por ejemplo, un boletín de la empresa).")

    s = sub.add_parser("anular-borrador", help="Deshace un borrador de Gmail que no se va a enviar.")
    s.add_argument("id")
    s.add_argument("--motivo", default="")

    sub.add_parser("seguimientos", help="Seguimientos vencidos y postulaciones para cerrar.")

    s = sub.add_parser("no-contactar", help="Bloquea una dirección o dominio.")
    s.add_argument("valor")
    s.add_argument("--motivo", default="")

    sub.add_parser("probar-conexion", help="Prueba Gmail sin enviar nada.")

    s = sub.add_parser("dashboard", help="Genera el dashboard HTML.")
    s.add_argument("--abrir", action="store_true")

    a = ap.parse_args(argv)
    r = Rutas(Path(a.raiz))
    comandos = {
        "iniciar": cmd_iniciar, "estado": cmd_estado, "alta": cmd_alta, "verificar": cmd_verificar,
        "revisar": cmd_revisar, "enviar": cmd_enviar, "registrar-envio": cmd_registrar_envio,
        "sincronizar": cmd_sincronizar, "etapa": cmd_etapa, "seguimientos": cmd_seguimientos,
        "anular-borrador": cmd_anular_borrador, "puntaje": cmd_puntaje, "salario": cmd_salario,
        "no-contactar": cmd_no_contactar, "probar-conexion": cmd_probar, "dashboard": cmd_dashboard,
    }
    try:
        if a.cmd not in ("iniciar", "salario") and not r.config.exists():
            raise Alto(f"No encuentro {r.rel(r.config)} en la carpeta de trabajo {r.raiz}. "
                       "Ejecuta el script desde la carpeta de tu búsqueda, indica --raiz, "
                       "o ejecuta 'iniciar' si es la primera vez.")
        cfg = cargar_config(r)
        idiomas = [str(x).strip().upper() for x in cfg.get("idiomas") or [] if str(x).strip()]
        if idiomas:
            IDIOMAS[:] = idiomas
        comandos[a.cmd](r, cfg, a)
    except Alto as e:
        print(f"ERROR: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
