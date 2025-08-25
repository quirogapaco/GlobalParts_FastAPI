from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database.database import get_db
from typing import List, Dict, Any
from schemas import Recoleccion, RecoleccionBase
from CRUD import RecoleccionCRUD

routes = APIRouter(prefix="/recoleccion", tags=["recoleccion"])

#Obtener todos las recolecciones
@routes.get("/recolecciones/", response_model = List[Recoleccion])
async def get_recolecciones(db:Session = Depends(get_db)):
    return RecoleccionCRUD.get_recolecciones(db=db)

#Crear recoleccion
@routes.post("/recolecciones/", response_model=Recoleccion)
def create_recoleccion(recoleccion: RecoleccionBase, db: Session = Depends(get_db)):
    return RecoleccionCRUD.create_recoleccion(db=db, recoleccion=recoleccion)

#Obtener recolecciones por mes-año
@routes.get("/recolecciones/{mes}/{anio}", response_model=List[Dict[str, Any]])
def get_recolecciones_by_month_endpoint(mes: int, anio: int, db: Session = Depends(get_db)):
    return RecoleccionCRUD.get_recolecciones_by_month(db=db, month=mes, year=anio)
