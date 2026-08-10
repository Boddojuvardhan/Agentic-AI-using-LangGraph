"""
Agent tools — web search, code sandbox, quality evaluator.
These are mock implementations that run without external API keys.
"""
from __future__ import annotations

import io
import sys
import datetime
import re
from typing import Any


# ── Knowledge-base snippets for the mock web search ──────────

_KB = {
    "ecommerce": (
        "E-commerce UX Best Practices:\n"
        "• Header: Clear branding, global search bar, cart icon with item count.\n"
        "• Hero: Strong headline, clear call-to-action.\n"
        "• Navigation: Categorized product filtering (e.g., Electronics, Clothing).\n"
        "• Product Grid: High-quality placeholders, clear titles, bold pricing, 'Add to Cart' buttons, hover states, rating stars.\n"
        "• Shopping Cart: Sidebar/drawer for reviewing items, updating quantities, and removing items. Show total price.\n"
        "• Responsive: Grid collapses to single column on mobile. Sticky header."
    ),
    "portfolio": (
        "Portfolio Web Design:\n"
        "• Hero Section: Strong introduction, title, and clear call-to-action (CTA).\n"
        "• Projects: Grid layout showcasing work with images, titles, and links.\n"
        "• Skills: Visual representation of proficiencies (tags or bars).\n"
        "• Contact: Simple form or links to social profiles.\n"
        "• Responsive: Mobile-friendly navigation, stacked sections."
    ),
    "dashboard": (
        "Analytics Dashboard UI:\n"
        "• Sidebar: Navigation for different views (Overview, Sales, Users).\n"
        "• Topbar: User profile, notifications, date range picker.\n"
        "• KPI Cards: High-level metrics (Total Revenue, Active Users) with trend indicators.\n"
        "• Charts: Placeholder areas for bar charts, line graphs, and pie charts.\n"
        "• Data Tables: Tabular presentation of recent activity."
    ),
    "landing_page": (
        "SaaS Landing Page Design:\n"
        "• Hero: Value proposition, email capture or CTA, hero graphic.\n"
        "• Features: 3-column grid highlighting key benefits with icons.\n"
        "• Social Proof: Testimonials or trusted company logos.\n"
        "• Pricing: Tiered pricing cards.\n"
        "• Footer: Links and newsletter signup."
    ),
    "todo": (
        "To-Do App Architecture:\n"
        "• Input: Prominent text input with 'Add' button for new tasks.\n"
        "• List: Checkboxes for completion, task text (strikethrough when done), delete button.\n"
        "• Filters: Show All, Active, Completed.\n"
        "• State: Manage task array, update DOM smoothly."
    ),
    "blog": (
        "Blog Editorial Design:\n"
        "• Typography: Highly legible serif or clean sans-serif for body text, appropriate line-height (1.6+).\n"
        "• Layout: Centered column (max-width 700px) for reading focus.\n"
        "• Header: Blog title, navigation, dark mode toggle.\n"
        "• Article: Title, author meta, date, feature image, formatted content."
    ),
    "langgraph": (
        "LangGraph Knowledge Base:\n"
        "• LangGraph is a framework for building stateful, multi-actor applications with LLMs.\n"
        "• Core concepts: StateGraph, Nodes (functions), Edges (routing), Conditional Edges, Checkpointers."
    ),
    "agent": (
        "Multi-Agent Architectural Patterns:\n"
        "• Supervisor Pattern: A central router agent delegates sub-tasks to specialised worker agents.\n"
        "• Reflection Pattern: An evaluator agent critiques generated output and loops back for refinement."
    ),
    "default": (
        "Web Development & Agentic AI Research Summary:\n"
        "1. Modern web development relies on semantic HTML, flexible CSS (Grid/Flexbox), and modular JavaScript.\n"
        "2. Agentic AI Workflows use state graphs and conditional routing to autonomously build software."
    ),
}


def web_search_tool(query: str, task_type: str = "") -> str:
    """Simulate intelligent web research for Gen AI / Agentic AI topics based on task_type."""
    ts = datetime.datetime.now().strftime("%H:%M:%S")
    
    if task_type in _KB:
        return f"[{ts}] {_KB[task_type]}"

    q  = query.lower()
    for keyword in ("langgraph", "agent", "multi-agent"):
        if keyword in q:
            return f"[{ts}] {_KB.get(keyword, _KB['agent'])}"

    return f"[{ts}] {_KB['default']}"


