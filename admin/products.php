<?php
require_once __DIR__ . '/../includes/functions.php';
require_once __DIR__ . '/header.php';

$db = getDB();
$action = $_GET['action'] ?? 'list';
$id = isset($_GET['id']) ? (int)$_GET['id'] : 0;
$msg = '';

// 保存产品
if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_POST['save'])) {
    $data = [
        'category_id' => (int)($_POST['category_id'] ?? 0),
        'name_zh' => trim($_POST['name_zh'] ?? ''),
        'name_en' => trim($_POST['name_en'] ?? ''),
        'name_my' => trim($_POST['name_my'] ?? ''),
        'desc_zh' => trim($_POST['desc_zh'] ?? ''),
        'desc_en' => trim($_POST['desc_en'] ?? ''),
        'desc_my' => trim($_POST['desc_my'] ?? ''),
        'price' => trim($_POST['price'] ?? ''),
        'sort_order' => (int)($_POST['sort_order'] ?? 0),
        'visible' => isset($_POST['visible']) ? 1 : 0,
    ];

    // 处理图片上传
    $imagePath = $_POST['old_image'] ?? '';
    if (!empty($_FILES['image']['tmp_name'])) {
        $uploaded = uploadImage($_FILES['image']);
        if ($uploaded) $imagePath = $uploaded;
    }

    if ($id > 0 && $action === 'edit') {
        $sql = "UPDATE products SET category_id=?, name_zh=?, name_en=?, name_my=?, desc_zh=?, desc_en=?, desc_my=?, price=?, image=?, sort_order=?, visible=? WHERE id=?";
        $db->prepare($sql)->execute([$data['category_id'], $data['name_zh'], $data['name_en'], $data['name_my'], $data['desc_zh'], $data['desc_en'], $data['desc_my'], $data['price'], $imagePath, $data['sort_order'], $data['visible'], $id]);
        $msg = '产品已更新';
    } else {
        $sql = "INSERT INTO products (category_id, name_zh, name_en, name_my, desc_zh, desc_en, desc_my, price, image, sort_order, visible) VALUES (?,?,?,?,?,?,?,?,?,?,?)";
        $db->prepare($sql)->execute([$data['category_id'], $data['name_zh'], $data['name_en'], $data['name_my'], $data['desc_zh'], $data['desc_en'], $data['desc_my'], $data['price'], $imagePath, $data['sort_order'], $data['visible']]);
        $msg = '产品已添加';
        $id = $db->lastInsertId();
        $action = 'edit';
    }
}

// 删除产品
if ($action === 'delete' && $id > 0) {
    $db->prepare("DELETE FROM products WHERE id = ?")->execute([$id]);
    redirect('products.php?msg=deleted');
}

if (isset($_GET['msg']) && $_GET['msg'] === 'deleted') $msg = '产品已删除';

