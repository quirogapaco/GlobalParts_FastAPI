from io import BytesIO
from fastapi import APIRouter, Depends, File,HTTPException, UploadFile
from sqlalchemy.orm import Session
import pandas as pd
from database.database import get_db
from typing import List
from models import AgrupaModel, ContenedorModel, RepuestoModel, RutaModel, VehiculoModel
from schemas import AgrupaBase, ContenedorBase
from CRUD import AgrupaCRUD, ContenedorCRUD, RepuestoCRUD, RutasCRUD, VehiculoCRUD

routes = APIRouter(prefix="/importar", tags=["Importar"])
###################################### Importar Contenedores Excel ###############################################################
@routes.post("/importar-contenedores/")
async def importar_contenedores(file: UploadFile = File(...), db: Session = Depends(get_db)):
    try:
        # Verifica que el archivo sea de tipo Excel
        if not file.filename.endswith(('.xlsx', '.xls')):
            raise HTTPException(status_code=400, detail="El archivo debe ser de tipo Excel")

        # Leer el archivo Excel
        df = pd.read_excel(file.file)
        
        # Verificar que el DataFrame no está vacío
        if df.empty:
            raise HTTPException(status_code=400, detail="El archivo está vacío o no contiene datos válidos.")
        
        df.fillna('', inplace=True)  # Reemplazar NaN con cadenas vacías

        # Convertir el DataFrame a una lista de diccionarios
        data_dict = df.to_dict(orient='records')

        duplicados = []

        # Insertar los datos en la base de datos
        for item in data_dict:
            contenedor_existente = db.query(ContenedorModel).filter(
                ContenedorModel.num_contenedor == item['num_contenedor']
            ).first()

            if contenedor_existente:
                duplicados.append(item['num_contenedor'])
            else:
                contenedor_data = ContenedorBase(**item)
                ContenedorCRUD.create_contenedor(db=db, contenedor=contenedor_data)

        if duplicados:
            return {
                "status": "Contenedores importados con algunos duplicados",
                "duplicados": duplicados
            }

        return {"mensaje": "Contenedores importados correctamente"}

    except pd.errors.EmptyDataError:
        raise HTTPException(status_code=400, detail="El archivo está vacío o no tiene datos válidos.")
    except pd.errors.ParserError:
        raise HTTPException(status_code=400, detail="El archivo tiene un formato incorrecto o está dañado.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

###################################### Fin Importar Contenedores Excel ###############################################################


###################################### Importar Agrupaciones Excel ###############################################################
@routes.post("/importar-agrupaciones/")
async def importar_agrupaciones(file: UploadFile = File(...), db: Session = Depends(get_db)):
    try:
        # Verifica que el archivo sea de tipo Excel
        if not file.filename.endswith(('.xlsx', '.xls')):
            raise HTTPException(status_code=400, detail="El archivo debe ser de tipo Excel")

        sheet_names = pd.ExcelFile(file.file).sheet_names

        duplicados = []

        for sheet_name in sheet_names:
            # Leer la hoja actual en un DataFrame
            df = pd.read_excel(file.file, sheet_name=sheet_name)

            # Verificar que el DataFrame no está vacío y contiene al menos una fila de datos
            if df.empty:
                raise HTTPException(status_code=400, detail=f"La hoja {sheet_name} está vacía o no contiene datos válidos.")

            # Reemplazar NaN con cadenas vacías
            df.fillna('', inplace=True)

            data_dict = df.to_dict(orient='records')

            for item in data_dict:
                contenedor = db.query(ContenedorModel).filter(ContenedorModel.num_contenedor == item['num_contenedor']).first()
                if not contenedor:
                    raise HTTPException(status_code=400, detail=f"El contenedor {item['num_contenedor']} no existe")
                
                ruta = db.query(RutaModel).filter(RutaModel.nombre_ruta == item['nombre_ruta']).first()
                if not ruta:
                    raise HTTPException(status_code=400, detail=f"La ruta {item['nombre_ruta']} no existe")
                
                agrupa = {
                    "id_contenedor": contenedor.id_contenedor,
                    "id_ruta": ruta.id_ruta,
                    "orden": item['orden']
                }

                # Verificación de duplicados
                agrupa_existente = db.query(AgrupaModel).filter(
                (AgrupaModel.id_contenedor == contenedor.id_contenedor) & 
                (AgrupaModel.id_ruta == ruta.id_ruta)
                ).first()


                if agrupa_existente:
                    duplicados.append(agrupa)
                else:
                    AgrupaCRUD.create_agrupa(db=db, agrupa=AgrupaBase(**agrupa))

        if duplicados:
            return {
                "status": "Agrupaciones importadas con algunos duplicados",
                "duplicados": duplicados
            }

        return {"status": "Agrupaciones importadas exitosamente"}

    except pd.errors.EmptyDataError:
        raise HTTPException(status_code=400, detail="El archivo está vacío o no tiene datos válidos.")
    except pd.errors.ParserError:
        raise HTTPException(status_code=400, detail="El archivo tiene un formato incorrecto o está dañado.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
###################################### Fin Importar Agrupaciones Excel ###############################################################

###################################### Importar Rutas Excel ###############################################################

def separar_horas(horario):
    if isinstance(horario, str) and ' a ' in horario:
        horas = horario.split(' a ')
        if len(horas) == 2:
            hora_inicio = horas[0].strip() + ":00"
            hora_fin = horas[1].strip() + ":00"
            return hora_inicio, hora_fin
    # Si el formato no es el esperado, devolver valores predeterminados o manejarlos como desees
    return "00:00:00", "00:00:00"

@routes.post("/importar_rutas/", summary="Importar rutas desde un archivo Excel")
async def importar_rutas(file: UploadFile = File(...), db: Session = Depends(get_db)):
    content = await file.read()
    df = pd.read_excel(BytesIO(content))
    df = df.iloc[1:]

    # Convertir 'Horario de Recolección' a string y separar horas
    df['Horario de Recolección'] = df['Horario de Recolección'].astype(str)
    df['hora_inicio'], df['hora_fin'] = zip(*df['Horario de Recolección'].apply(separar_horas))

    df.dropna(inplace=True)

    df = df.rename(columns={
        'Ruta': 'nombre_ruta',
        'Frecuencia de Recolección': 'frecuencia_recoleccion'
    })

    for _, row in df.iterrows():
            ruta_data = RutaModel(
                nombre_ruta=row['nombre_ruta'],
                frecuencia_recoleccion=row['frecuencia_recoleccion'],
                hora_inicio=row['hora_inicio'],
                hora_fin=row['hora_fin']
            )

    duplicados = []

            # Verificación de existencia en la base de datos
    ruta_existente = db.query(RutaModel).filter(
            (RutaModel.nombre_ruta == row['nombre_ruta'])
        ).first()

    if ruta_existente:
        duplicados.append({
                "nombre_ruta": row['nombre_ruta']
        })
    else:
        RutasCRUD.create_ruta(db, ruta_data)

    if duplicados:
        return {
            "status": "Vehículos importados con algunos duplicados",
            "duplicados": duplicados
        }

    return {"status": "Vehículos importados exitosamente"}

###################################### Fin Importar Rutas Excel ###############################################################

###################################### Importar Vehiculos Excel ###############################################################
@routes.post("/importar_vehiculos/", summary="Importar vehículos desde un archivo Excel")
async def importar_vehiculos(file: UploadFile = File(...), db: Session = Depends(get_db)):
    try:
        content = await file.read()
        df = pd.read_excel(BytesIO(content))
        
        # Verificar que el DataFrame no está vacío y contiene al menos una fila de datos
        if df.empty:
            raise HTTPException(status_code=400, detail="El archivo está vacío.")

        df = df.iloc[1:]  # Saltar la primera fila si es el encabezado
        df.dropna(inplace=True)

        # Verificar que las columnas requeridas existen
        required_columns = {'CODIGO', 'PLACA', 'MARCA', 'MODELO', 'COLOR'}
        if not required_columns.issubset(df.columns):
            raise HTTPException(status_code=400, detail="El archivo no contiene las columnas necesarias.")

        # Renombrar columnas
        df = df.rename(columns={
            'CODIGO': 'codigo',
            'PLACA': 'placa',
            'MARCA': 'marca',
            'MODELO': 'modelo',
            'COLOR': 'color'
        })

        duplicados = []

        for _, row in df.iterrows():
            vehiculo_data = VehiculoModel(
                codigo=row['codigo'],
                placa=row['placa'],
                marca=row['marca'],
                modelo=row['modelo'],
                color=row['color']
            )

            # Verificación de existencia en la base de datos
            vehiculo_existente = db.query(VehiculoModel).filter(
                (VehiculoModel.placa == row['placa']) | 
                (VehiculoModel.codigo == row['codigo'])
            ).first()

            if vehiculo_existente:
                duplicados.append({
                    "placa": row['placa'],
                    "codigo": row['codigo']
                })
            else:
                VehiculoCRUD.create_vehiculo(db, vehiculo_data)

        if duplicados:
            return {
                "status": "Vehículos importados con algunos duplicados",
                "duplicados": duplicados
            }

        return {"status": "Vehículos importados exitosamente"}

    except pd.errors.EmptyDataError:
        raise HTTPException(status_code=400, detail="El archivo está vacío o no tiene datos válidos.")
    except pd.errors.ParserError:
        raise HTTPException(status_code=400, detail="El archivo tiene un formato incorrecto o está dañado.")
    except Exception as e:
        # Capturar cualquier otro error y devolver un mensaje genérico
        raise HTTPException(status_code=500, detail=str(e))
    
###################################### Fin Importar Vehiculos Excel ###############################################################

###################################### Importar Repuestos Excel ###############################################################
@routes.post("/importar_repuestos/", summary="Importar repuestos desde un archivo Excel")
async def importar_repuestos(file: UploadFile = File(...), db: Session = Depends(get_db)):
    try:
        content = await file.read()
        df = pd.read_excel(BytesIO(content))
        
        # Verificar que el DataFrame no está vacío y contiene al menos una fila de datos
        if df.empty:
            raise HTTPException(status_code=400, detail="El archivo está vacío.")

        df = df.iloc[1:]  # Saltar la primera fila si es el encabezado
        df.dropna(inplace=True)

        # Verificar que las columnas requeridas existen
        required_columns = {'NOMBRE DEL REPUESTO'}
        if not required_columns.issubset(df.columns):
            raise HTTPException(status_code=400, detail="El archivo no contiene las columnas necesarias.")

        # Renombrar columnas
        df = df.rename(columns={
            'NOMBRE DEL REPUESTO': 'nombre_repuesto',
        })

        duplicados = []

        for _, row in df.iterrows():
            repuesto_data = RepuestoModel(
                nombre_repuesto=row['nombre_repuesto']
            )

            # Verificación de existencia en la base de datos
            repuesto_existente = db.query(RepuestoModel).filter(
                (RepuestoModel.nombre_repuesto == row['nombre_repuesto'])
            ).first()

            if repuesto_existente:
                duplicados.append({
                    "nombre_repuesto": row['nombre_repuesto']
                })
            else:
                RepuestoCRUD.create_repuesto(db, repuesto_data)

        if duplicados:
            return {
                "status": "Repuestos importados con algunos duplicados",
                "duplicados": duplicados
            }

        return {"status": "Repuestos importados exitosamente"}

    except pd.errors.EmptyDataError:
        raise HTTPException(status_code=400, detail="El archivo está vacío o no tiene datos válidos.")
    except pd.errors.ParserError:
        raise HTTPException(status_code=400, detail="El archivo tiene un formato incorrecto o está dañado.")
    except Exception as e:
        # Capturar cualquier otro error y devolver un mensaje genérico
        raise HTTPException(status_code=500, detail=str(e))
    
###################################### Fin Importar Repuestos Excel ###############################################################