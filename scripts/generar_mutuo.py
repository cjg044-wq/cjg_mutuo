#!/usr/bin/env python3
"""Genera un CONTRATO DE MUTUO en PDF (formato "Contrato Donación Caucas").

Uso:  python3 generar_mutuo.py datos.json salida.pdf
Ver ejemplos/datos_ejemplo.json para la estructura de los datos.
"""
import json
import sys
from datetime import date

from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from reportlab.platypus.flowables import HRFlowable

# ---------------------------------------------------------------- números en letras
_U = ["", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete", "ocho", "nueve", "diez",
      "once", "doce", "trece", "catorce", "quince", "dieciséis", "diecisiete", "dieciocho",
      "diecinueve", "veinte", "veintiuno", "veintidós", "veintitrés", "veinticuatro",
      "veinticinco", "veintiséis", "veintisiete", "veintiocho", "veintinueve"]
_D = ["", "", "", "treinta", "cuarenta", "cincuenta", "sesenta", "setenta", "ochenta", "noventa"]
_C = ["", "ciento", "doscientos", "trescientos", "cuatrocientos", "quinientos", "seiscientos",
      "setecientos", "ochocientos", "novecientos"]


def _hasta999(n):
    if n == 0:
        return ""
    if n == 100:
        return "cien"
    c, r = divmod(n, 100)
    parts = [_C[c]] if c else []
    if r < 30:
        if r:
            parts.append(_U[r])
    else:
        d, u = divmod(r, 10)
        parts.append(_D[d] + (" y " + _U[u] if u else ""))
    return " ".join(parts)


def letras(n, apocope=True):
    """Entero a letras. apocope=True: 'un', 'veintiún' (para 'un millón', 'veintiún mil pesos')."""
    n = int(n)
    if n == 0:
        return "cero"
    millones, resto = divmod(n, 1_000_000)
    miles, unidades = divmod(resto, 1000)
    out = []
    if millones:
        out.append("un millón" if millones == 1 else letras(millones) + " millones")
    if miles:
        out.append("mil" if miles == 1 else _apoc(_hasta999(miles)) + " mil")
    if unidades:
        txt = _hasta999(unidades)
        out.append(_apoc(txt) if apocope else txt)
    return " ".join(out)


def _apoc(txt):
    if txt.endswith("veintiuno"):
        return txt[:-9] + "veintiún"
    if txt.endswith("uno"):
        return txt[:-3] + "un"
    return txt


def pesos(monto):
    m = int(round(monto))
    txt = letras(m)
    return f"PESOS {txt.upper()} ($ {m:,.0f})".replace(",", ".")


MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]


def d(s):
    return date.fromisoformat(s)


def dia_txt(f):
    return f"{letras(f.day, apocope=False)} ({f.day})"


def fecha_larga(f):
    return f"{dia_txt(f)} de {MESES[f.month - 1]} de {f.year}"


