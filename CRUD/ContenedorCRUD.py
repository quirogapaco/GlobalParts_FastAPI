from sqlalchemy import asc
from sqlalchemy.orm import Session
from models import AgrupaModel, ContenedorModel
from schemas import ContenedorBase

#Obtener contenedor por numero
def get_contenedor_by_num(db: Session, num_contenedor: int):
    return db.query(ContenedorModel).filter(ContenedorModel.num_contenedor == num_contenedor).first()

#Obtener todos los contenedores
def get_contenedores(db: Session):
    return db.query(ContenedorModel).all()

#Obtener cantidad de contenedores
def get_cantidad_contenedores(db: Session):
    return db.query(ContenedorModel).count()

#Crear contenedor
def create_contenedor(db: Session, contenedor: ContenedorBase):
    
    new_contenedor = ContenedorModel(
        principal=contenedor.principal,
        transversal=contenedor.transversal,
        sector=contenedor.sector,
        num_contenedor=contenedor.num_contenedor,
        estado=contenedor.estado
    )
    db.add(new_contenedor)
    db.commit()
    db.refresh(new_contenedor)
    return new_contenedor

#Obtener id_contenedor, num_contenedor, principal y transversal de cada contenedor por ruta
def get_contenedores_by_ruta(db: Session, id_ruta: int):
    contenedores = db.query(
        ContenedorModel.id_contenedor,
        AgrupaModel.orden,
        ContenedorModel.num_contenedor,
        ContenedorModel.principal,
        ContenedorModel.transversal,
        ContenedorModel.sector,
    ).join(
            AgrupaModel, AgrupaModel.id_contenedor == ContenedorModel.id_contenedor
        ).filter(AgrupaModel.id_ruta == id_ruta).order_by(asc(AgrupaModel.orden)).all()
    
    # Convertir los resultados a un formato serializable
    contenedores_list = [dict(id_contenedor=c.id_contenedor, orden = c.orden,num_contenedor=c.num_contenedor, principal=c.principal, transversal=c.transversal, sector=c.sector) for c in contenedores]
    
    return contenedores_list