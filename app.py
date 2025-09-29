from flask import Flask, request, jsonify, send_from_directory, render_template
import json
import os
from datetime import datetime
from werkzeug.utils import secure_filename

app = Flask(__name__)

# File paths
REQUESTS_FILE = 'data/service_requests.json'
PRODUCTS_FILE = 'data/products.json'
ORDERS_FILE = 'data/orders.json'
UPLOAD_FOLDER = 'static/images'
os.makedirs('data', exist_ok=True)
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs('templates', exist_ok=True)

# Image upload settings
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# CORS headers for API responses
@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    return response

def init_data():
    """Initialize with sample data using local images"""
    sample_products = [
        {
            "id": 1, "name": "Stainless Steel Pipe 2-inch", "category": "pipes",
            "description": "304 Stainless steel pipe, 2-inch diameter, schedule 40",
            "price": 12.50, "unit": "foot", "stock": 150, 
            "image": "/static/images/pipe1.jpg",
            "specs": {"material": "304 SS", "diameter": "2 inch", "wall_thickness": "0.154 inch"},
            "features": ["Corrosion resistant", "Food grade", "Weldable"]
        },
        {
            "id": 2, "name": "Carbon Steel Pipe 3-inch", "category": "pipes",
            "description": "ASTM A106 carbon steel pipe, 3-inch diameter, schedule 80",
            "price": 8.75, "unit": "foot", "stock": 200, 
            "image": "/static/images/pipe2.jpg",
            "specs": {"material": "A106 Gr B", "diameter": "3 inch", "wall_thickness": "0.216 inch"},
            "features": ["High strength", "Cost effective", "Versatile"]
        },
        {
            "id": 3, "name": "Drilling Machine Industrial", "category": "machines",
            "description": "Heavy-duty pipe drilling machine with precision guides",
            "price": 4500.00, "unit": "unit", "stock": 15, 
            "image": "/static/images/drill-machine.jpg",
            "specs": {"max_capacity": "12 inch", "power": "5HP", "accuracy": "±0.001 inch"},
            "features": ["Industrial grade", "Precision drilling", "Safety features"]
        },
        {
            "id": 4, "name": "Carbide Drill Bit Set", "category": "tools",
            "description": "Professional carbide drill bits for steel pipes",
            "price": 189.99, "unit": "set", "stock": 50, 
            "image": "/static/images/drill-bits.jpg",
            "specs": {"sizes": "1/4\" to 2\"", "material": "Carbide", "shank": "3/8 inch"},
            "features": ["Long lasting", "Precision ground", "Heat resistant"]
        }
    ]

    sample_services = [
        {
            "id": 1, "name": "Precision Pipe Drilling", "category": "drilling",
            "description": "Professional pipe drilling service with precision accuracy",
            "hourly_rate": 85.00, "min_hours": 2, 
            "image": "/static/images/drilling-service.jpg",
            "features": ["Laser guided", "CAD/CAM support", "Quality certification"],
            "materials": ["Stainless Steel", "Carbon Steel", "Aluminum", "Copper"]
        },
        {
            "id": 2, "name": "Pipe Threading Service", "category": "threading", 
            "description": "High-quality pipe threading for perfect connections",
            "hourly_rate": 75.00, "min_hours": 1, 
            "image": "/static/images/threading-service.jpg",
            "features": ["NPT standards", "Precision threads", "Leak testing"],
            "materials": ["Steel", "Brass", "Stainless Steel"]
        }
    ]

    # Create files if they don't exist
    if not os.path.exists(PRODUCTS_FILE):
        with open(PRODUCTS_FILE, 'w') as f:
            json.dump({"products": sample_products, "services": sample_services}, f, indent=2)
    
    if not os.path.exists(REQUESTS_FILE):
        with open(REQUESTS_FILE, 'w') as f:
            json.dump([], f)
    
    if not os.path.exists(ORDERS_FILE):
        with open(ORDERS_FILE, 'w') as f:
            json.dump([], f)

def load_data(filename):
    """Load data from JSON file"""
    try:
        if os.path.exists(filename):
            with open(filename, 'r') as f:
                return json.load(f)
    except Exception as e:
        print(f"Error loading {filename}: {e}")
    return {}

def save_data(filename, data):
    """Save data to JSON file"""
    try:
        with open(filename, 'w') as f:
            json.dump(data, f, indent=2)
    except Exception as e:
        print(f"Error saving {filename}: {e}")

