<?php
require_once __DIR__ . '/includes/functions.php';

$lang = currentLang();
$brand = getSetting('brand_name', 'AM');
$categories = getCategories();
$banners = getBanners();
$products = getProducts();

function __($key) {
    $map = [
        'home' => ['首页', 'Home', 'Utama'],
        'products' => ['产品展示', 'Products', 'Produk'],
        'about' => ['关于我们', 'About Us', 'Tentang Kami'],
        'contact' => ['联系我们', 'Contact Us', 'Hubungi Kami'],
        'buy_now' => ['立即购买', 'Buy Now', 'Beli Sekarang'],
        'view_all' => ['查看全部', 'View All', 'Lihat Semua'],
        'prev' => ['上一张', 'Previous', 'Sebelumnya'],
        'next' => ['下一张', 'Next', 'Seterusnya'],
        'follow_us' => ['关注我们', 'Follow Us', 'Ikuti Kami'],
        'get_in_touch' => ['联系我们', 'Get In Touch', 'Hubungi Kami'],
        'email' => ['邮箱', 'Email', 'E-mel'],
        'phone' => ['电话', 'Phone', 'Telefon'],
        'wechat' => ['微信', 'WeChat', 'WeChat'],
        'address' => ['地址', 'Address', 'Alamat'],
        'all_products' => ['全部产品', 'All Products', 'Semua Produk'],
        'no_products' => ['暂无产品', 'No products yet', 'Tiada produk'],
    ];
    $lang = currentLang();
    $idx = $lang === 'en' ? 1 : ($lang === 'my' ? 2 : 0);
    return $map[$key][$idx] ?? $key;
}

$slogan = getSetting('brand_slogan_' . $lang, getSetting('brand_slogan_zh'));
?><!DOCTYPE html>
<html lang="<?= $lang === 'zh' ? 'zh-CN' : ($lang === 'my' ? 'ms' : 'en') ?>">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title><?= h($brand) ?> - <?= h($slogan) ?></title>
<link rel="stylesheet" href="assets/css/style.css">
</head>
<body>

<!-- 导航栏 -->
<header class="navbar" id="navbar">
    <div class="container nav-inner">
        <a href="#home" class="nav-logo"><?= h($brand) ?></a>
        <nav class="nav-menu" id="navMenu">
            <a href="#home" data-i18n="home"><?= __('home') ?></a>
            <a href="#products" data-i18n="products"><?= __('products') ?></a>
            <a href="#about" data-i18n="about"><?= __('about') ?></a>
            <a href="#contact" data-i18n="contact"><?= __('contact') ?></a>
        </nav>
        <div class="nav-right">
            <div class="lang-switch">
                <a href="?lang=zh" class="<?= $lang==='zh'?'active':'' ?>">中文</a>
                <a href="?lang=en" class="<?= $lang==='en'?'active':'' ?>">EN</a>
                <a href="?lang=my" class="<?= $lang==='my'?'active':'' ?>">BM</a>
            </div>
            <button class="nav-toggle" id="navToggle" aria-label="菜单">☰</button>
        </div>
    </div>
</header>

<!-- 首屏横幅轮播 -->
<section id="home" class="hero">
    <?php if (empty($banners)): ?>
    <div class="hero-slide" style="background:#1a1a2e;">
        <div class="hero-content">
            <h1><?= h($brand) ?></h1>
            <p><?= h($slogan) ?></p>
        </div>
    </div>
    <?php else: ?>
    <div class="hero-slider" id="heroSlider">
        <?php foreach ($banners as $i => $b): ?>
        <div class="hero-slide <?= $i===0?'active':'' ?>" style="background-image:url(<?= h($b['image']) ?>);">
            <div class="hero-content">
                <?php $titleField = 'title_' . $lang; ?>
                <?php if ($b[$titleField]): ?>
                <h1><?= h($b[$titleField]) ?></h1>
                <p><?= h($slogan) ?></p>
                <?php endif; ?>
            </div>
        </div>
        <?php endforeach; ?>
        <button class="hero-arrow hero-prev" id="heroPrev">‹</button>
        <button class="hero-arrow hero-next" id="heroNext">›</button>
        <div class="hero-dots" id="heroDots">
            <?php foreach ($banners as $i => $b): ?>
            <span class="hero-dot <?= $i===0?'active':'' ?>" data-index="<?= $i ?>"></span>
            <?php endforeach; ?>
        </div>
    </div>
    <?php endif; ?>
</section>