def sumar_meses(f, n, dia):
    m = f.month - 1 + n
    return date(f.year + m // 12, m % 12 + 1, dia)


# ---------------------------------------------------------------- textos
def roles(p, rol):
    """Devuelve (tratamiento con artículo, rol con artículo). Ej: ('la Sra.', 'LA MUTUARIA')."""
    fem = p.get("sexo", "M").upper().startswith("F")
    if rol == "MUTUARIO":
        rol_txt = "LA MUTUARIA" if fem else "EL MUTUARIO"
    else:
        rol_txt = "LA MUTUANTE" if fem else "EL MUTUANTE"
    return ("la Sra." if fem else "el Sr."), rol_txt


def construir(datos):
    mte, mto = datos["mutuante"], datos["mutuario"]
    tr_mte, MTE = roles(mte, "MUTUANTE")
    tr_mto, MTO = roles(mto, "MUTUARIO")
    ciudad = datos.get("ciudad", "Córdoba")
    provincia = datos.get("provincia", "Córdoba")
    jurisd = datos.get("jurisdiccion", ciudad)
    f_con = d(datos["fecha_contrato"])
    f_tr = d(datos["fecha_transferencia"])
    monto = datos["monto"]

    if f_tr == f_con:
        verbo = "se realiza"
        recibe = "declara recibir"
    elif f_tr < f_con:
        verbo = "se realizó"
        recibe = "declara haber recibido"
    else:
        verbo = "se realizará"
        recibe = "recibirá"

    def parte(p, tr, rol_txt):
        return (f"{tr} {p['nombre'].upper()}, DNI Nº {p['dni']}, CUIL {p['cuil']}, "
                f"con domicilio en {p['domicilio']}, en adelante {rol_txt}")

    cl = [
        f"En la ciudad de {ciudad}, provincia de {provincia}, República Argentina, a los "
        f"{letras(f_con.day, apocope=False)} ({f_con.day}) días del mes de {MESES[f_con.month - 1]} de "
        f"{f_con.year}, entre {parte(mte, tr_mte, MTE)}; y {parte(mto, tr_mto, MTO)}; convienen "
        f"celebrar el presente contrato de mutuo, con arreglo a las siguientes cláusulas:",
    ]

    cl.append(f"PRIMERA — OBJETO. {MTE} entrega a {MTO}, en calidad de préstamo de dinero, la suma de "
              f"{pesos(monto)}, que {MTO} acepta y se obliga a restituir en los términos y condiciones "
              f"del presente.")
    cl.append(f"SEGUNDA — TRANSFERENCIA BANCARIA. Las partes dejan constancia de que la entrega del dinero "
              f"correspondiente al mutuo {verbo} el día {fecha_larga(f_tr)}, mediante transferencia "
              f"bancaria por el importe indicado en la cláusula primera, desde la cuenta identificada con "
              f"{mte.get('tipo_cuenta', 'CBU')} {mte['cbu']}, de titularidad de {MTE}, hacia la cuenta "
              f"identificada con {mto.get('tipo_cuenta', 'CBU')} {mto['cbu']}, de titularidad de {MTO}.")
    cl.append(f"TERCERA — RECEPCIÓN Y ACEPTACIÓN. {MTO} reconoce y {recibe} en su cuenta bancaria el "
              f"importe prestado y presta plena conformidad con la operación. El presente instrumento, junto "
              f"con el comprobante bancario de la transferencia, constituye suficiente y eficaz recibo de la "
              f"suma entregada en calidad de préstamo.")

    dev = datos["devolucion"]
    if dev["tipo"] == "pago_unico":
        cl.append(f"CUARTA — RESTITUCIÓN. {MTO} se obliga a restituir la suma recibida en un único pago, "
                  f"con vencimiento el día {fecha_larga(d(dev['fecha']))}.")
    else:
        n = int(dev["cantidad"])
        cuota = dev.get("monto_cuota", monto / n)
        primera = d(dev["primer_vencimiento"])
        dia = primera.day
        ultima = sumar_meses(primera, n - 1, dia)
        cl.append(f"CUARTA — RESTITUCIÓN. {MTO} se obliga a restituir la suma recibida en "
                  f"{letras(n, apocope=False)} ({n}) cuotas mensuales, iguales y consecutivas de "
                  f"{pesos(cuota)} cada una, en concepto de capital. La primera cuota vencerá el día "
                  f"{fecha_larga(primera)} y las restantes los días {dia_txt(primera)} de cada mes "
                  f"subsiguiente, siendo la última cuota con vencimiento el día {fecha_larga(ultima)}.")

    interes = datos.get("interes")
    if interes:
        cl.append(f"QUINTA — INTERESES. El presente préstamo devengará {interes}.")
    else:
        cl.append(f"QUINTA — AUSENCIA DE INTERESES. El presente préstamo se otorga sin devengar intereses, "
                  f"por lo que {MTO} restituirá únicamente el capital recibido.")

    ord_ = ["SEXTA", "SÉPTIMA", "OCTAVA", "NOVENA", "DÉCIMA", "UNDÉCIMA"]
    i = 0
    if datos.get("cancelacion_anticipada", True):
        cl.append(f"{ord_[i]} — CANCELACIÓN ANTICIPADA. {MTO} podrá cancelar anticipadamente, en forma "
                  f"total o parcial, el saldo adeudado.")
        i += 1
    for extra in datos.get("clausulas_extra", []):
        cl.append(f"{ord_[i]} — {extra['titulo'].upper()}. {extra['texto']}")
        i += 1
    cl.append(f"{ord_[i]} — DOMICILIOS Y JURISDICCIÓN. Las partes constituyen domicilios especiales y "
              f"legales a todos los efectos del presente en los indicados en el encabezamiento, donde se "
              f"tendrán por válidas todas las notificaciones y/o citaciones que se les cursaren, debiendo "
              f"notificarse cualquier cambio de domicilio indefectiblemente por telegrama colacionado. "
              f"Asimismo, renuncian expresamente a cualquier otro fuero o jurisdicción que les pudiera "
              f"corresponder, sometiéndose a los Tribunales Ordinarios de la ciudad de {jurisd}, provincia "
              f"de {provincia}.")
    i += 1
    cl.append(f"{ord_[i]} — RENUNCIAS. {MTO} renuncia al beneficio de excusión y división y al derecho de "
              f"recusar sin causa en las acciones deducidas por {MTE} derivadas del presente contrato.")
    i += 1
    cl.append(f"{ord_[i]} — CONFORMIDAD. Leído el presente y en prueba de conformidad, las partes lo firman "
              f"en dos (2) ejemplares de un mismo tenor y a un solo efecto, en el lugar y fecha indicados.")
    return cl


# ---------------------------------------------------------------- PDF
def generar(datos, salida):
    fdir = "/usr/share/fonts/truetype/dejavu/"
    pdfmetrics.registerFont(TTFont("DV", fdir + "DejaVuSans.ttf"))
    pdfmetrics.registerFont(TTFont("DVB", fdir + "DejaVuSans-Bold.ttf"))
    title = ParagraphStyle("t", fontName="DVB", fontSize=12, alignment=TA_CENTER, leading=15)
    body = ParagraphStyle("b", fontName="DV", fontSize=8.6, leading=14.2, alignment=TA_JUSTIFY,
                          spaceAfter=10)
    sn = ParagraphStyle("s", fontName="DVB", fontSize=7.6, leading=10)
    sd = ParagraphStyle("d", fontName="DV", fontSize=7.2, leading=10)

    story = [Spacer(1, 4 * mm), Paragraph("CONTRATO DE MUTUO", title), Spacer(1, 2 * mm),
             HRFlowable(width="100%", thickness=0.8, color="black", spaceBefore=2, spaceAfter=12)]
    story += [Paragraph(c, body) for c in construir(datos)]
    story.append(Spacer(1, 14 * mm))

    mte, mto = datos["mutuante"], datos["mutuario"]
    w = A4[0] - 40 * mm
    sig = Table([[Paragraph(mte["nombre"].upper(), sn), "", Paragraph(mto["nombre"].upper(), sn)],
                 [Paragraph("DNI " + mte["dni"], sd), "", Paragraph("DNI " + mto["dni"], sd)]],
                colWidths=[w * 0.46, w * 0.08, w * 0.46])
    sig.setStyle(TableStyle([
        ("LINEABOVE", (0, 0), (0, 0), 0.7, "black"), ("LINEABOVE", (2, 0), (2, 0), 0.7, "black"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, 0), 5),
        ("TOPPADDING", (0, 1), (-1, 1), 0)]))
    story.append(sig)

    SimpleDocTemplate(salida, pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=18 * mm,
                      bottomMargin=16 * mm, title="CONTRATO DE MUTUO").build(story)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Uso: python3 generar_mutuo.py datos.json salida.pdf")
    with open(sys.argv[1], encoding="utf-8") as fh:
        generar(json.load(fh), sys.argv[2])
    print("PDF generado:", sys.argv[2])