# Create template file if it doesn't exist
def create_template_file():
    template_content = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Tuu Tuu Family Pipe & Tube Wall Drilling Services</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        :root {
            --primary: #2c3e50;
            --secondary: #3498db;
            --accent: #e74c3c;
            --success: #27ae60;
            --warning: #f39c12;
            --light: #ecf0f1;
            --dark: #2c3e50;
        }
        
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #f8f9fa; }
        
        .header { 
            background: linear-gradient(135deg, var(--primary), var(--secondary));
            color: white; padding: 2rem 0; text-align: center;
        }
        
        .nav-tabs { 
            display: flex; background: var(--dark); justify-content: center;
            position: sticky; top: 0; z-index: 100; flex-wrap: wrap;
        }
        .nav-tab { 
            padding: 1rem 2rem; color: white; cursor: pointer; border: none;
            background: none; transition: all 0.3s; font-weight: 500;
        }
        .nav-tab:hover { background: rgba(255,255,255,0.1); }
        .nav-tab.active { background: var(--secondary); }
        
        .container { max-width: 1200px; margin: 0 auto; padding: 2rem; }
        .tab-content { display: none; animation: fadeIn 0.5s; }
        .tab-content.active { display: block; }
        
        .card { 
            background: white; padding: 2rem; margin: 1rem 0; 
            border-radius: 10px; box-shadow: 0 2px 20px rgba(0,0,0,0.1);
        }
        
        .grid { 
            display: grid; gap: 2rem; 
            grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
        }
        
        .grid-2 {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 1rem;
        }
        
        .product-card, .service-card {
            border: 1px solid #e0e0e0; border-radius: 10px; padding: 1.5rem;
            transition: all 0.3s; background: white; overflow: hidden;
        }
        .product-card:hover, .service-card:hover {
            transform: translateY(-5px); box-shadow: 0 5px 25px rgba(0,0,0,0.15);
        }
        
        .product-image {
            width: 100%; height: 200px; border-radius: 8px; margin-bottom: 1rem;
            background: linear-gradient(45deg, #f8f9fa, #e9ecef); display: flex;
            align-items: center; justify-content: center; overflow: hidden;
            position: relative;
        }
        
        .product-image img {
            width: 100%; height: 100%; object-fit: cover; transition: transform 0.3s ease;
        }
        
        .product-card:hover .product-image img {
            transform: scale(1.05);
        }
        
        .product-image .placeholder-icon {
            font-size: 3rem; color: #bdc3c7;
        }
        
        .price { color: var(--accent); font-size: 1.4rem; font-weight: bold; }
        .rating { color: var(--warning); }
        
        .btn {
            padding: 12px 24px; border: none; border-radius: 6px; cursor: pointer;
            font-size: 1rem; transition: all 0.3s; margin: 5px; font-weight: 600;
        }
        .btn-primary { background: var(--secondary); color: white; }
        .btn-success { background: var(--success); color: white; }
        .btn-danger { background: var(--accent); color: white; }
        .btn-outline { background: transparent; border: 2px solid var(--secondary); color: var(--secondary); }
        
        .cart-item { 
            display: flex; justify-content: space-between; align-items: center; 
            padding: 1rem; border-bottom: 1px solid #eee;
        }
        .cart-item-image {
            width: 60px; height: 60px; border-radius: 6px; object-fit: cover;
            margin-right: 1rem;
        }
        .quantity-controls { display: flex; align-items: center; gap: 10px; }
        
        .form-group { margin: 1rem 0; }
        .form-control { 
            width: 100%; padding: 12px; border: 2px solid #ddd; border-radius: 6px;
            font-size: 1rem; transition: border-color 0.3s;
        }
        .form-control:focus { outline: none; border-color: var(--secondary); }
        
        .feature-tag {
            background: var(--light); padding: 4px 8px; border-radius: 4px;
            font-size: 0.8rem; margin: 2px; display: inline-block;
        }
        
        .search-container {
            position: relative;
            margin-bottom: 1rem;
        }
        
        .search-icon {
            position: absolute;
            right: 15px;
            top: 50%;
            transform: translateY(-50%);
            color: #7f8c8d;
        }
        
        .order-card {
            border-left: 4px solid var(--secondary);
            margin-bottom: 1rem;
            padding: 1rem;
            background: white;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        
        .order-status {
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 0.8rem;
            font-weight: bold;
        }
        
        .status-pending { background: #fff3cd; color: #856404; }
        .status-completed { background: #d4edda; color: #155724; }
        .status-in-progress { background: #cce5ff; color: #004085; }
        
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(20px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        .notification {
            position: fixed; top: 20px; right: 20px; padding: 1rem 2rem;
            border-radius: 5px; color: white; z-index: 1000; animation: slideIn 0.3s;
        }
        .notification.success { background: var(--success); }
        .notification.error { background: var(--accent); }
        
        @keyframes slideIn {
            from { transform: translateX(100%); opacity: 0; }
            to { transform: translateX(0); opacity: 1; }
        }
        
        @media (max-width: 768px) {
            .nav-tabs { flex-direction: column; }
            .nav-tab { width: 100%; text-align: center; }
            .grid { grid-template-columns: 1fr; }
            .cart-item { flex-direction: column; align-items: flex-start; gap: 1rem; }
        }
        
        .loading {
            text-align: center;
            padding: 2rem;
            color: #7f8c8d;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1><i class="fas fa-tools"></i> Tuu Tuu Family Pipe & Tube Well Services</h1>
        <p>Professional Pipe Drilling Services & Industrial Supplies</p>
    </div>
    
    <div class="nav-tabs">
        <button class="nav-tab active" onclick="switchTab('home')"><i class="fas fa-home"></i> Home</button>
        <button class="nav-tab" onclick="switchTab('services')"><i class="fas fa-concierge-bell"></i> Drilling Services</button>
        <button class="nav-tab" onclick="switchTab('products')"><i class="fas fa-shopping-cart"></i> Pipe Supplies</button>
        <button class="nav-tab" onclick="switchTab('cart')"><i class="fas fa-shopping-bag"></i> Cart (<span id="cartCount">0</span>)</button>
        <button class="nav-tab" onclick="switchTab('orders')"><i class="fas fa-clipboard-list"></i> My Orders</button>
    </div>
    
    <div class="container">
        <!-- Home Tab -->
        <div id="home" class="tab-content active">
            <div class="card">
                <h2>Welcome to Tuu Tuu Family Pipe & Tube Well Services</h2>
                <p>Your one-stop solution for professional pipe drilling services and industrial pipe supplies.</p>
                
                <div class="grid" style="margin-top: 2rem;">
                    <div class="card">
                        <h3><i class="fas fa-hammer"></i> Drilling Services</h3>
                        <p>Professional pipe drilling, threading, and fabrication services</p>
                        <button class="btn btn-primary" onclick="switchTab('services')">Book Service</button>
                    </div>
                    <div class="card">
                        <h3><i class="fas fa-box-open"></i> Pipe Supplies</h3>
                        <p>High-quality pipes, tools, and drilling equipment</p>
                        <button class="btn btn-primary" onclick="switchTab('products')">Shop Now</button>
                    </div>
                </div>
            </div>
        </div>
        
        <!-- Services Tab -->
        <div id="services" class="tab-content">
            <h2>Professional Drilling Services</h2>
            <div class="card">
                <h3>Book a Service</h3>
                <form id="serviceForm" class="grid-2">
                    <div class="form-group">
                        <label>Service Type</label>
                        <select id="serviceType" class="form-control" required>
                            <option value="">Select Service</option>
                            <option value="precision-drilling">Precision Drilling</option>
                            <option value="threading">Pipe Threading</option>
                            <option value="fabrication">Custom Fabrication</option>
                            <option value="emergency">Emergency Repair</option>
                        </select>
                    </div>
                    <div class="form-group">
                        <label>Pipe Material</label>
                        <select id="pipeMaterial" class="form-control" required>
                            <option value="">Select Material</option>
                            <option value="stainless-steel">Stainless Steel</option>
                            <option value="carbon-steel">Carbon Steel</option>
                            <option value="aluminum">Aluminum</option>
                            <option value="copper">Copper</option>
                        </select>
                    </div>
                    <div class="form-group">
                        <label>Pipe Diameter (inches)</label>
                        <input type="number" id="pipeDiameter" class="form-control" step="0.1" required>
                    </div>
                    <div class="form-group">
                        <label>Estimated Hours</label>
                        <input type="number" id="estimatedHours" class="form-control" min="1" required>
                    </div>
                    <div class="form-group" style="grid-column: 1 / -1;">
                        <label>Project Description</label>
                        <textarea id="projectDescription" class="form-control" rows="4" required></textarea>
                    </div>
                    <div class="form-group">
                        <label>Contact Name</label>
                        <input type="text" id="contactName" class="form-control" required>
                    </div>
                    <div class="form-group">
                        <label>Email</label>
                        <input type="email" id="contactEmail" class="form-control" required>
                    </div>
                    <div class="form-group">
                        <label>Phone</label>
                        <input type="tel" id="contactPhone" class="form-control" required>
                    </div>
                    <div class="form-group" style="grid-column: 1 / -1;">
                        <button type="submit" class="btn btn-success">Submit Service Request</button>
                    </div>
                </form>
            </div>
            
            <h3>Available Services</h3>
            <div id="servicesContainer" class="grid">
                <div class="loading">
                    <i class="fas fa-spinner fa-spin"></i> Loading services...
                </div>
            </div>
        </div>
        
        <!-- Products Tab -->
        <div id="products" class="tab-content">
            <h2>Pipe Supplies & Equipment</h2>
            <div class="card">
                <div class="search-container">
                    <input type="text" id="productSearch" placeholder="Search pipes, tools, equipment..." class="form-control">
                    <i class="fas fa-search search-icon"></i>
                </div>
            </div>
            <div id="productsContainer" class="grid">
                <div class="loading">
                    <i class="fas fa-spinner fa-spin"></i> Loading products...
                </div>
            </div>
        </div>
        
        <!-- Cart Tab -->
        <div id="cart" class="tab-content">
            <h2>Shopping Cart</h2>
            <div id="cartContainer"></div>
            <div class="card">
                <h3>Order Summary</h3>
                <div id="cartSummary"></div>
                <button class="btn btn-success" onclick="checkout()">Proceed to Checkout</button>
            </div>
        </div>
        
        <!-- Orders Tab -->
        <div id="orders" class="tab-content">
            <h2>My Orders & Service Requests</h2>
            <div class="card">
                <h3>Service Requests</h3>
                <div id="serviceRequests">
                    <div class="loading">
                        <i class="fas fa-spinner fa-spin"></i> Loading service requests...
                    </div>
                </div>
            </div>
            <div class="card">
                <h3>Product Orders</h3>
                <div id="productOrders">
                    <div class="loading">
                        <i class="fas fa-spinner fa-spin"></i> Loading product orders...
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script>
        // Global variables
        let products = [];
        let services = [];
        let shoppingCart = JSON.parse(localStorage.getItem('pipeDrillCart')) || [];
        
        // API functions with better error handling
        async function fetchProducts() {
            try {
                const response = await fetch('/api/products');
                if (!response.ok) {
                    throw new Error(`HTTP error! status: ${response.status}`);
                }
                const data = await response.json();
                if (data.success) {
                    products = data.products;
                    return products;
                } else {
                    throw new Error(data.error || 'Failed to fetch products');
                }
            } catch (error) {
                console.error('Error fetching products:', error);
                showNotification('Error loading products: ' + error.message, 'error');
                return [];
            }
        }
        
        async function fetchServices() {
            try {
                const response = await fetch('/api/services');
                if (!response.ok) {
                    throw new Error(`HTTP error! status: ${response.status}`);
                }
                const data = await response.json();
                if (data.success) {
                    services = data.services;
                    return services;
                } else {
                    throw new Error(data.error || 'Failed to fetch services');
                }
            } catch (error) {
                console.error('Error fetching services:', error);
                showNotification('Error loading services: ' + error.message, 'error');
                return [];
            }
        }
        
        async function submitServiceRequest(requestData) {
            try {
                console.log('Submitting service request:', requestData);
                
                const response = await fetch('/api/service-request', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify(requestData)
                });
                
                // Check if response is JSON
                const contentType = response.headers.get('content-type');
                if (!contentType || !contentType.includes('application/json')) {
                    const text = await response.text();
                    console.error('Non-JSON response:', text.substring(0, 200));
                    throw new Error('Server returned HTML instead of JSON. Check API endpoint.');
                }
                
                if (!response.ok) {
                    throw new Error(`HTTP error! status: ${response.status}`);
                }
                
                return await response.json();
            } catch (error) {
                console.error('Error submitting service request:', error);
                return { success: false, error: error.message };
            }
        }
        
        async function placeProductOrder(orderData) {
            try {
                const response = await fetch('/api/place-order', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify(orderData)
                });
                
                if (!response.ok) {
                    throw new Error(`HTTP error! status: ${response.status}`);
                }
                
                const data = await response.json();
                return data;
            } catch (error) {
                console.error('Error placing order:', error);
                return { success: false, error: error.message };
            }
        }
        
        async function fetchServiceRequests() {
            try {
                const response = await fetch('/api/service-requests');
                if (!response.ok) {
                    throw new Error(`HTTP error! status: ${response.status}`);
                }
                const data = await response.json();
                if (data.success) {
                    return data.requests;
                } else {
                    throw new Error(data.error || 'Failed to fetch service requests');
                }
            } catch (error) {
                console.error('Error fetching service requests:', error);
                return [];
            }
        }
        
        async function fetchProductOrders() {
            try {
                const response = await fetch('/api/product-orders');
                if (!response.ok) {
                    throw new Error(`HTTP error! status: ${response.status}`);
                }
                const data = await response.json();
                if (data.success) {
                    return data.orders;
                } else {
                    throw new Error(data.error || 'Failed to fetch product orders');
                }
            } catch (error) {
                console.error('Error fetching product orders:', error);
                return [];
            }
        }
        
        // UI Functions
        function switchTab(tabName) {
            document.querySelectorAll('.tab-content').forEach(tab => {
                tab.classList.remove('active');
            });
            
            document.querySelectorAll('.nav-tab').forEach(tab => {
                tab.classList.remove('active');
            });
            
            document.getElementById(tabName).classList.add('active');
            
            const tabButtons = document.querySelectorAll('.nav-tab');
            for (let tab of tabButtons) {
                if (tab.textContent.includes(tabName.charAt(0).toUpperCase() + tabName.slice(1)) || 
                    (tabName === 'home' && tab.textContent.includes('Home'))) {
                    tab.classList.add('active');
                    break;
                }
            }
            
            updateCartCount();
            
            if (tabName === 'cart') updateCartDisplay();
            if (tabName === 'orders') loadOrders();
            if (tabName === 'products') loadProducts();
            if (tabName === 'services') loadServices();
        }
        
        function updateCartCount() {
            const count = shoppingCart.reduce((total, item) => total + item.quantity, 0);
            document.getElementById('cartCount').textContent = count;
        }
        
        function showNotification(message, type = 'success') {
            const notification = document.createElement('div');
            notification.className = `notification ${type}`;
            notification.textContent = message;
            document.body.appendChild(notification);
            
            setTimeout(() => {
                notification.remove();
            }, 5000);
        }
        
        // Service request form handler
        document.getElementById('serviceForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            
            // Form data collection with validation
            const formData = {
                service_type: document.getElementById('serviceType').value,
                pipe_material: document.getElementById('pipeMaterial').value,
                pipe_diameter: parseFloat(document.getElementById('pipeDiameter').value),
                estimated_hours: parseInt(document.getElementById('estimatedHours').value),
                description: document.getElementById('projectDescription').value,
                contact_name: document.getElementById('contactName').value,
                contact_email: document.getElementById('contactEmail').value,
                contact_phone: document.getElementById('contactPhone').value
            };
            
            // Basic validation
            if (!formData.service_type || !formData.pipe_material || !formData.contact_name || !formData.contact_email || !formData.contact_phone) {
                showNotification('Please fill in all required fields', 'error');
                return;
            }
            
            console.log('Submitting service request:', formData);
            
            const result = await submitServiceRequest(formData);
            if (result.success) {
                showNotification('Service request submitted successfully! We will contact you soon.');
                e.target.reset();
                // Reload orders to show the new request
                if (document.getElementById('orders').classList.contains('active')) {
                    loadOrders();
                }
            } else {
                showNotification('Error submitting service request: ' + result.error, 'error');
            }
        });
        
        // Load products with images
        async function loadProducts() {
            const container = document.getElementById('productsContainer');
            container.innerHTML = '<div class="loading"><i class="fas fa-spinner fa-spin"></i> Loading products...</div>';
            
            await fetchProducts();
            
            if (products.length === 0) {
                container.innerHTML = '<div class="card"><p>No products available</p></div>';
                return;
            }
            
            renderProducts(products);
            
            document.getElementById('productSearch').addEventListener('input', function(e) {
                const searchTerm = e.target.value.toLowerCase();
                const filteredProducts = products.filter(product => 
                    product.name.toLowerCase().includes(searchTerm) || 
                    product.description.toLowerCase().includes(searchTerm)
                );
                renderProducts(filteredProducts);
            });
        }
        
        function renderProducts(productsToRender) {
            const container = document.getElementById('productsContainer');
            if (productsToRender.length === 0) {
                container.innerHTML = '<div class="card"><p>No products found matching your search.</p></div>';
                return;
            }
            
            container.innerHTML = productsToRender.map(product => `
                <div class="product-card">
                    <div class="product-image">
                        ${product.image ? 
                            `<img src="${product.image}" alt="${product.name}" onerror="this.style.display='none'; this.nextElementSibling.style.display='flex';">` :
                            ''
                        }
                        <div class="placeholder-icon" style="display: ${product.image ? 'none' : 'flex'};">
                            <i class="fas fa-box"></i>
                        </div>
                    </div>
                    <h3>${product.name}</h3>
                    <p>${product.description}</p>
                    <p class="price">$${product.price.toFixed(2)}/${product.unit}</p>
                    <p>Stock: ${product.stock}</p>
                    <div style="margin: 10px 0;">
                        ${product.features ? product.features.map(feature => 
                            `<span class="feature-tag">${feature}</span>`
                        ).join('') : ''}
                    </div>
                    <button class="btn btn-primary" onclick="addToCart(${product.id})">
                        Add to Cart
                    </button>
                </div>
            `).join('');
        }
        
        // Load services
        async function loadServices() {
            const container = document.getElementById('servicesContainer');
            container.innerHTML = '<div class="loading"><i class="fas fa-spinner fa-spin"></i> Loading services...</div>';
            
            await fetchServices();
            
            if (services.length === 0) {
                container.innerHTML = '<div class="card"><p>No services available</p></div>';
                return;
            }
            
            container.innerHTML = services.map(service => `
                <div class="service-card">
                    <h3>${service.name}</h3>
                    <p>${service.description}</p>
                    <p class="price">$${service.hourly_rate}/hour</p>
                    <div style="margin: 10px 0;">
                        ${service.features ? service.features.map(feature => 
                            `<span class="feature-tag">${feature}</span>`
                        ).join('') : ''}
                    </div>
                    <button class="btn btn-outline" onclick="bookService(${service.id})">
                        Book This Service
                    </button>
                </div>
            `).join('');
        }
        
        // Shopping cart functions
        function addToCart(productId) {
            const product = products.find(p => p.id === productId);
            if (!product) return;
            
            const existingItem = shoppingCart.find(item => item.id === productId);
            if (existingItem) {
                existingItem.quantity += 1;
            } else {
                shoppingCart.push({
                    id: product.id,
                    name: product.name,
                    price: product.price,
                    quantity: 1,
                    unit: product.unit,
                    image: product.image
                });
            }
            
            localStorage.setItem('pipeDrillCart', JSON.stringify(shoppingCart));
            updateCartCount();
            showNotification(`${product.name} added to cart!`);
        }
        
        function updateCartDisplay() {
            const container = document.getElementById('cartContainer');
            const summary = document.getElementById('cartSummary');
            
            if (shoppingCart.length === 0) {
                container.innerHTML = '<div class="card"><p>Your cart is empty</p></div>';
                summary.innerHTML = '<p>Total: $0.00</p>';
                return;
            }
            
            container.innerHTML = shoppingCart.map(item => `
                <div class="cart-item card">
                    <div style="display: flex; align-items: center;">
                        ${item.image ? `<img src="${item.image}" alt="${item.name}" class="cart-item-image" onerror="this.style.display='none'">` : ''}
                        <div>
                            <h4>${item.name}</h4>
                            <p>$${item.price.toFixed(2)}/${item.unit}</p>
                        </div>
                    </div>
                    <div class="quantity-controls">
                        <button class="btn btn-outline" onclick="updateQuantity(${item.id}, ${item.quantity - 1})">-</button>
                        <span>${item.quantity}</span>
                        <button class="btn btn-outline" onclick="updateQuantity(${item.id}, ${item.quantity + 1})">+</button>
                        <button class="btn btn-danger" onclick="removeFromCart(${item.id})"><i class="fas fa-trash"></i></button>
                    </div>
                </div>
            `).join('');
            
            const subtotal = shoppingCart.reduce((sum, item) => sum + (item.price * item.quantity), 0);
            const tax = subtotal * 0.08;
            const total = subtotal + tax;
            
            summary.innerHTML = `
                <p>Subtotal: $${subtotal.toFixed(2)}</p>
                <p>Tax (8%): $${tax.toFixed(2)}</p>
                <p><strong>Total: $${total.toFixed(2)}</strong></p>
            `;
        }
        
        function updateQuantity(productId, newQuantity) {
            if (newQuantity < 1) {
                removeFromCart(productId);
                return;
            }
            
            const item = shoppingCart.find(item => item.id === productId);
            if (item) {
                item.quantity = newQuantity;
                localStorage.setItem('pipeDrillCart', JSON.stringify(shoppingCart));
                updateCartDisplay();
                updateCartCount();
            }
        }
        
        function removeFromCart(productId) {
            const item = shoppingCart.find(item => item.id === productId);
            if (item) {
                shoppingCart = shoppingCart.filter(item => item.id !== productId);
                localStorage.setItem('pipeDrillCart', JSON.stringify(shoppingCart));
                updateCartDisplay();
                updateCartCount();
                showNotification(`${item.name} removed from cart`);
            }
        }
        
        async function checkout() {
            if (shoppingCart.length === 0) {
                showNotification('Your cart is empty', 'error');
                return;
            }
            
            const orderData = {
                items: shoppingCart,
                total: shoppingCart.reduce((sum, item) => sum + (item.price * item.quantity), 0) * 1.08
            };
            
            const result = await placeProductOrder(orderData);
            if (result.success) {
                shoppingCart = [];
                localStorage.setItem('pipeDrillCart', JSON.stringify(shoppingCart));
                
                updateCartDisplay();
                updateCartCount();
                
                showNotification('Order placed successfully! Thank you for your purchase.');
                switchTab('orders');
            } else {
                showNotification('Error placing order: ' + result.error, 'error');
            }
        }
        
        async function loadOrders() {
            // Service requests
            const serviceRequestsContainer = document.getElementById('serviceRequests');
            serviceRequestsContainer.innerHTML = '<div class="loading"><i class="fas fa-spinner fa-spin"></i> Loading service requests...</div>';
            
            const serviceRequests = await fetchServiceRequests();
            if (serviceRequests.length === 0) {
                serviceRequestsContainer.innerHTML = '<p>No service requests found.</p>';
            } else {
                serviceRequestsContainer.innerHTML = serviceRequests.map(request => `
                    <div class="order-card">
                        <h4>${request.service_type ? request.service_type.replace('-', ' ').toUpperCase() : 'SERVICE'} - ${request.pipe_material || 'N/A'}</h4>
                        <p>Diameter: ${request.pipe_diameter || 'N/A'}" | Hours: ${request.estimated_hours || 'N/A'}</p>
                        <p>Contact: ${request.contact_name || 'N/A'} (${request.contact_phone || 'N/A'})</p>
                        <p>Date: ${request.timestamp ? new Date(request.timestamp).toLocaleDateString() : 'N/A'}</p>
                        <span class="order-status status-${request.status ? request.status.toLowerCase() : 'pending'}">${(request.status || 'PENDING').toUpperCase()}</span>
                    </div>
                `).join('');
            }
            
            // Product orders
            const productOrdersContainer = document.getElementById('productOrders');
            productOrdersContainer.innerHTML = '<div class="loading"><i class="fas fa-spinner fa-spin"></i> Loading product orders...</div>';
            
            const productOrders = await fetchProductOrders();
            if (productOrders.length === 0) {
                productOrdersContainer.innerHTML = '<p>No product orders found.</p>';
            } else {
                productOrdersContainer.innerHTML = productOrders.map(order => `
                    <div class="order-card">
                        <h4>Order #${order.id}</h4>
                        <p>Items: ${order.items ? order.items.length : 0} | Total: $${order.total ? order.total.toFixed(2) : '0.00'}</p>
                        <p>Date: ${order.timestamp ? new Date(order.timestamp).toLocaleDateString() : 'N/A'}</p>
                        <span class="order-status status-${order.status ? order.status.toLowerCase() : 'pending'}">${(order.status || 'PROCESSING').toUpperCase()}</span>
                    </div>
                `).join('');
            }
        }
        
        function bookService(serviceId) {
            const service = services.find(s => s.id === serviceId);
            if (service) {
                showNotification(`Redirecting to book ${service.name} service`);
                document.getElementById('serviceType').value = service.name.toLowerCase().replace(' ', '-');
                switchTab('services');
            }
        }
        
        // Initialize when page loads
        document.addEventListener('DOMContentLoaded', () => {
            updateCartCount();
            // Pre-load data for better user experience
            fetchProducts();
            fetchServices();
        });
    </script>
</body>
</html>'''
    
    if not os.path.exists('templates/index.html'):
        with open('templates/index.html', 'w', encoding='utf-8') as f:
            f.write(template_content)
        print("Template file created successfully!")

# Main route
@app.route('/')
def home():
    return render_template('index.html')

# Static files route
@app.route('/static/<path:filename>')
def serve_static(filename):
    return send_from_directory('static', filename)

# API Routes
@app.route('/api/upload-image', methods=['POST'])
def upload_image():
    try:
        if 'image' not in request.files:
            return jsonify({'success': False, 'error': 'No image file'}), 400
        
        file = request.files['image']
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No selected file'}), 400
        
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            name, ext = os.path.splitext(filename)
            filename = f"{name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}{ext}"
            
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(filepath)
            
            return jsonify({
                'success': True, 
                'filename': filename,
                'filepath': f'/static/images/{filename}'
            })
        else:
            return jsonify({'success': False, 'error': 'File type not allowed'}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/products')
def get_products():
    try:
        data = load_data(PRODUCTS_FILE)
        return jsonify({'success': True, 'products': data.get('products', [])})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/services')
def get_services():
    try:
        data = load_data(PRODUCTS_FILE)
        return jsonify({'success': True, 'services': data.get('services', [])})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/service-request', methods=['POST'])
def submit_service_request():
    try:
        print("Service request endpoint hit!")  # Debug log
        
        # Check if request has JSON data
        if not request.is_json:
            return jsonify({'success': False, 'error': 'Request must be JSON'}), 400
            
        data = request.get_json()
        print(f"Received data: {data}")  # Debug log
        
        # Validate required fields
        required_fields = ['service_type', 'pipe_material', 'pipe_diameter', 'estimated_hours', 
                          'description', 'contact_name', 'contact_email', 'contact_phone']
        
        for field in required_fields:
            if field not in data or not data[field]:
                return jsonify({'success': False, 'error': f'Missing required field: {field}'}), 400
        
        requests = load_data(REQUESTS_FILE) or []
        
        new_request = {
            'id': len(requests) + 1,
            **data,
            'timestamp': datetime.now().isoformat(),
            'status': 'Pending',
            'type': 'service'
        }
        
        requests.append(new_request)
        save_data(REQUESTS_FILE, requests)
        
        print(f"Service request saved with ID: {new_request['id']}")  # Debug log
        
        return jsonify({
            'success': True, 
            'request_id': new_request['id'],
            'message': 'Service request submitted successfully!'
        })
        
    except Exception as e:
        print(f"Error in service request: {e}")  # Debug log
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/place-order', methods=['POST'])
def place_order():
    try:
        if not request.is_json:
            return jsonify({'success': False, 'error': 'Request must be JSON'}), 400
            
        data = request.get_json()
        orders = load_data(ORDERS_FILE) or []
        
        new_order = {
            'id': len(orders) + 1,
            'items': data.get('items', []),
            'total': data.get('total', 0),
            'timestamp': datetime.now().isoformat(),
            'status': 'Processing',
            'type': 'product'
        }
        
        orders.append(new_order)
        save_data(ORDERS_FILE, orders)
        
        return jsonify({'success': True, 'order_id': new_order['id']})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/service-requests')
def get_service_requests():
    try:
        requests = load_data(REQUESTS_FILE) or []
        service_requests = [r for r in requests if r.get('type') == 'service']
        return jsonify({'success': True, 'requests': service_requests})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/product-orders')
def get_product_orders():
    try:
        orders = load_data(ORDERS_FILE) or []
        product_orders = [o for o in orders if o.get('type') == 'product']
        return jsonify({'success': True, 'orders': product_orders})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# Error handler for API routes
@app.errorhandler(404)
def not_found(error):
    if request.path.startswith('/api/'):
        return jsonify({'success': False, 'error': 'API endpoint not found'}), 404
    return render_template('index.html')

@app.errorhandler(500)
def internal_error(error):
    if request.path.startswith('/api/'):
        return jsonify({'success': False, 'error': 'Internal server error'}), 500
    return render_template('index.html')

if __name__ == '__main__':
    init_data()
    create_template_file()
    print("Starting Tuu Tuu Pipe Services...")
    print("Available API endpoints:")
    print("  GET  /api/products")
    print("  GET  /api/services") 
    print("  POST /api/service-request")
    print("  POST /api/place-order")
    print("  GET  /api/service-requests")
    print("  GET  /api/product-orders")
    app.run(debug=True, port=5000)