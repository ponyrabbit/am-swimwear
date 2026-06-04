#!/usr/bin/env python3
"""
AM Swimwear Website - Python HTTP Server
Usage: python3 server.py [port]
Serves the same website as the PHP version, using the same SQLite database.
"""
import http.server
import sqlite3
import os
import re
import urllib.parse
import json
import mimetypes
import io
import shutil
from pathlib import Path

BASE = Path(__file__).parent
DATA_DIR = BASE / 'data'
DB_PATH = DATA_DIR / 'site.db'
UPLOAD_DIR = BASE / 'uploads'
ADMIN_SESSION = {}

def get_session_id(handler):
    cookie = handler.headers.get('Cookie', '')
    for part in cookie.split(';'):
        part = part.strip()
        if part.startswith('admin_session='):
            return part.split('=', 1)[1]
    return ''

def is_admin_logged_in(handler):
    sid = get_session_id(handler)
    return sid and sid in ADMIN_SESSION

# ============================================================
# Database
# ============================================================
def get_db():
    is_new = not DB_PATH.exists()
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    if is_new:
        init_db(conn)
    return conn

def init_db(conn):
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS settings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            key_name TEXT UNIQUE NOT NULL,
            value TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name_zh TEXT NOT NULL, name_en TEXT NOT NULL, name_my TEXT NOT NULL,
            sort_order INTEGER DEFAULT 0, visible INTEGER DEFAULT 1
        );
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_id INTEGER DEFAULT 0,
            name_zh TEXT NOT NULL, name_en TEXT NOT NULL, name_my TEXT NOT NULL,
            desc_zh TEXT DEFAULT '', desc_en TEXT DEFAULT '', desc_my TEXT DEFAULT '',
            price TEXT DEFAULT '', image TEXT DEFAULT '',
            sort_order INTEGER DEFAULT 0, visible INTEGER DEFAULT 1,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS banners (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            image TEXT DEFAULT '',
            title_zh TEXT DEFAULT '', title_en TEXT DEFAULT '', title_my TEXT DEFAULT '',
            link TEXT DEFAULT '', sort_order INTEGER DEFAULT 0
        );
    """)

    defaults = [
        ('brand_name', 'AM'),
        ('brand_slogan_zh', '重新定义泳装美学'),
        ('brand_slogan_en', 'Redefining Swimwear Aesthetics'),
        ('brand_slogan_my', 'Mentakrifkan Semula Estetika Pakaian Renang'),
        ('default_lang', 'zh'),
        ('contact_email', 'hello@amswim.com'),
        ('contact_phone', '+86 400-888-8888'),
        ('contact_wechat', 'AM_Swimwear'),
        ('contact_instagram', 'https://instagram.com/amswimwear'),
        ('contact_tiktok', 'https://tiktok.com/@amswimwear'),
        ('contact_address_zh', '中国广东省广州市'),
        ('contact_address_en', 'Guangzhou, Guangdong, China'),
        ('contact_address_my', 'Guangzhou, Guangdong, China'),
        ('footer_text_zh', '© 2026 AM Swimwear. 保留所有权利。'),
        ('footer_text_en', '© 2026 AM Swimwear. All Rights Reserved.'),
        ('footer_text_my', '© 2026 AM Swimwear. Hak Cipta Terpelihara.'),
        ('about_title_zh', '关于 AM'),
        ('about_title_en', 'About AM'),
        ('about_title_my', 'Tentang AM'),
        ('about_content_zh', 'AM 是一个专注于高品质泳装的品牌。我们致力于将时尚设计与舒适面料相结合，为每一位顾客打造完美的泳装体验。'),
        ('about_content_en', 'AM is a brand dedicated to high-quality swimwear. We combine fashionable design with comfortable fabrics to create the perfect swimwear experience for every customer.'),
        ('about_content_my', 'AM adalah jenama yang mengkhusus dalam pakaian renang berkualiti tinggi. Kami menggabungkan reka bentuk bergaya dengan fabrik selesa untuk mencipta pengalaman pakaian renang yang sempurna untuk setiap pelanggan.'),
        ('about_image', ''),
        ('admin_password', 'admin123'),
    ]
    conn.executemany("INSERT OR IGNORE INTO settings (key_name, value) VALUES (?, ?)", defaults)

    categories = [
        ('Burkini', 'Burkini', 'Burkini', 1),
        ('比基尼', 'Bikini', 'Bikini', 2),
        ('连体泳衣', 'One-Piece', 'One-Piece', 3),
        ('运动泳装', 'Active Swimwear', 'Pakaian Renang Aktif', 4),
        ('沙滩裙/罩衫', 'Beach Dress / Cover-up', 'Gaun Pantai / Cover-up', 5),
        ('男士泳裤', "Men's Swim Trunks", 'Seluar Renang Lelaki', 6),
    ]
    conn.executemany("INSERT OR IGNORE INTO categories (name_zh, name_en, name_my, sort_order) VALUES (?, ?, ?, ?)", categories)
    conn.commit()

def get_setting(key, default=''):
    conn = get_db()
    row = conn.execute("SELECT value FROM settings WHERE key_name = ?", (key,)).fetchone()
    return row['value'] if row else default

def set_setting(key, value):
    conn = get_db()
    conn.execute("INSERT INTO settings (key_name, value) VALUES (?, ?) ON CONFLICT(key_name) DO UPDATE SET value = ?", (key, value, value))
    conn.commit()

def get_categories():
    return get_db().execute("SELECT * FROM categories WHERE visible = 1 ORDER BY sort_order").fetchall()

def get_products(cat_id=None):
    db = get_db()
    if cat_id:
        return db.execute("SELECT p.*, c.name_zh as cat_zh, c.name_en as cat_en, c.name_my as cat_my FROM products p LEFT JOIN categories c ON p.category_id=c.id WHERE p.visible=1 AND p.category_id=? ORDER BY p.sort_order, p.id DESC", (cat_id,)).fetchall()
    return db.execute("SELECT p.*, c.name_zh as cat_zh, c.name_en as cat_en, c.name_my as cat_my FROM products p LEFT JOIN categories c ON p.category_id=c.id WHERE p.visible=1 ORDER BY p.sort_order, p.id DESC").fetchall()

def get_banners():
    return get_db().execute("SELECT * FROM banners ORDER BY sort_order").fetchall()

def h(text):
    if text is None: return ''
    return str(text).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')

def rget(row, key, default=''):
    """Safely get value from sqlite3.Row or dict"""
    if row is None: return default
    if hasattr(row, 'keys'):
        if key in row.keys(): return row[key]
    elif isinstance(row, dict):
        return row.get(key, default)
    return default

# ============================================================
# Template engine (simple string substitution)
# ============================================================
def render_template(filepath, context):
    with open(BASE / filepath, 'r', encoding='utf-8') as f:
        template = f.read()

    # Handle PHP-style includes
    def replace_php_include(match):
        inc_file = match.group(1).strip("'\"")
        inc_path = BASE / inc_file
        if inc_path.exists():
            with open(inc_path, 'r', encoding='utf-8') as f:
                return f.read()
        return ''

    template = re.sub(r'require(?:_once)?\s+__DIR__\s*\.\s*([\'\"][^\'\"]+[\'\"])', replace_php_include, template)
    template = re.sub(r'require(?:_once)?\s*\(?\s*__DIR__\s*\.\s*([\'\"][^\'\"]+[\'\"])\s*\)?', replace_php_include, template)

    # Simple PHP tag handling
    template = re.sub(r'<\?php[\s\S]*?\?>', '', template)  # Remove PHP blocks for now

    return template

def L(key_zh, key_en, key_my, lang):
    if lang == 'en': return key_en
    if lang == 'my': return key_my
    return key_zh

# ============================================================
# HTML Page Builders
# ============================================================
def build_index_html(lang, session_lang=None):
    if session_lang:
        lang = session_lang
    brand = get_setting('brand_name', 'AM')
    slogan = get_setting(f'brand_slogan_{lang}', get_setting('brand_slogan_zh'))
    categories = get_categories()
    banners = get_banners()

    def __(key):
        m = {
            'home': ('首页', 'Home', 'Utama'),
            'products': ('全部产品', 'Shop All', 'Semua'),
            'about': ('关于我们', 'About Us', 'Tentang Kami'),
            'contact': ('联系我们', 'Contact Us', 'Hubungi Kami'),
            'buy_now': ('查看详情', 'View Details', 'Lihat Butiran'),
            'view_all': ('查看全部', 'View All', 'Lihat Semua'),
            'follow_us': ('关注我们', 'Follow Us', 'Ikuti Kami'),
            'email': ('邮箱', 'Email', 'E-mel'),
            'phone': ('电话', 'Phone', 'Telefon'),
            'wechat': ('微信', 'WeChat', 'WeChat'),
            'address': ('地址', 'Address', 'Alamat'),
            'no_products': ('暂无产品', 'No products yet', 'Tiada produk'),
        }
        idx = 1 if lang == 'en' else (2 if lang == 'my' else 0)
        return m.get(key, (key, key, key))[idx]

    announce_text = {
        'zh': '🎉 AM 泳装新品上市 · 全球免邮 · 欢迎选购',
        'en': '🎉 AM Swimwear New Collection · Free Shipping Worldwide',
        'my': '🎉 AM Pakaian Renang Koleksi Baharu · Penghantaran Percuma',
    }.get(lang, '🎉 AM Swimwear New Collection')

    # Get banners and categories with products
    cats_with_products = [c for c in categories if get_products(c['id'])]
    used_banners = banners[:]

    # Build interleaved content: banner → category → banner → category ...
    content_blocks = ''
    for i, cat in enumerate(cats_with_products):
        # Insert banner before this category if available
        if i < len(used_banners):
            b = used_banners[i]
            title = rget(b, f'title_{lang}') or rget(b, 'title_zh')
            img_path = h(b['image']) + '?v=2'
            content_blocks += f'''
        <div class="hero-banner">
            <img src="{img_path}" alt="{h(title)}">
            <div class="hero-text"><h2>{h(title)}</h2></div>
        </div>'''

        # Category products
        cat_products = get_products(cat['id'])
        cards = []
        for p in cat_products:
            cards.append(build_product_card(p, lang, __))
        content_blocks += f'''
        <div class="category-block" id="cat-{cat['id']}">
            <div class="page-width">
                <h3 class="category-title">{h(rget(cat, f'name_{lang}', cat['name_zh']))}</h3>
                <div class="product-grid">{"".join(cards)}</div>
            </div>
        </div>'''

    # About section
    about_img = get_setting('about_image')
    about_title = get_setting(f'about_title_{lang}', get_setting('about_title_zh'))
    about_content = get_setting(f'about_content_{lang}', get_setting('about_content_zh'))
    about_content_html = about_content.replace('\n', '<br>')
    about_grid_class = 'about-grid' if about_img else 'about-grid no-img'
    about_img_html = f'<div class="about-image"><img src="{h(about_img)}" alt="{h(about_title)}" loading="lazy"></div>' if about_img else ''

    # Contact
    contact_items = []
    contact_items.append(f'''<div class="contact-item"><span class="contact-icon">✉</span><div><strong>{__("email")}</strong><a href="mailto:{h(get_setting("contact_email"))}">{h(get_setting("contact_email"))}</a></div></div>''')
    contact_items.append(f'''<div class="contact-item"><span class="contact-icon">✆</span><div><strong>{__("phone")}</strong><span>{h(get_setting("contact_phone"))}</span></div></div>''')
    contact_items.append(f'''<div class="contact-item"><span class="contact-icon">💬</span><div><strong>{__("wechat")}</strong><span>{h(get_setting("contact_wechat"))}</span></div></div>''')
    ig = get_setting('contact_instagram')
    if ig:
        contact_items.append(f'''<div class="contact-item"><span class="contact-icon">📷</span><div><strong>Instagram</strong><a href="{h(ig)}" target="_blank" rel="noopener">{h(ig)}</a></div></div>''')
    tk = get_setting('contact_tiktok')
    if tk:
        contact_items.append(f'''<div class="contact-item"><span class="contact-icon">🎵</span><div><strong>TikTok</strong><a href="{h(tk)}" target="_blank" rel="noopener">{h(tk)}</a></div></div>''')
    addr = get_setting(f'contact_address_{lang}')
    if addr:
        contact_items.append(f'''<div class="contact-item"><span class="contact-icon">⌂</span><div><strong>{__("address")}</strong><span>{h(addr)}</span></div></div>''')

    footer_text = get_setting(f'footer_text_{lang}', get_setting('footer_text_zh'))
    lang_class = lambda l: 'active' if lang == l else ''

    html = f'''<!DOCTYPE html>
<html lang="{'zh-CN' if lang == 'zh' else ('ms' if lang == 'my' else 'en')}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{h(brand)} | {h(slogan)}</title>
<link rel="stylesheet" href="assets/css/style.css?v=5">
</head>
<body>

<div class="announce-bar">{announce_text}</div>

<header class="header" id="header">
    <div class="header-inner">
        <div class="header-left">
            <button class="hamburger" id="hamburger" aria-label="Menu">☰</button>
            <a href="/" class="logo">{h(brand)}</a>
        </div>
        <nav class="header-nav" id="headerNav">
            <a href="/">{__("home")}</a>
            <a href="#about">{__("about")}</a>
            <a href="#contact">{__("contact")}</a>
        </nav>
        <div class="header-right">
            <div class="lang-switch">
                <a href="?lang=zh" class="{lang_class('zh')}">中文</a>
                <a href="?lang=en" class="{lang_class('en')}">EN</a>
                <a href="?lang=my" class="{lang_class('my')}">BM</a>
            </div>
        </div>
    </div>
</header>

<nav class="mobile-nav" id="mobileNav">
    <a href="/">{__("home")}</a>
    <a href="#about">{__("about")}</a>
    <a href="#contact">{__("contact")}</a>
</nav>

<section id="home" class="hero">{content_blocks}</section>

<section id="about" class="section about">
    <div class="page-width page-width--narrow">
        <div class="{about_grid_class}">
            {about_img_html}
            <div class="about-text">
                <h2 class="section-title">{h(about_title)}</h2>
                <p>{about_content_html}</p>
            </div>
        </div>
    </div>
</section>

<section id="contact" class="section section-alt">
    <div class="page-width page-width--narrow">
        <div class="section-header">
            <h2 class="section-title">{__("contact")}</h2>
        </div>
        <div class="contact-grid">{"".join(contact_items)}</div>
    </div>
</section>

<footer class="footer">
    <div class="page-width page-width--narrow">

<button class="back-to-top" id="backToTop" aria-label="Back to top">↑</button>
<script src="assets/js/main.js?v=5"></script>
</body>
</html>'''
    return html.encode('utf-8')

def build_product_card(p, lang, __):
    img = p['image']
    img_html = f'<img src="{h(img)}" alt="{h(rget(p, f"name_{lang}", p["name_zh"]))}" loading="lazy">' if img else '<div class="product-card-placeholder"></div>'
    price = f'<span class="product-card-price">{h(p["price"])}</span>' if p['price'] else ''
    desc = rget(p, f'desc_{lang}')
    desc_html = f'<p class="product-card-desc">{h(desc)}</p>' if desc else ''
    name = h(rget(p, f'name_{lang}', p['name_zh']))
    pid = p['id']
    return f'''<a href="/product?id={pid}" class="product-card">
        <div class="product-card-image">
            {img_html}
        </div>
        <div class="product-card-info">
            <p class="product-card-name">{name}</p>
            {price}
            {desc_html}
        </div>
    </a>'''

def build_product_detail(pid, lang):
    db = get_db()
    p = db.execute("SELECT p.*, c.name_zh as cat_zh, c.name_en as cat_en, c.name_my as cat_my FROM products p LEFT JOIN categories c ON p.category_id=c.id WHERE p.id=?", (pid,)).fetchone()
    if not p:
        return None

    brand = get_setting('brand_name', 'AM')
    slogan = get_setting(f'brand_slogan_{lang}', get_setting('brand_slogan_zh'))
    name = rget(p, f'name_{lang}', p['name_zh'])
    desc = rget(p, f'desc_{lang}', '')
    price = h(p['price']) if p['price'] else ''
    cat_name = rget(p, f'cat_{lang}', rget(p, 'cat_zh', ''))
    img = h(p['image']) if p['image'] else ''

    lang_class = lambda l: 'active' if lang == l else ''
    footer_text = get_setting(f'footer_text_{lang}', get_setting('footer_text_zh'))

    html = f'''<!DOCTYPE html>
<html lang="{'zh-CN' if lang == 'zh' else ('ms' if lang == 'my' else 'en')}">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{h(name)} | {h(brand)}</title>
<link rel="stylesheet" href="assets/css/style.css?v=5">
</head>
<body>

<div class="announce-bar">{"🎉 AM Swimwear"}</div>

<header class="header">
    <div class="header-inner">
        <div class="header-left">
            <a href="/" class="logo">{h(brand)}</a>
        </div>
        <nav class="header-nav">
            <a href="/">← {'返回首页' if lang == 'zh' else ('Back' if lang == 'en' else 'Kembali')}</a>
        </nav>
        <div class="header-right">
            <div class="lang-switch">
                <a href="/product?id={pid}&lang=zh" class="{lang_class('zh')}">中文</a>
                <a href="/product?id={pid}&lang=en" class="{lang_class('en')}">EN</a>
                <a href="/product?id={pid}&lang=my" class="{lang_class('my')}">BM</a>
            </div>
        </div>
    </div>
</header>

<div class="product-detail">
    <div class="pd-back">
        <div class="page-width">
            <a href="/" class="pd-back-link">← {'返回首页' if lang == 'zh' else ('Back to Home' if lang == 'en' else 'Kembali')}</a>
        </div>
    </div>
    <div class="page-width">
        <div class="pd-grid">
            <div class="pd-image">
                {f'<img src="{img}" alt="{h(name)}">' if img else '<div class="pd-image-placeholder"></div>'}
            </div>
            <div class="pd-info">
                <p class="pd-category">{h(cat_name)}</p>
                <h1 class="pd-name">{h(name)}</h1>
                {f'<p class="pd-price">{price}</p>' if price else ''}
                <div class="pd-divider"></div>
                {f'<p class="pd-description">{h(desc).replace(chr(10), "<br>")}</p>' if desc else ''}
                <div class="pd-actions">
                    <button class="pd-buy" disabled>{'查看详情' if lang == 'zh' else ('View Details' if lang == 'en' else 'Lihat Butiran')}</button>
                    <p class="pd-note">{'购买功能即将上线' if lang == 'zh' else ('Coming Soon' if lang == 'en' else 'Akan Datang')}</p>
                </div>
            </div>
        </div>
    </div>
</div>

<footer class="footer">
    <div class="page-width page-width--narrow">
        <div class="footer-grid">
            <div class="footer-brand">
                <h3>{h(brand)}</h3>
                <p>{h(slogan)}</p>
            </div>
        </div>
        <div class="footer-bottom"><p>{h(footer_text)}</p></div>
    </div>
</footer>

</body>
</html>'''
    return html.encode('utf-8')

# ============================================================
# Admin HTML
# ============================================================
ADMIN_CSS = '''<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;background:#f5f5f5;color:#333}
.admin-wrap{display:flex;min-height:100vh}
.sidebar{width:220px;background:#1a1a2e;color:#fff;flex-shrink:0}
.sidebar .logo{padding:24px 20px;font-size:20px;font-weight:700;border-bottom:1px solid rgba(255,255,255,.1)}
.sidebar .logo span{color:#8ab4f8}
.sidebar nav a{display:block;padding:14px 20px;color:rgba(255,255,255,.7);text-decoration:none;font-size:14px;transition:.15s;border-left:3px solid transparent}
.sidebar nav a:hover,.sidebar nav a.active{color:#fff;background:rgba(255,255,255,.06);border-left-color:#8ab4f8}
.main{flex:1;display:flex;flex-direction:column}
.topbar{background:#fff;padding:16px 28px;display:flex;justify-content:space-between;align-items:center;box-shadow:0 1px 4px rgba(0,0,0,.04)}
.topbar h2{font-size:18px;font-weight:600}
.topbar a{color:#888;text-decoration:none;font-size:14px}
.topbar a:hover{color:#333}
.content{padding:28px;flex:1}
.card{background:#fff;border-radius:6px;box-shadow:0 1px 6px rgba(0,0,0,.04);padding:24px;margin-bottom:20px}
.card h3{font-size:16px;margin-bottom:18px;color:#1a1a2e}
.btn{display:inline-block;padding:8px 18px;border-radius:4px;font-size:14px;cursor:pointer;border:none;text-decoration:none;transition:.15s}
.btn-primary{background:#1a1a2e;color:#fff}
.btn-primary:hover{background:#333}
.btn-danger{background:#e74c3c;color:#fff}
.btn-danger:hover{background:#c0392b}
.btn-sm{padding:5px 12px;font-size:13px}
table{width:100%;border-collapse:collapse}
table th,table td{padding:12px;text-align:left;border-bottom:1px solid #f0f0f0;font-size:14px}
table th{color:#888;font-weight:500}
table img.preview{width:60px;height:60px;object-fit:cover;border-radius:4px}
.form-group{margin-bottom:16px}
.form-group label{display:block;margin-bottom:6px;font-size:14px;font-weight:500;color:#555}
.form-group input[type="text"],.form-group input[type="url"],.form-group input[type="number"],.form-group input[type="file"],.form-group textarea,.form-group select{width:100%;padding:9px 12px;border:1px solid #e0e0e0;border-radius:4px;font-size:14px;outline:none;font-family:inherit}
.form-group input:focus,.form-group textarea:focus,.form-group select:focus{border-color:#1a1a2e}
.form-group textarea{resize:vertical;min-height:80px}
.form-row{display:grid;grid-template-columns:1fr 1fr 1fr;gap:16px}
.form-row-2{display:grid;grid-template-columns:1fr 1fr;gap:16px}
label .hint{font-weight:400;color:#aaa;font-size:12px;margin-left:6px}
@media(max-width:768px){.admin-wrap{flex-direction:column}.sidebar{width:100%}.sidebar nav{display:flex;overflow-x:auto}.sidebar nav a{white-space:nowrap;border-left:none;border-bottom:3px solid transparent}.sidebar nav a.active{border-left-color:transparent;border-bottom-color:#8ab4f8}.form-row,.form-row-2{grid-template-columns:1fr}}
.msg-success{background:#e8f5e9;color:#2e7d32;padding:10px 16px;border-radius:4px;margin-bottom:16px}
.msg-error{background:#ffebee;color:#c62828;padding:10px 16px;border-radius:4px;margin-bottom:16px}
.login-box{background:#fff;padding:40px;border-radius:8px;box-shadow:0 2px 20px rgba(0,0,0,.08);width:360px;max-width:90vw;margin:0 auto}
.login-box h1{text-align:center;font-size:28px;margin-bottom:8px;color:#1a1a2e}
.login-box p{text-align:center;color:#888;margin-bottom:28px;font-size:14px}
.login-box input[type="password"]{width:100%;padding:12px 16px;border:1px solid #e0e0e0;border-radius:4px;font-size:15px;outline:none}
.login-box input[type="password"]:focus{border-color:#1a1a2e}
.login-box button{width:100%;padding:12px;margin-top:20px;background:#1a1a2e;color:#fff;border:none;border-radius:4px;font-size:15px;cursor:pointer;transition:.2s}
.login-box button:hover{background:#333}
.centered{display:flex;justify-content:center;align-items:center;min-height:100vh;background:#f5f5f5}
</style>'''

def admin_sidebar(current):
    items = [
        ('/admin/dashboard', '控制台', '📋'),
        ('/admin/products', '产品管理', '📦'),
        ('/admin/categories', '分类管理', '📂'),
        ('/admin/banners', '横幅管理', '🖼️'),
        ('/admin/settings', '网站设置', '⚙️'),
    ]
    links = []
    for url, name, icon in items:
        cls = 'active' if current == name else ''
        links.append(f'<a href="{url}" class="{cls}">{icon} {name}</a>')
    links.append(f'<a href="/" target="_blank">🔗 查看网站</a>')
    return "".join(links)

def admin_header_html(current='控制台'):
    return f'''<!DOCTYPE html><html lang="zh-CN">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>{current} - AM 后台管理</title>{ADMIN_CSS}</head>
<body><div class="admin-wrap">
<aside class="sidebar"><div class="logo">AM <span>后台管理</span></div><nav>{admin_sidebar(current)}</nav></aside>
<div class="main"><div class="topbar"><h2>{current}</h2><a href="/admin/logout">退出登录</a></div><div class="content">'''

ADMIN_FOOTER = '</div></div></div></body></html>'

def build_admin_login(error=''):
    err_html = f'<p class="msg-error">{error}</p>' if error else ''
    return f'''<!DOCTYPE html><html lang="zh-CN">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>AM 后台管理 - 登录</title>{ADMIN_CSS}</head>
<body><div class="centered"><div class="login-box">
<h1>AM 后台管理</h1><p>请输入管理密码</p>
<form method="post"><input type="password" name="password" placeholder="管理密码" required autofocus>
<button type="submit">登 录</button></form>{err_html}</div></div></body></html>'''

def build_admin_dashboard():
    db = get_db()
    pcount = db.execute("SELECT COUNT(*) FROM products").fetchone()[0]
    ccount = db.execute("SELECT COUNT(*) FROM categories").fetchone()[0]
    bcount = db.execute("SELECT COUNT(*) FROM banners").fetchone()[0]
    return admin_header_html('控制台') + f'''
<div class="card"><h3>欢迎使用 AM 网站管理系统</h3><p style="color:#888;font-size:14px;">通过左侧菜单管理产品、分类、横幅和网站设置。</p></div>
<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:16px">
<div class="card" style="text-align:center"><div style="font-size:36px;font-weight:700;color:#1a1a2e">{pcount}</div><div style="color:#888;margin-top:8px">产品数量</div></div>
<div class="card" style="text-align:center"><div style="font-size:36px;font-weight:700;color:#1a1a2e">{ccount}</div><div style="color:#888;margin-top:8px">产品分类</div></div>
<div class="card" style="text-align:center"><div style="font-size:36px;font-weight:700;color:#1a1a2e">{bcount}</div><div style="color:#888;margin-top:8px">横幅图片</div></div>
</div>
<div class="card"><h3>快速操作</h3>
<a href="/admin/products?action=new" class="btn btn-primary">+ 添加新产品</a>
<a href="/admin/banners?action=new" class="btn btn-primary" style="margin-left:8px">+ 添加横幅</a>
<a href="/admin/settings" class="btn btn-primary" style="margin-left:8px">⚙ 网站设置</a></div>
''' + ADMIN_FOOTER

def build_admin_products(parsed, msg=''):
    db = get_db()
    action = parsed.get('action', ['list'])[0] if 'action' in parsed else 'list'

    if action == 'list':
        products = db.execute("SELECT p.*, c.name_zh as cat_zh FROM products p LEFT JOIN categories c ON p.category_id=c.id ORDER BY p.sort_order, p.id DESC").fetchall()
        msg_html = f'<div class="msg-success">{msg}</div>' if msg else ''
        rows = []
        for p in products:
            img_cell = f'<img class="preview" src="/{h(p["image"])}" alt="">' if p['image'] else '<span style="color:#ccc">无图</span>'
            visible = '✅ 显示' if p['visible'] else '❌ 隐藏'
            rows.append(f'''<tr>
                <td>{img_cell}</td><td>{h(p['name_zh'])}</td><td>{h(p['cat_zh'] or '-')}</td>
                <td>{h(p['price'])}</td><td>{p['sort_order']}</td><td>{visible}</td>
                <td><a href="/admin/products?action=edit&id={p['id']}" class="btn btn-primary btn-sm">编辑</a>
                <a href="/admin/products?action=delete&id={p['id']}" class="btn btn-danger btn-sm" onclick="return confirm('确定删除？')">删除</a></td>
            </tr>''')
        if not rows:
            rows = ['<tr><td colspan="7" style="text-align:center;color:#aaa;padding:40px">暂无产品</td></tr>']
        return admin_header_html('产品管理') + msg_html + f'''
        <div class="card"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:16px">
        <h3 style="margin:0">产品列表</h3><a href="/admin/products?action=new" class="btn btn-primary">+ 添加新产品</a></div>
        <table><thead><tr><th>图片</th><th>产品名称(中文)</th><th>分类</th><th>价格</th><th>排序</th><th>状态</th><th>操作</th></tr></thead>
        <tbody>{"".join(rows)}</tbody></table></div>''' + ADMIN_FOOTER

    elif action == 'delete':
        pid = int(parsed.get('id', ['0'])[0])
        db.execute("DELETE FROM products WHERE id=?", (pid,))
        db.commit()
        return build_admin_products({}, '产品已删除')

    elif action in ('new', 'edit'):
        is_new = action == 'new'
        pid = int(parsed.get('id', ['0'])[0]) if not is_new else 0
        product = {'category_id': 0, 'name_zh': '', 'name_en': '', 'name_my': '', 'desc_zh': '', 'desc_en': '', 'desc_my': '', 'price': '', 'image': '', 'sort_order': 0, 'visible': 1}
        if not is_new and pid > 0:
            row = db.execute("SELECT * FROM products WHERE id=?", (pid,)).fetchone()
            if row: product = dict(row)

        cats = get_categories()
        cat_options = '<option value="0">未分类</option>'
        for c in cats:
            sel = 'selected' if product['category_id'] == c['id'] else ''
            cat_options += f'<option value="{c["id"]}" {sel}>{h(c["name_zh"])}</option>'

        checked = 'checked' if product['visible'] else ''
        img_preview = f'<div style="margin-top:8px"><img src="/{h(product["image"])}" style="max-width:200px;border-radius:4px"></div>' if product['image'] else ''
        title = '添加新产品' if is_new else '编辑产品'
        msg_html = f'<div class="msg-success">{msg}</div>' if msg else ''

        return admin_header_html('产品管理') + msg_html + f'''
        <div class="card"><h3>{title}</h3>
        <form method="post" enctype="multipart/form-data">
        <input type="hidden" name="old_image" value="{h(product["image"])}">
        <input type="hidden" name="id" value="{pid}">
        <input type="hidden" name="save" value="1">
        <div class="form-row">
            <div class="form-group"><label>产品名称 - 中文 <span class="hint">必填</span></label><input type="text" name="name_zh" value="{h(product["name_zh"])}" required></div>
            <div class="form-group"><label>产品名称 - English</label><input type="text" name="name_en" value="{h(product["name_en"])}"></div>
            <div class="form-group"><label>产品名称 - BM</label><input type="text" name="name_my" value="{h(product["name_my"])}"></div>
        </div>
        <div class="form-row">
            <div class="form-group"><label>产品描述 - 中文</label><textarea name="desc_zh" rows="3">{h(product["desc_zh"])}</textarea></div>
            <div class="form-group"><label>产品描述 - English</label><textarea name="desc_en" rows="3">{h(product["desc_en"])}</textarea></div>
            <div class="form-group"><label>产品描述 - BM</label><textarea name="desc_my" rows="3">{h(product["desc_my"])}</textarea></div>
        </div>
        <div class="form-row-2">
            <div class="form-group"><label>产品分类</label><select name="category_id">{cat_options}</select></div>
            <div class="form-group"><label>价格</label><input type="text" name="price" value="{h(product["price"])}" placeholder="如: $39.00"></div>
        </div>
        <div class="form-row-2">
            <div class="form-group"><label>产品图片</label><input type="file" name="image" accept="image/*" style="padding:8px">{img_preview}</div>
            <div class="form-group"><label>排序</label><input type="number" name="sort_order" value="{product["sort_order"]}" style="width:120px"></div>
        </div>
        <div class="form-group"><label><input type="checkbox" name="visible" value="1" {checked}> 在网站显示</label></div>
        <button type="submit" class="btn btn-primary">保存</button>
        <a href="/admin/products" class="btn" style="border:1px solid #e0e0e0;color:#666;margin-left:8px">返回列表</a>
        </form></div>''' + ADMIN_FOOTER

    return admin_header_html('产品管理') + ADMIN_FOOTER

def build_admin_categories(parsed, msg=''):
    db = get_db()
    action = parsed.get('action', ['list'])[0] if 'action' in parsed else 'list'

    if action == 'list':
        cats = db.execute("SELECT c.*, (SELECT COUNT(*) FROM products WHERE category_id=c.id) as pc FROM categories c ORDER BY c.sort_order").fetchall()
        msg_html = f'<div class="msg-success">{msg}</div>' if msg else ''
        rows = []
        for c in cats:
            visible = '✅ 显示' if c['visible'] else '❌ 隐藏'
            rows.append(f'''<tr><td>{c['sort_order']}</td><td>{h(c['name_zh'])}</td><td>{h(c['name_en'])}</td>
                <td>{h(c['name_my'])}</td><td>{c['pc']}</td><td>{visible}</td>
                <td><a href="/admin/categories?action=edit&id={c['id']}" class="btn btn-primary btn-sm">编辑</a>
                <a href="/admin/categories?action=delete&id={c['id']}" class="btn btn-danger btn-sm" onclick="return confirm('确定删除？')">删除</a></td></tr>''')
        return admin_header_html('分类管理') + msg_html + f'''
        <div class="card"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:16px">
        <h3 style="margin:0">分类列表</h3><a href="/admin/categories?action=new" class="btn btn-primary">+ 添加分类</a></div>
        <table><thead><tr><th>排序</th><th>中文名</th><th>English</th><th>BM</th><th>产品数</th><th>状态</th><th>操作</th></tr></thead>
        <tbody>{"".join(rows)}</tbody></table></div>''' + ADMIN_FOOTER

    elif action == 'delete':
        cid = int(parsed.get('id', ['0'])[0])
        db.execute("DELETE FROM categories WHERE id=?", (cid,))
        db.commit()
        return build_admin_categories({}, '分类已删除')

    elif action in ('new', 'edit'):
        is_new = action == 'new'
        cid = int(parsed.get('id', ['0'])[0]) if not is_new else 0
        cat = {'name_zh': '', 'name_en': '', 'name_my': '', 'sort_order': 0, 'visible': 1}
        if not is_new and cid > 0:
            row = db.execute("SELECT * FROM categories WHERE id=?", (cid,)).fetchone()
            if row: cat = dict(row)
        checked = 'checked' if cat['visible'] else ''
        title = '添加分类' if is_new else '编辑分类'
        msg_html = f'<div class="msg-success">{msg}</div>' if msg else ''
        return admin_header_html('分类管理') + msg_html + f'''
        <div class="card"><h3>{title}</h3>
        <form method="post"><input type="hidden" name="id" value="{cid}"><input type="hidden" name="save" value="1">
        <div class="form-row">
            <div class="form-group"><label>分类名称 - 中文</label><input type="text" name="name_zh" value="{h(cat["name_zh"])}" required></div>
            <div class="form-group"><label>分类名称 - English</label><input type="text" name="name_en" value="{h(cat["name_en"])}"></div>
            <div class="form-group"><label>分类名称 - BM</label><input type="text" name="name_my" value="{h(cat["name_my"])}"></div>
        </div>
        <div class="form-group"><label>排序</label><input type="number" name="sort_order" value="{cat["sort_order"]}" style="width:120px"></div>
        <div class="form-group"><label><input type="checkbox" name="visible" value="1" {checked}> 在网站显示</label></div>
        <button type="submit" class="btn btn-primary">保存</button>
        <a href="/admin/categories" class="btn" style="border:1px solid #e0e0e0;color:#666;margin-left:8px">返回列表</a>
        </form></div>''' + ADMIN_FOOTER
    return admin_header_html('分类管理') + ADMIN_FOOTER

def build_admin_banners(parsed, msg=''):
    db = get_db()
    action = parsed.get('action', ['list'])[0] if 'action' in parsed else 'list'

    if action == 'list':
        banners = db.execute("SELECT * FROM banners ORDER BY sort_order").fetchall()
        msg_html = f'<div class="msg-success">{msg}</div>' if msg else ''
        rows = []
        for b in banners:
            img_cell = f'<img class="preview" src="/{h(b["image"])}" alt="" style="width:120px;height:auto">' if b['image'] else '<span style="color:#ccc">无图</span>'
            rows.append(f'''<tr><td>{img_cell}</td><td>{h(b['title_zh'] or '-')}</td><td>{b['sort_order']}</td>
                <td><a href="/admin/banners?action=edit&id={b['id']}" class="btn btn-primary btn-sm">编辑</a>
                <a href="/admin/banners?action=delete&id={b['id']}" class="btn btn-danger btn-sm" onclick="return confirm('确定删除？')">删除</a></td></tr>''')
        if not rows:
            rows = ['<tr><td colspan="4" style="text-align:center;color:#aaa;padding:40px">暂无横幅</td></tr>']
        return admin_header_html('横幅管理') + msg_html + f'''
        <div class="card"><div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:16px">
        <h3 style="margin:0">横幅列表</h3><a href="/admin/banners?action=new" class="btn btn-primary">+ 添加横幅</a></div>
        <table><thead><tr><th>图片</th><th>标题(中文)</th><th>排序</th><th>操作</th></tr></thead>
        <tbody>{"".join(rows)}</tbody></table></div>''' + ADMIN_FOOTER

    elif action == 'delete':
        bid = int(parsed.get('id', ['0'])[0])
        db.execute("DELETE FROM banners WHERE id=?", (bid,))
        db.commit()
        return build_admin_banners({}, '横幅已删除')

    elif action in ('new', 'edit'):
        is_new = action == 'new'
        bid = int(parsed.get('id', ['0'])[0]) if not is_new else 0
        banner = {'image': '', 'title_zh': '', 'title_en': '', 'title_my': '', 'link': '', 'sort_order': 0}
        if not is_new and bid > 0:
            row = db.execute("SELECT * FROM banners WHERE id=?", (bid,)).fetchone()
            if row: banner = dict(row)
        title = '添加横幅' if is_new else '编辑横幅'
        img_html = f'<div style="margin-top:8px"><img src="/{h(banner["image"])}" style="max-width:400px;border-radius:4px"></div>' if banner['image'] else ''
        msg_html = f'<div class="msg-success">{msg}</div>' if msg else ''
        return admin_header_html('横幅管理') + msg_html + f'''
        <div class="card"><h3>{title}</h3>
        <form method="post" enctype="multipart/form-data">
        <input type="hidden" name="old_image" value="{h(banner["image"])}">
        <input type="hidden" name="id" value="{bid}"><input type="hidden" name="save" value="1">
        <div class="form-group"><label>横幅图片 <span class="hint">建议尺寸 1920x900</span></label><input type="file" name="image" accept="image/*" style="padding:8px">{img_html}</div>
        <div class="form-row">
            <div class="form-group"><label>标题 - 中文</label><input type="text" name="title_zh" value="{h(banner["title_zh"])}"></div>
            <div class="form-group"><label>标题 - English</label><input type="text" name="title_en" value="{h(banner["title_en"])}"></div>
            <div class="form-group"><label>标题 - BM</label><input type="text" name="title_my" value="{h(banner["title_my"])}"></div>
        </div>
        <div class="form-row-2">
            <div class="form-group"><label>点击链接</label><input type="text" name="link" value="{h(banner["link"])}"></div>
            <div class="form-group"><label>排序</label><input type="number" name="sort_order" value="{banner["sort_order"]}" style="width:120px"></div>
        </div>
        <button type="submit" class="btn btn-primary">保存</button><a href="/admin/banners" class="btn" style="border:1px solid #e0e0e0;color:#666;margin-left:8px">返回列表</a></form></div>''' + ADMIN_FOOTER
    return admin_header_html('横幅管理') + ADMIN_FOOTER

def build_admin_settings(msg=''):
    def sv(key, default=''):
        return h(get_setting(key, default))
    def sel(lang):
        return 'selected' if get_setting('default_lang', 'zh') == lang else ''
    abt_img = get_setting('about_image')
    abt_img_html = f'<div style="margin-top:8px"><img src="/{h(abt_img)}" style="max-width:300px;border-radius:4px"></div>' if abt_img else ''
    msg_html = f'<div class="msg-success">{msg}</div>' if msg else ''

    return admin_header_html('网站设置') + msg_html + f'''
    <form method="post" enctype="multipart/form-data">
    <div class="card"><h3>🏷️ 品牌信息</h3>
    <div class="form-row-2">
        <div class="form-group"><label>品牌名称</label><input type="text" name="brand_name" value="{sv('brand_name')}"></div>
        <div class="form-group"><label>默认语言</label><select name="default_lang"><option value="zh" {sel('zh')}>中文</option><option value="en" {sel('en')}>English</option><option value="my" {sel('my')}>Bahasa Melayu</option></select></div>
    </div>
    <div class="form-row">
        <div class="form-group"><label>口号-中文</label><input type="text" name="brand_slogan_zh" value="{sv('brand_slogan_zh')}"></div>
        <div class="form-group"><label>口号-EN</label><input type="text" name="brand_slogan_en" value="{sv('brand_slogan_en')}"></div>
        <div class="form-group"><label>口号-BM</label><input type="text" name="brand_slogan_my" value="{sv('brand_slogan_my')}"></div>
    </div></div>
    <div class="card"><h3>🔐 修改管理密码</h3>
    <div class="form-group"><label>新密码 <span class="hint">留空不修改，至少4位</span></label><input type="text" name="new_password" placeholder="输入新密码" style="width:260px"></div></div>
    <div class="card"><h3>📞 联系方式</h3>
    <div class="form-row-2">
        <div class="form-group"><label>邮箱</label><input type="text" name="contact_email" value="{sv('contact_email')}"></div>
        <div class="form-group"><label>电话</label><input type="text" name="contact_phone" value="{sv('contact_phone')}"></div>
    </div>
    <div class="form-row-2">
        <div class="form-group"><label>微信</label><input type="text" name="contact_wechat" value="{sv('contact_wechat')}"></div>
        <div class="form-group"><label>Instagram</label><input type="url" name="contact_instagram" value="{sv('contact_instagram')}"></div>
    </div>
    <div class="form-group"><label>TikTok</label><input type="url" name="contact_tiktok" value="{sv('contact_tiktok')}"></div>
    <div class="form-row">
        <div class="form-group"><label>地址-中文</label><input type="text" name="contact_address_zh" value="{sv('contact_address_zh')}"></div>
        <div class="form-group"><label>地址-EN</label><input type="text" name="contact_address_en" value="{sv('contact_address_en')}"></div>
        <div class="form-group"><label>地址-BM</label><input type="text" name="contact_address_my" value="{sv('contact_address_my')}"></div>
    </div></div>
    <div class="card"><h3>📝 关于我们</h3>
    <div class="form-row">
        <div class="form-group"><label>标题-中文</label><input type="text" name="about_title_zh" value="{sv('about_title_zh')}"></div>
        <div class="form-group"><label>标题-EN</label><input type="text" name="about_title_en" value="{sv('about_title_en')}"></div>
        <div class="form-group"><label>标题-BM</label><input type="text" name="about_title_my" value="{sv('about_title_my')}"></div>
    </div>
    <div class="form-row">
        <div class="form-group"><label>内容-中文</label><textarea name="about_content_zh" rows="4">{sv('about_content_zh')}</textarea></div>
        <div class="form-group"><label>内容-EN</label><textarea name="about_content_en" rows="4">{sv('about_content_en')}</textarea></div>
        <div class="form-group"><label>内容-BM</label><textarea name="about_content_my" rows="4">{sv('about_content_my')}</textarea></div>
    </div>
    <div class="form-group"><label>关于我们图片</label><input type="file" name="about_image" accept="image/*" style="padding:8px">{abt_img_html}</div></div>
    <div class="card"><h3>📄 页脚信息</h3>
    <div class="form-row">
        <div class="form-group"><label>页脚-中文</label><input type="text" name="footer_text_zh" value="{sv('footer_text_zh')}"></div>
        <div class="form-group"><label>页脚-EN</label><input type="text" name="footer_text_en" value="{sv('footer_text_en')}"></div>
        <div class="form-group"><label>页脚-BM</label><input type="text" name="footer_text_my" value="{sv('footer_text_my')}"></div>
    </div></div>
    <button type="submit" class="btn btn-primary" style="font-size:16px;padding:12px 36px">💾 保存所有设置</button></form>''' + ADMIN_FOOTER

# ============================================================
# File upload handler
# ============================================================
def handle_upload(file_item, subdir='products'):
    if not file_item or not file_item.filename:
        return ''
    ext = os.path.splitext(file_item.filename)[1].lower()
    if ext not in ('.jpg', '.jpeg', '.png', '.gif', '.webp'):
        return ''
    import uuid
    filename = uuid.uuid4().hex + ext
    dir_path = UPLOAD_DIR / subdir
    dir_path.mkdir(parents=True, exist_ok=True)
    filepath = dir_path / filename
    with open(filepath, 'wb') as f:
        f.write(file_item.file.read())
    return f'uploads/{subdir}/{filename}'

def handle_admin_post(path, parsed, form):
    """Handle POST to admin endpoints. Returns (html, redirect_url_or_None)"""
    db = get_db()

    if path == '/admin/login':
        password = form.get('password', [''])[0]
        if password == get_setting('admin_password', 'admin123'):
            return None, '/admin/dashboard'
        return build_admin_login('密码错误，请重试'), None

    # Product save
    if path == '/admin/products' and 'save' in form:
        pid = int(form.get('id', ['0'])[0])
        data = {
            'category_id': int(form.get('category_id', ['0'])[0]),
            'name_zh': form.get('name_zh', [''])[0],
            'name_en': form.get('name_en', [''])[0],
            'name_my': form.get('name_my', [''])[0],
            'desc_zh': form.get('desc_zh', [''])[0],
            'desc_en': form.get('desc_en', [''])[0],
            'desc_my': form.get('desc_my', [''])[0],
            'price': form.get('price', [''])[0],
            'sort_order': int(form.get('sort_order', ['0'])[0]),
            'visible': 1 if 'visible' in form else 0,
        }
        image_path = form.get('old_image', [''])[0]
        if 'image' in form and form['image'][0].filename:
            uploaded = handle_upload(form['image'][0])
            if uploaded: image_path = uploaded

        if pid > 0:
            db.execute("UPDATE products SET category_id=?, name_zh=?, name_en=?, name_my=?, desc_zh=?, desc_en=?, desc_my=?, price=?, image=?, sort_order=?, visible=? WHERE id=?",
                       (data['category_id'], data['name_zh'], data['name_en'], data['name_my'], data['desc_zh'], data['desc_en'], data['desc_my'], data['price'], image_path, data['sort_order'], data['visible'], pid))
            db.commit()
            return build_admin_products({}, '产品已更新'), None
        else:
            db.execute("INSERT INTO products (category_id, name_zh, name_en, name_my, desc_zh, desc_en, desc_my, price, image, sort_order, visible) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                       (data['category_id'], data['name_zh'], data['name_en'], data['name_my'], data['desc_zh'], data['desc_en'], data['desc_my'], data['price'], image_path, data['sort_order'], data['visible']))
            db.commit()
            return build_admin_products({}, '产品已添加'), None

    # Category save
    if path == '/admin/categories' and 'save' in form:
        cid = int(form.get('id', ['0'])[0])
        data = {
            'name_zh': form.get('name_zh', [''])[0],
            'name_en': form.get('name_en', [''])[0],
            'name_my': form.get('name_my', [''])[0],
            'sort_order': int(form.get('sort_order', ['0'])[0]),
            'visible': 1 if 'visible' in form else 0,
        }
        if cid > 0:
            db.execute("UPDATE categories SET name_zh=?, name_en=?, name_my=?, sort_order=?, visible=? WHERE id=?",
                       (data['name_zh'], data['name_en'], data['name_my'], data['sort_order'], data['visible'], cid))
        else:
            db.execute("INSERT INTO categories (name_zh, name_en, name_my, sort_order, visible) VALUES (?,?,?,?,?)",
                       (data['name_zh'], data['name_en'], data['name_my'], data['sort_order'], data['visible']))
        db.commit()
        return build_admin_categories({}, '分类已保存'), None

    # Banner save
    if path == '/admin/banners' and 'save' in form:
        bid = int(form.get('id', ['0'])[0])
        data = {
            'title_zh': form.get('title_zh', [''])[0],
            'title_en': form.get('title_en', [''])[0],
            'title_my': form.get('title_my', [''])[0],
            'link': form.get('link', [''])[0],
            'sort_order': int(form.get('sort_order', ['0'])[0]),
        }
        image_path = form.get('old_image', [''])[0]
        if 'image' in form and form['image'][0].filename:
            uploaded = handle_upload(form['image'][0], 'banners')
            if uploaded: image_path = uploaded

        if bid > 0:
            db.execute("UPDATE banners SET image=?, title_zh=?, title_en=?, title_my=?, link=?, sort_order=? WHERE id=?",
                       (image_path, data['title_zh'], data['title_en'], data['title_my'], data['link'], data['sort_order'], bid))
        else:
            db.execute("INSERT INTO banners (image, title_zh, title_en, title_my, link, sort_order) VALUES (?,?,?,?,?,?)",
                       (image_path, data['title_zh'], data['title_en'], data['title_my'], data['link'], data['sort_order']))
        db.commit()
        return build_admin_banners({}, '横幅已保存'), None

    # Settings save
    if path == '/admin/settings':
        keys = ['brand_name', 'brand_slogan_zh', 'brand_slogan_en', 'brand_slogan_my', 'default_lang',
                'contact_email', 'contact_phone', 'contact_wechat', 'contact_instagram', 'contact_tiktok',
                'contact_address_zh', 'contact_address_en', 'contact_address_my',
                'footer_text_zh', 'footer_text_en', 'footer_text_my',
                'about_title_zh', 'about_title_en', 'about_title_my',
                'about_content_zh', 'about_content_en', 'about_content_my']
        for key in keys:
            if key in form:
                set_setting(key, form[key][0].strip())
        new_pass = form.get('new_password', [''])[0].strip()
        msg = ''
        if new_pass:
            if len(new_pass) < 4:
                msg = '密码至少需要4个字符！'
            else:
                set_setting('admin_password', new_pass)
                msg = f'密码已修改！新密码: {new_pass}'
        if 'about_image' in form and form['about_image'][0].filename:
            uploaded = handle_upload(form['about_image'][0], 'banners')
            if uploaded: set_setting('about_image', uploaded)
        if not msg:
            msg = '设置已保存'
        return build_admin_settings(msg), None

    return None, None

# ============================================================
# HTTP Server
# ============================================================
class AMServer(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        query = urllib.parse.parse_qs(parsed.query)

        # Language from cookie or query
        lang_cookie = ''
        for c in (self.headers.get('Cookie', '')).split(';'):
            c = c.strip()
            if c.startswith('lang='):
                lang_cookie = c.split('=', 1)[1]
                break
        lang = lang_cookie

        # Language switch via query param (only on homepage)
        if path == '/' and 'lang' in query:
            lang = query['lang'][0]
            if lang in ('zh', 'en', 'my'):
                self.send_response(302)
                self.send_header('Location', '/')
                self.send_header('Set-Cookie', f'lang={lang}; Path=/')
                self.end_headers()
                return

        # Static files
        if path.startswith('/assets/') or path.startswith('/uploads/'):
            filepath = BASE / path.lstrip('/')
            if filepath.exists() and filepath.is_file():
                self.serve_static(str(filepath))
                return
            self.send_error(404)
            return

        # Admin routes
        if path.startswith('/admin'):
            if path == '/admin/login' or path == '/admin/' or path == '/admin':
                html = build_admin_login()
                self.send_html(html)
                return

            if path == '/admin/logout':
                self.send_response(302)
                self.send_header('Location', '/admin/login')
                self.send_header('Set-Cookie', 'admin_session=; Path=/')
                self.end_headers()
                return

            if not is_admin_logged_in(self):
                self.send_response(302)
                self.send_header('Location', '/admin/login')
                self.end_headers()
                return

            if path == '/admin/dashboard':
                self.send_html(build_admin_dashboard())
            elif path == '/admin/products':
                self.send_html(build_admin_products(query))
            elif path == '/admin/categories':
                self.send_html(build_admin_categories(query))
            elif path == '/admin/banners':
                self.send_html(build_admin_banners(query))
            elif path == '/admin/settings':
                self.send_html(build_admin_settings())
            else:
                self.send_error(404)
            return

        lang = lang_cookie
        if not lang:
            lang = get_setting('default_lang', 'zh')

        # Product detail page
        if path == '/product' and 'id' in query:
            pid = int(query['id'][0])
            html = build_product_detail(pid, lang)
            if html:
                self.send_html(html)
                return
            self.send_error(404)
            return

        # Front page
        html = build_index_html(lang, lang)
        self.send_html(html)

    def do_POST(self):
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        content_type = self.headers.get('Content-Type', '')
        form = {}
        files = {}
        file_items = []

        if 'multipart/form-data' in content_type:
            boundary = content_type.split('boundary=')[1]
            body = self.rfile.read(int(self.headers.get('Content-Length', 0)))
            form, file_items = self.parse_multipart(body, boundary.encode())
        else:
            length = int(self.headers.get('Content-Length', 0))
            body = self.rfile.read(length).decode('utf-8')
            form = urllib.parse.parse_qs(body)

        # Convert file items to a file-like format compatible with handle_upload
        class FakeFile:
            def __init__(self, name, data):
                self.filename = name
                self.file = io.BytesIO(data)
        fake_files = [FakeFile(name, data) for name, data in file_items]
        if fake_files:
            for i, ff in enumerate(fake_files):
                # Add to form dict as list
                for field_name, field_data in file_items:
                    form[field_name] = [FakeFile(field_name, field_data)]

        # Rebuild form with files properly
        for field_name, data in file_items:
            form[field_name] = [FakeFile(field_name, data)]

        if path == '/admin/login':
            html, redirect = handle_admin_post(path, {}, form)
            if redirect:
                import uuid
                sid = uuid.uuid4().hex
                ADMIN_SESSION[sid] = True
                self.send_response(302)
                self.send_header('Location', redirect)
                self.send_header('Set-Cookie', f'admin_session={sid}; Path=/')
                self.end_headers()
                return
            if html:
                self.send_html(html)
                return

        # Other admin POST
        if path.startswith('/admin'):
            if not is_admin_logged_in(self):
                self.send_response(302)
                self.send_header('Location', '/admin/login')
                self.end_headers()
                return
            html, _ = handle_admin_post(path, urllib.parse.parse_qs(parsed.query), form)
            if html:
                self.send_html(html)
                return

        self.send_error(404)

    def parse_multipart(self, body, boundary):
        """Very simple multipart parser"""
        parts = body.split(b'--' + boundary)
        form = {}
        file_items = []
        for part in parts:
            if b'\r\n\r\n' not in part:
                continue
            headers, content = part.split(b'\r\n\r\n', 1)
            content = content.rstrip(b'\r\n--')
            # Parse headers
            hdr_text = headers.decode('utf-8', errors='replace')
            if 'name="' not in hdr_text:
                continue
            name = hdr_text.split('name="')[1].split('"')[0]
            if 'filename="' in hdr_text:
                fname = hdr_text.split('filename="')[1].split('"')[0]
                file_items.append((name, content))
                form[name] = [content]
            else:
                form[name] = [content.decode('utf-8', errors='replace')]
        return form, file_items

    def send_html(self, html):
        if isinstance(html, str):
            html = html.encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', len(html))
        self.end_headers()
        self.wfile.write(html)

    def serve_static(self, filepath):
        mime, _ = mimetypes.guess_type(filepath)
        if mime is None:
            mime = 'application/octet-stream'
        with open(filepath, 'rb') as f:
            data = f.read()
        self.send_response(200)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', len(data))
        self.send_header('Cache-Control', 'public, max-age=3600')
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, format, *args):
        print(f"[{self.log_date_time_string()}] {args[0]}")

if __name__ == '__main__':
    import sys
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    server = http.server.HTTPServer(('0.0.0.0', port), AMServer)
    print(f"""
=================================
  AM Swimwear 品牌网站
=================================
  前台: http://localhost:{port}
  后台: http://localhost:{port}/admin/login
  密码: admin123

  其他设备访问: http://<你的IP>:{port}
  按 Ctrl+C 停止服务器
=================================
""")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n服务器已停止")
        server.server_close()
