<?php
require_once __DIR__ . '/../includes/functions.php';
require_once __DIR__ . '/header.php';

$db = getDB();
$action = $_GET['action'] ?? 'list';
$id = isset($_GET['id']) ? (int)$_GET['id'] : 0;
$msg = '';

if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_POST['save'])) {
    $data = [
        'name_zh' => trim($_POST['name_zh'] ?? ''),
        'name_en' => trim($_POST['name_en'] ?? ''),
        'name_my' => trim($_POST['name_my'] ?? ''),
        'sort_order' => (int)($_POST['sort_order'] ?? 0),
        'visible' => isset($_POST['visible']) ? 1 : 0,
    ];
    if ($id > 0 && $action === 'edit') {
        $db->prepare("UPDATE categories SET name_zh=?, name_en=?, name_my=?, sort_order=?, visible=? WHERE id=?")
            ->execute([$data['name_zh'], $data['name_en'], $data['name_my'], $data['sort_order'], $data['visible'], $id]);
        $msg = '分类已更新';
    } else {
        $db->prepare("INSERT INTO categories (name_zh, name_en, name_my, sort_order, visible) VALUES (?,?,?,?,?)")
            ->execute([$data['name_zh'], $data['name_en'], $data['name_my'], $data['sort_order'], $data['visible']]);
        $msg = '分类已添加';
    }
}

if ($action === 'delete' && $id > 0) {
    $db->prepare("DELETE FROM categories WHERE id = ?")->execute([$id]);
    redirect('categories.php?msg=deleted');
}

if (isset($_GET['msg']) && $_GET['msg'] === 'deleted') $msg = '分类已删除';

if ($action === 'list') {
    adminHeader('分类管理');
    if ($msg) echo '<p style="background:#e8f5e9;color:#2e7d32;padding:10px 16px;border-radius:4px;margin-bottom:16px;">'.$msg.'</p>';
    $categories = $db->query("SELECT c.*, (SELECT COUNT(*) FROM products WHERE category_id = c.id) as product_count FROM categories c ORDER BY c.sort_order ASC")->fetchAll();
    ?>
    <div class="card">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:16px;">
            <h3 style="margin:0;">分类列表</h3>
            <a href="?action=new" class="btn btn-primary">+ 添加分类</a>
        </div>
        <table>
            <thead><tr><th>排序</th><th>中文名</th><th>English</th><th>BM</th><th>产品数</th><th>状态</th><th>操作</th></tr></thead>
            <tbody>
            <?php foreach ($categories as $c): ?>
            <tr>
                <td><?= $c['sort_order'] ?></td>
                <td><?= h($c['name_zh']) ?></td>
                <td><?= h($c['name_en']) ?></td>
                <td><?= h($c['name_my']) ?></td>
                <td><?= $c['product_count'] ?></td>
                <td><?= $c['visible'] ? '✅ 显示' : '❌ 隐藏' ?></td>
                <td><a href="?action=edit&id=<?= $c['id'] ?>" class="btn btn-primary btn-sm">编辑</a> <a href="?action=delete&id=<?= $c['id'] ?>" class="btn btn-danger btn-sm" onclick="return confirm('确定删除该分类？')">删除</a></td>
            </tr>
            <?php endforeach; ?>
            </tbody>
        </table>
    </div>
    <?php
} else {
    adminHeader($action === 'new' ? '添加分类' : '编辑分类');
    if ($msg) echo '<p style="background:#e8f5e9;color:#2e7d32;padding:10px 16px;border-radius:4px;margin-bottom:16px;">'.$msg.'</p>';

    $cat = ['name_zh'=>'','name_en'=>'','name_my'=>'','sort_order'=>0,'visible'=>1];
    if ($action === 'edit' && $id > 0) {
        $stmt = $db->prepare("SELECT * FROM categories WHERE id = ?");
        $stmt->execute([$id]);
        $cat = $stmt->fetch() ?: $cat;
    }
    ?>
    <div class="card">
        <h3><?= $action === 'new' ? '添加分类' : '编辑分类' ?></h3>
        <form method="post">
            <div class="form-row">
                <div class="form-group">
                    <label>分类名称 - 中文 <span class="hint">必填</span></label>
                    <input type="text" name="name_zh" value="<?= h($cat['name_zh']) ?>" required>
                </div>
                <div class="form-group">
                    <label>分类名称 - English</label>
                    <input type="text" name="name_en" value="<?= h($cat['name_en']) ?>">
                </div>
                <div class="form-group">
                    <label>分类名称 - Bahasa Melayu</label>
                    <input type="text" name="name_my" value="<?= h($cat['name_my']) ?>">
                </div>
            </div>
            <div class="form-group">
                <label>排序 <span class="hint">数字越小越靠前</span></label>
                <input type="number" name="sort_order" value="<?= $cat['sort_order'] ?>" style="width:120px;">
            </div>
            <div class="form-group">
                <label><input type="checkbox" name="visible" value="1" <?= $cat['visible'] ? 'checked' : '' ?>> 在网站显示</label>
            </div>
            <button type="submit" name="save" class="btn btn-primary">保存</button>
            <a href="categories.php" class="btn" style="border:1px solid #e0e0e0;color:#666;margin-left:8px;">返回列表</a>
        </form>
    </div>
    <?php
}
adminFooter();
