from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database.database import get_db
from typing import List
from schemas import ContenedorBase, Contenedor
from CRUD import ContenedorCRUD, RegistroCRUD

routes = APIRouter(prefix="/contenedores", tags=["contenedores"])


#Obtener todos los contenedores
@routes.get("/contenedores/", response_model=List[Contenedor])
async def get_contenedores(db: Session = Depends(get_db)):
    return ContenedorCRUD.get_contenedores(db=db)

#Crear contenedor
@routes.post("/contenedores/", response_model=Contenedor)
async def create_contenedor(contenedor: ContenedorBase, db: Session = Depends(get_db)):
    contenedor_db = ContenedorCRUD.get_contenedor_by_num(db=db, num_contenedor=contenedor.num_contenedor)
    if contenedor_db:
        raise HTTPException(status_code=400, detail=f"El contenedor con numero {contenedor.num_contenedor} ya existe")
    return ContenedorCRUD.create_contenedor(db=db, contenedor=contenedor)

#Promedio contenedores por mes anio
@routes.get("/contenedores/promedio/{mes}/{anio}")
async def get_promedio_contenedores(id_contenedor:int, mes: int, anio: int, db: Session = Depends(get_db)):
    return RegistroCRUD.get_promedio_porcentaje(db=db,id_contenedor = id_contenedor, mes=mes, anio=anio)

#Obtener id_contenedor, num_contenedor, principal y transversal de cada contenedor por ruta
@routes.get("/contenedores/ruta/{id_ruta}")
async def get_contenedores_by_ruta(id_ruta: int, db: Session = Depends(get_db)):
    return ContenedorCRUD.get_contenedores_by_ruta(db=db, id_ruta=id_ruta)