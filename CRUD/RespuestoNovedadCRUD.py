from sqlalchemy.orm import Session
from models import Repuesto_NovedadModel, RepuestoModel
from schemas import RepuestoNovedad, RepuestoNovedadBase

#Crear Repuesto
def create_repuesto(db: Session, repuesto: RepuestoNovedadBase):
    new_repuesto = Repuesto_NovedadModel(
        id_repuesto=repuesto.id_repuesto,
        id_contenedor_novedad=repuesto.id_contenedor_novedad,
        cantidad=repuesto.cantidad
    )
    db.add(new_repuesto)
    db.commit()
    db.refresh(new_repuesto)  # Para asegurarte de que obtienes los valores actualizados del nuevo registro
    return new_repuesto

#Obtener todos los repuestos
def get_repuestos(db: Session):
    return db.query(RepuestoModel).order_by(RepuestoModel.nombre_repuesto.asc()).all()


#Eliminar repuesto
def delete_respuesto_novedad(db: Session, id_repuesto_novedad: int):
    repuesto_novedad = db.query(Repuesto_NovedadModel).filter(
        Repuesto_NovedadModel.id_repuesto_novedad == id_repuesto_novedad).first()
    db.delete(repuesto_novedad)
    db.commit()
    return repuesto_novedad

def update_repuesto(db: Session, id: int, cantidad: int):
    repuesto = db.query(Repuesto_NovedadModel).filter(
        Repuesto_NovedadModel.id_repuesto_novedad == id).first()
    repuesto.cantidad = cantidad
    db.commit()
    return repuesto