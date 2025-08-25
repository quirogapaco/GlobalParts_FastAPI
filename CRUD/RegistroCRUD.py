from datetime import datetime
from sqlalchemy import extract, func
from sqlalchemy.orm import Session
from models import RegistroModel as RegistroModel
from schemas import Registro, RegistroBase, RegistroCreate, UpsertRegistroRequest


#Crear Registro
def create_registro(db: Session, registro_data: dict):
    fecha_hora_actual = datetime.now()

    # Formatear la fecha y hora como una cadena
    fecha_actual = fecha_hora_actual.strftime("%Y-%m-%d")
    hora_actual = fecha_hora_actual.strftime("%H:%M:%S")

    # Crear el nuevo registro usando la notación de diccionario
    new_registro = RegistroModel(
        id_viaje=registro_data.get('id_viaje'),
        contenedor_id=registro_data.get('contenedor_id'),
        fecha_registro=fecha_actual,
        hora_registro=hora_actual,
        porcentaje=registro_data.get('porcentaje'),
    )
    db.add(new_registro)
    db.commit()
    db.refresh(new_registro)
    return new_registro

def set_registro(db: Session, registro_existente, registro_data:dict):

    registro_existente.fecha_registro = registro_data['fecha_registro']
    registro_existente.hora_registro = registro_data['hora_registro']
    if 'porcentaje' in registro_data:
        registro_existente.porcentaje = registro_data['porcentaje']
    db.commit()
    db.refresh(registro_existente)
    return registro_existente



#create registro novedad
def create_novedad(db: Session, registro: RegistroBase):
    new_registro = RegistroModel(
        id_viaje=registro.id_viaje,
        contenedor_id = registro.contenedor_id,
        fecha_registro = registro.fecha_registro,
        hora_registro = registro.hora_registro,
        porcentaje = registro.porcentaje,
        existe_novedad = True
    )
    db.add(new_registro)
    db.commit()
    db.flush(new_registro)
    return new_registro

#create contenedor_novedad
def create_contenedor_novedad(db: Session, registro: RegistroBase):
    new_registro = RegistroModel(
        id_viaje=registro.id_viaje,
        contenedor_id = registro.contenedor_id,
        fecha_registro = registro.fecha_registro,
        hora_registro = registro.hora_registro,
        porcentaje = registro.porcentaje,
        novedad = True
    )
    db.add(new_registro)
    db.commit()
    db.flush(new_registro)
    return new_registro

#Obtener todos los registros
def get_registros(db: Session):
    return db.query(RegistroModel).all()


#Obtener registros por id contenedor en un mes especifico y promedio del porcentaje de todos los registros
def get_registros_by_contenedor(db: Session, id_contenedor: int, mes: int, anio: int):
    registros = db.query(
        RegistroModel.id_registro,
        RegistroModel.fecha_registro,
        RegistroModel.hora_registro,
        RegistroModel.porcentaje,
        RegistroModel.id_viaje,
        ).filter(
        RegistroModel.contenedor_id == id_contenedor,
        extract('month', RegistroModel.fecha_registro) == mes,
        extract('year', RegistroModel.fecha_registro) == anio
    ).all()

    return registros

#Obtener promedio de porcentaje por contenedor por mes por anio
def get_promedio_porcentaje(db: Session, id_contenedor: int, mes: int, anio: int) -> float:
    promedio_porcentaje = db.query(
        func.avg(RegistroModel.porcentaje)
    ).filter(
        RegistroModel.contenedor_id == id_contenedor,
        extract('month', RegistroModel.fecha_registro) == mes,
        extract('year', RegistroModel.fecha_registro) == anio
    ).scalar()

    if promedio_porcentaje is not None:
        # Redondear el promedio a enteros
        promedio_porcentaje = round(promedio_porcentaje)
    else:
        promedio_porcentaje = 0
    
    return promedio_porcentaje