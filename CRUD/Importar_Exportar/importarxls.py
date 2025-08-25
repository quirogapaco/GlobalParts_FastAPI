import pandas as pd
import json

# Ruta del archivo Excel
archivo = 'C:\\Users\\paqui\\Desktop\\Proyectos\\GlobalParts\\GlobalParts_FastAPI\\Documentos\\Contenedores.xlsx'

# Leer el archivo Excel en un DataFrame
df = pd.read_excel(archivo)

# Reemplazar valores NaN con cadenas vacías
df.fillna('', inplace=True)

# Convertir el DataFrame a un diccionario
data_dict = df.to_dict(orient='records')

# Convertir el diccionario a JSON, asegurándose de no escapar caracteres no ASCII
json_data = json.dumps(data_dict, ensure_ascii=False, indent=4)

# Imprimir los datos en formato JSON
print(json_data)

with open("Importar/contenedores.json", "w", encoding='utf-8') as json_file:
    json_file.write(json_data)
