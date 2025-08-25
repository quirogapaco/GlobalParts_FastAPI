from sqlalchemy.orm import Session
from models import ViajeModel,RecoleccionModel, VehiculoModel
from schemas import Viaje, Recoleccion, Vehiculo

#Iniciar Ruta - Crear una recolección, enviando ID ruta, ID vehículo, km_inicial, ID registrador 
# Crear Viaje enviando ID recolección y asignado número de viaje

def iniciar_ruta(db: Session, recoleccion: RecoleccionModel):
    db_recoleccion = RecoleccionModel(
        id_ruta=recoleccion.id_ruta,
        id_vehiculo=recoleccion.id_vehiculo,
        km_inicial=recoleccion.km_inicial,
        id_registrador=recoleccion.id_registrador
    )
    db_viaje = ViajeModel(
        id_recoleccion=db_recoleccion.id_recoleccion,
        numero_viaje=1
    )
    db.add(db_recoleccion)
    db.commit()
    db.refresh(db_recoleccion)
    
    db.add(db_viaje)
    db.commit()
    db.refresh(db_viaje)
    return db_recoleccion

#Update de viaje para finalizar viaje

def finalizar_viaje(db: Session, id_viaje: int, viaje: ViajeModel):
    db_viaje = db.query(ViajeModel).filter(ViajeModel.id_viaje == id_viaje).first()
    db_viaje.tonelaje_entrada = viaje.tonelaje_entrada
    db_viaje.foto_entrada = viaje.foto_entrada
    db_viaje.tonelaje_salida = viaje.tonelaje_salida
    db_viaje.foto_salida = viaje.foto_salida
    db_viaje.tonelaje_viaje = viaje.tonelaje_viaje
    db.commit()
    db.refresh(db_viaje)
    return db_viaje
