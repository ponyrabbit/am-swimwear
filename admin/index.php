<?php
require_once __DIR__ . '/../includes/config.php';

$error = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $pass = $_POST['password'] ?? '';
    if ($pass === getAdminPassword()) {
        $_SESSION['admin_logged_in'] = true;
        redirect('dashboard.php');
    } else {
        $error = '密码错误，请重试';
    }
}
?><!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>AM 后台管理 - 登录</title>
<style>
* { margin: 0; padding: 0; box-sizing: border-box; }
body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; background: #f5f5f5; display: flex; justify-content: center; align-items: center; min-height: 100vh; }
.login-box { background: #fff; padding: 40px; border-radius: 8px; box-shadow: 0 2px 20px rgba(0,0,0,0.08); width: 360px; max-width: 90vw; }
.login-box h1 { text-align: center; font-size: 28px; margin-bottom: 8px; color: #1a1a2e; }
.login-box p { text-align: center; color: #888; margin-bottom: 28px; font-size: 14px; }
.login-box input[type="password"] { width: 100%; padding: 12px 16px; border: 1px solid #e0e0e0; border-radius: 4px; font-size: 15px; outline: none; transition: border-color .2s; }
.login-box input[type="password"]:focus { border-color: #1a1a2e; }
.login-box button { width: 100%; padding: 12px; margin-top: 20px; background: #1a1a2e; color: #fff; border: none; border-radius: 4px; font-size: 15px; cursor: pointer; transition: background .2s; }
.login-box button:hover { background: #333; }
.error { color: #e74c3c; text-align: center; margin-top: 16px; font-size: 14px; }
</style>
</head>
<body>
<div class="login-box">
    <h1>AM 后台管理</h1>
    <p>请输入管理密码</p>
    <form method="post">
        <input type="password" name="password" placeholder="管理密码" required autofocus>
        <button type="submit">登 录</button>
    </form>
    <?php if ($error): ?><p class="error"><?= h($error) ?></p><?php endif; ?>
</div>
</body>
</html>
