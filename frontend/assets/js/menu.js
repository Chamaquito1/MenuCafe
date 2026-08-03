requireAuth();

const menuGrid = document.getElementById('menuGrid');
const categoryList = document.getElementById('categoryList');
const cartPill = document.getElementById('cartPill');
const cartButton = document.getElementById('cartButton');
const cartCount = document.getElementById('cartCount');
const cartTotal = document.getElementById('cartTotal');

let allItems = [];
let cart = {}; // { menu_item_id: { item, qty } }

function money(n) {
  return Number(n).toFixed(2);
}

function renderCard(item) {
  const article = document.createElement('article');
  article.className =
    'bg-surface-container-lowest rounded-xl p-sm flex gap-md items-center ambient-shadow transition-transform hover:-translate-y-1 duration-300';

  const thumb = document.createElement('div');
  thumb.className = 'w-24 h-24 rounded-lg overflow-hidden bg-surface relative shrink-0';
  if (item.image_url) {
    thumb.innerHTML = `<img src="${item.image_url}" alt="${item.name}" class="w-full h-full object-cover grayscale"/>`;
  } else {
    thumb.classList.add('placeholder-thumb');
    thumb.innerHTML = `<span class="material-symbols-outlined text-[36px]">coffee</span>`;
  }
  if (item.featured) {
    const badge = document.createElement('div');
    badge.className =
      'absolute top-xs right-xs bg-surface-container-lowest px-xs py-[2px] rounded-full shadow-sm';
    badge.innerHTML = `<span class="font-label-caps text-label-caps text-primary" style="font-size:9px;">TOP</span>`;
    thumb.appendChild(badge);
  }

  const info = document.createElement('div');
  info.className = 'flex-grow';
  info.innerHTML = `
    <h2 class="font-headline-sm text-headline-sm text-primary mb-xs">${item.name}</h2>
    <p class="font-body-sm text-body-sm text-on-surface-variant line-clamp-2 mb-sm">${item.description || ''}</p>
    <div class="flex justify-between items-center">
      <span class="font-body-md text-body-md font-semibold text-primary">$${money(item.price)}</span>
      <button aria-label="Agregar ${item.name}" class="add-btn w-8 h-8 rounded-full bg-primary text-on-primary flex items-center justify-center hover:bg-surface-tint transition-colors active:scale-90">
        <span class="material-symbols-outlined" style="font-size: 20px;">add</span>
      </button>
    </div>
  `;

  article.appendChild(thumb);
  article.appendChild(info);

  info.querySelector('.add-btn').addEventListener('click', () => addToCart(item));
  return article;
}

function renderMenu(items) {
  menuGrid.innerHTML = '';
  if (items.length === 0) {
    menuGrid.innerHTML = `<p class="font-body-sm text-on-surface-variant">No hay productos en esta categoría todavía.</p>`;
    return;
  }
  items.forEach((item) => menuGrid.appendChild(renderCard(item)));
}

function addToCart(item) {
  if (!cart[item.id]) {
    cart[item.id] = { item, qty: 0 };
  }
  cart[item.id].qty += 1;
  updateCartPill();
}

function updateCartPill() {
  const entries = Object.values(cart);
  const count = entries.reduce((sum, e) => sum + e.qty, 0);
  const total = entries.reduce((sum, e) => sum + e.qty * e.item.price, 0);
  cartCount.textContent = count;
  cartTotal.textContent = money(total);
  cartPill.classList.toggle('hidden', count === 0);
}

async function checkout() {
  const items = Object.values(cart).map((e) => ({ menu_item_id: e.item.id, qty: e.qty }));
  if (items.length === 0) return;

  cartButton.disabled = true;
  try {
    const result = await apiFetch('/api/orders', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ items }),
    });
    if (result) {
      cart = {};
      updateCartPill();
      window.location.href = 'orders.html';
    }
  } catch (err) {
    alert(err.message);
  } finally {
    cartButton.disabled = false;
  }
}

cartButton.addEventListener('click', checkout);

categoryList.addEventListener('click', (e) => {
  const btn = e.target.closest('.cat-btn');
  if (!btn) return;
  categoryList.querySelectorAll('.cat-btn').forEach((b) => b.classList.remove('active'));
  btn.classList.add('active');
  const category = btn.dataset.category;
  const filtered = category ? allItems.filter((i) => i.category === category) : allItems;
  renderMenu(filtered);
});

async function loadMenu() {
  try {
    allItems = await apiFetch('/api/menu');
    renderMenu(allItems);
  } catch (err) {
    menuGrid.innerHTML = `<p class="font-body-sm text-error">${err.message}</p>`;
  }
}

loadMenu();