if ($action === 'list') {
    adminHeader('产品管理');
    if ($msg) echo '<p style="background:#e8f5e9;color:#2e7d32;padding:10px 16px;border-radius:4px;margin-bottom:16px;">'.$msg.'</p>';
    $products = $db->query("SELECT p.*, c.name_zh as cat_zh FROM products p LEFT JOIN categories c ON p.category_id = c.id ORDER BY p.sort_order ASC, p.id DESC")->fetchAll();
    ?>
    <div class="card">
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:16px;">
            <h3 style="margin:0;">产品列表</h3>
            <a href="?action=new" class="btn btn-primary">+ 添加新产品</a>
        </div>
        <table>
            <thead><tr><th>图片</th><th>产品名称(中文)</th><th>分类</th><th>价格</th><th>排序</th><th>状态</th><th>操作</th></tr></thead>
            <tbody>
            <?php foreach ($products as $p): ?>
            <tr>
                <td><?php if ($p['image']): ?><img class="preview" src="../<?= h($p['image']) ?>" alt=""><?php else: ?><span style="color:#ccc;">无图</span><?php endif; ?></td>
                <td><?= h($p['name_zh']) ?></td>
                <td><?= h($p['cat_zh'] ?? '-') ?></td>
                <td><?= h($p['price']) ?></td>
                <td><?= $p['sort_order'] ?></td>
                <td><?= $p['visible'] ? '✅ 显示' : '❌ 隐藏' ?></td>
                <td><a href="?action=edit&id=<?= $p['id'] ?>" class="btn btn-primary btn-sm">编辑</a> <a href="?action=delete&id=<?= $p['id'] ?>" class="btn btn-danger btn-sm" onclick="return confirm('确定删除该产品？')">删除</a></td>
            </tr>
            <?php endforeach; ?>
            <?php if (empty($products)): ?>
            <tr><td colspan="7" style="text-align:center;color:#aaa;padding:40px;">暂无产品，点击右上角添加</td></tr>
            <?php endif; ?>
            </tbody>
        </table>
    </div>
    <?php
} else {
    adminHeader($action === 'new' ? '添加产品' : '编辑产品');
    if ($msg) echo '<p style="background:#e8f5e9;color:#2e7d32;padding:10px 16px;border-radius:4px;margin-bottom:16px;">'.$msg.'</p>';

    $product = ['category_id'=>0,'name_zh'=>'','name_en'=>'','name_my'=>'','desc_zh'=>'','desc_en'=>'','desc_my'=>'','price'=>'','image'=>'','sort_order'=>0,'visible'=>1];
    if ($action === 'edit' && $id > 0) {
        $stmt = $db->prepare("SELECT * FROM products WHERE id = ?");
        $stmt->execute([$id]);
        $product = $stmt->fetch() ?: $product;
    }
    $categories = getCategories();
    ?>
    <div class="card">
        <h3><?= $action === 'new' ? '添加新产品' : '编辑产品' ?></h3>
        <form method="post" enctype="multipart/form-data">
            <input type="hidden" name="old_image" value="<?= h($product['image']) ?>">
            <div class="form-row">
                <div class="form-group">
                    <label>产品名称 - 中文 <span class="hint">必填</span></label>
                    <input type="text" name="name_zh" value="<?= h($product['name_zh']) ?>" required>
                </div>
                <div class="form-group">
                    <label>产品名称 - English</label>
                    <input type="text" name="name_en" value="<?= h($product['name_en']) ?>">
                </div>
                <div class="form-group">
                    <label>产品名称 - Bahasa Melayu</label>
                    <input type="text" name="name_my" value="<?= h($product['name_my']) ?>">
                </div>
            </div>
            <div class="form-row">
                <div class="form-group">
                    <label>产品描述 - 中文</label>
                    <textarea name="desc_zh" rows="3"><?= h($product['desc_zh']) ?></textarea>
                </div>
                <div class="form-group">
                    <label>产品描述 - English</label>
                    <textarea name="desc_en" rows="3"><?= h($product['desc_en']) ?></textarea>
                </div>
                <div class="form-group">
                    <label>产品描述 - Bahasa Melayu</label>
                    <textarea name="desc_my" rows="3"><?= h($product['desc_my']) ?></textarea>
                </div>
            </div>
            <div class="form-row-2">
                <div class="form-group">
                    <label>产品分类</label>
                    <select name="category_id">
                        <option value="0">未分类</option>
                        <?php foreach ($categories as $c): ?>
                        <option value="<?= $c['id'] ?>" <?= $product['category_id'] == $c['id'] ? 'selected' : '' ?>><?= h($c['name_zh']) ?></option>
                        <?php endforeach; ?>
                    </select>
                </div>
                <div class="form-group">
                    <label>价格</label>
                    <input type="text" name="price" value="<?= h($product['price']) ?>" placeholder="如: $39.00 或 RM 129">
                </div>
            </div>
            <div class="form-row-2">
                <div class="form-group">
                    <label>产品图片</label>
                    <input type="file" name="image" accept="image/*" style="padding:8px;">
                    <?php if ($product['image']): ?>
                    <div style="margin-top:8px;"><img src="../<?= h($product['image']) ?>" style="max-width:200px;border-radius:4px;"></div>
                    <?php endif; ?>
                </div>
                <div class="form-group">
                    <label>排序 <span class="hint">数字越小越靠前</span></label>
                    <input type="number" name="sort_order" value="<?= $product['sort_order'] ?>">
                </div>
            </div>
            <div class="form-group">
                <label><input type="checkbox" name="visible" value="1" <?= $product['visible'] ? 'checked' : '' ?>> 在网站显示</label>
            </div>
            <button type="submit" name="save" class="btn btn-primary">保存</button>
            <a href="products.php" class="btn" style="border:1px solid #e0e0e0;color:#666;margin-left:8px;">返回列表</a>
        </form>
    </div>
    <?php
}
adminFooter();
