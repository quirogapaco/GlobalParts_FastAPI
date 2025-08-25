from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
from models import Base
from database.database import Base, engine
from Routes.app.login.login import router as login_router
from Routes.vehiculo.vehiculos import routes as vehiculos_routes
from Routes.rutas.rutas import routes as rutas_routes
from Routes.contenedores.contenedores import routes as contenedores_routes
from Routes.agrupa.agrupa import routes as agrupa_routes
from Routes.importar.importaciones import routes as importaciones_routes
from Routes.recoleccion.recoleccion import routes as recoleccion_routes
from Routes.viaje.viajes import routes as viajes_routes
from Routes.IniciarRuta.iniciarRuta import routes as iniciar_ruta_routes
from Routes.finalizarViaje.finalizarViaje import routes as finalizar_viaje_routes
from Routes.finalizarRuta.finalizarRuta import routes as finalizar_ruta_routes
from Routes.RegistroTabla.registro import routes as registro_routes
from Routes.novedad.novedad import routes as novedades_routes
from Routes.Dashboard.dashboard import routes as dashboard_routes
from Routes.Alertas.alertas import routes as alertas_routes
from Websocket.websocket_manager import WebSocketManager
from facade import GlobalPartsFacade


# Crear tablas de datos si no están creadas
Base.metadata.create_all(bind=engine)

# Instanciar el facade y obtener la aplicación configurada
facade = GlobalPartsFacade()
app = facade.get_app()
websocket_manager = WebSocketManager()

@app.get("/")
def read_root():
    return {"GPM_API"}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket_manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_json()
           
            print(f"Mensaje recibido: {data}")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        websocket_manager.disconnect(websocket)