from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database.database import get_db
from typing import List
from schemas import AgrupaBase, Agrupa
from CRUD import AgrupaCRUD

routes = APIRouter(prefix="/agrupaciones", tags=["agrupaciones"])


@routes.post("/agrupaciones/", response_model=Agrupa)
async def create_agrupa(agrupa: AgrupaBase, db: Session = Depends(get_db)):
    return AgrupaCRUD.create_agrupa(db=db, agrupa=agrupa)

#Obtener todos los agrupamientos
@routes.get("/agrupaciones/", response_model=List[AgrupaBase])
async def get_agrupamientos(db: Session = Depends(get_db)):
    return AgrupaCRUD.get_agrupamientos(db=db)

#Eliminar agrupa
@routes.delete("/agrupaciones/{id_contenedor}/{id_ruta}/")
def delete_agrupa(id_contenedor: int, id_ruta: int, db: Session = Depends(get_db)):
    return AgrupaCRUD.delete_agrupa(db=db, id_contenedor=id_contenedor, id_ruta=id_ruta)

#Reordenar agrupaciones
@routes.put("/agrupaciones/reordenar/")
async def reordenar_agrupaciones(agrupaciones: List[AgrupaBase], db: Session = Depends(get_db)):
    return AgrupaCRUD.reordenar_agrupaciones(db=db, agrupaciones=agrupaciones)