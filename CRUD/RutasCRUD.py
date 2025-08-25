from sqlalchemy.orm import Session
from models import AgrupaModel, ContenedorModel, RutaModel
from schemas import RutaBase

#Crear Ruta
def create_ruta(db: Session, ruta: RutaBase):
    new_ruta = RutaModel(nombre_ruta=ruta.nombre_ruta, frecuencia_recoleccion=ruta.frecuencia_recoleccion, hora_inicio=ruta.hora_inicio, hora_fin=ruta.hora_fin)
    db.add(new_ruta)
    db.commit()
    db.flush(new_ruta)
    return new_ruta

#Obtener id_ruta y nombre todas las rutas
def get_rutas_nombre(db: Session):
    return db.query(RutaModel.id_ruta, RutaModel.nombre_ruta).all()

#Obtener todas las rutas
#Obtener id_ruta y nombre todas las rutas
def get_rutas(db: Session):
    return db.query(RutaModel).all()

def get_rutas_contenedores(db: Session):
    rutas = db.query(RutaModel.id_ruta, RutaModel.nombre_ruta).all()
    rutas_contenedores = []
    for ruta in rutas:
        contenedores = db.query(
            AgrupaModel.orden,
            ContenedorModel.id_contenedor,
            ContenedorModel.num_contenedor,
            ContenedorModel.principal,
            ContenedorModel.transversal,
            ContenedorModel.sector
            ).join(
            AgrupaModel, ContenedorModel.id_contenedor == AgrupaModel.id_contenedor).filter(
            AgrupaModel.id_ruta == ruta[0]).order_by(
                AgrupaModel.orden.asc()
            ).all()
        
        contenedores_list = [
            {
                "orden": contenedor.orden,
                "id_contenedor": contenedor.id_contenedor,
                "num_contenedor": contenedor.num_contenedor,
                "principal": contenedor.principal,
                "transversal": contenedor.transversal,
                "sector": contenedor.sector
            }
            for contenedor in contenedores
        ]

        rutas_contenedores.append({"id_ruta": ruta.id_ruta, "nombre_ruta": ruta.nombre_ruta, "contenedores": contenedores_list})
    
    return rutas_contenedores
