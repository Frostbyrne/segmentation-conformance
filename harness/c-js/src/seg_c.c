/* c-js harness, C side: one binary, one library per process (argv[1]):
 *   icu          ICU4C ubrk_* (system libicu), root locale, character/word/sentence/line
 *   libgrapheme  suckless libgrapheme grapheme/word/sentence/line
 *   utf8proc     utf8proc_grapheme_break_stateful (grapheme only)
 * Protocol: JSON lines on stdin/stdout (see driver/run.py). Offsets in code points.
 * Strings are decoded straight from JSON escapes to code points, so lone
 * surrogates (\ud800) survive as U+D800 code points (never mangled by UTF-8). */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include <unicode/ubrk.h>
#include <unicode/uchar.h>
#include <unicode/uversion.h>
#include <unicode/ustring.h>

#include "grapheme.h"
#include "utf8proc.h"

#ifndef LIBGRAPHEME_VER
#define LIBGRAPHEME_VER "?"
#endif

enum { L_ICU, L_LG, L_U8P } lib;

/* ---------------- output buffer ---------------- */
static char *ob; static size_t on, ocap;
static void oput(const char *s, size_t n) {
	if (on + n + 1 > ocap) { ocap = (on + n + 1) * 2; ob = realloc(ob, ocap); if (!ob) exit(3); }
	memcpy(ob + on, s, n); on += n;
}
static void oputs(const char *s) { oput(s, strlen(s)); }
static void oint(long v) { char b[32]; int n = snprintf(b, sizeof b, "%ld", v); oput(b, n); }
static void ostr(const char *s) { /* JSON string, ASCII-safe */
	oput("\"", 1);
	for (; *s; s++) {
		unsigned char c = *s;
		if (c == '"' || c == '\\') { oput("\\", 1); oput((char *)&c, 1); }
		else if (c < 0x20 || c >= 0x7f) { char b[8]; snprintf(b, sizeof b, "\\u%04x", c); oput(b, 6); }
		else oput((char *)&c, 1);
	}
	oput("\"", 1);
}
static void oflush(void) { oput("\n", 1); fwrite(ob, 1, on, stdout); fflush(stdout); on = 0; }

/* ---------------- minimal JSON reader ---------------- */
static const char *p;
static void ws(void) { while (*p == ' ' || *p == '\t' || *p == '\r' || *p == '\n') p++; }
static int hex4(uint32_t *v) {
	*v = 0;
	for (int i = 0; i < 4; i++) {
		char c = p[i]; *v <<= 4;
		if (c >= '0' && c <= '9') *v |= c - '0';
		else if (c >= 'a' && c <= 'f') *v |= c - 'a' + 10;
		else if (c >= 'A' && c <= 'F') *v |= c - 'A' + 10;
		else return -1;
	}
	p += 4; return 0;
}
/* parse a JSON string at p into code points; returns count or -1 */
static long jstr(uint32_t **out, size_t *cap) {
	size_t n = 0;
	if (*p != '"') return -1;
	p++;
	for (;;) {
		uint32_t c;
		unsigned char ch = *p;
		if (!ch) return -1;
		if (ch == '"') { p++; break; }
		if (ch == '\\') {
			p++;
			switch (*p++) {
			case '"': c = '"'; break; case '\\': c = '\\'; break; case '/': c = '/'; break;
			case 'b': c = 8; break; case 'f': c = 12; break; case 'n': c = 10; break;
			case 'r': c = 13; break; case 't': c = 9; break;
			case 'u':
				if (hex4(&c)) return -1;
				if (c >= 0xD800 && c < 0xDC00 && p[0] == '\\' && p[1] == 'u') {
					const char *save = p; uint32_t lo; p += 2;
					if (!hex4(&lo) && lo >= 0xDC00 && lo < 0xE000) c = 0x10000 + ((c - 0xD800) << 10) + (lo - 0xDC00);
					else p = save;
				}
				break;
			default: return -1;
			}
		} else if (ch < 0x80) { c = ch; p++; }
		else { /* raw UTF-8 */
			int k = ch >= 0xF0 ? 3 : ch >= 0xE0 ? 2 : ch >= 0xC0 ? 1 : -1;
			if (k < 0) return -1;
			c = ch & (0x3F >> k); p++;
			for (int i = 0; i < k; i++) { if ((*p & 0xC0) != 0x80) return -1; c = (c << 6) | (*p++ & 0x3F); }
		}
		if (n + 1 > *cap) { *cap = *cap ? *cap * 2 : 64; *out = realloc(*out, *cap * sizeof **out); if (!*out) exit(3); }
		(*out)[n++] = c;
	}
	return (long)n;
}
static int jskip(void);
static int jskip(void) {
	ws();
	if (*p == '"') { uint32_t *t = NULL; size_t c = 0; long r = jstr(&t, &c); free(t); return r < 0 ? -1 : 0; }
	if (*p == '{' || *p == '[') {
		char close = *p == '{' ? '}' : ']'; p++; ws();
		if (*p == close) { p++; return 0; }
		for (;;) {
			if (jskip()) return -1; ws();
			if (close == '}' && *p == ':') { p++; if (jskip()) return -1; ws(); }
			if (*p == ',') { p++; continue; }
			if (*p == close) { p++; return 0; }
			return -1;
		}
	}
	while (*p && !strchr(",]} \t\r\n", *p)) p++;
	return 0;
}

