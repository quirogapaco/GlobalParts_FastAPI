from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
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

class GlobalPartsFacade:
    def __init__(self):
        self.app = FastAPI()
        self.websocket_manager = WebSocketManager()
        self._setup_cors()
        self._setup_routes()
        self._setup_websocket()

    def _setup_cors(self):
        origins = [
            "http://localhost:3000",
            "http://localhost:5173",
            "http://localhost:5174",
            "http://198.244.132.50:5173",
            "http://globalparts.rastreoweb.com:5173",
            "http://globalparts.rastreoweb.com",
        ]
        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=origins,
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    def _setup_routes(self):
        routers = [
            login_router, vehiculos_routes, rutas_routes,
            contenedores_routes, agrupa_routes, importaciones_routes,
            recoleccion_routes, novedades_routes, viajes_routes,
            iniciar_ruta_routes, finalizar_viaje_routes,
            finalizar_ruta_routes, registro_routes,
            dashboard_routes, alertas_routes
        ]
        for router in routers:
            self.app.include_router(router)

        @self.app.get("/")
        def read_root():
            return {"message": "GPM_API"}

    def _setup_websocket(self):
        @self.app.websocket("/ws")
        async def websocket_endpoint(websocket: WebSocket):
            await self.websocket_manager.connect(websocket)
            try:
                while True:
                    data = await websocket.receive_json()
                    print(f"Mensaje recibido: {data}")
            except Exception as e:
                print(f"Error: {e}")
            finally:
                self.websocket_manager.disconnect(websocket)

    def get_app(self):
        return self.app

    def get_websocket_manager(self):
        return self.websocket_manager
