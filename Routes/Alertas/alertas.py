from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from CRUD import ContenedorNovedadCRUD, RespuestoNovedadCRUD
from database.database import get_db
from models import Contenedor_NovedadModel
from schemas import ContenedorNovedadSolucionar, RepuestoNovedadBase
from datetime import date
import openpyxl
from openpyxl.styles import PatternFill
import io


routes = APIRouter(prefix="/alertas", tags=["Alertas"])

#Funcion para excelimport openpyxl
def generar_reporte_excel(datos, fechas_filtradas):
    # Crear un nuevo libro de Excel y seleccionar la hoja activa
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Contenedores y Novedades"

    # Estilo de fondo verde claro para el título
    verde_claro = PatternFill(start_color="B2FFC8", end_color="B2FFC8", fill_type="solid")

    # Agregar una celda de título con las fechas filtradas
    ws.merge_cells("A1:D1")
    ws["A1"] = f"Reporte filtrado por fechas: {fechas_filtradas}"
    ws["A1"].alignment = openpyxl.styles.Alignment(horizontal="center", vertical="center")
    ws["A1"].font = openpyxl.styles.Font(bold=True)
    ws["A1"].fill = verde_claro  # Aplicar el color de fondo

    # Establecer encabezados de columnas
    encabezados = ["Número de Contenedor", "Nombre de Ruta", "Novedades", "Checklist"]
    ws.append(encabezados)

    # Estilo de borde para los encabezados
    borde_normal = openpyxl.styles.Border(
        left=openpyxl.styles.Side(style='thin'),
        right=openpyxl.styles.Side(style='thin'),
        top=openpyxl.styles.Side(style='thin'),
        bottom=openpyxl.styles.Side(style='thin')
    )

    # Aplicar bordes y alinear los encabezados al centro
    for cell in ws[2]:
        cell.alignment = openpyxl.styles.Alignment(horizontal="center", vertical="center")
        cell.border = borde_normal

    # Estilo de borde grueso para el recuadro de novedades
    grueso_border = openpyxl.styles.Border(
        left=openpyxl.styles.Side(style='thick'),
        right=openpyxl.styles.Side(style='thick'),
        top=openpyxl.styles.Side(style='thick'),
        bottom=openpyxl.styles.Side(style='thick')
    )

    fila_actual = 3  # Iniciar en la fila 3 (debajo del título y los encabezados)

    for item in datos:
        # Escribir la información básica (contenedor, ruta) en la fila actual
        ws[f"A{fila_actual}"] = item["num_contenedor"]
        ws[f"B{fila_actual}"] = item["nombre_ruta"]

        # Alinear los datos al centro
        ws[f"A{fila_actual}"].alignment = openpyxl.styles.Alignment(horizontal="center", vertical="center")
        ws[f"B{fila_actual}"].alignment = openpyxl.styles.Alignment(horizontal="center", vertical="center")

        # Aplicar bordes normales a las celdas de contenedor y ruta
        ws[f"A{fila_actual}"].border = borde_normal
        ws[f"B{fila_actual}"].border = borde_normal

        # Escribir cada novedad en una celda separada debajo y centrar
        for novedad_idx, novedad in enumerate(item["novedades"]):
            fila_novedad = fila_actual + novedad_idx
            ws[f"C{fila_novedad}"] = novedad
            
            # Alinear las novedades al centro
            ws[f"C{fila_novedad}"].alignment = openpyxl.styles.Alignment(horizontal="center", vertical="center")

            # Aplicar borde normal a la celda de novedades
            ws[f"C{fila_novedad}"].border = borde_normal

            # Dejar la celda D vacía pero con un recuadro grueso
            ws[f"D{fila_novedad}"].border = grueso_border

        # Mover la fila actual hacia abajo, dependiendo del número de novedades
        fila_actual += len(item["novedades"])

    # Ajustar el ancho de las columnas
    ws.column_dimensions["A"].width = 30  # Estira la celda de Número de Contenedor
    ws.column_dimensions["B"].width = 20  # Ajustar ancho de Nombre de Ruta
    ws.column_dimensions["C"].width = 20  # Ajustar ancho de Novedades
    ws.column_dimensions["D"].width = 20  # Ajustar ancho de Recuadro Novedades

    # Ajustar la altura de las filas para que se adapten a los encabezados
    for row in range(1, fila_actual + 1):
        ws.row_dimensions[row].height = 25  # Ajusta la altura según sea necesario

    # Guardar el libro de Excel en un objeto BytesIO
    archivo_excel = io.BytesIO()
    wb.save(archivo_excel)
    archivo_excel.seek(0)

    return archivo_excel


