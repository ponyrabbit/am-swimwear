<?php
require_once __DIR__ . '/../includes/functions.php';
require_once __DIR__ . '/header.php';

$db = getDB();
$msg = '';

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $keys = [
        'brand_name', 'brand_slogan_zh', 'brand_slogan_en', 'brand_slogan_my',
        'contact_email', 'contact_phone', 'contact_wechat', 'contact_instagram', 'contact_tiktok',
        'contact_address_zh', 'contact_address_en', 'contact_address_my',
        'footer_text_zh', 'footer_text_en', 'footer_text_my',
        'about_title_zh', 'about_title_en', 'about_title_my',
        'about_content_zh', 'about_content_en', 'about_content_my',
        'default_lang',
    ];
    foreach ($keys as $key) {
        if (isset($_POST[$key])) {
            setSetting($key, trim($_POST[$key]));
        }
    }

    // 修改密码
    $newPass = trim($_POST['new_password'] ?? '');
    if ($newPass !== '') {
        if (strlen($newPass) < 4) {
            $msg = '密码至少需要4个字符！';
        } else {
            setSetting('admin_password', $newPass);
            $msg = '密码已修改！新密码: ' . $newPass;
        }
    }

    // 关于我们图片
    if (!empty($_FILES['about_image']['tmp_name'])) {
        $uploaded = uploadImage($_FILES['about_image'], 'banners');
        if ($uploaded) setSetting('about_image', $uploaded);
    }

    if (!$msg) $msg = '设置已保存';
}

adminHeader('网站设置');
if ($msg) echo '<p style="background:#e8f5e9;color:#2e7d32;padding:10px 16px;border-radius:4px;margin-bottom:16px;">'.$msg.'</p>';
?>

<form method="post" enctype="multipart/form-data">

<div class="card">
    <h3>🏷️ 品牌信息</h3>
    <div class="form-row-2">
        <div class="form-group"><label>品牌名称</label><input type="text" name="brand_name" value="<?= h(getSetting('brand_name')) ?>"></div>
        <div class="form-group"><label>默认语言</label>
            <select name="default_lang">
                <option value="zh" <?= getSetting('default_lang')==='zh'?'selected':'' ?>>中文 (默认)</option>
                <option value="en" <?= getSetting('default_lang')==='en'?'selected':'' ?>>English</option>
                <option value="my" <?= getSetting('default_lang')==='my'?'selected':'' ?>>Bahasa Melayu</option>
            </select>
        </div>
    </div>
    <div class="form-row">
        <div class="form-group"><label>品牌口号 - 中文</label><input type="text" name="brand_slogan_zh" value="<?= h(getSetting('brand_slogan_zh')) ?>"></div>
        <div class="form-group"><label>品牌口号 - English</label><input type="text" name="brand_slogan_en" value="<?= h(getSetting('brand_slogan_en')) ?>"></div>
        <div class="form-group"><label>品牌口号 - BM</label><input type="text" name="brand_slogan_my" value="<?= h(getSetting('brand_slogan_my')) ?>"></div>
    </div>
</div>

<div class="card">
    <h3>🔐 修改管理密码</h3>
    <div class="form-group">
        <label>新密码 <span class="hint">留空则不修改，至少4个字符</span></label>
        <input type="text" name="new_password" placeholder="输入新密码" style="width:260px;">
    </div>
</div>

<div class="card">
    <h3>📞 联系方式</h3>
    <div class="form-row-2">
        <div class="form-group"><label>电子邮箱</label><input type="text" name="contact_email" value="<?= h(getSetting('contact_email')) ?>"></div>
        <div class="form-group"><label>联系电话</label><input type="text" name="contact_phone" value="<?= h(getSetting('contact_phone')) ?>"></div>
    </div>
    <div class="form-row-2">
        <div class="form-group"><label>微信 ID</label><input type="text" name="contact_wechat" value="<?= h(getSetting('contact_wechat')) ?>"></div>
        <div class="form-group"><label>Instagram 链接</label><input type="url" name="contact_instagram" value="<?= h(getSetting('contact_instagram')) ?>"></div>
    </div>
    <div class="form-group"><label>TikTok 链接</label><input type="url" name="contact_tiktok" value="<?= h(getSetting('contact_tiktok')) ?>"></div>
    <div class="form-row">
        <div class="form-group"><label>地址 - 中文</label><input type="text" name="contact_address_zh" value="<?= h(getSetting('contact_address_zh')) ?>"></div>
        <div class="form-group"><label>地址 - English</label><input type="text" name="contact_address_en" value="<?= h(getSetting('contact_address_en')) ?>"></div>
        <div class="form-group"><label>地址 - BM</label><input type="text" name="contact_address_my" value="<?= h(getSetting('contact_address_my')) ?>"></div>
    </div>
</div>

<div class="card">
    <h3>📝 关于我们</h3>
    <div class="form-row">
        <div class="form-group"><label>标题 - 中文</label><input type="text" name="about_title_zh" value="<?= h(getSetting('about_title_zh')) ?>"></div>
        <div class="form-group"><label>标题 - English</label><input type="text" name="about_title_en" value="<?= h(getSetting('about_title_en')) ?>"></div>
        <div class="form-group"><label>标题 - BM</label><input type="text" name="about_title_my" value="<?= h(getSetting('about_title_my')) ?>"></div>
    </div>
    <div class="form-row">
        <div class="form-group"><label>内容 - 中文</label><textarea name="about_content_zh" rows="4"><?= h(getSetting('about_content_zh')) ?></textarea></div>
        <div class="form-group"><label>内容 - English</label><textarea name="about_content_en" rows="4"><?= h(getSetting('about_content_en')) ?></textarea></div>
        <div class="form-group"><label>内容 - BM</label><textarea name="about_content_my" rows="4"><?= h(getSetting('about_content_my')) ?></textarea></div>
    </div>
    <div class="form-group">
        <label>关于我们图片 <span class="hint">建议尺寸 800x600</span></label>
        <input type="file" name="about_image" accept="image/*" style="padding:8px;">
        <?php $abtImg = getSetting('about_image'); if ($abtImg): ?>
        <div style="margin-top:8px;"><img src="../<?= h($abtImg) ?>" style="max-width:300px;border-radius:4px;"></div>
        <?php endif; ?>
    </div>
</div>

<div class="card">
    <h3>📄 页脚信息</h3>
    <div class="form-row">
        <div class="form-group"><label>页脚文字 - 中文</label><input type="text" name="footer_text_zh" value="<?= h(getSetting('footer_text_zh')) ?>"></div>
        <div class="form-group"><label>页脚文字 - English</label><input type="text" name="footer_text_en" value="<?= h(getSetting('footer_text_en')) ?>"></div>
        <div class="form-group"><label>页脚文字 - BM</label><input type="text" name="footer_text_my" value="<?= h(getSetting('footer_text_my')) ?>"></div>
    </div>
</div>

<button type="submit" class="btn btn-primary" style="font-size:16px;padding:12px 36px;">💾 保存所有设置</button>

</form>

<?php adminFooter(); ?>
