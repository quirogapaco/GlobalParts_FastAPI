from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from database.database import get_db
from schemas import RecoleccionBase
from CRUD import RecoleccionCRUD, VehiculoCRUD

routes = APIRouter(prefix="/finalizarRuta", tags=["Finalizar Ruta"])

#Finalizar recoleccion
@routes.put("/recolecciones/{id_recoleccion}")
async def finalizar_recoleccion(id_recoleccion: int, recoleccion: RecoleccionBase, db: Session = Depends(get_db)):
    #Cambiar estado vehiculo
    VehiculoCRUD.cambiar_estado_vehiculo(db=db, id_vehiculo=recoleccion.id_vehiculo, estado="Disponible")	
    return RecoleccionCRUD.finalizar_recoleccion(db=db, id_recoleccion=id_recoleccion, recoleccion=recoleccion)

@routes.get("/recolecciones/{id_recoleccion}/tonelaje")
async def get_tonelaje_total_recoleccion(id_recoleccion: int, db: Session = Depends(get_db)):
    return RecoleccionCRUD.get_tonelaje_total_recoleccion(db=db, id_recoleccion=id_recoleccion)