requireAuth();

const profileUsername = document.getElementById('profileUsername');
const profileGranos = document.getElementById('profileGranos');
const avatarImg = document.getElementById('avatarImg');
const avatarFallback = document.getElementById('avatarFallback');
const editAvatarBtn = document.getElementById('editAvatarBtn');
const avatarForm = document.getElementById('avatarForm');
const avatarUrlInput = document.getElementById('avatarUrlInput');
const logoutBtn = document.getElementById('logoutBtn');

function paintAvatar(url) {
  if (url) {
    avatarImg.src = url;
    avatarImg.classList.remove('hidden');
    avatarFallback.classList.add('hidden');
  } else {
    avatarImg.classList.add('hidden');
    avatarFallback.classList.remove('hidden');
  }
}

async function loadProfile() {
  try {
    const profile = await apiFetch('/api/profile');
    if (!profile) return;
    profileUsername.textContent = profile.username;
    profileGranos.textContent = `${profile.granos} Granos`;
    paintAvatar(profile.avatar_url);
  } catch (err) {
    profileUsername.textContent = 'Error al cargar perfil';
  }
}

editAvatarBtn.addEventListener('click', () => {
  avatarForm.classList.toggle('hidden');
});

avatarForm.addEventListener('submit', async (e) => {
  e.preventDefault();
  const url = avatarUrlInput.value.trim();
  try {
    await apiFetch('/api/profile', {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ avatar_url: url }),
    });
    paintAvatar(url);
    avatarForm.classList.add('hidden');
  } catch (err) {
    alert(err.message);
  }
});

document.querySelectorAll('[data-soon]').forEach((btn) => {
  btn.addEventListener('click', () => alert('Próximamente 🙂'));
});

logoutBtn.addEventListener('click', async () => {
  try {
    await apiFetch('/api/auth/logout', { method: 'POST' });
  } catch (err) {
    // Aunque falle en el servidor, igual cerramos sesión localmente.
  }
  clearSession();
  window.location.href = 'login.html';
});

loadProfile();
