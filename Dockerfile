# Usar la imagen oficial de Python
FROM python:3.11.3-slim

# Desactivar la verificación de versiones de pip y establecer algunas configuraciones
ENV PIP_DISABLE_PIP_VERSION_CHECK=1
ENV PYTHONUNBUFFERED=1

# Instalar locales, zona horaria y generar la configuración regional 'es_ES.UTF-8'
RUN apt-get update && apt-get install -y locales tzdata && \
    echo "es_ES.UTF-8 UTF-8" > /etc/locale.gen && \
    locale-gen es_ES.UTF-8 && \
    ln -sf /usr/share/zoneinfo/America/Guayaquil /etc/localtime && \
    dpkg-reconfigure -f noninteractive tzdata

# Establecer la configuración regional por defecto a 'es_ES.UTF-8'
ENV LANG es_ES.UTF-8
ENV LANGUAGE es_ES:es
ENV LC_ALL es_ES.UTF-8

# Establecer el directorio de trabajo en /app
WORKDIR /app

# Copiar el archivo de requisitos
COPY requirements.txt .

# Instalar las dependencias
RUN pip install --no-cache-dir -r requirements.txt

# Copiar el resto del código de la aplicación
COPY . .

# Exponer el puerto en el que se ejecutará la aplicación
EXPOSE 8000

# Definir el comando para ejecutar la aplicación
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
