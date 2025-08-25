from sqlalchemy import asc
from sqlalchemy.orm import Session
from models import AgrupaModel
from schemas import AgrupaBase

#Crear Agrupa
def create_agrupa(db: Session, agrupa: AgrupaBase):
    db_agrupa = AgrupaModel(
        id_contenedor=agrupa.id_contenedor,
        id_ruta=agrupa.id_ruta,
        orden=agrupa.orden
    )
    db.add(db_agrupa)
    db.commit()
    db.refresh(db_agrupa)
    return db_agrupa


#Obtener todos los agrupamientos
def get_agrupamientos(db: Session):
    return db.query(AgrupaModel).all()

#Obtener agrupamientos por id rura
def get_agrupamientos_by_ruta(db: Session, id_ruta: int):
    return db.query(AgrupaModel).filter(AgrupaModel.id_ruta == id_ruta).order_by(asc(AgrupaModel.orden)).all()

def reordenar_agrupaciones(db: Session, agrupaciones: list):
    
    for agrupacion in agrupaciones:
        print(agrupacion)
        db.query(AgrupaModel).filter(
            AgrupaModel.id_ruta == agrupacion.id_ruta,
            AgrupaModel.id_contenedor == agrupacion.id_contenedor
        ).update({"orden": agrupacion.orden})
        db.commit()
    return {"message": "Agrupaciones reordenadas con éxito"}

def delete_agrupa(db: Session, id_contenedor: int, id_ruta: int):
    db.query(AgrupaModel).filter(AgrupaModel.id_contenedor == id_contenedor, AgrupaModel.id_ruta == id_ruta).delete()
    db.commit()
    return {"message": "Agrupación eliminada con éxito"}