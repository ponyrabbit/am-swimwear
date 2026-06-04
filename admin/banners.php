<?php
require_once __DIR__ . '/../includes/functions.php';
require_once __DIR__ . '/header.php';

$db = getDB();
$action = $_GET['action'] ?? 'list';
$id = isset($_GET['id']) ? (int)$_GET['id'] : 0;
$msg = '';

if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_POST['save'])) {
    $data = [
        'title_zh' => trim($_POST['title_zh'] ?? ''),
        'title_en' => trim($_POST['title_en'] ?? ''),
        'title_my' => trim($_POST['title_my'] ?? ''),
        'link' => trim($_POST['link'] ?? ''),
        'sort_order' => (int)($_POST['sort_order'] ?? 0),
    ];

    $imagePath = $_POST['old_image'] ?? '';
    if (!empty($_FILES['image']['tmp_name'])) {
        $uploaded = uploadImage($_FILES['image'], 'banners');
        if ($uploaded) $imagePath = $uploaded;
    }

    if ($id > 0 && $action === 'edit') {
        $db->prepare("UPDATE banners SET image=?, title_zh=?, title_en=?, title_my=?, link=?, sort_order=? WHERE id=?")
            ->execute([$imagePath, $data['title_zh'], $data['title_en'], $data['title_my'], $data['link'], $data['sort_order'], $id]);
        $msg = '横幅已更新';
    } else {
        $db->prepare("INSERT INTO banners (image, title_zh, title_en, title_my, link, sort_order) VALUES (?,?,?,?,?,?)")
            ->execute([$imagePath, $data['title_zh'], $data['title_en'], $data['title_my'], $data['link'], $data['sort_order']]);
        $msg = '横幅已添加';
    }
}

if ($action === 'delete' && $id > 0) {
    $db->prepare("DELETE FROM banners WHERE id = ?")->execute([$id]);
    redirect('banners.php?msg=deleted');
}

if (isset($_GET['msg']) && $_GET['msg'] === 'deleted') $msg = '横幅已删除';

if ($action === 'list') {
    adminHeader('横幅管理');
    if ($msg) echo '<p style="background:#e8f5e9;color:#2e7d32;padding:10px 16px;border-radius:4px;margin-bottom:16px;">'.$msg.'</p>';
    $banners = $db->query("SELECT * FROM banners ORDER BY sort_order ASC")->fetchAll();
    ?>
    <div class="card">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:16px;">
            <h3 style="margin:0;">横幅列表 <span style="font-weight:400;font-size:13px;color:#aaa;">（首页顶部轮播图片）</span></h3>
            <a href="?action=new" class="btn btn-primary">+ 添加横幅</a>
        </div>
        <table>
            <thead><tr><th>图片</th><th>标题(中文)</th><th>排序</th><th>操作</th></tr></thead>
            <tbody>
            <?php foreach ($banners as $b): ?>
            <tr>
                <td><?php if ($b['image']): ?><img class="preview" src="../<?= h($b['image']) ?>" alt="" style="width:120px;height:auto;"><?php else: ?><span style="color:#ccc;">无图</span><?php endif; ?></td>
                <td><?= h($b['title_zh'] ?: '-') ?></td>
                <td><?= $b['sort_order'] ?></td>
                <td><a href="?action=edit&id=<?= $b['id'] ?>" class="btn btn-primary btn-sm">编辑</a> <a href="?action=delete&id=<?= $b['id'] ?>" class="btn btn-danger btn-sm" onclick="return confirm('确定删除？')">删除</a></td>
            </tr>
            <?php endforeach; ?>
            <?php if (empty($banners)): ?>
            <tr><td colspan="4" style="text-align:center;color:#aaa;padding:40px;">暂无横幅，点击右上角添加</td></tr>
            <?php endif; ?>
            </tbody>
        </table>
    </div>
    <?php
} else {
    adminHeader($action === 'new' ? '添加横幅' : '编辑横幅');
    if ($msg) echo '<p style="background:#e8f5e9;color:#2e7d32;padding:10px 16px;border-radius:4px;margin-bottom:16px;">'.$msg.'</p>';

    $banner = ['image'=>'','title_zh'=>'','title_en'=>'','title_my'=>'','link'=>'','sort_order'=>0];
    if ($action === 'edit' && $id > 0) {
        $stmt = $db->prepare("SELECT * FROM banners WHERE id = ?");
        $stmt->execute([$id]);
        $banner = $stmt->fetch() ?: $banner;
    }
    ?>
    <div class="card">
        <h3><?= $action === 'new' ? '添加横幅' : '编辑横幅' ?></h3>
        <form method="post" enctype="multipart/form-data">
            <input type="hidden" name="old_image" value="<?= h($banner['image']) ?>">
            <div class="form-group">
                <label>横幅图片 <span class="hint">建议尺寸 1920x900 像素</span></label>
                <input type="file" name="image" accept="image/*" style="padding:8px;">
                <?php if ($banner['image']): ?>
                <div style="margin-top:8px;"><img src="../<?= h($banner['image']) ?>" style="max-width:400px;border-radius:4px;"></div>
                <?php endif; ?>
            </div>
            <div class="form-row">
                <div class="form-group"><label>标题 - 中文</label><input type="text" name="title_zh" value="<?= h($banner['title_zh']) ?>"></div>
                <div class="form-group"><label>标题 - English</label><input type="text" name="title_en" value="<?= h($banner['title_en']) ?>"></div>
                <div class="form-group"><label>标题 - BM</label><input type="text" name="title_my" value="<?= h($banner['title_my']) ?>"></div>
            </div>
            <div class="form-row-2">
                <div class="form-group"><label>点击链接 <span class="hint">可选</span></label><input type="text" name="link" value="<?= h($banner['link']) ?>" placeholder="留空则不可点击"></div>
                <div class="form-group"><label>排序</label><input type="number" name="sort_order" value="<?= $banner['sort_order'] ?>" style="width:120px;"></div>
            </div>
            <button type="submit" name="save" class="btn btn-primary">保存</button>
            <a href="banners.php" class="btn" style="border:1px solid #e0e0e0;color:#666;margin-left:8px;">返回列表</a>
        </form>
    </div>
    <?php
}
adminFooter();
