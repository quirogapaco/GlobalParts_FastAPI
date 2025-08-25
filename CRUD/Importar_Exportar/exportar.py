import locale
import openpyxl
import calendar
from datetime import datetime
from openpyxl.utils import get_column_letter
from openpyxl.styles import PatternFill, Font, Border, Side, Alignment

locale.setlocale(locale.LC_TIME, 'es_ES.utf8')

centrado = Alignment(horizontal='center', vertical='center')

def alinear_celdas(sheet, columnas):
    # Centrar el texto en la columna B
    for row in sheet.iter_rows(min_col=2, max_col=2):
        for cell in row:
            cell.alignment = centrado

    # Centrar el texto en todas las columnas del arreglo 'columnas'
    for col in columnas:
        col_index = openpyxl.utils.column_index_from_string(col)
        for row in sheet.iter_rows(min_col=col_index, max_col=col_index):
            for cell in row:
                cell.alignment = centrado

def ajustar_ancho_columnas_max(sheet, columnas):
    for col_letter in columnas:
        max_length = 0
        for cell in sheet[col_letter]:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(cell.value)
            except:
                pass
        adjusted_width = (max_length + 2)  # Ajustar el ancho con un margen extra
        sheet.column_dimensions[col_letter].width = max_length - 10

def ajustar_ancho_columnas_registros(sheet, columnas, ancho):
    for col in columnas:
        col_letter = get_column_letter(openpyxl.utils.column_index_from_string(col))
        sheet.column_dimensions[col_letter].width = ancho

def dias_del_mes(mes, anio):
    # Crear un calendario para el mes y año dados
    cal = calendar.Calendar()

    # Obtener todos los días del mes como (año, mes, día)
    dias = cal.itermonthdays3(anio, mes)

    # Filtrar solo los días que están en el mes actual (descartar los días de meses anteriores y siguientes)
    dias_del_mes = [(anio, actual_mes, dia) for (anio, actual_mes, dia) in dias if dia != 0 and actual_mes == mes]

    # Convertir a formato deseado
    resultado = []
    for dia in dias_del_mes:
        fecha = datetime(dia[0], dia[1], dia[2])
        nombre_dia = fecha.strftime("%A")
        inicial_dia = nombre_dia[0].upper()  # Obtener la inicial del nombre del día
        resultado.append((f"{inicial_dia}", f"{dia[2]}"))

    #print(resultado)
    return resultado

def obtener_letras_columnas(inicial, cantidad):
    # Convertir la columna inicial a un índice
    indice_inicial = ord(inicial) - ord('A')
    columnas = []
    
    for i in range(cantidad):
        indice_actual = indice_inicial + i
        # Convertir el índice actual a una letra de columna
        columna = chr(ord('A') + indice_actual % 26)
        if indice_actual >= 26:
            columna = chr(ord('A') + indice_actual // 26 - 1) + columna
        columnas.append(columna)
    #print(columnas)
    return columnas

def pintar_fila(sheet, fila, desde_columna, hasta_columna, color="80AF81"):
    # Crear un objeto de tipo PatternFill con el color deseado
    fill = PatternFill(start_color=color, end_color=color, fill_type="solid")
    
    # Convertir las columnas a índices para poder iterar correctamente
    def col_letter_to_index(col):
        index = 0
        for i, c in enumerate(reversed(col)):
            index += (ord(c) - ord('A') + 1) * (26 ** i)
        return index

    # Convertir de índice a letra
    def col_index_to_letter(index):
        letters = ''
        while index:
            index, remainder = divmod(index - 1, 26)
            letters = chr(remainder + ord('A')) + letters
        return letters

    start_index = col_letter_to_index(desde_columna)
    end_index = col_letter_to_index(hasta_columna)
    
    for col_index in range(start_index, end_index + 1):
        col_letter = col_index_to_letter(col_index)
        cell = sheet[f"{col_letter}{fila}"]
        cell.fill = fill

