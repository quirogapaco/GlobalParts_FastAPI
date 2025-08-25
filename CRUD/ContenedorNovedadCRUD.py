from fastapi import HTTPException
from sqlalchemy import extract
from sqlalchemy.orm import Session
from CRUD import CodificarImagen
from models import AgrupaModel, Contenedor_NovedadModel, ContenedorModel, NovedadModel, Repuesto_NovedadModel, RepuestoModel, RutaModel
from schemas import ContenedorNovedadCreate, ContenedorNovedadSolucionar
from PIL import Image
import io
import zlib
from datetime import date


# Fun comprimir img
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

# Crear contenedor novedad
def create_contenedor_novedad(db: Session, contenedor_novedad: ContenedorNovedadCreate):
    novedad = db.query(NovedadModel).filter(
        NovedadModel.id_novedad == contenedor_novedad.id_novedad).first()
    
    if novedad.nombre_novedad == "Siniestrado":
        estado_novedad = "Urgente"
    else:
        estado_novedad = "Pendiente"
        
    if contenedor_novedad.foto_novedad:
        foto_compresion = compress_image(contenedor_novedad.foto_novedad)
        compressed_image = zlib.compress(foto_compresion)
    else:
        compressed_image = None 

    new_contenedor_novedad = Contenedor_NovedadModel(
        id_novedad=contenedor_novedad.id_novedad,
        id_contenedor=contenedor_novedad.id_contenedor,
        foto_novedad=compressed_image,
        solventado=contenedor_novedad.solventado,
        fecha_novedad=contenedor_novedad.fecha_novedad,
        hora_novedad=contenedor_novedad.hora_novedad,
        estado_novedad=estado_novedad,
        id_recoleccion=contenedor_novedad.id_recoleccion
    )
    db.add(new_contenedor_novedad)
    db.commit()
    db.refresh(new_contenedor_novedad)
    return new_contenedor_novedad

# Obtener todas las novedades
def get_contenedor_novedades(db: Session):
    return db.query(Contenedor_NovedadModel).all()

# Borrar contenedor novedad
def delete_contenedor_novedad(db: Session, id_contenedor_novedad: int):
    contenedor_novedad = db.query(Contenedor_NovedadModel).filter(
        Contenedor_NovedadModel.id_contenedor_novedad == id_contenedor_novedad).first()
    db.delete(contenedor_novedad)
    db.commit()
    return contenedor_novedad

# Obtener novedades no solventadas
def get_novedades_pendientes(db: Session):
    alertas = db.query(Contenedor_NovedadModel).filter(
        Contenedor_NovedadModel.solventado == False
    ).all()

    response = []
    
    for alerta in alertas:
        response.append({
            "id_recoleccion": alerta.id_recoleccion,
            "id_contenedor_novedad": alerta.id_contenedor_novedad,
            "id_contenedor": alerta.id_contenedor,
            "id_novedad": alerta.id_novedad,
            "foto_novedad": "data:image/jpeg;base64," + CodificarImagen.converir_imagenBinario_a_Base64(alerta.foto_novedad),
            "fecha_novedad": alerta.fecha_novedad,
            "hora_novedad": alerta.hora_novedad,
            "estado_novedad": alerta.estado_novedad,
            "solventado": alerta.solventado
        })

    return response

# Setear solución contenedor novedad
def solucionar_contenedor_novedad(db: Session, contenedor_novedad: Contenedor_NovedadModel, solucion: ContenedorNovedadSolucionar):
    contenedor_novedad.fecha_solucion = solucion.fecha_solucion
    contenedor_novedad.hora_solucion = solucion.hora_solucion
    contenedor_novedad.solucion = solucion.solucion
    contenedor_novedad.solventado = True
    contenedor_novedad.estado_novedad = "Solventado"
    db.commit()
    db.refresh(contenedor_novedad)
    return contenedor_novedad

# Obtener contenedor novedad por rango de fecha
def get_contenedor_novedad_by_date_range(db: Session, start_date: date, end_date: date):
    alertas = db.query(
        Contenedor_NovedadModel.id_contenedor_novedad,
        Contenedor_NovedadModel.id_contenedor,
        ContenedorModel.num_contenedor,
        RutaModel.nombre_ruta,
        NovedadModel.nombre_novedad,
        Contenedor_NovedadModel.fecha_novedad
    ).join(ContenedorModel, Contenedor_NovedadModel.id_contenedor == ContenedorModel.id_contenedor
    ).join(NovedadModel, Contenedor_NovedadModel.id_novedad == NovedadModel.id_novedad
    ).join(AgrupaModel, ContenedorModel.id_contenedor == AgrupaModel.id_contenedor
    ).join(RutaModel, AgrupaModel.id_ruta == RutaModel.id_ruta
    ).filter(
        Contenedor_NovedadModel.fecha_novedad.between(start_date, end_date)
    ).order_by(Contenedor_NovedadModel.fecha_novedad.desc()).all()

    response = []
    contenedores = {}

    for alerta in alertas:
        contenedor_key = alerta.id_contenedor

        if contenedor_key not in contenedores:
            contenedores[contenedor_key] = {
                "num_contenedor": alerta.num_contenedor,
                "nombre_ruta": alerta.nombre_ruta,
                "novedades": [],
            }

        # Añadir las novedades si no están ya en la lista
        if alerta.nombre_novedad not in contenedores[contenedor_key]["novedades"]:
            contenedores[contenedor_key]["novedades"].append(alerta.nombre_novedad)
    
    # Crear la respuesta con solo los datos requeridos
    response = [
        {
            "nombre_ruta": contenedor["nombre_ruta"],
            "num_contenedor": contenedor["num_contenedor"],
            "novedades": contenedor["novedades"]
        }
        for contenedor in contenedores.values()
    ]

    return response

