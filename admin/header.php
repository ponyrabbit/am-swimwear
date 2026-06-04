<?php
require_once __DIR__ . '/../includes/config.php';
if (empty($_SESSION['admin_logged_in'])) {
    redirect('index.php');
}
function adminHeader($title = '后台管理') {
    $current = basename($_SERVER['PHP_SELF']);
    ?>
<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title><?= h($title) ?> - AM 后台管理</title>
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; background: #f5f5f5; color: #333; }
.admin-wrap { display: flex; min-height: 100vh; }
.sidebar { width: 220px; background: #1a1a2e; color: #fff; flex-shrink: 0; }
.sidebar .logo { padding: 24px 20px; font-size: 20px; font-weight: 700; border-bottom: 1px solid rgba(255,255,255,0.1); }
.sidebar .logo span { color: #8ab4f8; }
.sidebar nav a { display: block; padding: 14px 20px; color: rgba(255,255,255,0.7); text-decoration: none; font-size: 14px; transition: .15s; border-left: 3px solid transparent; }
.sidebar nav a:hover, .sidebar nav a.active { color: #fff; background: rgba(255,255,255,0.06); border-left-color: #8ab4f8; }
.main { flex: 1; display: flex; flex-direction: column; }
.topbar { background: #fff; padding: 16px 28px; display: flex; justify-content: space-between; align-items: center; box-shadow: 0 1px 4px rgba(0,0,0,0.04); }
.topbar h2 { font-size: 18px; font-weight: 600; }
.topbar a { color: #888; text-decoration: none; font-size: 14px; }
.topbar a:hover { color: #333; }
.content { padding: 28px; flex: 1; }
.card { background: #fff; border-radius: 6px; box-shadow: 0 1px 6px rgba(0,0,0,0.04); padding: 24px; margin-bottom: 20px; }
.card h3 { font-size: 16px; margin-bottom: 18px; color: #1a1a2e; }
.btn { display: inline-block; padding: 8px 18px; border-radius: 4px; font-size: 14px; cursor: pointer; border: none; text-decoration: none; transition: .15s; }
.btn-primary { background: #1a1a2e; color: #fff; }
.btn-primary:hover { background: #333; }
.btn-danger { background: #e74c3c; color: #fff; }
.btn-danger:hover { background: #c0392b; }
.btn-sm { padding: 5px 12px; font-size: 13px; }
table { width: 100%; border-collapse: collapse; }
table th, table td { padding: 12px; text-align: left; border-bottom: 1px solid #f0f0f0; font-size: 14px; }
table th { color: #888; font-weight: 500; }
table img.preview { width: 60px; height: 60px; object-fit: cover; border-radius: 4px; }
.form-group { margin-bottom: 16px; }
.form-group label { display: block; margin-bottom: 6px; font-size: 14px; font-weight: 500; color: #555; }
.form-group input[type="text"],
.form-group input[type="url"],
.form-group input[type="number"],
.form-group textarea,
.form-group select { width: 100%; padding: 9px 12px; border: 1px solid #e0e0e0; border-radius: 4px; font-size: 14px; outline: none; font-family: inherit; }
.form-group input:focus, .form-group textarea:focus, .form-group select:focus { border-color: #1a1a2e; }
.form-group textarea { resize: vertical; min-height: 80px; }
.form-row { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 16px; }
.form-row-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
@media (max-width: 768px) {
    .admin-wrap { flex-direction: column; }
    .sidebar { width: 100%; }
    .sidebar nav { display: flex; overflow-x: auto; }
    .sidebar nav a { white-space: nowrap; border-left: none; border-bottom: 3px solid transparent; }
    .sidebar nav a.active { border-left-color: transparent; border-bottom-color: #8ab4f8; }
    .form-row, .form-row-2 { grid-template-columns: 1fr; }
}
label .hint { font-weight: 400; color: #aaa; font-size: 12px; margin-left: 6px; }
</style>
</head>
<body>
<div class="admin-wrap">
<aside class="sidebar">
    <div class="logo">AM <span>后台管理</span></div>
    <nav>
        <a href="dashboard.php" class="<?= $current==='dashboard.php'?'active':'' ?>">📋 控制台</a>
        <a href="products.php" class="<?= $current==='products.php'?'active':'' ?>">📦 产品管理</a>
        <a href="categories.php" class="<?= $current==='categories.php'?'active':'' ?>">📂 分类管理</a>
        <a href="banners.php" class="<?= $current==='banners.php'?'active':'' ?>">🖼️ 横幅管理</a>
        <a href="settings.php" class="<?= $current==='settings.php'?'active':'' ?>">⚙️ 网站设置</a>
        <a href="../" target="_blank">🔗 查看网站</a>
    </nav>
</aside>
<div class="main">
    <div class="topbar">
        <h2><?= h($title) ?></h2>
        <a href="logout.php">退出登录</a>
    </div>
    <div class="content">
    <?php
}

function adminFooter() {
    ?>
    </div>
</div>
</div>
</body>
</html>
    <?php
}
