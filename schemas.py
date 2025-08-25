from pydantic import BaseModel
from fastapi import UploadFile
from typing import List, Optional
from datetime import date, datetime, time

# Vehiculo Schemas
class VehiculoBase(BaseModel):
    placa: str
    modelo: str
    marca: str
    color: str
    codigo: str

class VehiculoCreate(VehiculoBase):
    pass

class Vehiculo(VehiculoBase):
    id_vehiculo: int

    class Config:
        from_attributes = True

# Ruta Schemas
class RutaBase(BaseModel):
    nombre_ruta: str
    frecuencia_recoleccion: str
    hora_inicio: time
    hora_fin: time

class RutaCreate(RutaBase):
    pass

class Ruta(RutaBase):
    id_ruta: int

    class Config:
        from_attributes = True

# Recoleccion Schemas
class RecoleccionBase(BaseModel):
    id_ruta: int
    id_vehiculo: int
    km_inicial: Optional[int] = None
    km_final: Optional[int] = None
    tonelaje_total: Optional[float] = None
    id_registrador: int
    fecha_recoleccion: Optional[date] = None

class RecoleccionCreate(RecoleccionBase):
    pass


class Recoleccion(RecoleccionBase):
    id_recoleccion: int
    ruta: Ruta
    vehiculo: Vehiculo


    class Config:
        from_attributes = True

# Viaje Schemas
class ViajeBase(BaseModel):
    id_recoleccion: int
    tonelaje_viaje: Optional[float] = None
    numero_viaje: int
    foto_entrada: bytes 
    foto_salida: bytes 
    tonelaje_entrada: Optional[float] = None
    tonelaje_salida: Optional[float] = None

class ViajeCreate(ViajeBase):
    pass

class Viaje(ViajeBase):
    id_viaje: int
    recoleccion: Recoleccion
    

    class Config:
        from_attributes = True

# Registro Schemas
class RegistroBase(BaseModel):
    id_viaje: int
    contenedor_id: int
    fecha_registro: Optional[date] = None
    hora_registro: Optional[time] = None
    porcentaje: int

class RegistroCreate(RegistroBase):
    id_viaje: int
    contenedor_id: int
    porcentaje: int

class Registro(RegistroBase):
    id_registro: int
    viaje: Viaje

    class Config:
        from_attributes = True

# Agrupa Schemas
class AgrupaBase(BaseModel):
    id_contenedor: int
    id_ruta: int
    orden: int

class AgrupaCreate(AgrupaBase):
    pass

class Agrupa(AgrupaBase):
    ruta: Ruta
    contenedor: 'Contenedor'

    class Config:
        from_attributes = True

# Contenedor Schemas
class ContenedorBase(BaseModel):
    principal: Optional[str] = None
    transversal: Optional[str] = None
    sector: Optional[str] = None
    estado: Optional[str] = "Disponible"
    num_contenedor: int

class ContenedorCreate(ContenedorBase):
    pass

class Contenedor(ContenedorBase):
    id_contenedor: int

    class Config:
        from_attributes = True

# ContenedorNovedad Schemas
class ContenedorNovedadBase(BaseModel):
    id_novedad: int
    id_contenedor: int
    encargado: Optional[str] = None
    foto_novedad: Optional[bytes] = None
    foto_solucion: Optional[bytes] = None
    solucion: Optional[str] = None
    solventado: Optional[bool] = False
    fecha_solucion: Optional[date] = None
    hora_solucion: Optional[time] = None
    fecha_novedad: Optional[date] = None
    hora_novedad: Optional[time] = None
    estado_novedad: Optional[str] = None
    id_recoleccion: int

class ContenedorNovedadCreate(BaseModel):
    id_novedad: int
    foto_novedad: UploadFile
    id_recoleccion: int

class ContenedorNovedadSolucionar(BaseModel):
    fecha_solucion: date
    hora_solucion: time
    solucion: str


class ContenedorNovedad(ContenedorNovedadBase):
    id_contenedor_novedad: int
    contenedor: Contenedor
    novedad: 'Novedad'

    class Config:
        from_attributes = True

# Novedad Schemas
class NovedadBase(BaseModel):
    nombre_novedad: str
    descripcion_novedad: Optional[str] = None

class NovedadCreate(NovedadBase):
    pass

class Novedad(NovedadBase):
    id_novedad: int

    class Config:
        from_attributes = True

# RepuestoNovedad Schemas
class RepuestoNovedadBase(BaseModel):
    id_repuesto: int
    id_contenedor_novedad: int
    cantidad: int

class RepuestoNovedadCreate(RepuestoNovedadBase):
    pass

class RepuestoNovedad(RepuestoNovedadBase):
    id_repuesto_novedad: int
    contenedor_novedad: ContenedorNovedad
    repuesto: 'Repuesto'

    class Config:
        from_attributes = True

# Repuesto Schemas
class RepuestoBase(BaseModel):
    nombre_repuesto: str
    descripcion_repuesto: Optional[str] = None

class RepuestoCreate(RepuestoBase):
    pass

class Repuesto(RepuestoBase):
    id_repuesto: int

    class Config:
        from_attributes = True

# User Schemas
class UserBase(BaseModel):
    email: str
    telefono: str
    nombre_usuario: str
    apellido_usuario: str
    cedula: str
    rol: str
    disable: bool = False

class UserCreate(UserBase):
    hashed_password: str

class User(UserBase):
    id_user: int

    class Config:
        from_attributes = True


class UpsertRegistroRequest(BaseModel):
    id_viaje: int
    contenedor_id: int
    porcentaje: int
    novedades: List[ContenedorNovedadCreate]