#Alertas por contenedor no solventados
@routes.get("/alertas")
async def get_contenedor_novedad_by_date_range(start_date: date, end_date: date, db: Session = Depends(get_db)):
    data = ContenedorNovedadCRUD.get_contenedor_novedad_by_date_range(db, start_date, end_date)
    excel_file = generar_reporte_excel(data, f"{start_date} - {end_date}")
    return StreamingResponse(excel_file, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", 
                             headers={"Content-Disposition": f"attachment; filename=contenedor_novedades.xlsx"})

#Alertas por contenedor no solventados
@routes.get("/alertas_fecha")
async def get_contenedor_novedad_by_date_range(start_date: date, end_date: date, db: Session = Depends(get_db)):
    return ContenedorNovedadCRUD.get_contenedor_novedad_by_date_range_f(db=db, start_date=start_date, end_date=end_date)

@routes.get("/num_notificaciones")
async def get_num_notificaciones( db: Session = Depends(get_db)):
    return ContenedorNovedadCRUD. get_num_notificaciones(db=db)

## POST
# Crear repuesto_novedad con id repuesto, id_contenedor_novedad y la cantidad de respuestos
@routes.post("/repuesto_novedad")
async def create_repuesto_novedad( registro_repuesto: RepuestoNovedadBase, db: Session = Depends(get_db)):
    nuevo_repuesto = RespuestoNovedadCRUD.create_repuesto(db=db, repuesto=registro_repuesto)
    return nuevo_repuesto


## PUT
# Update contenedor_novedad solucionado
@routes.put("/solucionar_novedad")
async def solucionar_contendor_novedad(id_contenedor_novedad: int, solucion_info: ContenedorNovedadSolucionar, db: Session = Depends(get_db)):
    contenedor_novedad = db.query(Contenedor_NovedadModel).filter(
        Contenedor_NovedadModel.id_contenedor_novedad == id_contenedor_novedad
    ).first()

    return ContenedorNovedadCRUD.solucionar_contenedor_novedad(db=db,contenedor_novedad=contenedor_novedad, solucion=solucion_info)

#Obtener contenedor novedad por año
@routes.get("/alertas/{anio}")
async def get_contenedor_novedad_by_year(anio: int, db: Session = Depends(get_db)):
    return ContenedorNovedadCRUD.get_contenedor_novedad_by_year(db=db, year=anio)

#Obtener repuestos
@routes.get("/repuestos")
async def get_repuestos(db: Session = Depends(get_db)):
    return RespuestoNovedadCRUD.get_repuestos(db=db)

#Eliminar repuesto
@routes.delete("/repuesto/{id_repuesto_novedad}")
async def delete_repuesto(id_repuesto_novedad: int, db: Session = Depends(get_db)):
    return RespuestoNovedadCRUD.delete_respuesto_novedad(db=db, id_repuesto_novedad=id_repuesto_novedad)

#Obtener imagenes por id_recoleccion y id_contenedor
@routes.get("/imagenes_novedad", summary="Obtener imagenes de las novedades de un contenedor")
async def get_alertas(id_recoleccion: int, id_contenedor: int, db: Session = Depends(get_db)):
    return ContenedorNovedadCRUD.get_imagenes_novedades(db=db, id_recoleccion=id_recoleccion, id_contenedor=id_contenedor)

#UPDATE
@routes.put("/updateRepuesto/{id}")
async def update_repuesto(id: int, cantidad: int, db: Session = Depends(get_db)):
    return RespuestoNovedadCRUD.update_repuesto(db=db, id=id, cantidad=cantidad)