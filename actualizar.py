"""Descarga la oferta INDER, aplica el contrato de datos y genera CSV y Excel."""
import csv, re, unicodedata, requests
from collections import Counter
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.chart import BarChart, Reference

URL = "https://www.datos.gov.co/resource/kvs2-zsr7.json"
VIGENCIA = "2024"
DIAS = "lunes martes miercoles jueves viernes sabado domingo".split()
COMUNAS = ("Popular,Santa Cruz,Manrique,Aranjuez,Castilla,Doce de Octubre,Robledo,Villa Hermosa,Buenos Aires,"
           "La Candelaria,Laureles,La América,San Javier,El Poblado,Guayabal,Belén,San Sebastián de Palmitas,"
           "San Cristóbal,Altavista,San Antonio de Prado,Santa Elena").split(",")
COPIAS = {str(i) for i in range(370, 376)}

def llave(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    t = re.sub(r"\(.*?\)|^\s*(comuna\s*\d+\.?|corregimiento)", "", t)
    return re.sub(r"[^a-z]", "", t)

CATALOGO = {llave(c): c for c in COMUNAS} | {"laurelesestadio": "Laureles"}

def descargar():
    filas = []
    while True:
        r = requests.get(URL, params={"$order": ":id", "$limit": 1000, "$offset": len(filas)}, timeout=60)
        r.raise_for_status()
        if not r.json():
            return filas
        filas += r.json()

def limpiar(registros):
    salida = []
    for r in registros:
        if r.get("nombre_estrategia") != "CANAS AL AIRE" or not r.get("fecha_inicial", "").startswith(VIGENCIA):
            continue
        dias = {d: r.get(d, "NULL") for d in DIAS}
        dias = {d: "" if v == "NULL" else v for d, v in dias.items()}
        comuna = CATALOGO.get(llave(r.get("nombre_comuna", "")))
        malo = any(v and v != "REGISTRADO" and not ("05:00:00" <= v[:8] < v[-8:] <= "22:00:00") for v in dias.values())
        motivos = [m for m, f in [
            ("estado no permitido", r.get("estado") not in ("Activo", "Inactivo")),
            ("fechas inválidas", not r["fecha_inicial"] <= r.get("fecha_final", "")),
            ("comuna múltiple, vacía o desconocida", comuna is None),
            ("horario imposible", malo), ("posible copia", r["id"] in COPIAS)] if f]
        salida.append({"id": int(r["id"]), "comuna": comuna or r.get("nombre_comuna", ""), "estado": r.get("estado"),
                       **{d: 1 if v else 0 for d, v in dias.items()}, "motivo": "; ".join(motivos) or "OK"})
    assert len({f["id"] for f in salida}) == len(salida), "Hay ids repetidos"
    return salida

def exportar(filas, nota):
    with open("data/oferta_canas.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, filas[0].keys()); w.writeheader(); w.writerows(filas)
    wb = Workbook(); res = wb.active; res.title = "Resumen"; dat = wb.create_sheet("Datos"); n = wb.create_sheet("Notas")
    dat.append(["id", "comuna", "estado", *DIAS, "motivo", "incluida", "sesiones", "con_horario"])
    for i, f in enumerate(filas, 2):
        dat.append([*f.values(), f'=IF(K{i}="OK",1,0)', f"=SUM(D{i}:J{i})*L{i}", f"=IF(M{i}>0,1,0)"])
    u = len(filas) + 1
    col = lambda c: f"Datos!${c}$2:${c}${u}"
    res.append(["Comuna o corregimiento", "Ofertas", "Activas", "Con horario", "Activas con horario", "% con horario", "Sesiones semanales"])
    for i, c in enumerate(COMUNAS, 2):
        base = f'{col("B")},A{i},{col("L")},1'
        res.append([c, f"=COUNTIFS({base})", f'=COUNTIFS({base},{col("C")},"Activo")', f"=COUNTIFS({base},{col('N')},1)",
                    f'=COUNTIFS({base},{col("C")},"Activo",{col("N")},1)', f'=IF(B{i}=0,"",D{i}/B{i})',
                    f'=SUMIFS({col("M")},{col("B")},A{i})'])
        res[f"F{i}"].number_format = "0.0%"
    t = len(COMUNAS) + 2
    res.append(["Total", *[f"=SUM({c}2:{c}{t-1})" for c in "BCDE"], f'=IF(B{t}=0,"",D{t}/B{t})', f"=SUM(G2:G{t-1})"])
    res[f"F{t}"].number_format = "0.0%"
    g = BarChart(); g.type = "bar"; g.title = "Ofertas y ofertas con horario"; g.height, g.width = 12, 18
    for c in (2, 4):
        g.add_data(Reference(res, min_col=c, min_row=1, max_row=t-1), titles_from_data=True)
    g.set_categories(Reference(res, min_col=1, min_row=2, max_row=t-1))
    g.roundedCorners = False; g.legend.overlay = False; g.title.overlay = False
    g.x_axis.delete = False; g.y_axis.delete = False; g.x_axis.scaling.orientation = "maxMin"
    res.add_chart(g, "I2")
    for linea in [nota, f"Fuente: {URL}", f"Vigencia: {VIGENCIA} (según fecha_inicial)",
                  "Solo las filas con motivo OK entran a los indicadores.", "Días: 1 = con horario registrado.",
                  "No se incluyen nombres de formadores ni gestores."]:
        n.append([linea])
    for h in wb:
        for fila in h.iter_rows():
            for c in fila:
                c.font = Font(name="Arial", bold=c.row == 1 and h != n, color="FFFFFF" if c.row == 1 and h != n else "000000")
                if c.row == 1 and h != n: c.fill = PatternFill("solid", fgColor="14504A")
    for h in (res, dat):
        h.freeze_panes = "B2"
        for letra in "ABCDEFGHIJKLMN": h.column_dimensions[letra].width = 15
    res.column_dimensions["A"].width = 28; dat.column_dimensions["K"].width = 38; n.column_dimensions["A"].width = 100
    wb.save("oferta_canas.xlsx")

if __name__ == "__main__":
    datos = limpiar(descargar())
    exportar(datos, "Descarga completa de la API.")
    print(len(datos), "ofertas;", Counter(f["motivo"] for f in datos))