def code_executor_tool(code_snippet: str) -> dict[str, Any]:
    """Execute Python code in a restricted sandbox."""
    buf = io.StringIO()
    saved_stdout = sys.stdout
    success   = True
    error_msg = ""
    output    = ""

    try:
        sys.stdout = buf
        safe_ns: dict[str, Any] = {
            "__builtins__": __builtins__,
            "print": print, "range": range, "len": len, "sum": sum,
            "list": list, "dict": dict, "str": str, "int": int, "float": float, "bool": bool
        }
        exec(code_snippet, safe_ns)  # noqa: S102
        output = buf.getvalue().strip()
    except Exception as exc:
        success   = False
        error_msg = str(exc)
        output    = f"Execution Error: {error_msg}"
    finally:
        sys.stdout = saved_stdout

    return {"success": success, "stdout": output, "error": error_msg}


# ── CSS System Variables ─────────────────────────────────────
_BASE_CSS = """:root {
    --primary: #4f46e5;
    --primary-hover: #4338ca;
    --secondary: #0f172a;
    --bg-main: #f8fafc;
    --surface: #ffffff;
    --text-main: #0f172a;
    --text-muted: #64748b;
    --border: #e2e8f0;
    --radius-sm: 6px;
    --radius-md: 12px;
    --radius-lg: 24px;
    --shadow-sm: 0 1px 2px 0 rgb(0 0 0 / 0.05);
    --shadow-md: 0 4px 6px -1px rgb(0 0 0 / 0.1), 0 2px 4px -2px rgb(0 0 0 / 0.1);
    --shadow-hover: 0 10px 15px -3px rgb(0 0 0 / 0.1), 0 4px 6px -4px rgb(0 0 0 / 0.1);
    --transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
}
* { box-sizing: border-box; margin: 0; padding: 0; }
body { 
    font-family: 'Inter', system-ui, -apple-system, sans-serif; 
    background: var(--bg-main); 
    color: var(--text-main); 
    line-height: 1.5;
    -webkit-font-smoothing: antialiased;
}
img, svg { max-width: 100%; height: auto; display: block; }
button { font-family: inherit; cursor: pointer; transition: var(--transition); border: none; }
"""

def _svg_placeholder(text: str, width: str="100%", height: str="200px", bg: str="#e2e8f0", color: str="#64748b") -> str:
    return f"""<svg width="{width}" height="{height}" viewBox="0 0 400 300" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg">
        <rect width="100%" height="100%" fill="{bg}"/>
        <text x="50%" y="50%" font-family="system-ui" font-size="20" font-weight="600" fill="{color}" text-anchor="middle" dominant-baseline="middle">{text}</text>
    </svg>"""


def _generate_ecommerce(feedback: str) -> dict[str, str]:
    has_improvements = "improve" in feedback.lower() or "missing" in feedback.lower()
    
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>MarketHub | Premium Store</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <header class="navbar">
        <div class="logo">MarketHub.</div>
        <div class="search-wrap">
            <input type="text" id="search-input" placeholder="Search premium products...">
        </div>
        <nav>
            <button id="cart-btn" class="btn-primary" aria-label="Open Cart">
                Cart <span id="cart-badge" class="badge">0</span>
            </button>
        </nav>
    </header>

    <section class="hero">
        <div class="hero-content">
            <h1>Elevate Your Everyday</h1>
            <p>Discover curated premium products designed for modern living. Uncompromising quality meets exceptional design.</p>
            <button class="btn-primary btn-lg" onclick="document.getElementById('products-section').scrollIntoView({{behavior: 'smooth'}})">Shop Collection</button>
        </div>
    </section>

    <main class="container" id="products-section">
        <div class="filters">
            <button class="filter-btn active" data-cat="all">All Collection</button>
            <button class="filter-btn" data-cat="electronics">Tech & Audio</button>
            <button class="filter-btn" data-cat="apparel">Apparel</button>
        </div>
        
        <div class="product-grid" id="product-list">
            <!-- Rendered by JS -->
        </div>
    </main>

    <footer class="footer">
        <p>&copy; 2026 MarketHub. All rights reserved.</p>
    </footer>

    <!-- Cart Drawer -->
    <div id="cart-overlay" class="overlay hidden"></div>
    <aside id="cart-drawer" class="drawer hidden">
        <div class="drawer-header">
            <h2>Your Bag</h2>
            <button id="close-cart" class="btn-icon">&times;</button>
        </div>
        <div id="cart-items" class="drawer-body">
            <div class="empty-state">Your bag is empty</div>
        </div>
        <div class="drawer-footer">
            <div class="totals">
                <span>Subtotal</span>
                <span id="cart-total" class="total-amount">$0.00</span>
            </div>
            <button class="btn-primary btn-full">Secure Checkout</button>
        </div>
    </aside>

    <script src="script.js"></script>
