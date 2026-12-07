//! Rust segmentation harness (JSON lines protocol, see driver/run.py).
//!
//! One configuration per process, selected by argv[1]:
//!   unicode-segmentation   graphemes(true) / split_word_bound_indices / split_sentence_bound_indices
//!   unicode-linebreak      linebreaks() (Mandatory + Allowed opportunities)
//!   finl_unicode           grapheme_clusters::Graphemes
//!   icu4x                  stable default constructors: GraphemeClusterSegmenter::new,
//!                          WordSegmenter::new_auto, SentenceSegmenter::new   (V1 data)
//!   icu4x-line             LineSegmenter::new_auto(default options)          (V1 data)
//!   icu4x-line-noncomplex  LineSegmenter::new_for_non_complex_scripts        (V1 data)
//!   icu4x-neo              `unstable` V2 state-machine data: new_neo / new_neo_for_non_complex_scripts
//!   icu4x-line17           `unstable` LineSegmenter::new_17_for_non_complex_scripts (V3 data)
//!
//! All byte offsets are converted to code point offsets.
use icu_segmenter::options::{
    LineBreakOptions, SentenceBreakInvariantOptions, WordBreakInvariantOptions,
};
use icu_segmenter::{GraphemeClusterSegmenter, LineSegmenter, SentenceSegmenter, WordSegmenter};
use serde_json::{json, Value};
use std::io::{BufRead, Write};
use unicode_segmentation::UnicodeSegmentation;

const V_USEG: &str = "1.13.3";
const V_ULB: &str = "0.1.5";
const V_FINL: &str = "1.5.1";
const V_ICU4X: &str = "2.4.0";

type SegFn = Box<dyn Fn(&str) -> Vec<usize>>;

/// Convert byte offsets (sorted, incl. 0 and len) to code point offsets.
fn to_cp(s: &str, bytes: impl IntoIterator<Item = usize>) -> Vec<usize> {
    let mut map = vec![usize::MAX; s.len() + 1];
    let mut n = 0;
    for (i, _) in s.char_indices() {
        map[i] = n;
        n += 1;
    }
    map[s.len()] = n;
    let mut out: Vec<usize> = Vec::new();
    for b in bytes {
        let cp = if b <= s.len() { map[b] } else { usize::MAX };
        if cp == usize::MAX {
            panic!("boundary at byte {b} is not a char boundary");
        }
        out.push(cp);
    }
    out
}

/// Boundaries from segment start offsets (as returned by *_indices iterators).
fn from_starts(s: &str, starts: impl Iterator<Item = usize>) -> Vec<usize> {
    let mut b: Vec<usize> = starts.collect();
    if b.first() != Some(&0) {
        b.insert(0, 0);
    }
    b.push(s.len());
    b.dedup();
    to_cp(s, b)
}

fn from_slices<'a>(s: &'a str, it: impl Iterator<Item = &'a str>) -> Vec<usize> {
    let mut b = vec![0usize];
    let mut p = 0usize;
    for seg in it {
        p += seg.len();
        b.push(p);
    }
    if p != s.len() {
        panic!("segments cover {p} of {} bytes", s.len());
    }
    to_cp(s, b)
}

/// Arbitrary boundary positions -> sorted, deduplicated, with 0 and len added.
fn normalize_bounds(s: &str, it: impl Iterator<Item = usize>) -> Vec<usize> {
    let mut b: Vec<usize> = it.collect();
    b.push(0);
    b.push(s.len());
    b.sort_unstable();
    b.dedup();
    to_cp(s, b)
}

fn uv<A: std::fmt::Display, B: std::fmt::Display, C: std::fmt::Display>(t: (A, B, C)) -> String {
    format!("{}.{}.{}", t.0, t.1, t.2)
}

