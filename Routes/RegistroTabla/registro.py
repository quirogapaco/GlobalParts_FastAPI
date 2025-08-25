from datetime import date, datetime
from fastapi import APIRouter, Depends, File, UploadFile, Form, HTTPException, Request, WebSocket
from sqlalchemy.orm import Session
from database.database import get_db
from models import Contenedor_NovedadModel, RecoleccionModel, RutaModel, ViajeModel, RegistroModel
from schemas import RegistroBase, RegistroCreate, UpsertRegistroRequest
from CRUD import ContenedorNovedadCRUD, RegistroCRUD
from typing import List, Optional
from Websocket.websocket_manager import WebSocketManager
import json

routes = APIRouter(prefix="/registros", tags=["Registros"])

websocket_manager = WebSocketManager()


@routes.get("/registros/")
async def get_registros(db: Session = Depends(get_db)):
    return RegistroCRUD.get_registros(db=db)



@routes.post("/upsertRegistro_admin/")
async def upsert_registro(request: Request, db: Session = Depends(get_db)):
    
    form = await request.form()

    # Extraer datos del FormData
    id_viaje = form.get("id_viaje")
    contenedor_id = form.get("contenedor_id")
    fecha_registro = form.get("fecha_registro")
    hora_registro = form.get("hora_registro")
    porcentaje = form.get("porcentaje")


    #obtener id_recoleccion del viaje
    viaje = db.query(ViajeModel).filter(ViajeModel.id_viaje == id_viaje).first()
    
    # Imprimir o procesar los datos
    json_data = {
        "id_viaje": id_viaje,
        "contenedor_id": contenedor_id,
        "fecha_registro": fecha_registro,
        "hora_registro": hora_registro,
        "porcentaje": porcentaje,
    }
    
    # Convertir id_viaje y contenedor_id a enteros si es necesario
    id_viaje_int = int(json_data.get("id_viaje"))
    contenedor_id_int = int(contenedor_id)
    porcentaje_int = int(porcentaje)

    viaje = db.query(ViajeModel).filter(ViajeModel.id_viaje == id_viaje_int).first()
    
    if viaje:
        
        registro_existente = db.query(RegistroModel).join(ViajeModel, RegistroModel.id_viaje == ViajeModel.id_viaje).filter(
            ViajeModel.id_recoleccion == viaje.id_recoleccion,
            RegistroModel.contenedor_id == contenedor_id_int,
        ).first()

        if registro_existente:
            # Procesar el registro existente
            registro_actualizado = RegistroCRUD.set_registro(db=db, registro_existente=registro_existente, registro_data={
                "contenedor_id": contenedor_id,
                "fecha_registro": fecha_registro,
                "hora_registro": hora_registro,
                "porcentaje": porcentaje,
            })


            response = {
                "id_viaje": viaje.id_viaje,
                "contenedor_id": registro_actualizado.contenedor_id,
                "fecha_registro": str(registro_actualizado.fecha_registro),
                "hora_registro": str(registro_actualizado.hora_registro),
                "porcentaje": registro_actualizado.porcentaje,
            }

            return response

        else:
            # Si no existe, se crea un nuevo registro
            registro_actualizado = RegistroCRUD.create_registro(db=db, registro_data={
                "id_viaje": viaje.id_viaje,
                "contenedor_id": contenedor_id_int,
                "fecha_registro": fecha_registro,
                "hora_registro": hora_registro,
                "porcentaje": porcentaje,
            })
            
        
            response = {
                "id_viaje": viaje.id_viaje,
                "contenedor_id": registro_actualizado.contenedor_id,
                "fecha_registro": str(registro_actualizado.fecha_registro),
                "hora_registro": str(registro_actualizado.hora_registro),
                "porcentaje": registro_actualizado.porcentaje,
            }

            return response

    else:
        return {"error": "Viaje no encontrado"}
    

