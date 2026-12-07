<?php
// JSON-lines segmentation harness for PHP ext/intl (run with: php -n -d extension=intl seg.php MODE)
//   split : grapheme_str_split()                 (grapheme only)
//   ibi   : IntlBreakIterator::create{Character,Word,Sentence,Line}Instance("root")
// Boundaries in code points incl. 0 and len.
$mode = $argv[1] ?? 'ibi';
const MARK = "\u{FFFF}\u{FFFE}\u{FFFF}";

function cp_breaks_from_bytes(string $s, array $bytes): array {
    $out = []; $pos = 0; $cp = 0; $n = strlen($s);
    foreach ($bytes as $b) {
        if ($b < $pos || $b > $n) throw new Exception("bad boundary $b");
        while ($pos < $b) {
            $c = ord($s[$pos]);
            $pos += $c < 0x80 ? 1 : ($c < 0xE0 ? 2 : ($c < 0xF0 ? 3 : 4));
            $cp++;
        }
        if ($pos != $b) throw new Exception("boundary inside UTF-8 sequence at byte $b");
        $out[] = $cp;
    }
    return $out;
}

function seg(string $mode, string $kind, string $s): array {
    if ($mode === 'split') {
        if ($kind !== 'grapheme') throw new Exception("unsupported kind $kind");
        if ($s === '') return [0];
        $parts = grapheme_str_split($s);
        if ($parts === false) throw new Exception("grapheme_str_split failed: " . intl_get_error_message());
        $b = [0]; $cp = 0;
        foreach ($parts as $p) { $cp += mb_strlen($p, 'UTF-8'); $b[] = $cp; }
        return $b;
    }
    switch ($kind) {
        case 'grapheme': $it = IntlBreakIterator::createCharacterInstance('root'); break;
        case 'word': $it = IntlBreakIterator::createWordInstance('root'); break;
        case 'sentence': $it = IntlBreakIterator::createSentenceInstance('root'); break;
        case 'line': $it = IntlBreakIterator::createLineInstance('root'); break;
        default: throw new Exception("unsupported kind $kind");
    }
    if (!$it) throw new Exception("create failed: " . intl_get_error_message());
    if ($it->setText($s) === false) throw new Exception("setText failed: " . intl_get_error_message());
    $bytes = [];
    foreach ($it as $b) $bytes[] = $b;   // UTF-8 byte offsets, starts at 0
    if (!$bytes) $bytes = [0];
    return cp_breaks_from_bytes($s, $bytes);
}

function probe_unicode(): string {
    $v = IntlChar::getUnicodeVersion();
    return $v[0] . '.' . $v[1] . ($v[2] ? '.' . $v[2] : '');
}

$in = fopen('php://stdin', 'r');
while (($line = fgets($in)) !== false) {
    $line = trim($line);
    if ($line === '') continue;
    try {
        $req = json_decode($line, true, 512, JSON_THROW_ON_ERROR);
    } catch (Throwable $e) {
        // lone UTF-16 surrogate escapes are not representable in a PHP UTF-8 string
        $fixed = preg_replace('/\\\\u[dD][89abAB][0-9a-fA-F]{2}\\\\u[dD][c-fC-F][0-9a-fA-F]{2}(*SKIP)(*F)|\\\\u[dD][89a-fA-F][0-9a-fA-F]{2}/', '\\\\uffff\\\\ufffe\\\\uffff', $line);
        $req = json_decode($fixed, true);
        if (!is_array($req)) { echo json_encode(['error' => 'bad request: ' . $e->getMessage()]), "\n"; flush(); continue; }
    }
    $op = $req['op'] ?? '';
    if ($op === 'info') {
        $api = $mode === 'split' ? 'grapheme_str_split' : 'IntlBreakIterator(root)';
        $resp = ['impl' => "PHP " . PHP_VERSION . " ext/intl $api (ICU " . INTL_ICU_VERSION . ", data " . INTL_ICU_DATA_VERSION . ")",
                 'unicode' => probe_unicode(),
                 'kinds' => $mode === 'split' ? ['grapheme'] : ['grapheme', 'word', 'sentence', 'line']];
    } elseif ($op === 'seg') {
        $r = [];
        foreach ($req['s'] ?? [] as $s) {
            try {
                if (!is_string($s)) throw new Exception('not a string');
                if (str_contains($s, MARK)) throw new Exception('lone surrogate not representable in PHP UTF-8 string');
                $r[] = seg($mode, $req['kind'] ?? '', $s);
            } catch (Throwable $e) { $r[] = 'err:' . $e->getMessage(); }
        }
        $resp = ['r' => $r];
    } else {
        $resp = ['error' => "unknown op $op"];
    }
    echo json_encode($resp, JSON_INVALID_UTF8_SUBSTITUTE), "\n";
    flush();
}