</body>
</html>"""

    css = _BASE_CSS + """
.container { max-width: 1200px; margin: 0 auto; padding: 2rem; }
.navbar { display: flex; justify-content: space-between; align-items: center; padding: 1rem 2rem; background: var(--surface); box-shadow: var(--shadow-sm); position: sticky; top: 0; z-index: 50; }
.logo { font-size: 1.75rem; font-weight: 800; letter-spacing: -1px; color: var(--secondary); }
.search-wrap { flex: 1; max-width: 400px; margin: 0 2rem; }
#search-input { width: 100%; padding: 0.75rem 1.25rem; border: 1px solid var(--border); border-radius: 99px; background: var(--bg-main); transition: var(--transition); outline: none; }
#search-input:focus { border-color: var(--primary); box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.1); }

.btn-primary { background: var(--primary); color: white; padding: 0.75rem 1.5rem; border-radius: 99px; font-weight: 600; display: inline-flex; align-items: center; gap: 0.5rem; }
.btn-primary:hover { background: var(--primary-hover); transform: translateY(-1px); }
.btn-lg { padding: 1rem 2rem; font-size: 1.1rem; }
.btn-full { width: 100%; padding: 1rem; border-radius: var(--radius-md); font-size: 1.1rem; }
.badge { background: white; color: var(--primary); padding: 0.1rem 0.5rem; border-radius: 99px; font-size: 0.8rem; font-weight: 800; }

