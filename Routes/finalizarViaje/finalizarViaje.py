from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy.orm import Session
from database.database import get_db
from typing import List
from models import ViajeModel
from schemas import Viaje, ViajeBase
from CRUD import ViajeCRUD

routes = APIRouter(prefix="/finalizarViaje", tags=["Finalizar Viaje"])

# Finalizar viaje
@routes.put("/viajes/{id_viaje}")
async def finalizar_viaje(id_viaje: int, request: Request, db: Session = Depends(get_db)):
    
    form = await request.form()
    
    # Extract data from FormData
    id_recoleccion = form["id_recoleccion"]
    tonelaje_entrada =form["tonelaje_entrada"]
    tonelaje_salida = form["tonelaje_salida"]
    tonelajeViaje = form["tonelajeViaje"]
    numero_viaje = form["numero_viaje"]
    foto_entrada_file = await form["foto_entrada"].read()  # This will be bytes
    foto_salida_file = await form["foto_salida"].read()    # This will be bytes


    # Create an instance of ViajeBase with the extracted data
    viaje = ViajeBase(
        id_recoleccion=id_recoleccion,
        numero_viaje=numero_viaje,
        tonelaje_entrada=tonelaje_entrada,
        tonelaje_salida=tonelaje_salida,
        foto_entrada=foto_entrada_file,
        foto_salida=foto_salida_file,
        tonelaje_viaje=tonelajeViaje
    )
    
    envio = ViajeCRUD.finalizar_viaje(db=db, id_viaje=id_viaje, viaje=viaje)

    return ("Viaje finalizado correctamente")



#crear nuevo viaje en recoleccion aumentando en numero de viaje en 1
@routes.post("/viajes/recoleccion/{id_recoleccion}")
async def nuevo_viaje(id_recoleccion: int, db: Session = Depends(get_db)):
    return ViajeCRUD.nuevo_viaje(db=db, id_recoleccion=id_recoleccion)

#Devolver ID viaje y nombre viaje de todos los viajes relacionados a la recolección
@routes.get("/viajes/recoleccion/{id_recoleccion}", response_model=List[dict])
async def get_viajes_recoleccion(id_recoleccion: int, db: Session = Depends(get_db)):
    return ViajeCRUD.get_viajes_recoleccion_completo(db=db, id_recoleccion=id_recoleccion)