# Obtener contenedor novedad por rango de fecha
def get_contenedor_novedad_by_date_range_f(db: Session, start_date: date, end_date: date):
    alertas = db.query(
        Contenedor_NovedadModel.id_contenedor_novedad,
        Contenedor_NovedadModel.id_recoleccion,
        Contenedor_NovedadModel.id_contenedor,
        ContenedorModel.num_contenedor,
        RutaModel.nombre_ruta,
        Contenedor_NovedadModel.fecha_novedad,
        Contenedor_NovedadModel.estado_novedad,
        NovedadModel.id_novedad,
        NovedadModel.nombre_novedad,
        NovedadModel.descripcion_novedad,
        Contenedor_NovedadModel.estado_novedad,
        Contenedor_NovedadModel.solucion,
        Contenedor_NovedadModel.solventado,
        Repuesto_NovedadModel.id_repuesto_novedad,
        RepuestoModel.id_repuesto,
        RepuestoModel.nombre_repuesto,
        Repuesto_NovedadModel.cantidad
    ).join(ContenedorModel, Contenedor_NovedadModel.id_contenedor == ContenedorModel.id_contenedor
    ).join(NovedadModel, Contenedor_NovedadModel.id_novedad == NovedadModel.id_novedad
    ).join(AgrupaModel, ContenedorModel.id_contenedor == AgrupaModel.id_contenedor
    ).join(RutaModel, AgrupaModel.id_ruta == RutaModel.id_ruta
    ).outerjoin(Repuesto_NovedadModel, Contenedor_NovedadModel.id_contenedor_novedad == Repuesto_NovedadModel.id_contenedor_novedad
    ).outerjoin(RepuestoModel, Repuesto_NovedadModel.id_repuesto == RepuestoModel.id_repuesto
    ).filter(
        Contenedor_NovedadModel.fecha_novedad.between(start_date, end_date)
    ).order_by(Contenedor_NovedadModel.fecha_novedad.desc()).all()
    response = []
    contenedores = {}
    for alerta in alertas:
        contenedor_recoleccion_key = (alerta.id_contenedor, alerta.id_recoleccion)
        if contenedor_recoleccion_key not in contenedores:
            contenedores[contenedor_recoleccion_key] = {
                "id_recoleccion": alerta.id_recoleccion,
                "id_contenedor": alerta.id_contenedor,
                "num_contenedor": alerta.num_contenedor,
                "nombre_ruta": alerta.nombre_ruta,
                "fecha_novedad": alerta.fecha_novedad,
                "novedades": [],
            }
        novedad_existente = next((n for n in contenedores[contenedor_recoleccion_key]["novedades"] 
            if n["id_contenedor_novedad"] == alerta.id_contenedor_novedad and 
            alerta.id_recoleccion == contenedores[contenedor_recoleccion_key]["id_recoleccion"]), 
            None)
        if not novedad_existente:
            novedad_existente = {
                "id_contenedor_novedad": alerta.id_contenedor_novedad,
                "id_novedad": alerta.id_novedad,
                "nombre_novedad": alerta.nombre_novedad,
                "descripcion_novedad": alerta.descripcion_novedad,
                "estado_novedad": alerta.estado_novedad,
                "solucion": alerta.solucion,
                "solventado": alerta.solventado,
                "repuestos": []
            }
            contenedores[contenedor_recoleccion_key]["novedades"].append(novedad_existente)
        if alerta.id_repuesto:
            novedad_existente["repuestos"].append({
                "id_repuesto_novedad": alerta.id_repuesto_novedad,
                "id_repuesto": alerta.id_repuesto,
                "nombre_repuesto": alerta.nombre_repuesto,
                "cantidad": alerta.cantidad
            })
    
    return list(contenedores.values())


# Obtener número de notificaciones por rango de fecha
def get_num_notificaciones(db: Session):
    alertas = db.query(
        Contenedor_NovedadModel.id_contenedor_novedad,
    ).filter(
        Contenedor_NovedadModel.estado_novedad != "Solventado"
    ).count()  
    return alertas