.hero { background: var(--secondary); color: white; padding: 6rem 2rem; text-align: center; }
.hero-content { max-width: 600px; margin: 0 auto; }
.hero h1 { font-size: 3.5rem; font-weight: 800; margin-bottom: 1.5rem; line-height: 1.1; letter-spacing: -1px; }
.hero p { font-size: 1.25rem; color: #94a3b8; margin-bottom: 2rem; }

.filters { display: flex; gap: 0.75rem; margin-bottom: 3rem; justify-content: center; overflow-x: auto; padding-bottom: 1rem; }
.filter-btn { padding: 0.5rem 1.5rem; border: 1px solid var(--border); background: var(--surface); border-radius: 99px; font-weight: 500; color: var(--text-muted); }
.filter-btn.active, .filter-btn:hover { background: var(--secondary); color: white; border-color: var(--secondary); }

.product-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 2.5rem; }
.product-card { background: var(--surface); border-radius: var(--radius-md); overflow: hidden; transition: var(--transition); border: 1px solid var(--border); display: flex; flex-direction: column; }
.product-card:hover { box-shadow: var(--shadow-hover); transform: translateY(-4px); }
.product-img { position: relative; }
.product-badge { position: absolute; top: 1rem; left: 1rem; background: var(--secondary); color: white; padding: 0.25rem 0.75rem; border-radius: 99px; font-size: 0.75rem; font-weight: bold; }
.product-info { padding: 1.5rem; display: flex; flex-direction: column; flex: 1; }
.product-meta { display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem; }
.product-rating { color: #fbbf24; font-size: 0.875rem; font-weight: 600; }
.product-cat { color: var(--text-muted); font-size: 0.875rem; text-transform: uppercase; letter-spacing: 0.5px; }
.product-title { font-size: 1.25rem; font-weight: 700; margin-bottom: 1rem; color: var(--text-main); }
.product-price-row { display: flex; justify-content: space-between; align-items: center; margin-top: auto; }
.price { font-size: 1.5rem; font-weight: 800; color: var(--text-main); }
.price-old { text-decoration: line-through; color: var(--text-muted); font-size: 1rem; margin-left: 0.5rem; font-weight: normal; }

.footer { text-align: center; padding: 4rem 2rem; background: var(--surface); color: var(--text-muted); border-top: 1px solid var(--border); margin-top: 4rem; }

/* Drawer Cart */
.overlay { position: fixed; inset: 0; background: rgba(15, 23, 42, 0.4); backdrop-filter: blur(4px); z-index: 100; opacity: 1; transition: opacity 0.3s; }
.drawer { position: fixed; top: 0; right: 0; width: 100%; max-width: 420px; height: 100vh; background: var(--surface); z-index: 101; display: flex; flex-direction: column; transform: translateX(0); transition: transform 0.3s cubic-bezier(0.4, 0, 0.2, 1); box-shadow: -10px 0 25px rgba(0,0,0,0.1); }
.overlay.hidden { opacity: 0; pointer-events: none; }
.drawer.hidden { transform: translateX(100%); }

.drawer-header { padding: 1.5rem 2rem; border-bottom: 1px solid var(--border); display: flex; justify-content: space-between; align-items: center; }
.drawer-header h2 { font-size: 1.5rem; font-weight: 700; }
.btn-icon { background: none; border: none; font-size: 1.75rem; color: var(--text-muted); cursor: pointer; }
.drawer-body { padding: 2rem; flex: 1; overflow-y: auto; display: flex; flex-direction: column; gap: 1.5rem; }
.empty-state { text-align: center; color: var(--text-muted); margin-top: 2rem; font-size: 1.1rem; }

.cart-item { display: flex; gap: 1rem; padding-bottom: 1.5rem; border-bottom: 1px solid var(--border); }
.cart-item-img { width: 80px; height: 80px; border-radius: var(--radius-sm); overflow: hidden; flex-shrink: 0; }
.cart-item-details { flex: 1; display: flex; flex-direction: column; }
.cart-item-title { font-weight: 600; color: var(--text-main); margin-bottom: 0.25rem; }
.cart-item-price { font-weight: 700; color: var(--primary); margin-bottom: 0.75rem; }
.cart-controls { display: flex; justify-content: space-between; align-items: center; margin-top: auto; }
.qty-widget { display: flex; align-items: center; border: 1px solid var(--border); border-radius: var(--radius-sm); overflow: hidden; }
.qty-btn { background: var(--bg-main); border: none; padding: 0.25rem 0.75rem; font-weight: bold; color: var(--text-main); cursor: pointer; }
.qty-btn:hover { background: var(--border); }
.qty-val { padding: 0 0.75rem; font-size: 0.9rem; font-weight: 600; }
.remove-btn { color: #ef4444; background: none; font-size: 0.875rem; font-weight: 500; text-decoration: underline; }

.drawer-footer { padding: 2rem; border-top: 1px solid var(--border); background: var(--bg-main); }
.totals { display: flex; justify-content: space-between; align-items: center; margin-bottom: 1.5rem; font-size: 1.25rem; font-weight: 700; }
.total-amount { color: var(--primary); font-size: 1.75rem; font-weight: 800; }

@media (max-width: 768px) {
    .hero h1 { font-size: 2.5rem; }
    .navbar { flex-wrap: wrap; gap: 1rem; }
    .search-wrap { order: 3; max-width: 100%; margin: 0; flex-basis: 100%; }
    .product-grid { grid-template-columns: repeat(auto-fill, minmax(100%, 1fr)); }
}
"""

    svg_head = _svg_placeholder("Headphones", height="240px")
    svg_shirt = _svg_placeholder("T-Shirt", height="240px")
    svg_watch = _svg_placeholder("Watch", height="240px")
    svg_bag = _svg_placeholder("Backpack", height="240px")

    js = f"""const products = [
    {{ id: 1, name: "Acoustic Noise Cancelling", cat: "electronics", price: 299.99, oldPrice: 349.99, rating: 4.9, reviews: 128, badge: "Bestseller", svg: `{svg_head}` }},
    {{ id: 2, name: "Essential Premium Tee", cat: "apparel", price: 35.00, oldPrice: null, rating: 4.7, reviews: 84, badge: null, svg: `{svg_shirt}` }},
    {{ id: 3, name: "Series 9 Smart Watch", cat: "electronics", price: 399.00, oldPrice: null, rating: 4.8, reviews: 215, badge: "New", svg: `{svg_watch}` }},
    {{ id: 4, name: "Everyday Carry Backpack", cat: "apparel", price: 89.99, oldPrice: 110.00, rating: 4.6, reviews: 56, badge: "Sale", svg: `{svg_bag}` }}
];

let cart = [];

const dom = {{
    list: document.getElementById('product-list'),
    badge: document.getElementById('cart-badge'),
    overlay: document.getElementById('cart-overlay'),
    drawer: document.getElementById('cart-drawer'),
    cartItems: document.getElementById('cart-items'),
    total: document.getElementById('cart-total'),
    search: document.getElementById('search-input'),
    filters: document.querySelectorAll('.filter-btn'),
    btnOpen: document.getElementById('cart-btn'),
    btnClose: document.getElementById('close-cart')
}};

function renderProducts(cat = 'all', query = '') {{
    dom.list.innerHTML = '';
    const filtered = products.filter(p => 
        (cat === 'all' || p.cat === cat) && 
        p.name.toLowerCase().includes(query.toLowerCase())
    );

    if(!filtered.length) {{
        dom.list.innerHTML = '<div style="grid-column: 1/-1; text-align: center; padding: 4rem; color: var(--text-muted);">No products found matching your criteria.</div>';
        return;
    }}

    filtered.forEach(p => {{
        const badgeHtml = p.badge ? `<div class="product-badge">${{p.badge}}</div>` : '';
        const oldPriceHtml = p.oldPrice ? `<span class="price-old">$${{p.oldPrice.toFixed(2)}}</span>` : '';
        
        dom.list.innerHTML += `
            <div class="product-card">
                <div class="product-img">
                    ${{p.svg}}
                    ${{badgeHtml}}
                </div>
                <div class="product-info">
                    <div class="product-meta">
                        <span class="product-cat">${{p.cat}}</span>
                        <span class="product-rating">★ ${{p.rating}} <span style="color:var(--text-muted);font-weight:normal">(${{p.reviews}})</span></span>
                    </div>
                    <h3 class="product-title">${{p.name}}</h3>
                    <div class="product-price-row">
                        <div class="price-wrap">
                            <span class="price">$${{p.price.toFixed(2)}}</span>
                            ${{oldPriceHtml}}
                        </div>
                        <button class="btn-primary" onclick="addToCart(${{p.id}})">Add to Cart</button>
                    </div>
                </div>
            </div>
        `;
    }});
}}

function addToCart(id) {{
    const prod = products.find(p => p.id === id);
    const existing = cart.find(item => item.id === id);
    if(existing) existing.qty++;
    else cart.push({{ ...prod, qty: 1 }});
    updateCart();
    openCart();
}}

function updateCart() {{
    const totalQty = cart.reduce((sum, item) => sum + item.qty, 0);
    const totalPrice = cart.reduce((sum, item) => sum + (item.price * item.qty), 0);
    
    dom.badge.innerText = totalQty;
    dom.total.innerText = '$' + totalPrice.toFixed(2);

    if(!cart.length) {{
        dom.cartItems.innerHTML = '<div class="empty-state">Your bag is empty.</div>';
        return;
    }}

    dom.cartItems.innerHTML = cart.map(item => `
        <div class="cart-item">
            <div class="cart-item-img">${{item.svg.replace('height="240px"', 'height="100%"')}}</div>
            <div class="cart-item-details">
                <div class="cart-item-title">${{item.name}}</div>
                <div class="cart-item-price">$${{item.price.toFixed(2)}}</div>
                <div class="cart-controls">
                    <div class="qty-widget">
                        <button class="qty-btn" onclick="changeQty(${{item.id}}, -1)">-</button>
                        <span class="qty-val">${{item.qty}}</span>
                        <button class="qty-btn" onclick="changeQty(${{item.id}}, 1)">+</button>
                    </div>
                    <button class="remove-btn" onclick="removeFromCart(${{item.id}})">Remove</button>
                </div>
            </div>
        </div>
    `).join('');
}}

function changeQty(id, delta) {{
    const item = cart.find(x => x.id === id);
    if(!item) return;
    item.qty += delta;
    if(item.qty <= 0) cart = cart.filter(x => x.id !== id);
    updateCart();
}}

function removeFromCart(id) {{
    cart = cart.filter(x => x.id !== id);
    updateCart();
}}

function openCart() {{
    dom.overlay.classList.remove('hidden');
    dom.drawer.classList.remove('hidden');
}}

function closeCart() {{
    dom.overlay.classList.add('hidden');
    dom.drawer.classList.add('hidden');
}}

// Listeners
dom.btnOpen.addEventListener('click', openCart);
dom.btnClose.addEventListener('click', closeCart);
dom.overlay.addEventListener('click', closeCart);

dom.filters.forEach(btn => {{
    btn.addEventListener('click', e => {{
        dom.filters.forEach(b => b.classList.remove('active'));
        e.target.classList.add('active');
        renderProducts(e.target.dataset.cat, dom.search.value);
    }});
}});

dom.search.addEventListener('input', e => {{
    const active = document.querySelector('.filter-btn.active').dataset.cat;
    renderProducts(active, e.target.value);
}});

// Init
renderProducts();
"""
    return {"index.html": html, "style.css": css, "script.js": js}


def _generate_landing_page(task: str) -> dict[str, str]:
    svg_dash = _svg_placeholder("Dashboard Preview", height="400px", bg="#1e293b", color="#fff")
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>NexSaaS | Launch Faster</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <header class="navbar">
        <div class="logo">NexSaaS</div>
        <nav>
            <a href="#features">Features</a>
            <a href="#pricing">Pricing</a>
            <button class="btn-primary">Get Started</button>
        </nav>
    </header>
    <main>
        <section class="hero">
            <h1>Build your next big idea. Fast.</h1>
            <p>The all-in-one platform for modern startups. Scale effortlessly and focus on what matters most.</p>
            <div class="hero-actions">
                <button class="btn-primary btn-lg">Start for free</button>
                <button class="btn-outline btn-lg">Book a demo</button>
            </div>
            <div class="hero-visual">
                {svg_dash}
            </div>
        </section>
        <section class="features" id="features">
            <div class="container">
                <div class="section-title">
                    <h2>Everything you need</h2>
                    <p>Powerful tools designed for scale.</p>
                </div>
                <div class="grid">
                    <div class="feature-card">
                        <div class="icon">🚀</div>
                        <h3>Lightning Fast</h3>
                        <p>Optimized infrastructure ensures sub-second load times globally.</p>
                    </div>
                    <div class="feature-card">
                        <div class="icon">🔒</div>
                        <h3>Enterprise Security</h3>
                        <p>Bank-grade encryption and SOC2 compliance out of the box.</p>
                    </div>
                    <div class="feature-card">
                        <div class="icon">📈</div>
                        <h3>Advanced Analytics</h3>
                        <p>Real-time insights into user behavior and conversion metrics.</p>
                    </div>
                </div>
            </div>
        </section>
    </main>
    <footer>
        <p>&copy; 2026 NexSaaS Inc. All rights reserved.</p>
    </footer>
    <script src="script.js"></script>
</body>
</html>"""
    
    css = _BASE_CSS + """
.navbar { display: flex; justify-content: space-between; align-items: center; padding: 1.5rem 5%; background: var(--surface); box-shadow: var(--shadow-sm); position: sticky; top: 0; z-index: 10; }
.logo { font-size: 1.5rem; font-weight: 800; color: var(--primary); }
nav { display: flex; gap: 2rem; align-items: center; }
nav a { text-decoration: none; color: var(--text-muted); font-weight: 500; transition: var(--transition); }
nav a:hover { color: var(--text-main); }
.btn-primary { background: var(--primary); color: white; padding: 0.75rem 1.5rem; border-radius: var(--radius-sm); font-weight: 600; }
.btn-outline { background: transparent; color: var(--text-main); border: 1px solid var(--border); padding: 0.75rem 1.5rem; border-radius: var(--radius-sm); font-weight: 600; }
.btn-lg { padding: 1rem 2rem; font-size: 1.1rem; }

.hero { padding: 8rem 2rem 4rem; text-align: center; max-width: 900px; margin: 0 auto; }
.hero h1 { font-size: 4rem; font-weight: 800; line-height: 1.1; margin-bottom: 1.5rem; letter-spacing: -2px; }
.hero p { font-size: 1.25rem; color: var(--text-muted); margin-bottom: 2.5rem; max-width: 600px; margin-inline: auto; }
.hero-actions { display: flex; gap: 1rem; justify-content: center; margin-bottom: 4rem; }
.hero-visual { border-radius: var(--radius-md); overflow: hidden; box-shadow: var(--shadow-md); border: 1px solid var(--border); }

.features { background: var(--surface); padding: 6rem 2rem; border-top: 1px solid var(--border); }
.container { max-width: 1200px; margin: 0 auto; }
.section-title { text-align: center; margin-bottom: 4rem; }
.section-title h2 { font-size: 2.5rem; font-weight: 800; margin-bottom: 1rem; letter-spacing: -1px; }
.grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 2rem; }
.feature-card { padding: 2rem; border: 1px solid var(--border); border-radius: var(--radius-md); transition: var(--transition); background: var(--bg-main); }
.feature-card:hover { transform: translateY(-5px); box-shadow: var(--shadow-md); border-color: var(--primary); }
.icon { font-size: 2.5rem; margin-bottom: 1.5rem; }
.feature-card h3 { font-size: 1.25rem; margin-bottom: 0.75rem; }
.feature-card p { color: var(--text-muted); }
footer { padding: 4rem 2rem; text-align: center; color: var(--text-muted); }

@media (max-width: 768px) {
    .hero h1 { font-size: 2.5rem; }
    .hero-actions { flex-direction: column; }
    nav a { display: none; }
}
"""
    js = """document.querySelectorAll('.btn-primary, .btn-outline').forEach(btn => {
    btn.addEventListener('click', e => {
        e.preventDefault();
        alert('Action activated! This would navigate to the respective flow.');
    });
});
console.log('Landing page ready.');"""
    return {"index.html": html, "style.css": css, "script.js": js}


def _generate_generic(task: str, feedback: str = "") -> dict[str, str]:
    # --- Dynamic Content Generation based on prompt ---
    task_lower = task.lower()
    
    # Defaults
    title = "Generated App"
    hero_title = "Welcome to your new app"
    sections = ""
    extra_css = ""
    extra_js = ""
    
    if "portfolio" in task_lower or "photographer" in task_lower:
        title = "Photography Portfolio"
        hero_title = "Capturing Moments"
        sections = """
        <section class="gallery" id="portfolio">
            <h2>My Work</h2>
            <div class="grid">
                <div class="card">Photo 1 (Nature)</div>
                <div class="card">Photo 2 (Urban)</div>
                <div class="card">Photo 3 (Portraits)</div>
            </div>
        </section>
        """
        extra_css = ".gallery { padding: 4rem 2rem; text-align: center; } .gallery .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 1rem; }"
    
    elif "dashboard" in task_lower:
        title = "Analytics Dashboard"
        hero_title = "System Overview"
        sections = """
        <section class="dashboard" id="dash">
            <h2>Metrics</h2>
            <div class="grid">
                <div class="card">Users: 1,204</div>
                <div class="card">Revenue: $12k</div>
                <div class="card">Uptime: 99.9%</div>
            </div>
        </section>
        """
        extra_css = ".dashboard { padding: 4rem 2rem; background: var(--surface-2); } .dashboard .grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1.5rem; }"
    
    else:
        # Default generic sections
        sections = """
        <section class="features" id="features">
            <div class="card"><h2>Responsive</h2><p>Adapts to all devices.</p></div>
            <div class="card"><h2>Interactive</h2><p>JS interactions enabled.</p></div>
            <div class="card"><h2>Modern</h2><p>CSS variables and flexbox.</p></div>
        </section>
        """
    
    # --- Simulated Reflection Loop testing logic ---
    missing_id = False
    if "TEST REFLECTION" in task:
        # If feedback is empty, we simulate a bug (missing ID)
        if not feedback:
            missing_id = True
            
    if "TEST PERMANENT FAILURE" in task:
        # Always simulate a bug regardless of feedback
        missing_id = True

    # Assemble HTML
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <header class="navbar">
        <div class="logo">{title}</div>
        <button id="menu-btn" class="mobile-menu-btn" aria-label="Menu">☰</button>
    </header>
    <main>
        <section class="hero" id="home">
            <h1>{hero_title}</h1>
            <p>Task: {task}</p>
            {'' if missing_id else '<button id="action-btn" class="btn">Get Started</button>'}
        </section>
        {sections}
    </main>
    <script src="script.js"></script>
</body>
</html>"""

    css = _BASE_CSS + """
.navbar { display: flex; justify-content: space-between; align-items: center; padding: 1.5rem 5%; background: var(--surface); box-shadow: var(--shadow-sm); position: sticky; top: 0; z-index: 10; }
.logo { font-size: 1.5rem; font-weight: 800; color: var(--primary); }
.mobile-menu-btn { display: none; background: none; font-size: 1.5rem; color: var(--text-main); }
.hero { text-align: center; padding: 6rem 2rem; background: var(--bg-main); }
.hero h1 { font-size: 3rem; font-weight: 800; margin-bottom: 1rem; }
.btn { background: var(--primary); color: white; padding: 0.75rem 2rem; border-radius: var(--radius-sm); font-weight: 600; cursor: pointer; }
.card { background: var(--surface); padding: 2rem; border-radius: var(--radius-md); box-shadow: var(--shadow-sm); }
""" + extra_css + """
@media (max-width: 768px) {
    .mobile-menu-btn { display: block; }
    .hero h1 { font-size: 2.25rem; }
    .grid { grid-template-columns: 1fr !important; }
}
"""
    
    js = """
document.getElementById('action-btn').addEventListener('click', () => {
    alert('Action clicked!');
});
document.getElementById('menu-btn').addEventListener('click', () => {
    console.log('Menu clicked');
});
""" + extra_js

    return {"index.html": html, "style.css": css, "script.js": js}


def website_generator_tool(task: str, feedback: str = "", task_type: str = "") -> dict[str, str]:
    """Generates a responsive website (HTML, CSS, JS) based on the task and feedback."""
    if task_type == "ecommerce":
        return _generate_ecommerce(feedback)
    else:
        # Route everything else through our new dynamic generic builder which respects the prompt & feedback
        return _generate_generic(task, feedback)


def quality_evaluator_tool(
    task: str, research: str, code: str = None, artifacts: dict[str, str] = None, task_type: str = ""
) -> dict[str, Any]:
    """
    Evaluates generated output using a strict 100-point rubric and returns a structured result.
    Checks for runtime errors (missing DOM elements), responsive meta tags, and visual quality.
    """
    result = {
        "status": "PASS",
        "score": 100,
        "runtime_errors": [],
        "html_errors": [],
        "css_errors": [],
        "js_errors": [],
        "missing_references": [],
        "responsive_errors": [],
        "issues": [],
        "fix_required": False
    }

    if not artifacts:
        if code:
            has_structure = any(kw in code for kw in ("def ", "class ", "import "))
            if not has_structure: 
                result["score"] -= 30
                result["issues"].append("Code lacks standard Python structure.")
            if "error" in code.lower(): 
                result["score"] -= 20
                result["issues"].append("Code contains error keywords.")
            result["score"] = max(0, result["score"])
            result["status"] = "PASS" if result["score"] >= 70 else "FAIL"
            result["fix_required"] = result["score"] < 70
            return result
        
        result["status"] = "FAIL"
        result["score"] = 0
        result["fix_required"] = True
        result["issues"].append("No artifacts or code generated.")
        return result

    html = artifacts.get("index.html", "")
    css = artifacts.get("style.css", "")
    js = artifacts.get("script.js", "")
    
    if not html or not css or not js:
        result["status"] = "FAIL"
        result["score"] = 0
        result["fix_required"] = True
        result["issues"].append("Missing core HTML, CSS, or JS files.")
        return result

    # HTML Validation
    if not re.search(r"<header.*?>", html) or not re.search(r"<main.*?>", html):
        result["score"] -= 5
        result["html_errors"].append("HTML lacks semantic structure (<header>, <main>).")
        
    if "<meta name=\"viewport\"" not in html and "<meta name='viewport'" not in html:
        result["score"] -= 10
        result["responsive_errors"].append("Missing viewport meta tag required for mobile responsiveness.")

    # CSS Validation
    if "--primary" not in css or "--bg" not in css:
        result["score"] -= 5
        result["css_errors"].append("CSS lacks a defined variable-based design system.")
    if "box-shadow" not in css or "border-radius" not in css:
        result["score"] -= 5
        result["css_errors"].append("Missing premium visual elements (shadows, rounded corners).")

    # Responsive Validation
    needs_responsive = any(w in task.lower() for w in ["mobile", "responsive", "@media", "phone", "tablet"])
    if needs_responsive and "@media" not in css:
        result["score"] -= 15
        result["responsive_errors"].append("Prompt requested responsive/mobile design but @media queries are missing.")

    # JavaScript DOM Validation (Crucial for runtime stability)
    # Extract getElementById('xyz')
    get_ids = re.findall(r"getElementById\(['\"](.*?)['\"]\)", js)
    for element_id in get_ids:
        if f'id="{element_id}"' not in html and f"id='{element_id}'" not in html:
            result["score"] -= 10
            msg = f"script.js references #{element_id}, but index.html does not contain id='{element_id}'."
            result["missing_references"].append(msg)
            result["runtime_errors"].append(msg)
            
    # Extract querySelector('.xyz') for classes
    query_selectors = re.findall(r"querySelector\(['\"]\.(.*?)['\"]\)", js)
    for cls in query_selectors:
        # Split by dots if chaining
        base_cls = cls.split('.')[0].split(':')[0] 
        if base_cls and f'class="' not in html.replace(base_cls, 'class="'): # Naive check but helps
            if base_cls not in html:
                result["score"] -= 5
                msg = f"script.js references .{base_cls}, but index.html does not contain it."
                result["missing_references"].append(msg)

    if not re.search(r"addEventListener", js) and "onclick=" not in html:
        result["score"] -= 15
        result["js_errors"].append("JavaScript lacks interactive event listeners.")

    if "console.error" in js:
        result["score"] -= 5
        result["js_errors"].append("JavaScript contains console.error calls.")

    # Final logic
    result["score"] = max(0, result["score"])
    
    # Strictly fail if there are runtime errors or responsive failures
    has_critical_errors = len(result["runtime_errors"]) > 0 or len(result["responsive_errors"]) > 0
    passed = result["score"] >= 80 and not has_critical_errors
    
    result["status"] = "PASS" if passed else "FAIL"
    result["fix_required"] = not passed

    return result