fn make(cfg: &str) -> (Value, Vec<(&'static str, SegFn)>) {
    let std_uv = uv(char::UNICODE_VERSION);
    match cfg {
        "unicode-segmentation" => (
            json!({"impl": format!("unicode-segmentation {V_USEG} (Rust crate)"),
                   "unicode": uv(unicode_segmentation::UNICODE_VERSION),
                   "unicode_note": format!("crate tables {}; crate uses std char::is_alphabetic/is_numeric when std Unicode ({std_uv}) equals its table version",
                                           uv(unicode_segmentation::UNICODE_VERSION)),
                   "note": "grapheme=graphemes(true); word=split_word_bound_indices; sentence=split_sentence_bound_indices",
                   "kinds": ["grapheme", "word", "sentence"]}),
            vec![
                ("grapheme", Box::new(|s: &str| from_starts(s, s.grapheme_indices(true).map(|x| x.0))) as SegFn),
                ("word", Box::new(|s: &str| from_starts(s, s.split_word_bound_indices().map(|x| x.0)))),
                ("sentence", Box::new(|s: &str| from_starts(s, s.split_sentence_bound_indices().map(|x| x.0)))),
            ],
        ),
        "unicode-linebreak" => (
            json!({"impl": format!("unicode-linebreak {V_ULB} (Rust crate)"),
                   "unicode": uv(unicode_linebreak::UNICODE_VERSION),
                   "note": "line = all Mandatory and Allowed opportunities from linebreaks()",
                   "kinds": ["line"]}),
            vec![("line", Box::new(|s: &str| normalize_bounds(s, unicode_linebreak::linebreaks(s).map(|x| x.0))) as SegFn)],
        ),
        "finl_unicode" => (
            json!({"impl": format!("finl_unicode {V_FINL} (Rust crate)"),
                   "unicode": "18.0.0",
                   "unicode_note": "no version constant; the 1.5.x README states Unicode 18.0.0",
                   "kinds": ["grapheme"]}),
            vec![("grapheme", Box::new(|s: &str| from_slices(s, finl_unicode::grapheme_clusters::Graphemes::new(s))) as SegFn)],
        ),
        "icu4x" => (
            json!({"impl": format!("icu_segmenter {V_ICU4X} (ICU4X, compiled data, stable constructors)"),
                   "unicode": "17.0.0",
                   "unicode_note": "stable V1 baked data; the crate's own spec tests run these constructors against *BreakTest_17.txt",
                   "note": "grapheme=GraphemeClusterSegmenter::new(); word=WordSegmenter::new_auto (LSTM for SA scripts); sentence=SentenceSegmenter::new",
                   "kinds": ["grapheme", "word", "sentence"]}),
            vec![
                ("grapheme", Box::new(|s: &str| { let g = GraphemeClusterSegmenter::new(); normalize_bounds(s, g.segment_str(s)) }) as SegFn),
                ("word", Box::new(|s: &str| { let w = WordSegmenter::new_auto(WordBreakInvariantOptions::default()); normalize_bounds(s, w.segment_str(s)) })),
                ("sentence", Box::new(|s: &str| { let w = SentenceSegmenter::new(SentenceBreakInvariantOptions::default()); normalize_bounds(s, w.segment_str(s)) })),
            ],
        ),
        "icu4x-line" => (
            json!({"impl": format!("icu_segmenter {V_ICU4X} (ICU4X, LineSegmenter::new_auto, default options)"),
                   "unicode": "15.1.0",
                   "unicode_note": "stable V1 line rules; the crate's own spec test runs this data against a modified LineBreakTest 15.1 ('THIS IS NOT LineBreakTest-15.1.0.txt'); Unicode 17 line rules only via unstable new_17_*",
                   "note": "default LineBreakOptions resolve to strictness=Strict, word_option=Normal; LSTM for SA scripts",
                   "kinds": ["line"]}),
            vec![("line", Box::new(|s: &str| { let l = LineSegmenter::new_auto(LineBreakOptions::default()); normalize_bounds(s, l.segment_str(s)) }) as SegFn)],
        ),
        "icu4x-line-noncomplex" => (
            json!({"impl": format!("icu_segmenter {V_ICU4X} (ICU4X, LineSegmenter::new_for_non_complex_scripts)"),
                   "unicode": "15.1.0",
                   "unicode_note": "stable V1 line rules (see icu4x-line)",
                   "kinds": ["line"]}),
            vec![("line", Box::new(|s: &str| { let l = LineSegmenter::new_for_non_complex_scripts(LineBreakOptions::default()); normalize_bounds(s, l.segment_str(s)) }) as SegFn)],
        ),
        "icu4x-neo" => (
            json!({"impl": format!("icu_segmenter {V_ICU4X} (ICU4X, `unstable` new_neo* V2 data)"),
                   "unicode": "18.0.0",
                   "unicode_note": "unstable V2 data; the crate's own spec tests run these against the 18.0.0 *BreakTest.txt",
                   "note": "grapheme=new_neo; word=new_neo_for_non_complex_scripts; sentence=new_neo; line=new_neo_for_non_complex_scripts",
                   "kinds": ["grapheme", "word", "sentence", "line"]}),
            vec![
                ("grapheme", Box::new(|s: &str| { let g = GraphemeClusterSegmenter::new_neo(); normalize_bounds(s, g.segment_str(s)) }) as SegFn),
                ("word", Box::new(|s: &str| { let w = WordSegmenter::new_neo_for_non_complex_scripts(WordBreakInvariantOptions::default()); normalize_bounds(s, w.segment_str(s)) })),
                ("sentence", Box::new(|s: &str| { let w = SentenceSegmenter::new_neo(SentenceBreakInvariantOptions::default()); normalize_bounds(s, w.segment_str(s)) })),
                ("line", Box::new(|s: &str| { let l = LineSegmenter::new_neo_for_non_complex_scripts(LineBreakOptions::default()); normalize_bounds(s, l.segment_str(s)) })),
            ],
        ),
        "icu4x-line17" => (
            json!({"impl": format!("icu_segmenter {V_ICU4X} (ICU4X, `unstable` LineSegmenter::new_17_for_non_complex_scripts, V3 data)"),
                   "unicode": "17.0.0",
                   "kinds": ["line"]}),
            vec![("line", Box::new(|s: &str| { let l = LineSegmenter::new_17_for_non_complex_scripts(LineBreakOptions::default()); normalize_bounds(s, l.segment_str(s)) }) as SegFn)],
        ),
        _ => (json!({"impl": format!("rust:{cfg} (unknown config)"), "unicode": null, "kinds": []}), vec![]),
    }
}

fn panic_msg(e: &Box<dyn std::any::Any + Send>) -> String {
    if let Some(s) = e.downcast_ref::<&str>() {
        s.to_string()
    } else if let Some(s) = e.downcast_ref::<String>() {
        s.clone()
    } else {
        "panic".into()
    }
}

fn main() {
    std::panic::set_hook(Box::new(|_| {})); // panics are reported as err: per string
    let cfg = std::env::args().nth(1).unwrap_or_default();
    let (mut info, fns) = make(&cfg);
    info["rustc_std_unicode"] = json!(uv(char::UNICODE_VERSION));
    let stdin = std::io::stdin();
    let stdout = std::io::stdout();
    let mut out = stdout.lock();
    let mut input = stdin.lock();
    let mut buf: Vec<u8> = Vec::new();
    loop {
        buf.clear();
        match input.read_until(b'\n', &mut buf) {
            Ok(0) => break,
            Ok(_) => {}
            Err(_) => break,
        }
        let line = String::from_utf8_lossy(&buf);
        if line.trim().is_empty() {
            continue;
        }
        let resp = match serde_json::from_str::<Value>(&line) {
            Err(e) => json!({"error": format!("bad request: {e}")}),
            Ok(req) => match req.get("op").and_then(|v| v.as_str()) {
                Some("info") => info.clone(),
                Some("seg") => {
                    let kind = req.get("kind").and_then(|v| v.as_str()).unwrap_or("");
                    let f = fns.iter().find(|(k, _)| *k == kind).map(|(_, f)| f);
                    let empty = vec![];
                    let arr = req.get("s").and_then(|v| v.as_array()).unwrap_or(&empty);
                    let r: Vec<Value> = arr
                        .iter()
                        .map(|v| match (f, v.as_str()) {
                            (None, _) => json!(format!("err:kind {kind} unsupported")),
                            (_, None) => json!("err:not a string"),
                            (Some(_), Some("")) => json!([0]),
                            (Some(f), Some(s)) => {
                                match std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| f(s))) {
                                    Ok(b) => json!(b),
                                    Err(e) => json!(format!("err:panic: {}", panic_msg(&e))),
                                }
                            }
                        })
                        .collect();
                    json!({ "r": r })
                }
                other => json!({"error": format!("unknown op {:?}", other)}),
            },
        };
        let _ = writeln!(out, "{resp}");
        let _ = out.flush();
    }
}
