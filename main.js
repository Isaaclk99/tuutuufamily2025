// main.js
let cart = JSON.parse(localStorage.getItem('cart')) || [];
let serviceRequests = JSON.parse(localStorage.getItem('serviceRequests')) || [];
let orders = JSON.parse(localStorage.getItem('orders')) || [];

// Cart Functions
function addToCart(productId, productName, price, image = '') {
    const existingItem = cart.find(item => item.id === productId);
    if (existingItem) {
        existingItem.quantity += 1;
    } else {
        cart.push({ 
            id: productId, 
            name: productName, 
            price: price, 
            quantity: 1,
            image: image
        });
    }
    localStorage.setItem('cart', JSON.stringify(cart));
    updateCartCount();
    alert('Product added to cart!');
}

function updateCartCount() {
    const cartCount = cart.reduce((total, item) => total + item.quantity, 0);
    const cartElement = document.querySelector('.cart-count');
    if (cartElement) {
        cartElement.textContent = `(${cartCount})`;
    }
}

function removeFromCart(productId) {
    cart = cart.filter(item => item.id !== productId);
    localStorage.setItem('cart', JSON.stringify(cart));
    updateCartCount();
    displayCart();
}

// Display Cart
function displayCart() {
    const cartContainer = document.getElementById('cartContainer');
    if (!cartContainer) return;

    if (cart.length === 0) {
        cartContainer.innerHTML = '<p>Your cart is empty</p>';
        return;
    }

    let total = 0;
    cartContainer.innerHTML = cart.map(item => {
        const itemTotal = item.price * item.quantity;
        total += itemTotal;
        return `
            <div class="cart-item">
                <h4>${item.name}</h4>
                <p>Price: $${item.price}</p>
                <p>Quantity: ${item.quantity}</p>
                <p>Total: $${itemTotal}</p>
                <button onclick="removeFromCart('${item.id}')">Remove</button>
            </div>
        `;
    }).join('') + `<div class="cart-total"><h3>Total: $${total}</h3></div>`;
}

// Checkout Function
function checkout() {
    if (cart.length === 0) {
        alert('Your cart is empty!');
        return;
    }

    const order = {
        id: Date.now(),
        items: [...cart],
        total: cart.reduce((sum, item) => sum + (item.price * item.quantity), 0),
        status: 'Pending',
        date: new Date().toLocaleDateString()
    };

    orders.push(order);
    localStorage.setItem('orders', JSON.stringify(orders));
    
    // Clear cart
    cart = [];
    localStorage.setItem('cart', JSON.stringify(cart));
    updateCartCount();
    displayCart();
    
    alert('Order placed successfully!');
    displayOrders();
}

// Service Request Functions
function submitServiceRequest(event) {
    event.preventDefault();
    
    const formData = new FormData(event.target);
    const request = {
        id: Date.now(),
        customer_name: formData.get('customer_name'),
        email: formData.get('email'),
        phone: formData.get('phone'),
        service_type: formData.get('service_type'),
        details: formData.get('details'),
        status: 'Pending',
        date: new Date().toLocaleDateString()
    };

    serviceRequests.push(request);
    localStorage.setItem('serviceRequests', JSON.stringify(serviceRequests));
    
    alert('Service request submitted successfully!');
    event.target.reset();
    displayServiceRequests();
}

// Display Orders and Service Requests
function displayOrders() {
    const ordersContainer = document.getElementById('ordersContainer');
    if (!ordersContainer) return;

    if (orders.length === 0) {
        ordersContainer.innerHTML = '<p>No orders found</p>';
        return;
    }

    ordersContainer.innerHTML = orders.map(order => `
        <div class="order-item">
            <h4>Order #${order.id}</h4>
            <p>Date: ${order.date}</p>
            <p>Status: ${order.status}</p>
            <p>Total: $${order.total}</p>
            <div class="order-items">
                ${order.items.map(item => `
                    <div class="order-product">
                        ${item.name} - $${item.price} x ${item.quantity}
                    </div>
                `).join('')}
            </div>
        </div>
    `).join('');
}

function displayServiceRequests() {
    const requestsContainer = document.getElementById('serviceRequestsContainer');
    if (!requestsContainer) return;

    if (serviceRequests.length === 0) {
        requestsContainer.innerHTML = '<p>No service requests found</p>';
        return;
    }

    requestsContainer.innerHTML = serviceRequests.map(request => `
        <div class="service-request">
            <h4>Request #${request.id}</h4>
            <p>Customer: ${request.customer_name}</p>
            <p>Service: ${request.service_type}</p>
            <p>Status: ${request.status}</p>
            <p>Date: ${request.date}</p>
        </div>
    `).join('');
}

// Initialize when page loads
document.addEventListener('DOMContentLoaded', function() {
    updateCartCount();
    displayCart();
    displayOrders();
    displayServiceRequests();
});