<?php
// Relais lecture seule vers InfluxDB (même machine, port 8086).
// La page en https interroge InfluxDB par sa propre adresse : un seul port, un seul certificat, pas de CORS.
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
$q = isset($_GET['q']) ? trim($_GET['q']) : '';
if ($q === '' || !preg_match('/^(SELECT|SHOW)\s/i', $q) || strpos($q, ';') !== false) {
  http_response_code(400);
  echo json_encode(['error' => 'relais : seules les requêtes SELECT et SHOW sont autorisées']);
  exit;
}
$p = ['q' => $q];
foreach (['db', 'u', 'p', 'epoch'] as $k) if (isset($_GET[$k]) && $_GET[$k] !== '') $p[$k] = $_GET[$k];
$url = 'http://127.0.0.1:8086/query?' . http_build_query($p);
$ctx = stream_context_create(['http' => ['timeout' => 60, 'ignore_errors' => true]]);
$body = @file_get_contents($url, false, $ctx);
if ($body === false) {
  http_response_code(502);
  echo json_encode(['error' => 'relais : InfluxDB injoignable sur 127.0.0.1:8086']);
  exit;
}
$code = 200;
if (isset($http_response_header[0]) && preg_match('/\s(\d{3})\s/', $http_response_header[0], $m)) $code = (int)$m[1];
http_response_code($code);
echo $body;