<!-- 产品展示 -->
<section id="products" class="section products-section">
    <div class="container">
        <h2 class="section-title"><?= __('products') ?></h2>

        <?php if (empty($categories)): ?>
        <div class="product-grid">
            <?php foreach ($products as $p): ?>
            <div class="product-card">
                <div class="product-img-wrap">
                    <?php if ($p['image']): ?>
                    <img src="<?= h($p['image']) ?>" alt="<?= h($p['name_'.$lang]) ?>" loading="lazy">
                    <?php else: ?>
                    <div class="product-img-placeholder"></div>
                    <?php endif; ?>
                    <div class="product-overlay">
                        <span class="product-buy-btn"><?= __('buy_now') ?></span>
                    </div>
                </div>
                <div class="product-info">
                    <h3><?= h($p['name_'.$lang]) ?></h3>
                    <?php if ($p['price']): ?><span class="product-price"><?= h($p['price']) ?></span><?php endif; ?>
                    <?php if ($p['desc_'.$lang]): ?><p class="product-desc"><?= h($p['desc_'.$lang]) ?></p><?php endif; ?>
                </div>
            </div>
            <?php endforeach; ?>
            <?php if (empty($products)): ?>
            <p class="empty-hint"><?= __('no_products') ?></p>
            <?php endif; ?>
        </div>
        <?php else: ?>
        <?php foreach ($categories as $cat): ?>
        <div class="product-category" id="cat-<?= $cat['id'] ?>">
            <h3 class="category-title"><?= h($cat['name_'.$lang]) ?></h3>
            <div class="product-grid">
                <?php $catProducts = getProducts($cat['id']); ?>
                <?php foreach ($catProducts as $p): ?>
                <div class="product-card">
                    <div class="product-img-wrap">
                        <?php if ($p['image']): ?>
                        <img src="<?= h($p['image']) ?>" alt="<?= h($p['name_'.$lang]) ?>" loading="lazy">
                        <?php else: ?>
                        <div class="product-img-placeholder"></div>
                        <?php endif; ?>
                        <div class="product-overlay">
                            <span class="product-buy-btn"><?= __('buy_now') ?></span>
                        </div>
                    </div>
                    <div class="product-info">
                        <h3><?= h($p['name_'.$lang]) ?></h3>
                        <?php if ($p['price']): ?><span class="product-price"><?= h($p['price']) ?></span><?php endif; ?>
                        <?php if ($p['desc_'.$lang]): ?><p class="product-desc"><?= h($p['desc_'.$lang]) ?></p><?php endif; ?>
                    </div>
                </div>
                <?php endforeach; ?>
                <?php if (empty($catProducts)): ?>
                <p class="empty-hint"><?= __('no_products') ?></p>
                <?php endif; ?>
            </div>
        </div>
        <?php endforeach; ?>
        <?php endif; ?>
    </div>
</section>

<!-- 关于我们 -->
<section id="about" class="section about-section">
    <div class="container">
        <?php
        $aboutImg = getSetting('about_image');
        $aboutTitle = getSetting('about_title_'.$lang, getSetting('about_title_zh'));
        $aboutContent = getSetting('about_content_'.$lang, getSetting('about_content_zh'));
        ?>
        <div class="about-grid <?= $aboutImg ? '' : 'no-img' ?>">
            <?php if ($aboutImg): ?>
            <div class="about-img-wrap">
                <img src="<?= h($aboutImg) ?>" alt="<?= h($aboutTitle) ?>" loading="lazy">
            </div>
            <?php endif; ?>
            <div class="about-text">
                <h2 class="section-title"><?= h($aboutTitle) ?></h2>
                <p><?= nl2br(h($aboutContent)) ?></p>
            </div>
        </div>
    </div>
</section>

<!-- 联系我们 -->
<section id="contact" class="section contact-section">
    <div class="container">
        <h2 class="section-title"><?= __('contact') ?></h2>
        <div class="contact-grid">
            <div class="contact-item">
                <span class="contact-icon">✉️</span>
                <div>
                    <strong><?= __('email') ?></strong>
                    <a href="mailto:<?= h(getSetting('contact_email')) ?>"><?= h(getSetting('contact_email')) ?></a>
                </div>
            </div>
            <div class="contact-item">
                <span class="contact-icon">📞</span>
                <div>
                    <strong><?= __('phone') ?></strong>
                    <span><?= h(getSetting('contact_phone')) ?></span>
                </div>
            </div>
            <div class="contact-item">
                <span class="contact-icon">💬</span>
                <div>
                    <strong><?= __('wechat') ?></strong>
                    <span><?= h(getSetting('contact_wechat')) ?></span>
                </div>
            </div>
            <?php $ig = getSetting('contact_instagram'); if ($ig): ?>
            <div class="contact-item">
                <span class="contact-icon">📷</span>
                <div>
                    <strong>Instagram</strong>
                    <a href="<?= h($ig) ?>" target="_blank" rel="noopener"><?= h($ig) ?></a>
                </div>
            </div>
            <?php endif; ?>
            <?php $tk = getSetting('contact_tiktok'); if ($tk): ?>
            <div class="contact-item">
                <span class="contact-icon">🎵</span>
                <div>
                    <strong>TikTok</strong>
                    <a href="<?= h($tk) ?>" target="_blank" rel="noopener"><?= h($tk) ?></a>
                </div>
            </div>
            <?php endif; ?>
            <?php $addr = getSetting('contact_address_'.$lang); if ($addr): ?>
            <div class="contact-item">
                <span class="contact-icon">📍</span>
                <div>
                    <strong><?= __('address') ?></strong>
                    <span><?= h($addr) ?></span>
                </div>
            </div>
            <?php endif; ?>
        </div>
    </div>
</section>

<!-- 页脚 -->
<footer class="footer">
    <div class="container">
        <div class="footer-grid">
            <div class="footer-brand">
                <h3><?= h($brand) ?></h3>
                <p><?= h($slogan) ?></p>
            </div>
            <div class="footer-links">
                <h4><?= h($brand) ?></h4>
                <a href="#home"><?= __('home') ?></a>
                <a href="#products"><?= __('products') ?></a>
                <a href="#about"><?= __('about') ?></a>
                <a href="#contact"><?= __('contact') ?></a>
            </div>
            <div class="footer-social">
                <h4><?= __('follow_us') ?></h4>
                <div class="social-links">
                    <?php if ($ig): ?><a href="<?= h($ig) ?>" target="_blank" rel="noopener">Instagram</a><?php endif; ?>
                    <?php if ($tk): ?><a href="<?= h($tk) ?>" target="_blank" rel="noopener">TikTok</a><?php endif; ?>
                </div>
            </div>
        </div>
        <div class="footer-bottom">
            <p><?= h(getSetting('footer_text_'.$lang, getSetting('footer_text_zh'))) ?></p>
        </div>
    </div>
</footer>

<!-- 返回顶部 -->
<button class="back-to-top" id="backToTop" aria-label="返回顶部">↑</button>

<script src="assets/js/main.js"></script>
</body>
</html>
