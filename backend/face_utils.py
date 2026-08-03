"""
Huella facial SIMPLIFICADA para el demo de login con FaceID.

IMPORTANTE — léelo antes de usar esto en algo real:
Esto NO es reconocimiento facial de verdad. No detecta rostros ni compara
rasgos faciales. Lo que hace es promediar las fotos recibidas, reducirlas a
una miniatura de 8x8 en escala de grises y generar un "hash perceptual" de
64 bits (parecido a un aHash de detección de imágenes duplicadas). Dos
fotos parecidas (mismo encuadre, misma persona, misma iluminación) dan un
hash con poca distancia de Hamming entre sí.

Sirve como demo funcional para un proyecto escolar, pero es fácil de
engañar (con otra foto similar en tono/luz alcanza) y sensible a cambios de
iluminación o encuadre. Para algo con seguridad real, esto debería
reemplazarse por una librería de reconocimiento facial de verdad (por
ejemplo `face_recognition`/dlib, mediapipe, o una API en la nube como AWS
Rekognition / Azure Face API).
"""
from io import BytesIO
from typing import Iterable

from PIL import Image

HASH_SIZE = 8  # miniatura de 8x8 -> huella de 64 bits
MATCH_THRESHOLD = 12  # distancia de Hamming máxima (sobre 64) para aceptar el match


def _grayscale_pixels(image_bytes: bytes) -> list[int]:
    img = Image.open(BytesIO(image_bytes)).convert("L").resize((HASH_SIZE, HASH_SIZE))
    return list(img.getdata())


def average_fingerprint(images_bytes: Iterable[bytes]) -> str:
    """Combina varias fotos en una sola huella (string de 64 '0'/'1')."""
    images_bytes = list(images_bytes)
    if not images_bytes:
        raise ValueError("No se recibieron imágenes")

    accum = [0.0] * (HASH_SIZE * HASH_SIZE)
    for raw in images_bytes:
        pixels = _grayscale_pixels(raw)
        for i, value in enumerate(pixels):
            accum[i] += value

    n = len(images_bytes)
    avg = [v / n for v in accum]
    mean = sum(avg) / len(avg)
    return "".join("1" if px > mean else "0" for px in avg)


def hamming_distance(hash_a: str, hash_b: str) -> int:
    if not hash_a or not hash_b or len(hash_a) != len(hash_b):
        return HASH_SIZE * HASH_SIZE
    return sum(a != b for a, b in zip(hash_a, hash_b))
