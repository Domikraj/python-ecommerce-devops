const money = value => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(value);
let products = [];
const cart = {};

async function loadProducts() {
  const grid = document.getElementById('product-grid');
  try {
    const response = await fetch('/api/products');
    if (!response.ok) throw new Error('API returned ' + response.status);
    products = await response.json();
    document.getElementById('product-count').textContent = `${products.length} items`;
    grid.innerHTML = products.map((p, index) => `
      <article class="product-card">
        <div class="product-art art-${index % 4}"><span>${p.emoji}</span><small>${p.category}</small></div>
        <div class="product-info"><h3>${escapeHtml(p.name)}</h3><p>${escapeHtml(p.description)}</p>
          <div class="product-bottom"><strong>${money(p.price)}</strong>
            <button type="button" onclick="changeQty('${p.id}', 1)">Add to cart</button></div>
        </div>
      </article>`).join('');
  } catch (error) {
    grid.innerHTML = '';
    const notice = document.getElementById('load-error');
    notice.hidden = false;
    notice.textContent = 'Unable to load products. Check backend and database: ' + error.message;
  }
}

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, char => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));
}

function changeQty(id, delta) {
  cart[id] = Math.max(0, Math.min(99, (cart[id] || 0) + delta));
  if (cart[id] === 0) delete cart[id];
  renderCart();
}

function renderCart() {
  const selected = products.filter(p => cart[p.id]).map(p => ({...p, quantity: cart[p.id]}));
  const count = selected.reduce((sum, p) => sum + p.quantity, 0);
  const total = selected.reduce((sum, p) => sum + p.price * p.quantity, 0);
  document.getElementById('cart-count').textContent = count;
  document.getElementById('place-order').disabled = selected.length === 0;
  document.getElementById('place-order').textContent = `Place demo order · ${money(total)}`;
  const target = document.getElementById('cart-items');
  if (!selected.length) {
    target.innerHTML = '<p class="muted">Your cart is empty. Add a product to get started.</p>';
    return;
  }
  target.innerHTML = selected.map(p => `
    <div class="cart-row"><div><b>${escapeHtml(p.name)}</b><small>${money(p.price)} each</small></div>
      <div class="qty"><button type="button" aria-label="Decrease" onclick="changeQty('${p.id}',-1)">−</button><b>${p.quantity}</b><button type="button" aria-label="Increase" onclick="changeQty('${p.id}',1)">+</button></div>
      <strong>${money(p.price * p.quantity)}</strong></div>`).join('') +
      `<div class="total-row"><span>Total</span><strong>${money(total)}</strong></div>`;
}

document.getElementById('checkout').addEventListener('submit', async event => {
  event.preventDefault();
  const selected = products.filter(p => cart[p.id]).map(p => ({product_id: p.id, quantity: cart[p.id]}));
  const message = document.getElementById('order-message');
  message.hidden = false;
  message.textContent = 'Submitting order…';
  try {
    const response = await fetch('/api/orders', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({
        customer: {
          name: document.getElementById('customer-name').value,
          email: document.getElementById('customer-email').value
        },
        items: selected
      })
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.error || 'Order failed');
    message.textContent = `Order placed! Demo order ID: ${data.order_id}. Total: ${money(data.total)}.`;
    Object.keys(cart).forEach(key => delete cart[key]);
    document.getElementById('checkout').reset();
    renderCart();
  } catch (error) {
    message.textContent = error.message;
  }
});

loadProducts();
