<?php
require_once __DIR__ . '/../includes/functions.php';
require_once __DIR__ . '/header.php';

$db = getDB();
$productCount = $db->query("SELECT COUNT(*) FROM products")->fetchColumn();
$catCount = $db->query("SELECT COUNT(*) FROM categories")->fetchColumn();
$bannerCount = $db->query("SELECT COUNT(*) FROM banners")->fetchColumn();

adminHeader('控制台');
?>
<div class="card">
    <h3>欢迎使用 AM 网站管理系统</h3>
    <p style="color:#888;font-size:14px;">通过左侧菜单管理产品、分类、横幅和网站设置。所有操作即时生效。</p>
</div>
<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:16px;">
    <div class="card" style="text-align:center;">
        <div style="font-size:36px;font-weight:700;color:#1a1a2e;"><?= $productCount ?></div>
        <div style="color:#888;margin-top:8px;">产品数量</div>
    </div>
    <div class="card" style="text-align:center;">
        <div style="font-size:36px;font-weight:700;color:#1a1a2e;"><?= $catCount ?></div>
        <div style="color:#888;margin-top:8px;">产品分类</div>
    </div>
    <div class="card" style="text-align:center;">
        <div style="font-size:36px;font-weight:700;color:#1a1a2e;"><?= $bannerCount ?></div>
        <div style="color:#888;margin-top:8px;">横幅图片</div>
    </div>
</div>
<div class="card">
    <h3>快速操作</h3>
    <a href="products.php?action=new" class="btn btn-primary">+ 添加新产品</a>
    <a href="banners.php?action=new" class="btn btn-primary" style="margin-left:8px;">+ 添加横幅</a>
    <a href="settings.php" class="btn btn-primary" style="margin-left:8px;">⚙ 网站设置</a>
</div>
<?php adminFooter(); ?>