# Obtener contenedor novedad por año
def get_contenedor_novedad_by_year(db: Session, year: int):
    alertas = db.query(
        Contenedor_NovedadModel.id_contenedor_novedad,
        Contenedor_NovedadModel.id_recoleccion,
        Contenedor_NovedadModel.id_contenedor,
        ContenedorModel.num_contenedor,
        RutaModel.nombre_ruta,
        Contenedor_NovedadModel.fecha_novedad,
        Contenedor_NovedadModel.estado_novedad,
        NovedadModel.id_novedad,
        NovedadModel.nombre_novedad,
        NovedadModel.descripcion_novedad,
        Contenedor_NovedadModel.estado_novedad,
        Contenedor_NovedadModel.solucion,
        Contenedor_NovedadModel.solventado,
        Repuesto_NovedadModel.id_repuesto_novedad,
        RepuestoModel.id_repuesto,
        RepuestoModel.nombre_repuesto,
        Repuesto_NovedadModel.cantidad
    ).join(ContenedorModel, Contenedor_NovedadModel.id_contenedor == ContenedorModel.id_contenedor
    ).join(NovedadModel, Contenedor_NovedadModel.id_novedad == NovedadModel.id_novedad
    ).join(AgrupaModel, ContenedorModel.id_contenedor == AgrupaModel.id_contenedor
    ).join(RutaModel, AgrupaModel.id_ruta == RutaModel.id_ruta
    ).outerjoin(Repuesto_NovedadModel, Contenedor_NovedadModel.id_contenedor_novedad == Repuesto_NovedadModel.id_contenedor_novedad
    ).outerjoin(RepuestoModel, Repuesto_NovedadModel.id_repuesto == RepuestoModel.id_repuesto
    ).filter(
        extract('year', Contenedor_NovedadModel.fecha_novedad) == year
    ).order_by(Contenedor_NovedadModel.fecha_novedad.desc()).all()

    response = []
    contenedores = {}

    for alerta in alertas:
        # Ahora incluimos el id_recoleccion en la clave
        contenedor_recoleccion_key = (alerta.id_contenedor, alerta.id_recoleccion)

        if contenedor_recoleccion_key not in contenedores:
            contenedores[contenedor_recoleccion_key] = {
                "id_recoleccion": alerta.id_recoleccion,
                "id_contenedor": alerta.id_contenedor,	
                "num_contenedor": alerta.num_contenedor,
                "nombre_ruta": alerta.nombre_ruta,
                "fecha_novedad": alerta.fecha_novedad,
                "novedades": [],
            }

        # Ahora se compara tanto el id_contenedor_novedad como el id_recoleccion
        novedad_existente = next((n for n in contenedores[contenedor_recoleccion_key]["novedades"] 
            if n["id_contenedor_novedad"] == alerta.id_contenedor_novedad and 
            alerta.id_recoleccion == contenedores[contenedor_recoleccion_key]["id_recoleccion"]), 
            None)

        # Si la novedad no existe, la creamos
        if not novedad_existente:
            novedad_existente = {
                "id_contenedor_novedad": alerta.id_contenedor_novedad,
                "id_novedad": alerta.id_novedad,
                "nombre_novedad": alerta.nombre_novedad,
                "descripcion_novedad": alerta.descripcion_novedad,
                "estado_novedad": alerta.estado_novedad,
                "solucion": alerta.solucion,
                "solventado": alerta.solventado,
                "repuestos": []
            }
            contenedores[contenedor_recoleccion_key]["novedades"].append(novedad_existente)

        # Añadir repuesto a la novedad si existe
        if alerta.id_repuesto:
            novedad_existente["repuestos"].append({
                "id_repuesto_novedad": alerta.id_repuesto_novedad,
                "id_repuesto": alerta.id_repuesto,
                "nombre_repuesto": alerta.nombre_repuesto,
                "cantidad": alerta.cantidad
            })
    
    return list(contenedores.values())

#Obtener imagenes de novedades por id_recoleccion y id_contenedor
def get_imagenes_novedades(id_recoleccion: int, id_contenedor: int, db: Session):
    alertas = db.query(Contenedor_NovedadModel).filter(
        Contenedor_NovedadModel.id_recoleccion == id_recoleccion,
        Contenedor_NovedadModel.id_contenedor == id_contenedor
    ).all()
    
    if not alertas:
        raise HTTPException(status_code=404, detail="No se encontraron novedades para los parámetros proporcionados.")

    response = []
    
    for alerta in alertas:
        
        if alerta.foto_novedad:
            response.append({
                "id_contenedor_novedad": alerta.id_contenedor_novedad,
                "id_contenedor": alerta.id_contenedor,
                "id_novedad": alerta.id_novedad,
                "id_recoleccion": alerta.id_recoleccion,
                "foto_novedad": "data:image/jpeg;base64," + CodificarImagen.convertir_imagen_a_base64(alerta.foto_novedad),
            })

    return response