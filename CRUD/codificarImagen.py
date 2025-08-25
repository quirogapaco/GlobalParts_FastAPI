import base64
import zlib

#Codificar imagenes a base64
def convertir_imagen_a_base64(imagen_bytes):
    decompressed_image = zlib.decompress(imagen_bytes)
    imagen_base64 = base64.b64encode(decompressed_image).decode('utf-8')
    return imagen_base64

def converir_imagenBinario_a_Base64(imagen_bytes):
    imagen_base64 = base64.b64encode(imagen_bytes).decode('utf-8')
    return imagen_base64