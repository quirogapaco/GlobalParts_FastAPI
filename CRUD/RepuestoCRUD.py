from sqlalchemy.orm import Session
from models import RepuestoModel
from schemas import RepuestoBase

#Crear Repuesto
def create_repuesto(db: Session, repuesto: RepuestoBase):
    new_repuesto = RepuestoModel(
        nombre_repuesto=repuesto.nombre_repuesto,
        descripcion_repuesto=repuesto.descripcion_repuesto
    )
    db.add(new_repuesto)
    db.commit()
    db.flush(new_repuesto)
    return new_repuesto

#Obtener todos los repuestos
def get_repuestos(db: Session):
    return db.query(RepuestoModel).all()