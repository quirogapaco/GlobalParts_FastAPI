from collections import defaultdict
from fastapi import APIRouter, Depends
from sqlalchemy import asc, extract
from sqlalchemy.orm import Session
from CRUD import ContenedorCRUD, RegistroCRUD, RutasCRUD
from database.database import get_db
from models import AgrupaModel, ContenedorModel, RecoleccionModel, RegistroModel, ViajeModel

def get_reporte(mes: int, anio: int, db:Session = Depends(get_db)):
    reporte = {"rutas":[]}

    rutas = RutasCRUD.get_rutas_nombre(db=db)

    for ruta in rutas:
        id_ruta = ruta[0]
        nombre_ruta = ruta[1]

        contenedores = ContenedorCRUD.get_contenedores_by_ruta(db=db, id_ruta=ruta[0])
        contenedores_info = []

        for contenedor in contenedores:
            id_contenedor = contenedor["id_contenedor"]
            num_contenedor = contenedor["num_contenedor"]
            principal = contenedor["principal"]
            transversal = contenedor["transversal"]
            sector = contenedor["sector"]

            registros = RegistroCRUD.get_registros_by_contenedor(db=db, id_contenedor=contenedor["id_contenedor"], mes=mes, anio=anio)
            promedio_mes = RegistroCRUD.get_promedio_porcentaje(db=db, id_contenedor=contenedor["id_contenedor"], mes=mes, anio=anio)

            registros_info = [{
                "id_registro": registro[0],
                "id_viaje": registro[4],
                "fecha_registro": registro[1],
                "hora_registro": registro[2],
                "porcentaje": registro[3]
            } for registro in registros]

            contenedores_info.append({
                "id_contenedor": id_contenedor,
                "num_contenedor": num_contenedor,
                "principal": principal,
                "transversal": transversal,
                "sector": sector,
                "promedio_mes": promedio_mes,
                "registros": registros_info
            })

        reporte["rutas"].append({
            "id_ruta": id_ruta,
            "nombre_ruta": nombre_ruta,
            "contenedores": contenedores_info
        })
                

    return reporte

def get_contenedores_levantados(mes: int, anio: int, db:Session = Depends(get_db)):
    response = {"rutas": []}

    rutas = RutasCRUD.get_rutas_nombre(db=db)

    for ruta in rutas:
        id_ruta = ruta[0]
        nombre_ruta = ruta[1]

        contenedores_levantados = db.query(RecoleccionModel, ViajeModel, RegistroModel).join(
            ViajeModel, RecoleccionModel.id_recoleccion == ViajeModel.id_recoleccion
        ).join(
            RegistroModel, ViajeModel.id_viaje == RegistroModel.id_viaje
        ).filter(
            RecoleccionModel.id_ruta == id_ruta,
            extract('month', RegistroModel.fecha_registro) == mes,
            extract('year', RegistroModel.fecha_registro) == anio,
            RegistroModel.porcentaje.isnot(None),
            RegistroModel.porcentaje != 0
        ).all()

        # Agrupando contenedores por fecha
        contenedores_por_fecha = defaultdict(int)
        for _, _, registro in contenedores_levantados:
            fecha = registro.fecha_registro  # Obtener solo la fecha sin hora
            contenedores_por_fecha[fecha] += 1

        # Crear la lista de levantados
        levantados = [{"fecha": fecha.strftime("%Y-%m-%d"), "contenedores": contenedores} 
                      for fecha, contenedores in sorted(contenedores_por_fecha.items())]

        # Añadir la ruta a la respuesta
        response["rutas"].append({
            "id_ruta": id_ruta,
            "nombre_ruta": nombre_ruta,
            "levantados": levantados
        })

    return response