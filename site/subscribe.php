<?php
// Hand Chords news sign-up: adds the address to the owner's Resend contacts, then sends the visitor back to the page.
// Hand-written (not generated). The Resend key is NOT in this file or this repo: it is read from
// resend-config.php one folder above public_html, which holds:  <?php return ['key' => '...', 'segment' => ''];
// ('segment' is optional: the id of a Resend segment to put new contacts in.)
function back($state){ header('Location: ./?news=' . $state . '#news', true, 303); exit; }

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') back('bad');
if (!empty($_POST['website'])) back('ok');                       // hidden field only robots fill in
$mail = trim((string)($_POST['email'] ?? ''));
if (strlen($mail) > 254 || !filter_var($mail, FILTER_VALIDATE_EMAIL)) back('bad');

$home = dirname(__DIR__);
$file = $home . '/resend-config.php';
if (!is_file($file) || !function_exists('curl_init')) back('down');
$cfg = require $file;
if (empty($cfg['key'])) back('down');

// at most 5 sign-ups an hour from one address; only a hash of the address is kept, for two hours
$dir = $home . '/signup-limit';
if (!is_dir($dir)) @mkdir($dir, 0700);
$ip = $_SERVER['HTTP_CF_CONNECTING_IP'] ?? ($_SERVER['REMOTE_ADDR'] ?? '');
$slot = $dir . '/' . hash('sha256', $ip . date('Y-m-d-H'));
$n = (int)@file_get_contents($slot);
if ($n >= 5) back('busy');
@file_put_contents($slot, (string)($n + 1), LOCK_EX);
foreach ((array)glob($dir . '/*') as $old) if (@filemtime($old) < time() - 7200) @unlink($old);

$body = ['email' => $mail, 'unsubscribed' => false];
if (!empty($cfg['segment'])) $body['segments'] = [['id' => $cfg['segment']]];
$ch = curl_init('https://api.resend.com/contacts');
curl_setopt_array($ch, [CURLOPT_POST => true, CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 10,
  CURLOPT_HTTPHEADER => ['Authorization: Bearer ' . $cfg['key'], 'Content-Type: application/json', 'User-Agent: handchords-signup/1'],
  CURLOPT_POSTFIELDS => json_encode($body)]);
curl_exec($ch);
$code = (int)curl_getinfo($ch, CURLINFO_HTTP_CODE);
curl_close($ch);
back(($code >= 200 && $code < 300) || $code === 409 ? 'ok' : 'down');   // 409: already on the list
