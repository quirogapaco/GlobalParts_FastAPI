from datetime import date
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import asc, func
from database.database import get_db
from models import AgrupaModel, ContenedorModel, RegistroModel,RecoleccionModel
from CRUD import  RecoleccionCRUD, RutasCRUD, VehiculoCRUD as vehiculoCRUD, ViajeCRUD
from schemas import RecoleccionCreate

routes  = APIRouter(prefix="/iniciarRuta", tags=["Iniciar Ruta"])

## GET ##
#Obtener id y placa vehiculos
@routes.get("/vehiculos/id_placa/")
async def get_vehiculos_placa(db: Session = Depends(get_db)):
    vehiculos = vehiculoCRUD.get_vehiculos_placa(db=db)
    return [{"id_vehiculo": vehiculo[0], "placa": vehiculo[1]} for vehiculo in vehiculos]

#Obtener id y nombre rutas
@routes.get("/rutas/id_nombre/")
async def get_rutas_nombre(db: Session = Depends(get_db)):
    rutas = RutasCRUD.get_rutas_nombre(db=db)
    return [{"id_ruta": ruta[0], "nombre_ruta": ruta[1]} for ruta in rutas]

#Obtener contenedores pertenecientes a una ruta
@routes.get("/contenedores/ruta/registro/")
async def get_contenedores_ruta(id_recoleccion: int, id_viaje:int, db: Session = Depends(get_db)):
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

        registro = db.query(RegistroModel).filter(
            RegistroModel.contenedor_id == contenedor.id_contenedor, 
            RegistroModel.id_viaje == id_viaje).all()

        if registro:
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
                "novedad": registro[0].existe_novedad
            })
        else:
            response.append({
                "orden": agrupa.orden,
                "id_contenedor": contenedor.id_contenedor,
                "num_contenedor": contenedor.num_contenedor,
                "principal": contenedor.principal,
                "transversal": contenedor.transversal,
                "sector": contenedor.sector,
                "fecha_registro": " ",
                "hora_registro": " ",
                "porcentaje": " ",
                "novedad": False
            })

    return response



@routes.post("/iniciarRuta/")
async def iniciar_ruta(request: RecoleccionCreate, db: Session = Depends(get_db)):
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

    response = {
        "id_recoleccion": new_recoleccion.id_recoleccion,
        "id_ruta": new_recoleccion.id_ruta,
        "id_vehiculo": new_recoleccion.id_vehiculo,
        "id_registrador": new_recoleccion.id_registrador,
        "km_inicial": new_recoleccion.km_inicial,
        "id_viaje": new_viaje.id_viaje,
        "numero_viaje": new_viaje.numero_viaje
    }

    return response