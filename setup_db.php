<?php
try {
    $pdo = new PDO('mysql:host=127.0.0.1', 'root', '');
    $pdo->exec('CREATE DATABASE IF NOT EXISTS user_service_db;');
    $pdo->exec('CREATE DATABASE IF NOT EXISTS food_service_db;');
    $pdo->exec('CREATE DATABASE IF NOT EXISTS order_service_db;');
    echo 'Success';
} catch(Exception $e) {
    echo 'Error: ' . $e->getMessage();
}
