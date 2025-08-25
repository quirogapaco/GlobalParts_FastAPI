from sqlalchemy.orm import Session
from models import VehiculoModel
from schemas import VehiculoBase
#Obtener todos los vehiculos
def get_vehiculos(db: Session):
    return db.query(VehiculoModel).all()

#Obtener placa vehiculos
def get_vehiculos_placa(db: Session):
    return db.query(VehiculoModel.id_vehiculo ,VehiculoModel.placa, VehiculoModel.codigo).all()

#Obtener placa vehiculos con estado disponible
def get_vehiculos_placa_disponible(db: Session):
    return db.query(VehiculoModel.id_vehiculo ,VehiculoModel.placa, VehiculoModel.codigo).filter(VehiculoModel.estado == "Disponible").all()

#Crear vehiculo
def create_vehiculo(db: Session, vehiculo: VehiculoBase):
    new_vehiculo = VehiculoModel(placa=vehiculo.placa, modelo=vehiculo.modelo, marca=vehiculo.marca, color=vehiculo.color, codigo=vehiculo.codigo)
    db.add(new_vehiculo)
    db.commit()
    db.flush(new_vehiculo)
    return new_vehiculo

def cambiar_estado_vehiculo(db: Session, id_vehiculo: int, estado: str):
    db_vehiculo = db.query(VehiculoModel).filter(VehiculoModel.id_vehiculo == id_vehiculo).first()
    db_vehiculo.estado = estado
    db.commit()
    db.refresh(db_vehiculo)
    return db_vehiculo

def get_vehiculo_by_placa(db: Session, placa: str):
    return db.query(VehiculoModel).filter(VehiculoModel.placa == placa).first()
