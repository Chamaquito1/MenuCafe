// Helper compartido por todas las páginas: llamadas a la API y sesión.
// El frontend se sirve desde el mismo origen que el backend (montado en
// /app por FastAPI), así que no hace falta configurar una URL base ni CORS.

function getToken() {
  return localStorage.getItem('nero_token');
}

function getUsername() {
  return localStorage.getItem('nero_username');
}

function setSession(token, username) {
  localStorage.setItem('nero_token', token);
  localStorage.setItem('nero_username', username);
}

function clearSession() {
  localStorage.removeItem('nero_token');
  localStorage.removeItem('nero_username');
}

// Redirige a login.html si no hay sesión. Llamar al inicio de cada
// página protegida (menu, orders, perfil).
function requireAuth() {
  if (!getToken()) {
    window.location.href = 'login.html';
  }
}

// Wrapper de fetch que agrega el token y maneja sesión expirada / errores.
async function apiFetch(path, options = {}) {
  const headers = options.headers || {};
  const token = getToken();
  if (token) headers['Authorization'] = `Bearer ${token}`;

  const res = await fetch(path, { ...options, headers });

  if (res.status === 401) {
    clearSession();
    window.location.href = 'login.html';
    return null;
  }

  let data = {};
  try {
    data = await res.json();
  } catch (e) {
    data = {};
  }

  if (!res.ok) {
    throw new Error(data.detail || 'Ocurrió un error inesperado');
  }
  return data;
}

// Convierte un <video> a un Blob JPEG capturando el frame actual.
function captureFrameAsBlob(videoEl) {
  const canvas = document.createElement('canvas');
  canvas.width = videoEl.videoWidth || 480;
  canvas.height = videoEl.videoHeight || 480;
  const ctx = canvas.getContext('2d');
  ctx.drawImage(videoEl, 0, 0, canvas.width, canvas.height);
  return new Promise((resolve) => {
    canvas.toBlob((blob) => resolve(blob), 'image/jpeg', 0.85);
  });
}

// Detiene todas las pistas de un stream de cámara.
function stopStream(stream) {
  if (!stream) return;
  stream.getTracks().forEach((track) => track.stop());
}
