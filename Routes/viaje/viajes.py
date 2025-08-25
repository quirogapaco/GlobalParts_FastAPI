from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database.database import get_db
from typing import List
from schemas import Viaje, ViajeBase
from CRUD import ViajeCRUD

routes = APIRouter(prefix="/viaje", tags=["viaje"])

#Obtener todos los viajes
@routes.get("/viajes/", response_model = List[Viaje])
async def get_viajes(db:Session = Depends(get_db)):
    return ViajeCRUD.get_viajes(db=db)

#Crear viaje
@routes.post("/viajes/", response_model=Viaje)
async def create_viaje(viaje: ViajeBase, db: Session = Depends(get_db)):
    return ViajeCRUD.create_viaje(db=db, viaje=viaje)

#Obtener todos los viajes de una recolección, todos los datos del viaje
@routes.get("/viajes/recoleccion/{id_recoleccion}", response_model=List[dict])
async def get_viajes_recoleccion(id_recoleccion: int, db: Session = Depends(get_db)):
    return ViajeCRUD.get_viajes_recoleccion_completo(db=db, id_recoleccion=id_recoleccion)