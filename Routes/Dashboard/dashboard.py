from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
import openpyxl
from sqlalchemy.orm import Session
from CRUD import ContenedorCRUD, DashboardCRUD
from CRUD.Importar_Exportar import exportar
from database.database import get_db
import openpyxl
import calendar
from openpyxl.styles import PatternFill, Font, Border, Side
from io import BytesIO


routes = APIRouter(prefix="/dashboard", tags=["Dashboard"])

@routes.get("/reporte/{mes}/{anio}")
async def reporte(mes: int, anio: int, db:Session = Depends(get_db)):
    return DashboardCRUD.get_reporte(mes, anio, db)
    
@routes.get("/contenedores_levantados/{mes}/{anio}")
async def contenedores_levantados(mes: int, anio: int, db: Session = Depends(get_db)):
    return DashboardCRUD.get_contenedores_levantados(mes, anio, db)

@routes.get("/exportar_admin/{mes}/{anio}")
async def exportar_admin( mes: int, anio: int, db: Session = Depends(get_db)):
    excel_book = openpyxl.Workbook()
    sheet = excel_book.active

    # Definir fuente en negrita
    bold_font = Font(bold=True)

    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
        )

    dias = exportar.dias_del_mes(mes, anio)
    columnas = exportar.obtener_letras_columnas('F', len(dias) + 1)

    # Aplicar negrita a las celdas
    sheet["L10"] = "SISTEMA CONTENERIZADO DE DISPOSICIÓN TEMPORAL Y RECOLECCIÓN"
    sheet["L10"].font = bold_font

    sheet["M11"] = "DE BASURA CON VEHÍCULOS DE CARGA LATERAL"
    sheet["M11"].font = bold_font

    sheet["M13"] = "REPORTE DE LLENADO DE CONTENEDORES POR ZONAS"
    sheet["M13"].font = bold_font

    sheet["C13"] = calendar.month_name[mes].upper()
    sheet["C13"].font = bold_font

    sheet["B15"] = "Cont"
    sheet["B15"].font = bold_font

    sheet["C15"] = "Principal"
    sheet["C15"].font = bold_font

    sheet["D15"] = "Transversal"
    sheet["D15"].font = bold_font

    sheet["E15"] = "Sector"
    sheet["E15"].font = bold_font

    sheet["AK15"] = "Prom"
    sheet["AK15"].font = bold_font

    sheet["AK16"] = "Mes"
    sheet["AK16"].font = bold_font

    for i, dia in enumerate(dias):
        sheet[f"{columnas[i]}15"] = dia[0]
        sheet[f"{columnas[i]}16"] = dia[1]

    
    reporte = DashboardCRUD.get_reporte(mes, anio, db)

    fila_actual = 17

    for ruta in reporte["rutas"]:
        sheet[f"B{fila_actual}"] = ruta["nombre_ruta"]
        exportar.pintar_fila(sheet, fila_actual, "B", columnas[-1])

        fila_actual += 1

        for contenedor in ruta["contenedores"]:
            sheet[f"B{fila_actual}"] = contenedor["num_contenedor"]
            sheet[f"C{fila_actual}"] = contenedor["principal"]
            sheet[f"D{fila_actual}"] = contenedor["transversal"]
            sheet[f"E{fila_actual}"] = contenedor["sector"]
            sheet[f"{columnas[-1]}{fila_actual}"] = contenedor["promedio_mes"]
            fill_verde = PatternFill(start_color= "90D26D", end_color="90D26D", fill_type="solid")
            fill_amarillo = PatternFill(start_color= "F6F193", end_color="F6F193", fill_type="solid")
            if int(contenedor["promedio_mes"]) < 60:
                sheet[f"{columnas[-1]}{fila_actual}"].fill = fill_verde
            else:
                sheet[f"{columnas[-1]}{fila_actual}"].fill = fill_amarillo

            # Aplicar borde a la fila del contenedor
            for col in exportar.obtener_letras_columnas("B", len(columnas)):
                cell = sheet[f"{col}{fila_actual}"]
                cell.border = thin_border

            for i, dia in enumerate(dias):
                porcentaje = next((registro["porcentaje"] for registro in contenedor["registros"] if registro["fecha_registro"].day == int(dia[1])), None)
                if porcentaje:
                    sheet[f"{columnas[i]}{fila_actual}"] = porcentaje 
                else:
                    sheet[f"{columnas[i]}{fila_actual}"] = 0  
            
                # Aplicar borde a cada celda de porcentaje
                cell = sheet[f"{columnas[i]}{fila_actual}"]
                cell.border = thin_border

            fila_actual += 1

    contenedores_levantados = DashboardCRUD.get_contenedores_levantados(mes, anio, db)
    total_contenedores = ContenedorCRUD.get_cantidad_contenedores(db)
    total=[]
    diferencia = []
    for i in range(len(dias)):
        total.append(0)
        diferencia.append(total_contenedores)

    for ruta in contenedores_levantados["rutas"]:
        sheet[f"E{fila_actual}"] = ruta["nombre_ruta"]
        sheet[f"E{fila_actual}"].font = bold_font
        sheet[f"E{fila_actual}"].border = thin_border


        for i, dia in enumerate(dias):
            levantado = next(
            (lev for lev in ruta["levantados"] if lev["fecha"].split("-")[2] == str(dia[1])),
            None
            )

            contenedores = levantado["contenedores"] if levantado else 0
            total[i] = total[i] + contenedores
            diferencia[i] = diferencia[i] - contenedores

            sheet[f"{columnas[i]}{fila_actual}"] = contenedores
        
        fila_actual += 1

    sheet[f"E{fila_actual}"] = "TACHOS LEVANTADOS"
    sheet[f"E{fila_actual}"].font = bold_font
    sheet[f"E{fila_actual}"].border = thin_border
    for i, dia in enumerate(dias):
        sheet[f"{columnas[i]}{fila_actual}"] = total[i]

    fila_actual += 1
    sheet[f"E{fila_actual}"] = "DIFERENCIA"
    sheet[f"E{fila_actual}"].font = bold_font
    sheet[f"E{fila_actual}"].border = thin_border
    for i, dia in enumerate(dias):
        sheet[f"{columnas[i]}{fila_actual}"] = diferencia[i]  

    # Aplicar la función para ajustar el ancho solo de las columnas C y D
    exportar.ajustar_ancho_columnas_max(sheet, ['C', 'D', 'E'])

    # Aplicar la función para ajustar el ancho de todas las columnas de los días
    exportar.ajustar_ancho_columnas_registros(sheet, columnas, 5)

    # Aplicar la función para centrar el texto en las columnas B y las columnas de los días
    exportar.alinear_celdas(sheet, ['B'] + columnas)

    excel_book.freeze_panes = sheet["A17"]

    # Guardar el libro de Excel
    excel_book.save("reporte.xlsx")

    # Crear un objeto de tipo BytesIO para almacenar el archivo en memoria
    excel_file = BytesIO()
    excel_book.save(excel_file)
    excel_file.seek(0)

    # Formatear el nombre del archivo incluyendo mes y año
    filename = f"Reporte_{mes}_{anio}.xlsx"

    return StreamingResponse(excel_file, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", 
                             headers={"Content-Disposition": f"attachment; filename={filename}"})



