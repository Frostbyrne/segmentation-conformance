// Minimal reproducer: unicode-linebreak 0.1.5 (UNICODE_VERSION = 15.0.0)
// vs LineBreakTest-15.0.0.txt.  Offsets are UTF-8 byte offsets of break
// opportunities as returned by the public `linebreaks` API (end of text included).
use unicode_linebreak::{linebreaks, UNICODE_VERSION};

fn main() {
    println!("unicode-linebreak UNICODE_VERSION = {:?}", UNICODE_VERSION);
    let cases: &[(&str, &str, &[usize])] = &[
        // LB30: (AL|HL|NU) x OP applies only to OP that is NOT East Asian F/W/H.
        // U+2329 is OP with ea=W -> break expected (LineBreakTest-15.0.0 line 125: "× 0023 ÷ 2329 ÷")
        ("#\u{2329}", "AL + U+2329 (OP, ea=W)", &[1, 4]),
        // U+FF08 FULLWIDTH LEFT PARENTHESIS is OP with ea=F (test line 7611: "× 0061 × 0062 ÷ FF08 × 30AF ÷")
        ("ab\u{FF08}\u{30AF}", "AL AL + U+FF08 (OP, ea=F) + KATAKANA", &[2, 8]),
        // LB30b: [\p{Extended_Pictographic}&\p{Cn}] x EM. U+1F02C is unassigned in 15.0 and ExtPict.
        // (test line 7681: "× 1F02C × 1F3FF ÷")
        ("\u{1F02C}\u{1F3FF}", "unassigned ExtPict U+1F02C + EM U+1F3FF", &[8]),
    ];
    let mut fails = 0;
    for (s, what, expected) in cases {
        let got: Vec<usize> = linebreaks(s).map(|(i, _)| i).collect();
        let ok = got == *expected;
        if !ok { fails += 1; }
        println!("{:<45} expected {:?} got {:?} {}", what, expected, got, if ok { "OK" } else { "MISMATCH" });
    }
    std::process::exit(if fails > 0 { 1 } else { 0 });
}
