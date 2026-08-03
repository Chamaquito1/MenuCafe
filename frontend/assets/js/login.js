// Si ya hay sesión activa, saltar directo al menú.
if (getToken()) {
  window.location.href = 'menu.html';
}

const scannerContainer = document.getElementById('scannerContainer');
const scannerVideo = document.getElementById('scannerVideo');
const scannerIcon = document.getElementById('scannerIcon');
const statusTitle = document.getElementById('statusTitle');
const statusSubtitle = document.getElementById('statusSubtitle');
const passwordForm = document.getElementById('passwordForm');
const togglePasswordLink = document.getElementById('togglePasswordLink');
const togglePasswordLabel = document.getElementById('togglePasswordLabel');

let cameraStream = null;
let isScanning = false;

function setIcon(name, colorClass) {
  scannerIcon.innerText = name;
  scannerIcon.className =
    'material-symbols-outlined text-[64px] transition-colors duration-300 ' + colorClass;
}

function resetScanner() {
  scannerContainer.classList.remove('scanning-active');
  scannerVideo.classList.add('hidden');
  setIcon('face', 'text-primary');
  statusTitle.textContent = 'Inicia sesión con FaceID';
  statusSubtitle.textContent = 'Posiciona tu rostro en el marco para continuar.';
  isScanning = false;
  stopStream(cameraStream);
  cameraStream = null;
}

async function startFaceLogin() {
  if (isScanning) return;
  isScanning = true;

  try {
    cameraStream = await navigator.mediaDevices.getUserMedia({
      video: { facingMode: 'user' },
    });
    scannerVideo.srcObject = cameraStream;
    scannerVideo.classList.remove('hidden');
    scannerContainer.classList.add('scanning-active');
    setIcon('face_retouching_natural', 'text-primary-container');
    statusTitle.textContent = 'Escaneando…';
    statusSubtitle.textContent = 'Mantén el rostro dentro del marco.';

    // Le damos un momento a la cámara para enfocar antes de capturar.
    await new Promise((resolve) => setTimeout(resolve, 1800));

    const blob = await captureFrameAsBlob(scannerVideo);
    const formData = new FormData();
    formData.append('files', blob, 'login.jpg');

    const res = await fetch('/api/auth/login-face', { method: 'POST', body: formData });
    const data = await res.json().catch(() => ({}));

    if (res.ok) {
      setIcon('check_circle', 'text-primary');
      statusTitle.textContent = `¡Hola, ${data.username}!`;
      statusSubtitle.textContent = 'Rostro reconocido. Entrando…';
      setSession(data.token, data.username);
      stopStream(cameraStream);
      setTimeout(() => (window.location.href = 'menu.html'), 700);
      return;
    }

    setIcon('error', 'text-error');
    statusTitle.textContent = 'No te reconocimos';
    statusSubtitle.textContent =
      data.detail || 'Intenta de nuevo o entra con tu contraseña.';
    setTimeout(resetScanner, 1800);
  } catch (err) {
    setIcon('videocam_off', 'text-error');
    statusTitle.textContent = 'No hay acceso a la cámara';
    statusSubtitle.textContent =
      'Revisa los permisos del navegador o entra con tu contraseña.';
    setTimeout(resetScanner, 2200);
  }
}

scannerContainer.addEventListener('click', startFaceLogin);

togglePasswordLink.addEventListener('click', () => {
  const willShow = passwordForm.classList.contains('hidden');
  passwordForm.classList.toggle('hidden');
  togglePasswordLabel.textContent = willShow
    ? 'Usar FaceID en su lugar'
    : 'Entrar con contraseña';
  if (willShow) resetScanner();
});

passwordForm.addEventListener('submit', async (e) => {
  e.preventDefault();
  const username = document.getElementById('loginUsername').value.trim();
  const password = document.getElementById('loginPassword').value;
  if (!username || !password) return;

  try {
    const data = await apiFetch('/api/auth/login-password', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password }),
    });
    if (data) {
      setSession(data.token, data.username);
      window.location.href = 'menu.html';
    }
  } catch (err) {
    statusSubtitle.textContent = err.message;
  }
});
