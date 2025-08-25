from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database.database import get_db
from CRUD import NovedadCRUD
from schemas import NovedadCreate

routes = APIRouter(prefix="/novedad", tags=["Novedad"])

## GET ##
@routes.get("/getNovedades/")
async def get_novedades(db: Session = Depends(get_db)):
    novedades = NovedadCRUD.get_novedades(db=db)
    return novedades

## POST ##
@routes.post("/createNovedades/")
async def create_novedad(novedad: NovedadCreate, db: Session = Depends(get_db)):
    return NovedadCRUD.create_novedad(db=db, novedad=novedad)
