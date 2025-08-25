from sqlalchemy.orm import Session
from models import NovedadModel
from schemas import NovedadCreate

#obtener novedades
def get_novedades(db: Session):
    return db.query(NovedadModel).all()

#ingresar novedades
def create_novedad(db: Session, novedad: NovedadCreate):
    db_novedad = NovedadModel(
        nombre_novedad = novedad.nombre_novedad,
        descripcion_novedad = novedad.descripcion_novedad
    )
    db.add(db_novedad)
    db.commit()
    db.refresh(db_novedad)
    return db_novedad