<?php

declare(strict_types=1);

require __DIR__ . '/db.php';

$table = isset($_GET['table']) ? (string) $_GET['table'] : 'company';
if (!is_allowed_table($table)) {
    $table = 'company';
}

$q = isset($_GET['q']) ? trim((string) $_GET['q']) : '';
$industry = isset($_GET['industry']) ? (string) $_GET['industry'] : '';
$branch = isset($_GET['branch']) ? (string) $_GET['branch'] : '';
$minCgpa = isset($_GET['min_cgpa']) ? trim((string) $_GET['min_cgpa']) : '';
$companyId = isset($_GET['company_id']) ? trim((string) $_GET['company_id']) : '';
$minPackage = isset($_GET['min_package']) ? trim((string) $_GET['min_package']) : '';
$status = isset($_GET['status']) ? (string) $_GET['status'] : '';

$statuses = [
    'Applied',
    'Shortlisted',
    'Interview Scheduled',
    'Offer',
    'Rejected',
    'Withdrawn',
];

function badge_class(string $s): string
{
    $m = [
        'Applied' => 'badge-applied',
        'Shortlisted' => 'badge-shortlisted',
        'Interview Scheduled' => 'badge-interview',
        'Offer' => 'badge-offer',
        'Rejected' => 'badge-rejected',
        'Withdrawn' => 'badge-withdrawn',
    ];
    return $m[$s] ?? 'badge-applied';
}

$rows = [];
$error = null;
$count = 0;
$industries = [];
$branches = [];
$companies = [];

try {
    $pdo = db();
    $qt = '`' . str_replace('`', '``', $table) . '`';

    $where = ['1=1'];
    $params = [];

    if ($table === 'company') {
        if ($q !== '') {
            $where[] = '(name LIKE ? OR location LIKE ? OR IFNULL(website_url, \'\') LIKE ? OR industry_type LIKE ?)';
            $like = '%' . $q . '%';
            array_push($params, $like, $like, $like, $like);
        }
        if ($industry !== '') {
            $where[] = 'industry_type = ?';
            $params[] = $industry;
        }
    } elseif ($table === 'student') {
        if ($q !== '') {
            $where[] = '(name LIKE ? OR email LIKE ? OR phone LIKE ? OR branch LIKE ?)';
            $like = '%' . $q . '%';
            array_push($params, $like, $like, $like, $like);
        }
        if ($branch !== '') {
            $where[] = 'branch = ?';
            $params[] = $branch;
        }
        if ($minCgpa !== '' && is_numeric($minCgpa)) {
            $where[] = 'cgpa >= ?';
            $params[] = (float) $minCgpa;
        }
    } elseif ($table === 'job') {
        if ($q !== '') {
            $where[] = '(role LIKE ? OR CAST(deadline_date AS CHAR) LIKE ? OR CAST(posted_at AS CHAR) LIKE ?)';
            $like = '%' . $q . '%';
            array_push($params, $like, $like, $like);
        }
        if ($companyId !== '' && ctype_digit($companyId)) {
            $where[] = 'company_id = ?';
            $params[] = (int) $companyId;
        }
        if ($minPackage !== '' && is_numeric($minPackage)) {
            $where[] = 'package_amount >= ?';
            $params[] = (float) $minPackage;
        }
        if ($minCgpa !== '' && is_numeric($minCgpa)) {
            $where[] = 'min_cgpa >= ?';
            $params[] = (float) $minCgpa;
        }
    } elseif ($table === 'application') {
        if ($q !== '') {
            $where[] = '(status LIKE ? OR CAST(applied_at AS CHAR) LIKE ? OR IFNULL(resume_link, \'\') LIKE ?)';
            $like = '%' . $q . '%';
            array_push($params, $like, $like, $like);
        }
        if ($status !== '') {
            $where[] = 'status = ?';
            $params[] = $status;
        }
    }

    $wsql = implode(' AND ', $where);
    $stmt = $pdo->prepare("SELECT COUNT(*) AS c FROM {$qt} WHERE {$wsql}");
    $stmt->execute($params);
    $count = (int) ($stmt->fetch()['c'] ?? 0);

    $dataStmt = $pdo->prepare("SELECT * FROM {$qt} WHERE {$wsql} ORDER BY 1 ASC");
    $dataStmt->execute($params);
    $rows = $dataStmt->fetchAll();

    $industries = $pdo->query('SELECT DISTINCT industry_type FROM company ORDER BY 1')->fetchAll(PDO::FETCH_COLUMN);
    $branches = $pdo->query('SELECT DISTINCT branch FROM student ORDER BY 1')->fetchAll(PDO::FETCH_COLUMN);
    $companies = $pdo->query('SELECT company_id, name FROM company ORDER BY name')->fetchAll();
} catch (Throwable $e) {
    $error = 'Could not connect or read the database. Check `config.php` and that MySQL is running with `placement_db` imported.';
    $count = 0;
}

$tables = allowed_tables();

function h(string $s): string
{
    return htmlspecialchars($s, ENT_QUOTES, 'UTF-8');
}
?>
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Placement Tracking — Records</title>
  <link rel="stylesheet" href="assets/style.css">
