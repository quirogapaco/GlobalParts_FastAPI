from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database.database import get_db
from typing import List
from schemas import RutaBase, Ruta
from CRUD import RutasCRUD, VehiculoCRUD as vehiculoCRUD

routes = APIRouter(prefix="/rutas", tags=["rutas"])


#Obtener todos las rutas
@routes.get("/rutas/", response_model = List[Ruta])
async def get_rutas(db:Session = Depends(get_db)):
    return RutasCRUD.get_rutas(db=db)


#Crear ruta
@routes.post("/rutas/", response_model=Ruta)
async def create_ruta(ruta: RutaBase, db: Session = Depends(get_db)):
    return RutasCRUD.create_ruta(db=db, ruta=ruta)

@routes.get("/rutas/id_nombre/")
async def get_rutas_nombre(db: Session = Depends(get_db)):
    rutas = RutasCRUD.get_rutas_nombre(db=db)
    print(rutas)
    return [{"id_ruta": ruta[0], "nombre_ruta": ruta[1]} for ruta in rutas]

@routes.get("/rutas/contenedores/")
async def get_rutas_contenedores(db: Session = Depends(get_db)):
    rutas = RutasCRUD.get_rutas_contenedores(db=db)
    return rutas