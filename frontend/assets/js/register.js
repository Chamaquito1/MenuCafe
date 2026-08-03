if (getToken()) {
  window.location.href = 'menu.html';
}

const accountForm = document.getElementById('accountForm');
const regVideo = document.getElementById('regVideo');
const submitBtn = document.getElementById('submitBtn');
const statusText = document.getElementById('statusText');
const captureStatus = document.getElementById('captureStatus');

let cameraStream = null;
const PHOTOS_NEEDED = 5;

async function initCamera() {
  try {
    cameraStream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'user' } });
    regVideo.srcObject = cameraStream;
  } catch (err) {
    captureStatus.textContent = 'No pudimos acceder a la cámara. Revisa los permisos del navegador.';
  }
}
initCamera();

async function captureBatch() {
  const blobs = [];
  for (let i = 1; i <= PHOTOS_NEEDED; i++) {
    captureStatus.textContent = `Capturando foto ${i} de ${PHOTOS_NEEDED}…`;
    const blob = await captureFrameAsBlob(regVideo);
    blobs.push(blob);
    await new Promise((resolve) => setTimeout(resolve, 350));
  }
  return blobs;
}

accountForm.addEventListener('submit', async (e) => {
  e.preventDefault();
  const username = document.getElementById('regUsername').value.trim();
  const password = document.getElementById('regPassword').value;
  if (!username || !password) return;

  if (!cameraStream) {
    captureStatus.textContent = 'Necesitamos acceso a la cámara para continuar.';
    return;
  }

  submitBtn.disabled = true;
  try {
    const photos = await captureBatch();
    captureStatus.textContent = 'Subiendo tus datos…';

    const formData = new FormData();
    formData.append('username', username);
    formData.append('password', password);
    photos.forEach((blob, idx) => formData.append('files', blob, `reg_${idx}.jpg`));

    const res = await fetch('/api/auth/register', { method: 'POST', body: formData });
    const data = await res.json().catch(() => ({}));

    if (!res.ok) {
      throw new Error(data.detail || 'No se pudo completar el registro');
    }

    setSession(data.token, data.username);
    stopStream(cameraStream);
    statusText.textContent = '¡Cuenta creada! Entrando…';
    captureStatus.textContent = '';
    setTimeout(() => (window.location.href = 'menu.html'), 600);
  } catch (err) {
    captureStatus.textContent = err.message;
    submitBtn.disabled = false;
  }
});
