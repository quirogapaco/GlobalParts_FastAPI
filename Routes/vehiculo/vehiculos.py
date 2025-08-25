from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database.database import get_db
from typing import List
from schemas import VehiculoBase, Vehiculo
from CRUD import VehiculoCRUD as vehiculoCRUD


routes = APIRouter(prefix="/vehiculos", tags=["vehiculos"])



#Obtener todos los vehiculos
@routes.get("/vehiculos/", response_model = List[Vehiculo])
async def get_vehiculos(db:Session = Depends(get_db)):
    return vehiculoCRUD.get_vehiculos(db=db)


#Crear vehiculo
@routes.post("/vehiculos/", response_model=Vehiculo)
async def create_vehiculo(vehiculo: VehiculoBase, db: Session = Depends(get_db)):
    vehiculo_exist = vehiculoCRUD.get_vehiculo_by_placa(db=db, placa=vehiculo.placa)
    if vehiculo_exist:
        raise HTTPException(status_code=400, detail="La placa ya existe")
    return vehiculoCRUD.create_vehiculo(db=db, vehiculo=vehiculo)
