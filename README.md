# NERO Cafetería — Frontend + Backend integrados

Este proyecto junta:

- **`frontend/`** — los 3 mockups de Stitch (login FaceID, menú, perfil) ya
  convertidos de HTML estático a páginas funcionales conectadas a una API
  real, más una página de registro (`register.html`) y una de pedidos
  (`orders.html`) que no venían en el mockup original pero hacían falta
  para que el flujo completo (crear cuenta → pedir → ver pedidos) funcione.
- **`backend/`** — una API nueva en FastAPI + SQLite, hecha desde cero
  (el repo `menu_cafeteria_9A` no traía backend: era una app móvil Expo,
  ver nota abajo).
- **`mobile-app-expo/`** — copia del repo original `menu_cafeteria_9A`
  (la app Expo/React Native), incluida tal cual por si la siguen usando.

## Por qué existe este README (contexto rápido)

El repo de GitHub que se agregó como "backend" en realidad era una app
**móvil** (Expo) cuya única lógica real es `components/OpenCamera.tsx`:
toma 30 fotos del rostro y las sube a
`http://<ip-local>:8000/upload-dataset/`. Ese servidor nunca existió en el
repo. Por eso este proyecto agrega un backend real en `backend/`, y ese
mismo endpoint (`/upload-dataset/`, con los mismos nombres de campo) está
implementado ahí para que la app móvil pueda seguir usándose sin tocarle
código.

## Cómo correrlo

```bash
cd backend
python -m venv venv
source venv/bin/activate        # en Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload
```

Abre **http://localhost:8000** — redirige automáticamente a
`/app/login.html`. El frontend y la API viven en el mismo proceso
(FastAPI sirve los HTML como estáticos), así que no hay que configurar
CORS ni levantar dos servidores.

La base de datos SQLite (`backend/nero.db`) se crea sola la primera vez
que arrancas el servidor, con el menú ya precargado.

## Flujo para probarlo

1. Entra a `login.html` → "¿No tienes cuenta? Regístrate".
2. En `register.html`, escribe usuario y contraseña, autoriza la cámara:
   toma 5 fotos automáticamente y crea la cuenta.
3. Te manda al menú. Prueba las categorías y agrega productos (aparece un
   contador flotante abajo).
4. Al pagar, se crea el pedido, ganas "Granos" (puntos) y te manda a
   `orders.html` con el historial.
5. En `perfil.html` ves tu usuario y tus Granos, puedes poner una URL de
   avatar, y cerrar sesión.
6. Vuelve a `login.html` y prueba el escáner de FaceID (el círculo con la
   cara): pide permiso de cámara y compara tu rostro contra los usuarios
   registrados.

## Sobre el "FaceID" — léelo antes de confiar en él

`backend/face_utils.py` usa una huella facial **simplificada**: promedia
las fotos, las reduce a 8×8 píxeles en escala de grises y genera un hash
perceptual (parecido a lo que usan los buscadores de imágenes duplicadas).
**No es reconocimiento facial real** — no detecta rasgos ni geometría
facial, y es fácil de confundir con otra foto de iluminación/encuadre
parecidos. Es suficiente para una demo o proyecto escolar, pero si el
proyecto necesita seguridad de verdad, hay que reemplazar
`average_fingerprint`/`hamming_distance` por una librería real
(`face_recognition`/dlib, mediapipe) o una API en la nube (AWS
Rekognition, Azure Face API). Lo dejé bien comentado en el código para
que sea fácil de cambiar.

## Endpoints de la API

| Método | Ruta                     | Descripción                                          |
|--------|--------------------------|-------------------------------------------------------|
| POST   | `/api/auth/register`     | Crea usuario (form-data: username, password, files[]) |
| POST   | `/upload-dataset/`       | Compatibilidad con la app móvil Expo                   |
| POST   | `/api/auth/login-face`   | Login por foto (form-data: files[])                    |
| POST   | `/api/auth/login-password` | Login por usuario/contraseña (JSON)                 |
| POST   | `/api/auth/logout`       | Cierra sesión (requiere `Authorization: Bearer`)       |
| GET    | `/api/menu`              | Lista el menú (opcional `?category=`)                  |
| POST   | `/api/orders`            | Crea un pedido (requiere auth)                          |
| GET    | `/api/orders`            | Historial de pedidos del usuario (requiere auth)        |
| GET    | `/api/profile`           | Perfil del usuario (requiere auth)                      |
| PUT    | `/api/profile`           | Actualiza avatar_url (requiere auth)                    |

## Qué falta / próximos pasos sugeridos

- "Métodos de Pago" y "Configuración" en el perfil son botones visuales
  sin funcionalidad todavía (muestran "Próximamente").
- No hay panel de administración para editar el menú — se edita
  directamente en `backend/db.py` (la lista `seed`) o por SQL.
- Si van a desplegarlo en un teléfono real en la misma red, reemplacen
  `http://10.10.2.154:8000` en `mobile-app-expo/components/OpenCamera.tsx`
  por la IP real de la máquina donde corra `uvicorn`.
