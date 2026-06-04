<?php
session_start();
error_reporting(E_ALL);
ini_set('display_errors', 0);

define('BASE_PATH', dirname(__DIR__));
define('DATA_DIR', BASE_PATH . '/data');
define('UPLOAD_DIR', BASE_PATH . '/uploads');
function getAdminPassword() {
    return getSetting('admin_password', 'admin123');
}

function getDB() {
    static $db = null;
    if ($db === null) {
        $dbFile = DATA_DIR . '/site.db';
        $isNew = !file_exists($dbFile);
        $db = new PDO('sqlite:' . $dbFile);
        $db->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
        $db->setAttribute(PDO::ATTR_DEFAULT_FETCH_MODE, PDO::FETCH_ASSOC);
        if ($isNew) {
            initDatabase($db);
        }
    }
    return $db;
}

function initDatabase($db) {
    $db->exec("CREATE TABLE IF NOT EXISTS settings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        key_name TEXT UNIQUE NOT NULL,
        value TEXT DEFAULT ''
    )");

    $db->exec("CREATE TABLE IF NOT EXISTS categories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name_zh TEXT NOT NULL,
        name_en TEXT NOT NULL,
        name_my TEXT NOT NULL,
        sort_order INTEGER DEFAULT 0,
        visible INTEGER DEFAULT 1
    )");

    $db->exec("CREATE TABLE IF NOT EXISTS products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        category_id INTEGER DEFAULT 0,
        name_zh TEXT NOT NULL,
        name_en TEXT NOT NULL,
        name_my TEXT NOT NULL,
        desc_zh TEXT DEFAULT '',
        desc_en TEXT DEFAULT '',
        desc_my TEXT DEFAULT '',
        price TEXT DEFAULT '',
        image TEXT DEFAULT '',
        sort_order INTEGER DEFAULT 0,
        visible INTEGER DEFAULT 1,
        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
    )");

    $db->exec("CREATE TABLE IF NOT EXISTS banners (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        image TEXT DEFAULT '',
        title_zh TEXT DEFAULT '',
        title_en TEXT DEFAULT '',
        title_my TEXT DEFAULT '',
        link TEXT DEFAULT '',
        sort_order INTEGER DEFAULT 0
    )");

    // 默认设置
    $defaults = [
        'brand_name' => 'AM',
        'brand_slogan_zh' => '重新定义泳装美学',
        'brand_slogan_en' => 'Redefining Swimwear Aesthetics',
        'brand_slogan_my' => 'Mentakrifkan Semula Estetika Pakaian Renang',
        'default_lang' => 'zh',
        'contact_email' => 'hello@amswim.com',
        'contact_phone' => '+86 400-888-8888',
        'contact_wechat' => 'AM_Swimwear',
        'contact_instagram' => 'https://instagram.com/amswimwear',
        'contact_tiktok' => 'https://tiktok.com/@amswimwear',
        'contact_address_zh' => '中国广东省广州市',
        'contact_address_en' => 'Guangzhou, Guangdong, China',
        'contact_address_my' => 'Guangzhou, Guangdong, China',
        'footer_text_zh' => '© 2026 AM Swimwear. 保留所有权利。',
        'footer_text_en' => '© 2026 AM Swimwear. All Rights Reserved.',
        'footer_text_my' => '© 2026 AM Swimwear. Hak Cipta Terpelihara.',
        'about_title_zh' => '关于 AM',
        'about_title_en' => 'About AM',
        'about_title_my' => 'Tentang AM',
        'about_content_zh' => 'AM 是一个专注于高品质泳装的品牌。我们致力于将时尚设计与舒适面料相结合，为每一位顾客打造完美的泳装体验。',
        'about_content_en' => 'AM is a brand dedicated to high-quality swimwear. We combine fashionable design with comfortable fabrics to create the perfect swimwear experience for every customer.',
        'about_content_my' => 'AM adalah jenama yang mengkhusus dalam pakaian renang berkualiti tinggi. Kami menggabungkan reka bentuk bergaya dengan fabrik selesa untuk mencipta pengalaman pakaian renang yang sempurna untuk setiap pelanggan.',
        'about_image' => '',
        'admin_password' => 'admin123',
    ];

    $stmt = $db->prepare("INSERT OR IGNORE INTO settings (key_name, value) VALUES (?, ?)");
    foreach ($defaults as $key => $val) {
        $stmt->execute([$key, $val]);
    }

    // 默认分类
    $cats = [
        ['Burkini', 'Burkini', 'Burkini', 1],
        ['比基尼', 'Bikini', 'Bikini', 2],
        ['连体泳衣', 'One-Piece', 'One-Piece', 3],
        ['运动泳装', 'Active Swimwear', 'Pakaian Renang Aktif', 4],
        ['沙滩裙/罩衫', 'Beach Dress / Cover-up', 'Gaun Pantai / Cover-up', 5],
        ['男士泳裤', 'Men\'s Swim Trunks', 'Seluar Renang Lelaki', 6],
    ];
    $stmt = $db->prepare("INSERT OR IGNORE INTO categories (name_zh, name_en, name_my, sort_order) VALUES (?, ?, ?, ?)");
    foreach ($cats as $cat) {
        try { $stmt->execute($cat); } catch (Exception $e) {}
    }
}

function getSetting($key, $default = '') {
    $db = getDB();
    $stmt = $db->prepare("SELECT value FROM settings WHERE key_name = ?");
    $stmt->execute([$key]);
    $row = $stmt->fetch();
    return $row ? $row['value'] : $default;
}

function setSetting($key, $value) {
    $db = getDB();
    $stmt = $db->prepare("INSERT INTO settings (key_name, value) VALUES (?, ?) ON CONFLICT(key_name) DO UPDATE SET value = ?");
    $stmt->execute([$key, $value, $value]);
}

// 当前语言
function currentLang() {
    if (isset($_GET['lang']) && in_array($_GET['lang'], ['zh', 'en', 'my'])) {
        $_SESSION['lang'] = $_GET['lang'];
    }
    if (!isset($_SESSION['lang'])) {
        $_SESSION['lang'] = getSetting('default_lang', 'zh');
    }
    return $_SESSION['lang'];
}
