import base64
import zlib
from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import asc, func
from database.database import get_db
from models import AgrupaModel, Contenedor_NovedadModel, ContenedorModel, RegistroModel,RecoleccionModel, RutaModel, VehiculoModel, ViajeModel
from CRUD import  RecoleccionCRUD, RutasCRUD, VehiculoCRUD as vehiculoCRUD, ViajeCRUD, CodificarImagen
from schemas import RecoleccionCreate

routes  = APIRouter(prefix="/iniciarRuta", tags=["Iniciar Ruta"])

## GET ##
#Obtener id y placa vehiculos
@routes.get("/vehiculos/id_placa/")
async def get_vehiculos_placa(db: Session = Depends(get_db)):
    vehiculos = vehiculoCRUD.get_vehiculos_placa_disponible(db=db)
    return [{"id_vehiculo": vehiculo[0], "placa": vehiculo[1], "codigo": vehiculo[2]} for vehiculo in vehiculos]

#Obtener id y nombre rutas
@routes.get("/rutas/id_nombre/")
async def get_rutas_nombre(db: Session = Depends(get_db)):
    rutas = RutasCRUD.get_rutas_nombre(db=db)
    return [{"id_ruta": ruta[0], "nombre_ruta": ruta[1]} for ruta in rutas]

#Obtener contenedores pertenecientes a una ruta
@routes.get("/contenedores/ruta/registro/")
async def get_contenedores_ruta(id_recoleccion: int, db: Session = Depends(get_db)):
    recoleccion = db.query(RecoleccionModel).filter(RecoleccionModel.id_recoleccion == id_recoleccion).first()
    if recoleccion is None:
        raise HTTPException(status_code=404, detail="Recolección no encontrada")
    
    # Captura el id_ruta
    id_ruta = recoleccion.id_ruta

    contenedores = db.query(AgrupaModel, ContenedorModel).join(
        ContenedorModel, AgrupaModel.id_contenedor == ContenedorModel.id_contenedor
    ).filter(AgrupaModel.id_ruta == id_ruta).order_by(asc(AgrupaModel.orden)).all()

    if not contenedores:
        raise HTTPException(status_code=404, detail="No se encontraron contenedores")
    
    response = []
    for agrupa, contenedor in contenedores:

        # Obtener el registro
        registro = db.query(RegistroModel).join(ViajeModel, RegistroModel.id_viaje == ViajeModel.id_viaje).filter(
            RegistroModel.contenedor_id == contenedor.id_contenedor,
            ViajeModel.id_recoleccion == id_recoleccion).all()

        # Si el registro existe, buscar novedades
        if registro:
            novedades = db.query(Contenedor_NovedadModel).filter(
                Contenedor_NovedadModel.id_contenedor == contenedor.id_contenedor,
                Contenedor_NovedadModel.id_recoleccion == id_recoleccion
            ).all()  # Asegúrate de obtener todas las novedades

            # Construir la respuesta
            response.append({
                "orden": agrupa.orden,
                "id_contenedor": contenedor.id_contenedor,
                "num_contenedor": contenedor.num_contenedor,
                "principal": contenedor.principal,
                "transversal": contenedor.transversal,
                "sector": contenedor.sector,
                "fecha_registro": registro[0].fecha_registro,
                "hora_registro": registro[0].hora_registro,
                "porcentaje": registro[0].porcentaje,
                "novedades": [
                    {
                        "id_novedad": novedad.id_novedad,
                        "foto_novedad": "data:image/jpeg;base64," + CodificarImagen.convertir_imagen_a_base64(novedad.foto_novedad) if novedad.foto_novedad else None
                    }
                    for novedad in novedades
                ]
            })
        else:
            response.append({
                "orden": agrupa.orden,
                "id_contenedor": contenedor.id_contenedor,
                "num_contenedor": contenedor.num_contenedor,
                "principal": contenedor.principal,
                "transversal": contenedor.transversal,
                "sector": contenedor.sector,
                "fecha_registro": "",
                "hora_registro": "",
                "porcentaje": "",
                "novedades": []
            })

    return response