/* ---------------- segmentation ---------------- */
static UBreakIterator *bi[4];
static UChar *u16; static size_t u16cap; static int32_t *u2c; static size_t u2ccap;
static const char *KN[4] = {"grapheme", "word", "sentence", "line"};

static void seg_one(int kind, const uint32_t *cp, size_t n) {
	if (lib == L_U8P) {
		if (kind != 0) { ostr("err:unsupported kind"); return; }
		for (size_t i = 0; i < n; i++) if (cp[i] > 0x10FFFF) { ostr("err:code point > U+10FFFF"); return; }
		oputs("[0");
		utf8proc_int32_t state = 0;
		for (size_t i = 1; i < n; i++) {
			if (utf8proc_grapheme_break_stateful((utf8proc_int32_t)cp[i - 1], (utf8proc_int32_t)cp[i], &state)) {
				oput(",", 1); oint((long)i);
			}
		}
		if (n) { oput(",", 1); oint((long)n); }
		oputs("]");
		return;
	}
	if (lib == L_LG) {
		oputs("[0");
		size_t off = 0;
		while (off < n) {
			size_t (*f)(const uint_least32_t *, size_t) =
				kind == 0 ? grapheme_next_character_break : kind == 1 ? grapheme_next_word_break :
				kind == 2 ? grapheme_next_sentence_break : grapheme_next_line_break;
			size_t step = f((const uint_least32_t *)cp + off, n - off);
			if (step == 0) step = 1; /* defensive: never loop */
			off += step; if (off > n) off = n;
			oput(",", 1); oint((long)off);
		}
		oputs("]");
		return;
	}
	/* ICU: build UTF-16 (lone surrogates kept) + map UTF-16 index -> cp index */
	size_t need = 2 * n + 1;
	if (need > u16cap) { u16cap = need * 2; u16 = realloc(u16, u16cap * sizeof *u16); u2c = realloc(u2c, (u16cap + 1) * sizeof *u2c); if (!u16 || !u2c) exit(3); }
	(void)u2ccap;
	size_t m = 0;
	for (size_t i = 0; i < n; i++) {
		uint32_t c = cp[i];
		if (c > 0x10FFFF) { ostr("err:code point > U+10FFFF"); return; }
		if (c >= 0x10000) { u2c[m] = (int32_t)i; u16[m++] = (UChar)(0xD800 + ((c - 0x10000) >> 10)); u2c[m] = -1; u16[m++] = (UChar)(0xDC00 + ((c - 0x10000) & 0x3FF)); }
		else { u2c[m] = (int32_t)i; u16[m++] = (UChar)c; }
	}
	u2c[m] = (int32_t)n;
	UErrorCode st = U_ZERO_ERROR;
	ubrk_setText(bi[kind], u16, (int32_t)m, &st);
	if (U_FAILURE(st)) { char e[96]; snprintf(e, sizeof e, "err:ubrk_setText %s", u_errorName(st)); ostr(e); return; }
	oputs("[");
	int first = 1;
	for (int32_t b = ubrk_first(bi[kind]); b != UBRK_DONE; b = ubrk_next(bi[kind])) {
		if (b < 0 || (size_t)b > m || u2c[b] < 0) { /* mid-pair boundary: report as error */
			char e[96]; snprintf(e, sizeof e, "err:boundary inside surrogate pair at utf16 %d", b);
			/* rewind current array */
			while (on && ob[on - 1] != '[') on--;
			on--;
			ostr(e);
			return;
		}
		if (!first) oput(",", 1);
		first = 0; oint(u2c[b]);
	}
	oputs("]");
}

