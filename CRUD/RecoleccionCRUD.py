from datetime import datetime
from typing import List
from sqlalchemy import desc, or_
from sqlalchemy.orm import Session
from sqlalchemy.sql import func
from models import RecoleccionModel, RutaModel, UserModel, VehiculoModel, ViajeModel
from schemas import Recoleccion, RecoleccionBase


#Crear Recolección
def create_recoleccion(db: Session, recoleccion: RecoleccionBase):
    #capturar fecha actual
    now = datetime.now()
    new_recoleccion = RecoleccionModel(
        id_ruta=recoleccion.id_ruta,
        id_vehiculo=recoleccion.id_vehiculo,
        km_inicial=recoleccion.km_inicial,
        km_final=recoleccion.km_final,
        tonelaje_total=recoleccion.tonelaje_total,
        id_registrador=recoleccion.id_registrador,
        fecha_recoleccion= now.date()
    )
    db.add(new_recoleccion)
    db.commit()
    db.flush(new_recoleccion)
    return new_recoleccion

#Obtener todas las recolecciones
def get_recolecciones(db: Session):
    return db.query(RecoleccionModel).all()

#Finalizar ruta actulizando los campos km_final y tonelaje_total
def finalizar_recoleccion(db: Session, id_recoleccion: int, recoleccion: RecoleccionModel):
    db_recoleccion = db.query(RecoleccionModel).filter(RecoleccionModel.id_recoleccion == id_recoleccion).first()
    db_recoleccion.km_final = recoleccion.km_final
    db_recoleccion.tonelaje_total = recoleccion.tonelaje_total
    db.commit()
    db.refresh(db_recoleccion)
    return db_recoleccion

def get_tonelaje_total_recoleccion(db: Session, id_recoleccion: int):
    tonelaje_total = db.query(func.sum(ViajeModel.tonelaje_viaje)).filter(ViajeModel.id_recoleccion == id_recoleccion).scalar()
    return tonelaje_total


def iniciar_recoleccion(db: Session, id_ruta: int, id_vehiculo: int, km_inicial: int, id_registrador: int):
    now = datetime.now()
    
    new_recoleccion = RecoleccionModel(
        id_ruta=id_ruta,
        id_vehiculo=id_vehiculo,
        km_inicial=km_inicial,
        km_final=0,
        tonelaje_total=0,
        id_registrador=id_registrador,
        fecha_recoleccion= now.date()
    )
    db.add(new_recoleccion)
    db.commit()
    db.flush(new_recoleccion)

    return new_recoleccion


def get_recoleccion_actual_usuario(db: Session, id_usuario: int):
    recoleccion_actual = db.query(RecoleccionModel).filter(
                       RecoleccionModel.id_registrador == id_usuario,
                       RecoleccionModel.tonelaje_total == 0).first()
    
    if(recoleccion_actual):

        viaje_actual = db.query(ViajeModel).filter(
            ViajeModel.id_recoleccion == recoleccion_actual.id_recoleccion,
            or_(
                ViajeModel.tonelaje_viaje == None,
                ViajeModel.tonelaje_viaje == 0
            )
        ).first()

        if not viaje_actual:
            viaje_actual = db.query(ViajeModel).filter(ViajeModel.id_recoleccion == recoleccion_actual.id_recoleccion).order_by(ViajeModel.numero_viaje.desc()).first()

        ruta = db.query(RutaModel).filter(RutaModel.id_ruta == recoleccion_actual.id_ruta).first()
        vehiculo = db.query(VehiculoModel).filter(VehiculoModel.id_vehiculo == recoleccion_actual.id_vehiculo).first()

        
        response = {
            "id_recoleccion": recoleccion_actual.id_recoleccion,
            "id_ruta": recoleccion_actual.id_ruta,
            "nombre_ruta": ruta.nombre_ruta,
            "id_vehiculo": recoleccion_actual.id_vehiculo,
            "id_registrador": recoleccion_actual.id_registrador,
            "km_inicial": recoleccion_actual.km_inicial,
            "id_viaje": viaje_actual.id_viaje,
            "numero_viaje": viaje_actual.numero_viaje,
            "vehiculo_placa": vehiculo.placa,
            "vehiculo_codigo": vehiculo.codigo,
            "fecha_recoleccion": recoleccion_actual.fecha_recoleccion
        }
    
        return response
    
    else:
        return "No se encontro ninguna recoleccion actual"

#Obtener recolecciones por mes
def get_recolecciones_by_month(db: Session, month: int, year: int) -> List[dict]:
    recolecciones = db.query(
        RecoleccionModel.id_recoleccion,
        RecoleccionModel.id_ruta,
        RecoleccionModel.id_vehiculo,
        RecoleccionModel.km_inicial,
        RecoleccionModel.km_final,
        RecoleccionModel.tonelaje_total,
        RecoleccionModel.id_registrador,
        RecoleccionModel.fecha_recoleccion,
        RutaModel.nombre_ruta,
        VehiculoModel.placa,
        VehiculoModel.codigo,
    ).join(RutaModel, RecoleccionModel.id_ruta == RutaModel.id_ruta
    ).join(VehiculoModel, RecoleccionModel.id_vehiculo == VehiculoModel.id_vehiculo
    ).filter(
        func.extract('month', RecoleccionModel.fecha_recoleccion) == month,
        func.extract('year', RecoleccionModel.fecha_recoleccion) == year
    ).order_by(desc(RecoleccionModel.fecha_recoleccion)).all()

    response = []
    for rec in recolecciones:
        registrador = db.query(UserModel).filter(UserModel.id_user == rec.id_registrador).first()

        response.append({
            "id_recoleccion": rec.id_recoleccion,
            "id_ruta": rec.id_ruta,
            "id_vehiculo": rec.id_vehiculo,
            "km_inicial": rec.km_inicial,
            "km_final": rec.km_final,
            "tonelaje_total": rec.tonelaje_total,
            "registrador": {
                "id_registrador": rec.id_registrador,
                "nombre": registrador.nombre_usuario,
                "apellido": registrador.apellido_usuario
            },
            "fecha_recoleccion": rec.fecha_recoleccion,
            "ruta": {
                "nombre_ruta": rec.nombre_ruta
            },
            "vehiculo": {
                "placa": rec.placa,
                "codigo": rec.codigo,
            }
        })

    return response