#Obtener contenedores pertenecientes a una ruta
@routes.get("/recoleccion_registros/")
async def get_contenedores_ruta(id_recoleccion: int, db: Session = Depends(get_db)):
    recoleccion = db.query(RecoleccionModel).filter(RecoleccionModel.id_recoleccion == id_recoleccion).first()
    if recoleccion is None:
        raise HTTPException(status_code=404, detail="Recolección no encontrada")
    
    # Captura el id_ruta
    id_ruta = recoleccion.id_ruta

    contenedores = db.query(AgrupaModel, ContenedorModel).join(
        ContenedorModel, AgrupaModel.id_contenedor == ContenedorModel.id_contenedor
    ).filter(AgrupaModel.id_ruta == id_ruta).order_by(asc(AgrupaModel.orden)).all()
    if not contenedores:
        raise HTTPException(status_code=404, detail="No se encontraron contenedores")
    
    response = []
    for agrupa, contenedor in contenedores:

        registro = db.query(RegistroModel).join(ViajeModel, RegistroModel.id_viaje == ViajeModel.id_viaje).filter(
            RegistroModel.contenedor_id == contenedor.id_contenedor,
            ViajeModel.id_recoleccion == id_recoleccion).all()
        

        if registro:

            novedades = db.query(Contenedor_NovedadModel).filter(
                Contenedor_NovedadModel.id_contenedor == contenedor.id_contenedor,
                Contenedor_NovedadModel.id_recoleccion == id_recoleccion
            )
            
            response.append({
                "orden": agrupa.orden,
                "id_contenedor": contenedor.id_contenedor,
                "num_contenedor": contenedor.num_contenedor,
                "principal": contenedor.principal,
                "transversal": contenedor.transversal,
                "sector": contenedor.sector,
                "fecha_registro": registro[0].fecha_registro,
                "hora_registro": registro[0].hora_registro,
                "porcentaje": registro[0].porcentaje,
                "novedades": [{"id_novedad": novedad.id_novedad} for novedad in novedades]
            })
        else:
            response.append({
                "orden": agrupa.orden,
                "id_contenedor": contenedor.id_contenedor,
                "num_contenedor": contenedor.num_contenedor,
                "principal": contenedor.principal,
                "transversal": contenedor.transversal,
                "sector": contenedor.sector,
                "fecha_registro": "",
                "hora_registro": "",
                "porcentaje": "",
                "novedades": []
            })

    return response



@routes.post("/iniciarRuta/")
async def iniciar_ruta(request: RecoleccionCreate, db: Session = Depends(get_db)):
    #Cambiar estado vehiculo
    vehiculoCRUD.cambiar_estado_vehiculo(db=db, id_vehiculo=request.id_vehiculo, estado="En ruta")
    
    # Iniciar recoleccion
    new_recoleccion = RecoleccionCRUD.iniciar_recoleccion(
        db=db, 
        id_ruta=request.id_ruta, 
        id_vehiculo=request.id_vehiculo, 
        km_inicial=request.km_inicial, 
        id_registrador=request.id_registrador
    )
    
    # Iniciar viaje
    new_viaje = ViajeCRUD.nuevo_viaje(db=db, id_recoleccion=new_recoleccion.id_recoleccion)

    nombre_ruta = db.query(RutaModel).filter(RutaModel.id_ruta == new_recoleccion.id_ruta).first().nombre_ruta
    vehiculo = db.query(VehiculoModel).filter(VehiculoModel.id_vehiculo == new_recoleccion.id_vehiculo).first()

    response = {
        "id_recoleccion": new_recoleccion.id_recoleccion,
        "id_ruta": new_recoleccion.id_ruta,
        "nombre_ruta": nombre_ruta,
        "id_vehiculo": new_recoleccion.id_vehiculo,
        "id_registrador": new_recoleccion.id_registrador,
        "km_inicial": new_recoleccion.km_inicial,
        "id_viaje": new_viaje.id_viaje,
        "numero_viaje": new_viaje.numero_viaje,
        "vehiculo_placa": vehiculo.placa,
        "vehiculo_codigo": vehiculo.codigo,
        "fecha_recoleccion": new_recoleccion.fecha_recoleccion
    }

    return response

@routes.get("/recoleccion_actual_usuario/{id_usuario}")
async def get_recoleccion_usuario(id_usuario: int, db: Session = Depends(get_db)):
    recoleccion_actual = RecoleccionCRUD.get_recoleccion_actual_usuario(db=db, id_usuario=id_usuario)
    return recoleccion_actual