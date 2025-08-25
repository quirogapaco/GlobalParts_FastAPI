from sqlalchemy import Column, Integer, String, ForeignKey, Time, DateTime, LargeBinary, Float
from sqlalchemy.types import Boolean,TypeDecorator
from database.database import Base
from sqlalchemy.orm import relationship

#Clase Vheiculo
class VehiculoModel(Base):
    __tablename__ = 'vehiculo'

    id_vehiculo = Column(Integer, primary_key=True, autoincrement=True, nullable=False)
    placa = Column(String(10), index=True, unique=True, nullable=False)
    modelo = Column(String(50), nullable=False)
    marca = Column(String(25), nullable=False)
    color = Column(String(15), nullable=False)
    codigo = Column(String(10), nullable=False)
    estado = Column(String(20), default='disponible')

    recolecciones = relationship("RecoleccionModel", back_populates="vehiculo")


#Clase Recoleccion
class RecoleccionModel(Base):
    __tablename__ = 'recoleccion'

    id_recoleccion = Column(Integer, primary_key=True, autoincrement=True)
    
    id_ruta = Column(Integer, ForeignKey('ruta.id_ruta'), nullable=False)
    id_vehiculo = Column(Integer, ForeignKey('vehiculo.id_vehiculo'), nullable=False)
    
    km_inicial = Column(Integer)
    km_final = Column(Integer)
    tonelaje_total = Column(Float)
    id_registrador = Column(Integer, nullable=False)
    fecha_recoleccion = Column(DateTime)

    ruta = relationship("RutaModel", back_populates="recolecciones")
    vehiculo = relationship("VehiculoModel", back_populates="recolecciones")
    viajes = relationship("ViajeModel", back_populates="recoleccion")

#Clase Viaje
class ViajeModel(Base):
    __tablename__ ='viaje'

    id_viaje = Column(Integer, primary_key=True, index=True)
    id_recoleccion = Column(Integer, ForeignKey("recoleccion.id_recoleccion"))
    tonelaje_viaje = Column(Float)
    numero_viaje = Column(Integer, nullable=False)
    foto_entrada = Column(LargeBinary)
    foto_salida = Column(LargeBinary)
    tonelaje_entrada = Column(Float)
    tonelaje_salida = Column(Float)

    recoleccion = relationship("RecoleccionModel", back_populates="viajes")
    registros = relationship("RegistroModel", back_populates="viaje")



#Clase Registro
class RegistroModel(Base):
    __tablename__ ='registro'

    id_registro = Column(Integer, primary_key=True, index=True)
    id_viaje = Column(Integer, ForeignKey("viaje.id_viaje"))
    contenedor_id = Column(Integer, nullable=False)
    fecha_registro = Column(DateTime)
    hora_registro = Column(Time)
    porcentaje = Column(Integer, nullable=False)
    
    
    viaje = relationship("ViajeModel", back_populates="registros")



#Clase Ruta
class RutaModel(Base):
    __tablename__ = 'ruta'

    id_ruta = Column(Integer, primary_key=True, autoincrement=True)
    nombre_ruta = Column(String(10), nullable=False)
    frecuencia_recoleccion = Column(String(50), nullable=False)
    hora_inicio = Column(Time, nullable=False)
    hora_fin = Column(Time, nullable=False)

    recolecciones = relationship("RecoleccionModel", back_populates="ruta")
    agrupaciones = relationship("AgrupaModel", back_populates="ruta")


#Clase Agrupa
class AgrupaModel(Base):
    __tablename__ = 'agrupa'

    id_contenedor = Column(Integer, ForeignKey('contenedor.id_contenedor'), primary_key=True, nullable=False)
    id_ruta = Column(Integer, ForeignKey('ruta.id_ruta'), primary_key=True, nullable=False)
    orden = Column(Integer, nullable=False)

    ruta = relationship("RutaModel", back_populates="agrupaciones")
    contenedor = relationship("ContenedorModel", back_populates="agrupaciones")



#Clase Contenedor
class ContenedorModel(Base):
    __tablename__ = 'contenedor'

    id_contenedor = Column(Integer, primary_key=True, autoincrement=True)
    principal = Column(String(100))
    transversal = Column(String(100))
    sector = Column(String(100))
    estado = Column(String(50), default='Disponible')
    num_contenedor = Column(Integer, nullable=False)

    agrupaciones = relationship("AgrupaModel", back_populates="contenedor")
    contenedor_novedades = relationship("Contenedor_NovedadModel", back_populates="contenedor")

    



#Clase Contenedor_novedad
class Contenedor_NovedadModel(Base):
    __tablename__  = 'contenedor_novedad'

    id_contenedor_novedad = Column(Integer, primary_key=True, autoincrement=True)
    id_novedad = Column(Integer, ForeignKey('novedad.id_novedad'))
    id_contenedor = Column(Integer, ForeignKey('contenedor.id_contenedor'))
    encargado = Column(String(70))
    foto_novedad = Column(LargeBinary)
    foto_solucion = Column(LargeBinary)
    solucion = Column(String(500))
    solventado = Column(Boolean, default=False)
    fecha_solucion = Column(DateTime)
    hora_solucion = Column(Time)
    fecha_novedad = Column(DateTime)
    hora_novedad = Column(Time)
    estado_novedad = Column(String(15))
    id_recoleccion = Column(Integer, nullable=False)


    contenedor = relationship("ContenedorModel", back_populates="contenedor_novedades")
    novedad = relationship("NovedadModel", back_populates="contenedor_novedades")
    repuesto_novedades = relationship("Repuesto_NovedadModel", back_populates="contenedor_novedad")


#Clase Novedad
class NovedadModel(Base):
    __tablename__  = 'novedad'

    id_novedad = Column(Integer, primary_key=True, autoincrement=True)
    nombre_novedad = Column(String(50), nullable=False)
    descripcion_novedad = Column(String(200))

    contenedor_novedades = relationship("Contenedor_NovedadModel", back_populates="novedad")


#Clase respuesto novedad
class Repuesto_NovedadModel(Base):
    __tablename__ = 'repuesto_novedad'

    id_repuesto_novedad = Column(Integer, primary_key=True, autoincrement=True)
    id_repuesto = Column(Integer, ForeignKey('repuesto.id_repuesto'))
    id_contenedor_novedad = Column(Integer, ForeignKey('contenedor_novedad.id_contenedor_novedad'))
    cantidad = Column(Integer, nullable=False)

    contenedor_novedad = relationship("Contenedor_NovedadModel", back_populates="repuesto_novedades")
    repuesto = relationship("RepuestoModel", back_populates="repuesto_novedades")


#Clase Repuestos
class RepuestoModel(Base):
    __tablename__ = 'repuesto'

    id_repuesto = Column(Integer, primary_key=True, autoincrement=True)
    nombre_repuesto = Column(String(100), nullable=False)
    descripcion_repuesto = Column(String(100))

    repuesto_novedades = relationship("Repuesto_NovedadModel", back_populates="repuesto")



#cLase User
class UserModel(Base):
    __tablename__ = 'user'

    id_user = Column(Integer, primary_key=True, index=True)
    email = Column(String(50), unique=True, index=True)
    hashed_password = Column(String(70))
    telefono = Column(String(10), nullable=False)
    nombre_usuario = Column(String(50))
    apellido_usuario = Column(String(50))
    cedula = Column(String(10), nullable=False)
    rol = Column(String(15), nullable=False)
    disable = Column(Boolean, default=False)