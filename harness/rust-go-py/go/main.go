// Go segmentation harness (JSON lines protocol, see driver/run.py).
//
//	seg-go uniseg       rivo/uniseg standalone segmenters (FirstGraphemeClusterInString,
//	                    FirstWordInString, FirstSentenceInString, FirstLineSegmentInString)
//	seg-go uniseg-step  rivo/uniseg combined StepString (boundaries flags per grapheme cluster)
//
// Byte offsets are converted to code point offsets.  encoding/json replaces lone
// surrogate escapes with U+FFFD (one code point, so offsets stay aligned).
package main

import (
	"bufio"
	"encoding/json"
	"fmt"
	"os"
	"runtime/debug"
	"unicode/utf8"

	"github.com/rivo/uniseg"
)

const unisegUnicode = "15.0.0" // from uniseg v0.4.7 gen_properties.go / gen_breaktest.go URLs

func modVersion(path string) string {
	if bi, ok := debug.ReadBuildInfo(); ok {
		for _, d := range bi.Deps {
			if d.Path == path {
				return d.Version
			}
		}
	}
	return "unknown"
}

type segFn func(string) []int

// cps converts cumulative byte segment lengths into code point boundaries.
func fromSegments(s string, next func(rest string, state int) (seg, rest2 string, st int)) []int {
	out := []int{0}
	cp := 0
	state := -1
	rest := s
	for len(rest) > 0 {
		var seg string
		seg, rest, state = next(rest, state)
		if len(seg) == 0 { // defensive: avoid infinite loop
			panic("empty segment")
		}
		cp += utf8.RuneCountInString(seg)
		out = append(out, cp)
	}
	return out
}

func stepKind(kind string) segFn {
	return func(s string) []int {
		out := []int{0}
		cp := 0
		state := -1
		rest := s
		for len(rest) > 0 {
			var c string
			var b int
			c, rest, b, state = uniseg.StepString(rest, state)
			if len(c) == 0 {
				panic("empty cluster")
			}
			cp += utf8.RuneCountInString(c)
			isB := false
			switch kind {
			case "grapheme":
				isB = true
			case "word":
				isB = b&uniseg.MaskWord != 0
			case "sentence":
				isB = b&uniseg.MaskSentence != 0
			case "line":
				isB = b&uniseg.MaskLine != uniseg.LineDontBreak
			}
			if isB || len(rest) == 0 {
				out = append(out, cp)
			}
		}
		return out
	}
}

func main() {
	cfg := ""
	if len(os.Args) > 1 {
		cfg = os.Args[1]
	}
	ver := modVersion("github.com/rivo/uniseg")
	fns := map[string]segFn{}
	info := map[string]any{"unicode": unisegUnicode, "kinds": []string{"grapheme", "word", "sentence", "line"}}
	switch cfg {
	case "uniseg":
		info["impl"] = "github.com/rivo/uniseg " + ver + " (standalone First*InString)"
		fns["grapheme"] = func(s string) []int {
			return fromSegments(s, func(r string, st int) (string, string, int) {
				c, r2, _, st2 := uniseg.FirstGraphemeClusterInString(r, st)
				return c, r2, st2
			})
		}
		fns["word"] = func(s string) []int { return fromSegments(s, uniseg.FirstWordInString) }
		fns["sentence"] = func(s string) []int { return fromSegments(s, uniseg.FirstSentenceInString) }
		fns["line"] = func(s string) []int {
			return fromSegments(s, func(r string, st int) (string, string, int) {
				c, r2, _, st2 := uniseg.FirstLineSegmentInString(r, st)
				return c, r2, st2
			})
		}
	case "uniseg-step":
		info["impl"] = "github.com/rivo/uniseg " + ver + " (combined StepString)"
		for _, k := range []string{"grapheme", "word", "sentence", "line"} {
			fns[k] = stepKind(k)
		}
	default:
		info["impl"] = "go:" + cfg + " (unknown config)"
		info["kinds"] = []string{}
	}
	info["go"] = func() string {
		if bi, ok := debug.ReadBuildInfo(); ok {
			return bi.GoVersion
		}
		return ""
	}()

	in := bufio.NewReaderSize(os.Stdin, 1<<20)
	out := bufio.NewWriter(os.Stdout)
	enc := func(v any) {
		b, err := json.Marshal(v)
		if err != nil {
			b = []byte(`{"error":"marshal failed"}`)
		}
		out.Write(b)
		out.WriteByte('\n')
		out.Flush()
	}
	for {
		line, err := in.ReadBytes('\n')
		if len(line) > 0 {
			handle(line, info, fns, enc)
		}
		if err != nil {
			return
		}
	}
}

func handle(line []byte, info map[string]any, fns map[string]segFn, enc func(any)) {
	trimmed := 0
	for _, c := range line {
		if c != ' ' && c != '\n' && c != '\r' && c != '\t' {
			trimmed++
		}
	}
	if trimmed == 0 {
		return
	}
	var req struct {
		Op   string   `json:"op"`
		Kind string   `json:"kind"`
		S    []string `json:"s"`
	}
	if err := json.Unmarshal(line, &req); err != nil {
		enc(map[string]any{"error": "bad request: " + err.Error()})
		return
	}
	switch req.Op {
	case "info":
		enc(info)
	case "seg":
		f := fns[req.Kind]
		r := make([]any, 0, len(req.S))
		for _, s := range req.S {
			if f == nil {
				r = append(r, "err:kind "+req.Kind+" unsupported")
				continue
			}
			r = append(r, safe(f, s))
		}
		enc(map[string]any{"r": r})
	default:
		enc(map[string]any{"error": "unknown op " + req.Op})
	}
}

func safe(f segFn, s string) (res any) {
	defer func() {
		if p := recover(); p != nil {
			res = fmt.Sprintf("err:panic: %v", p)
		}
	}()
	if len(s) == 0 {
		return []int{0}
	}
	return f(s)
}