</head>
<body>
  <div class="wrap">
    <header class="hero">
      <h1>Placement Tracking System</h1>
      <p>Explore companies, students, job postings, and applications — filter and search in real time.</p>
      <div class="hero-meta">
        <span class="pill">RDBMS mini project</span>
        <span class="pill">Read-only viewer</span>
      </div>
    </header>

    <div class="tab-rail">
      <nav class="tables" aria-label="Tables">
        <?php foreach ($tables as $t): ?>
          <a href="?table=<?= h($t['key']) ?>"
             class="<?= $t['key'] === $table ? 'active' : '' ?>">
            <?= h($t['label']) ?>
          </a>
        <?php endforeach; ?>
      </nav>
    </div>

    <section class="card">
      <div class="card-head">
        <h2>
          <?php
          $label = $table;
          foreach ($tables as $t) {
              if ($t['key'] === $table) {
                  $label = $t['label'];
                  break;
              }
          }
          echo h($label);
          ?>
        </h2>
        <?php if ($error === null): ?>
          <span class="count"><?= (int) $count ?> row<?= $count === 1 ? '' : 's' ?> shown</span>
        <?php endif; ?>
      </div>

      <div class="panel-main">
      <form class="filters" method="get" action="">
        <input type="hidden" name="table" value="<?= h($table) ?>">
        <label>Search
          <input type="search" name="q" placeholder="Keywords…" value="<?= h($q) ?>">
        </label>

        <?php if ($table === 'company'): ?>
          <label>Industry
            <select name="industry">
              <option value="">All industries</option>
              <?php foreach ($industries as $ind): ?>
                <option value="<?= h((string) $ind) ?>" <?= $industry === (string) $ind ? 'selected' : '' ?>><?= h((string) $ind) ?></option>
              <?php endforeach; ?>
            </select>
          </label>
        <?php elseif ($table === 'student'): ?>
          <label>Branch
            <select name="branch">
              <option value="">All branches</option>
              <?php foreach ($branches as $br): ?>
                <option value="<?= h((string) $br) ?>" <?= $branch === (string) $br ? 'selected' : '' ?>><?= h((string) $br) ?></option>
              <?php endforeach; ?>
            </select>
          </label>
          <label>Min CGPA
            <input type="number" name="min_cgpa" step="0.01" min="0" max="10" placeholder="e.g. 7.5" value="<?= h($minCgpa) ?>">
          </label>
        <?php elseif ($table === 'job'): ?>
          <label>Company
            <select name="company_id">
              <option value="">All companies</option>
              <?php foreach ($companies as $co): ?>
                <option value="<?= (int) $co['company_id'] ?>" <?= $companyId === (string) $co['company_id'] ? 'selected' : '' ?>>
                  <?= h((string) $co['name']) ?>
                </option>
              <?php endforeach; ?>
            </select>
          </label>
          <label>Min package (₹)
            <input type="number" name="min_package" step="1000" min="0" placeholder="e.g. 800000" value="<?= h($minPackage) ?>">
          </label>
          <label>Min CGPA req.
            <input type="number" name="min_cgpa" step="0.01" min="0" max="10" value="<?= h($minCgpa) ?>">
          </label>
        <?php elseif ($table === 'application'): ?>
          <label>Status
            <select name="status">
              <option value="">All statuses</option>
              <?php foreach ($statuses as $st): ?>
                <option value="<?= h($st) ?>" <?= $status === $st ? 'selected' : '' ?>><?= h($st) ?></option>
              <?php endforeach; ?>
            </select>
          </label>
        <?php endif; ?>

        <div class="filter-actions">
          <button type="submit" class="btn btn-primary">Apply filters</button>
          <a class="btn btn-ghost" href="?table=<?= h($table) ?>">Reset</a>
        </div>
      </form>

      <?php if ($error !== null): ?>
        <p class="msg error"><?= h($error) ?></p>
      <?php elseif (count($rows) === 0): ?>
        <p class="msg">No rows match your filters.</p>
      <?php else: ?>
        <div class="table-scroll">
          <table class="data">
            <thead>
              <tr>
                <?php foreach (array_keys($rows[0]) as $col): ?>
                  <th><?= h((string) $col) ?></th>
                <?php endforeach; ?>
              </tr>
            </thead>
            <tbody>
              <?php
              $numCols = ['package_amount', 'cgpa', 'min_cgpa', 'company_id', 'student_id', 'job_id', 'application_id'];
              foreach ($rows as $row): ?>
                <tr>
                  <?php foreach ($row as $col => $cell): ?>
                    <?php
                    $col = (string) $col;
                    $v = (string) $cell;
                    if ($table === 'application' && $col === 'status'):
                    ?>
                      <td><span class="badge <?= h(badge_class($v)) ?>"><?= h($v) ?></span></td>
                    <?php elseif (in_array($col, $numCols, true)): ?>
                      <td class="num"><?= h($v) ?></td>
                    <?php else: ?>
                      <td><?= h($v) ?></td>
                    <?php endif; ?>
                  <?php endforeach; ?>
                </tr>
              <?php endforeach; ?>
            </tbody>
          </table>
        </div>
      <?php endif; ?>
      </div>
    </section>

    <footer class="site">
      Data from MySQL <code>placement_db</code> — import <code>database/schema.sql</code> for the full dataset.
    </footer>
  </div>
  <script src="assets/app.js" defer></script>
</body>
</html>
