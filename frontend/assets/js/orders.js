requireAuth();

const ordersList = document.getElementById('ordersList');

function money(n) {
  return Number(n).toFixed(2);
}

function renderOrder(order) {
  const itemsHtml = order.items
    .map((i) => `<li class="flex justify-between"><span>${i.qty}× ${i.name}</span><span>$${money(i.price * i.qty)}</span></li>`)
    .join('');

  return `
    <article class="bg-surface-container-lowest rounded-xl p-md ambient-shadow">
      <div class="flex justify-between items-center mb-sm">
        <span class="font-headline-sm text-headline-sm text-primary">Pedido #${order.id}</span>
        <span class="font-body-sm text-body-sm text-on-surface-variant">${order.created_at}</span>
      </div>
      <ul class="font-body-sm text-body-sm text-on-surface-variant flex flex-col gap-xs mb-sm">${itemsHtml}</ul>
      <div class="flex justify-between font-body-md text-body-md font-semibold text-primary border-t border-surface-variant pt-sm">
        <span>Total</span>
        <span>$${money(order.total)}</span>
      </div>
    </article>
  `;
}

async function loadOrders() {
  try {
    const orders = await apiFetch('/api/orders');
    if (!orders || orders.length === 0) {
      ordersList.innerHTML = `<p class="font-body-sm text-on-surface-variant">Todavía no tienes pedidos. ¡Ve al menú y pide algo!</p>`;
      return;
    }
    ordersList.innerHTML = orders.map(renderOrder).join('');
  } catch (err) {
    ordersList.innerHTML = `<p class="font-body-sm text-error">${err.message}</p>`;
  }
}

loadOrders();
