# GlobalParts_FastAPI
## INSTALACION
## Requerimientos
- Visual Studio Code
- Docker
## INSTALACION PARA CREACION DE BASE DE DATOS DOCKER

1. Entra a cmd o una terminal
2. Ejecuta `docker pull mysql`
3. Ejecuta `docker run --name GlobalPartsDB -p 3306:3306 -e MYSQL_ROOT_PASSWORD=12345 -d mysql`
4. Accede al contenedor ejecutando `docker exec -it GlobalPartsDB bash`
5. Crea la base de datos ejecutando `create database GlobalPartsDB`

## INSTALACION PARA USO DEL BACKEND

1. Clona el repositorio
2. Crear un entorno virtual ejecutando en la terminal del la carpeta donde se alla el proyecto `python -m venv venv`
3. Entra al entorno virtual ejecutando `venv/Scripts/active`
4. Instala las depedencias, para ello ejecuta `pip install -r requirements.txt`
5. Crea un archivo `.env` el cual contengan las variables de entorno necesarias
6. Ejecuta el proyecto con el siguiente comando `uvicorn main:app --reload`

## Autor
Global Parts Developers
