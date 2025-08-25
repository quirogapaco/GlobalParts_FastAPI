import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from dotenv import load_dotenv
from urllib.parse import quote_plus

# Leer variables de entorno
load_dotenv()

# Codificar la contraseña para manejar caracteres especiales como '@'
DB_NAME = os.getenv('DB_NAME')
DB_HOST = os.getenv('DB_HOST')
DB_DIALECT = os.getenv('DB_DIALECT')
DB_PASSWORD = quote_plus(os.getenv('DB_PASSWORD'))  # Codifica la contraseña
DB_USER = os.getenv('DB_USER')

# Imprimir variables de entorno (opcional, para depuración)
print(DB_NAME, DB_HOST, DB_DIALECT, DB_PASSWORD, DB_USER)

# Construir la URL de conexión con la contraseña codificada
URL_CONNECTION = f"{DB_DIALECT}://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}?connect_timeout=1000"

# Configuración del motor con parámetros de pool de conexiones
engine = create_engine(
    URL_CONNECTION,
    pool_size=10,
    max_overflow=20,
    pool_timeout=30,
)

# Configuración del sessionmaker
localsesion = sessionmaker(autoflush=False, autocommit=False, bind=engine)

# Configuración de la base
Base = declarative_base()

# Dependencia para obtener la sesión de la BD y cerrarla
def get_db():
    db = localsesion()
    try:
        yield db
    finally:
        db.close()