@routes.post("/upsertRegistro/")
async def upsert_registro(request: Request, db: Session = Depends(get_db)):
    now = datetime.now()
    
    form = await request.form()

    # Extraer datos del FormData
    id_viaje = form.get("id_viaje")
    contenedor_id = form.get("contenedor_id")
    fecha_registro = now.date()
    hora_registro = now.time()
    porcentaje = form.get("porcentaje")
    
    # Extraer archivos y IDs de novedades
    novedades_files = form.getlist("novedades")
    novedades_ids = form.getlist("novedades_id")

    #obtener id_recoleccion del viaje
    viaje = db.query(ViajeModel).filter(ViajeModel.id_viaje == id_viaje).first()

    #Obtener idRuta a partir del viaje
    rutaId = db.query(ViajeModel, RecoleccionModel, RutaModel).join(
        RecoleccionModel, ViajeModel.id_recoleccion == RecoleccionModel.id_recoleccion).join(
            RutaModel, RecoleccionModel.id_ruta == RutaModel.id_ruta).filter(ViajeModel.id_viaje == id_viaje).first().RutaModel.id_ruta

    novedades = []
    for idx, file in enumerate(novedades_files):
        novedades.append({
            "id_novedad": novedades_ids[idx],
            "foto_novedad": file,
            "id_recoleccion": viaje.id_recoleccion,
        })

    # Imprimir o procesar los datos
    json_data = {
        "id_viaje": id_viaje,
        "contenedor_id": contenedor_id,
        "fecha_registro": fecha_registro,
        "hora_registro": hora_registro,
        "porcentaje": porcentaje,
        "novedades": novedades
    }
    
    
    print(json_data.get("novedades"))
    
    # Convertir id_viaje y contenedor_id a enteros si es necesario
    id_viaje_int = int(json_data.get("id_viaje"))
    contenedor_id_int = int(contenedor_id)
    porcentaje_int = int(porcentaje)

    viaje = db.query(ViajeModel).filter(ViajeModel.id_viaje == id_viaje_int).first()
    
    if viaje:
        
        registro_existente = db.query(RegistroModel).join(ViajeModel, RegistroModel.id_viaje == ViajeModel.id_viaje).filter(
            ViajeModel.id_recoleccion == viaje.id_recoleccion,
            RegistroModel.contenedor_id == contenedor_id_int,
        ).first()

        if registro_existente:
            # Procesar el registro existente
            registro_actualizado = RegistroCRUD.set_registro(db=db, registro_existente=registro_existente, registro_data={
                "contenedor_id": contenedor_id,
                "fecha_registro": fecha_registro,
                "hora_registro": hora_registro,
                "porcentaje": porcentaje,
            })

            # Verificar si existe novedad con este registro
            novedades_existentes = db.query(Contenedor_NovedadModel).filter(
                Contenedor_NovedadModel.id_contenedor == registro_existente.contenedor_id,
                Contenedor_NovedadModel.id_recoleccion == viaje.id_recoleccion,
            ).all()

            if novedades_existentes:
                # Borrar todas las novedades de ese registro
                for novedad in novedades_existentes:
                    ContenedorNovedadCRUD.delete_contenedor_novedad(db=db, id_contenedor_novedad=novedad.id_contenedor_novedad)

            # Crear nuevas novedades enviadas
            for novedad in novedades:
                if novedad['foto_novedad']:  # Si hay una foto, la procesas
                    novedad_file = await novedad['foto_novedad'].read()  # Leer el archivo
                else:
                    novedad_file = None  # Si no hay foto, lo marcas como None o lo que prefieras

                new_contenedor_novedad = Contenedor_NovedadModel(
                    id_novedad=novedad['id_novedad'],
                    id_contenedor=contenedor_id_int,
                    foto_novedad=novedad_file,  # Guarda el contenido del archivo o None si no hay foto
                    solventado=False,
                    fecha_novedad=fecha_registro,
                    hora_novedad=hora_registro,
                    id_recoleccion=viaje.id_recoleccion,
                )
                print(new_contenedor_novedad)
                ContenedorNovedadCRUD.create_contenedor_novedad(db=db, contenedor_novedad=new_contenedor_novedad)


            response = {
                "id_ruta": rutaId,
                "id_viaje": viaje.id_viaje,
                "contenedor_id": registro_actualizado.contenedor_id,
                "fecha_registro": str(registro_actualizado.fecha_registro),
                "hora_registro": str(registro_actualizado.hora_registro),
                "porcentaje": registro_actualizado.porcentaje,
                "novedades": [
                    {
                        "id_novedad": novedad['id_novedad'], 
                        "foto_novedad": novedad['foto_novedad'].filename if hasattr(novedad['foto_novedad'], 'filename') else None
                    }
                    for novedad in novedades
                ]
            }

            # Enviar datos a través del WebSocket
            await websocket_manager.broadcast(response)

            # Enviar datos a través del WebSocket
            # await websocket_manager.broadcast("Nuevo registro enviado")

            return response

        else:
            # Si no existe, se crea un nuevo registro
            registro_actualizado = RegistroCRUD.create_registro(db=db, registro_data={
                "id_viaje": viaje.id_viaje,
                "contenedor_id": contenedor_id_int,
                "fecha_registro": fecha_registro,
                "hora_registro": hora_registro,
                "porcentaje": porcentaje,
            })
            
            # Crear nuevas novedades enviadas
            for novedad in novedades:
                if novedad['foto_novedad']:  # Si hay una foto, la procesas
                    novedad_file = await novedad['foto_novedad'].read()  # Leer el archivo
                else:
                    novedad_file = None  # Si no hay foto, lo marcas como None o lo que prefieras

                new_contenedor_novedad = Contenedor_NovedadModel(
                    id_novedad=novedad['id_novedad'],
                    id_contenedor=contenedor_id_int,
                    foto_novedad=novedad_file,  # Guarda el contenido del archivo o None si no hay foto
                    solventado=False,
                    fecha_novedad=fecha_registro,
                    hora_novedad=hora_registro,
                    id_recoleccion=viaje.id_recoleccion,
                )
                ContenedorNovedadCRUD.create_contenedor_novedad(db=db, contenedor_novedad=new_contenedor_novedad)

            response = {
                "id_ruta": rutaId,
                "id_viaje": viaje.id_viaje,
                "contenedor_id": registro_actualizado.contenedor_id,
                "fecha_registro": str(registro_actualizado.fecha_registro),
                "hora_registro": str(registro_actualizado.hora_registro),
                "porcentaje": registro_actualizado.porcentaje,
                "novedades": [
                    {
                        "id_novedad": novedad['id_novedad'], 
                        "foto_novedad": novedad['foto_novedad'].filename if hasattr(novedad['foto_novedad'], 'filename') else None
                    }
                    for novedad in novedades
                ]
            }
            
            await websocket_manager.broadcast(response)

            # Enviar datos a través del WebSocket
            # await websocket_manager.broadcast("Nuevo registro creado")

            return response

    else:
        return {"error": "Viaje no encontrado"}


# Botón Registrar Novedad Crear contenedor_novedad enviando ID novedad, nombre novedad, ID contenedor, foto novedad, solventado=false, fecha novedad, hora novedad. Si nombre novedad es Siniestrado estado_novedad=Urgente, caso contrario estado_novedad=Urgente pendiente 
@routes.post("/contenedor_novedad/")
async def create_contenedor_novedad(registro: RegistroBase, db: Session = Depends(get_db)):
    return RegistroCRUD.create_contenedor_novedad(db=db, registro=registro)