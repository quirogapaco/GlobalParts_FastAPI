import base64
import io
import zlib
from PIL import Image
from sqlalchemy.orm import Session
from sqlalchemy import desc
from models import ViajeModel
from schemas import ViajeBase
from CRUD import CodificarImagen

#create viaje
def create_viaje(db: Session, viaje: ViajeBase):
    db_viaje = ViajeModel(
        id_recoleccion= viaje.id_recoleccion,
        tonelaje_viaje= viaje.tonelaje_viaje,
        numero_viaje= viaje.numero_viaje,
        foto_entrada= viaje.foto_entrada,
        foto_salida= viaje.foto_salida,
        tonelaje_entrada= viaje.tonelaje_entrada,
        tonelaje_salida= viaje.tonelaje_salida
    )
    db.add(db_viaje)
    db.commit()
    db.refresh(db_viaje)
    return db_viaje

#obtener todos los viajes
def get_viajes(db: Session):
    return db.query(ViajeModel).all()


def compress_image(image_bytes: bytes, quality: int = 40) -> bytes:
    """Comprime la imagen y la devuelve en bytes, manejando diferentes formatos de imagen."""
    image = Image.open(io.BytesIO(image_bytes))
    output = io.BytesIO()

    # Si la imagen es en modo RGBA (con transparencia)
    if image.mode == 'RGBA':
        # Convertir la imagen a RGB eliminando la transparencia
        background = Image.new('RGB', image.size, (255, 255, 255))
        background.paste(image, mask=image.split()[3])  # Usar el canal alfa como máscara
        image = background
    
    # Guardar la imagen en formato JPEG
    image.save(output, format='JPEG', quality=quality)
    
    return output.getvalue()


#update de viaje
def finalizar_viaje(db: Session, id_viaje: int, viaje: ViajeBase):
    foto_entrada_compresion = compress_image(viaje.foto_entrada)
    foto_salida_compresion = compress_image(viaje.foto_salida)
    
    foto_e_compress = zlib.compress(foto_entrada_compresion)
    foto_s_compress = zlib.compress(foto_salida_compresion)
    
    db_viaje = db.query(ViajeModel).filter(ViajeModel.id_viaje == id_viaje).first()
    db_viaje.id_recoleccion = viaje.id_recoleccion
    db_viaje.tonelaje_entrada = viaje.tonelaje_entrada
    db_viaje.numero_viaje = viaje.numero_viaje
    db_viaje.foto_entrada = foto_e_compress
    db_viaje.tonelaje_salida = viaje.tonelaje_salida
    db_viaje.foto_salida = foto_s_compress
    db_viaje.tonelaje_viaje = viaje.tonelaje_viaje
    db.commit()
    db.refresh(db_viaje)
    return db_viaje

#crear nuevo viaje en recoleccion aumentando en numero de viaje en 1
def nuevo_viaje(db: Session, id_recoleccion: int):

    ultimo_viaje = db.query(ViajeModel).filter(ViajeModel.id_recoleccion == id_recoleccion).order_by(desc(ViajeModel.numero_viaje)).first()
    
    if ultimo_viaje is None:
        numero_viaje = 1
    else:
        numero_viaje = ultimo_viaje.numero_viaje + 1
    
    db_viaje = ViajeModel(
        id_recoleccion=id_recoleccion,
        numero_viaje=numero_viaje
    )
    db.add(db_viaje)
    db.commit()
    db.refresh(db_viaje)
    
    return db_viaje

#Devolver ID viaje y nombre viaje de todos los viajes relacionados a la recolección
def get_viajes_recoleccion(db: Session, id_recoleccion: int):
    viajes = db.query(ViajeModel.id_viaje, ViajeModel.numero_viaje).filter(ViajeModel.id_recoleccion == id_recoleccion).all()
    return [{"id_viaje": id_viaje, "numero_viaje": numero_viaje} for id_viaje, numero_viaje in viajes]

#Obtener todos los viajes de una recolección, todos los datos de la tabla viaje
def get_viajes_recoleccion_completo(db: Session, id_recoleccion: int):
    viajes_all = db.query(ViajeModel).filter(ViajeModel.id_recoleccion == id_recoleccion).all()
    return [{
        "id_viaje": viaje.id_viaje,
        "id_recoleccion": viaje.id_recoleccion,
        "tonelaje_viaje": viaje.tonelaje_viaje,
        "numero_viaje": viaje.numero_viaje,
        "foto_entrada": "data:image/jpeg;base64," + CodificarImagen.convertir_imagen_a_base64(viaje.foto_entrada) if viaje.foto_entrada else None,
        "foto_salida": "data:image/jpeg;base64," + CodificarImagen.convertir_imagen_a_base64(viaje.foto_salida) if viaje.foto_salida else None,
        "tonelaje_entrada": viaje.tonelaje_entrada,
        "tonelaje_salida": viaje.tonelaje_salida
    } for viaje in viajes_all]
