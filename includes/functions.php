<?php
require_once __DIR__ . '/config.php';

function L($key_zh, $key_en, $key_my) {
    $lang = currentLang();
    if ($lang === 'en') return $key_en;
    if ($lang === 'my') return $key_my;
    return $key_zh;
}

function h($str) {
    return htmlspecialchars($str, ENT_QUOTES, 'UTF-8');
}

function redirect($url) {
    header('Location: ' . $url);
    exit;
}

function uploadImage($file, $subdir = 'products') {
    if (!isset($file['tmp_name']) || !is_uploaded_file($file['tmp_name'])) {
        return '';
    }
    $ext = strtolower(pathinfo($file['name'], PATHINFO_EXTENSION));
    $allowed = ['jpg', 'jpeg', 'png', 'gif', 'webp'];
    if (!in_array($ext, $allowed)) {
        return '';
    }
    $name = uniqid() . '.' . $ext;
    $dir = UPLOAD_DIR . '/' . $subdir;
    if (!is_dir($dir)) mkdir($dir, 0755, true);
    $dest = $dir . '/' . $name;
    if (move_uploaded_file($file['tmp_name'], $dest)) {
        return 'uploads/' . $subdir . '/' . $name;
    }
    return '';
}

function getProducts($categoryId = null) {
    $db = getDB();
    if ($categoryId) {
        $stmt = $db->prepare("SELECT p.*, c.name_zh as cat_zh, c.name_en as cat_en, c.name_my as cat_my 
            FROM products p LEFT JOIN categories c ON p.category_id = c.id 
            WHERE p.visible = 1 AND p.category_id = ? ORDER BY p.sort_order ASC, p.id DESC");
        $stmt->execute([$categoryId]);
    } else {
        $stmt = $db->query("SELECT p.*, c.name_zh as cat_zh, c.name_en as cat_en, c.name_my as cat_my 
            FROM products p LEFT JOIN categories c ON p.category_id = c.id 
            WHERE p.visible = 1 ORDER BY p.sort_order ASC, p.id DESC");
    }
    return $stmt->fetchAll();
}

function getCategories() {
    $db = getDB();
    return $db->query("SELECT * FROM categories WHERE visible = 1 ORDER BY sort_order ASC")->fetchAll();
}

function getBanners() {
    $db = getDB();
    return $db->query("SELECT * FROM banners ORDER BY sort_order ASC")->fetchAll();
}
