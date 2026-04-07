<?php

declare(strict_types=1);

function db(): PDO
{
    static $pdo = null;
    if ($pdo instanceof PDO) {
        return $pdo;
    }

    $cfg = require __DIR__ . '/config.php';
    $dsn = sprintf(
        'mysql:host=%s;port=%s;dbname=%s;charset=%s',
        $cfg['host'],
        $cfg['port'],
        $cfg['dbname'],
        $cfg['charset']
    );

    $pdo = new PDO($dsn, $cfg['user'], $cfg['password'], [
        PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
        PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC,
    ]);

    return $pdo;
}

/** @return array<int, array<string, string>> */
function allowed_tables(): array
{
    return [
        ['key' => 'company', 'label' => 'Companies'],
        ['key' => 'student', 'label' => 'Students'],
        ['key' => 'job', 'label' => 'Jobs'],
        ['key' => 'application', 'label' => 'Applications'],
    ];
}

function is_allowed_table(string $name): bool
{
    foreach (allowed_tables() as $t) {
        if ($t['key'] === $name) {
            return true;
        }
    }
    return false;
}