static void handle(char *line) {
	p = line; ws();
	if (*p != '{') { oputs("{\"error\":\"bad json\"}"); return; }
	p++;
	char op[16] = "", kindname[16] = "";
	const char *sarr = NULL;
	ws();
	while (*p && *p != '}') {
		uint32_t *k = NULL; size_t kc = 0; long kn = jstr(&k, &kc);
		if (kn < 0) { free(k); oputs("{\"error\":\"bad json\"}"); return; }
		char key[16] = ""; for (long i = 0; i < kn && i < 15; i++) key[i] = (char)k[i];
		free(k);
		ws(); if (*p != ':') { oputs("{\"error\":\"bad json\"}"); return; } p++; ws();
		if (!strcmp(key, "op") || !strcmp(key, "kind")) {
			uint32_t *v = NULL; size_t vc = 0; long vn = jstr(&v, &vc);
			char *dst = key[0] == 'o' ? op : kindname;
			for (long i = 0; i < vn && i < 15; i++) dst[i] = (char)v[i];
			free(v);
			if (vn < 0) { oputs("{\"error\":\"bad json\"}"); return; }
		} else {
			if (!strcmp(key, "s")) sarr = p;
			if (jskip()) { oputs("{\"error\":\"bad json\"}"); return; }
		}
		ws(); if (*p == ',') { p++; ws(); }
	}
	if (!strcmp(op, "info")) {
		oputs("{\"impl\":");
		char b[160];
		if (lib == L_ICU) {
			UVersionInfo v; char vs[U_MAX_VERSION_STRING_LENGTH], us[U_MAX_VERSION_STRING_LENGTH];
			u_getVersion(v); u_versionToString(v, vs);
			u_getUnicodeVersion(v); u_versionToString(v, us);
			snprintf(b, sizeof b, "ICU4C %s (system libicu, ubrk root locale)", vs); ostr(b);
			oputs(",\"unicode\":"); ostr(us);
			oputs(",\"kinds\":[\"grapheme\",\"word\",\"sentence\",\"line\"]}");
		} else if (lib == L_LG) {
			ostr("libgrapheme " LIBGRAPHEME_VER); oputs(",\"unicode\":\"15.0.0\"");
			oputs(",\"kinds\":[\"grapheme\",\"word\",\"sentence\",\"line\"]}");
		} else {
			snprintf(b, sizeof b, "utf8proc %s", utf8proc_version()); ostr(b);
			oputs(",\"unicode\":"); ostr(utf8proc_unicode_version());
			oputs(",\"kinds\":[\"grapheme\"]}");
		}
		return;
	}
	if (strcmp(op, "seg")) { oputs("{\"error\":\"unknown op\"}"); return; }
	int kind = -1;
	for (int i = 0; i < 4; i++) if (!strcmp(kindname, KN[i])) kind = i;
	if (kind < 0 || !sarr) { oputs("{\"error\":\"bad kind or missing s\"}"); return; }
	p = sarr; ws();
	if (*p != '[') { oputs("{\"error\":\"s not array\"}"); return; }
	p++; ws();
	oputs("{\"r\":[");
	static uint32_t *buf; static size_t cap;
	int first = 1;
	while (*p && *p != ']') {
		if (!first) oput(",", 1);
		first = 0;
		long n = jstr(&buf, &cap);
		if (n < 0) { ostr("err:bad string"); if (jskip()) break; }
		else seg_one(kind, buf, (size_t)n);
		ws(); if (*p == ',') { p++; ws(); }
	}
	oputs("]}");
}

int main(int argc, char **argv) {
	if (argc < 2) { fprintf(stderr, "usage: seg_c icu|libgrapheme|utf8proc\n"); return 2; }
	if (!strcmp(argv[1], "icu")) lib = L_ICU;
	else if (!strcmp(argv[1], "libgrapheme")) lib = L_LG;
	else if (!strcmp(argv[1], "utf8proc")) lib = L_U8P;
	else { fprintf(stderr, "unknown lib %s\n", argv[1]); return 2; }
	if (lib == L_ICU) {
		UBreakIteratorType t[4] = {UBRK_CHARACTER, UBRK_WORD, UBRK_SENTENCE, UBRK_LINE};
		for (int i = 0; i < 4; i++) {
			UErrorCode st = U_ZERO_ERROR;
			bi[i] = ubrk_open(t[i], "", NULL, 0, &st);
			if (U_FAILURE(st)) { fprintf(stderr, "ubrk_open %d: %s\n", i, u_errorName(st)); return 1; }
		}
	}
	char *line = NULL; size_t lcap = 0; ssize_t len;
	while ((len = getline(&line, &lcap, stdin)) > 0) {
		if (len == 1 && line[0] == '\n') continue;
		handle(line);
		oflush();
	}
	free(line);
	return 0;
}
