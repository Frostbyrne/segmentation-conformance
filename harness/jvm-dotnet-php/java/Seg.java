// JSON-lines segmentation harness for the JVM.
//   java -cp build/java:icu4j.jar   Seg jdk      -> java.text.BreakIterator (Locale.ROOT)
//   java -cp build/java:icu4j.jar   Seg icu4j   -> com.ibm.icu.text.BreakIterator (ULocale.ROOT)
// Boundaries are reported in code points, including 0 and len (empty string -> [0]).
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;

public class Seg {
    interface Breaker { int[] breaks(String kind, String s) throws Exception; }

    // ---------------- java.text ----------------
    static final class JdkBreaker implements Breaker {
        public int[] breaks(String kind, String s) {
            java.text.BreakIterator bi;
            switch (kind) {
                case "grapheme": bi = java.text.BreakIterator.getCharacterInstance(Locale.ROOT); break;
                case "word": bi = java.text.BreakIterator.getWordInstance(Locale.ROOT); break;
                case "sentence": bi = java.text.BreakIterator.getSentenceInstance(Locale.ROOT); break;
                case "line": bi = java.text.BreakIterator.getLineInstance(Locale.ROOT); break;
                default: throw new IllegalArgumentException("unsupported kind " + kind);
            }
            bi.setText(s);
            ArrayList<Integer> u16 = new ArrayList<>();
            for (int b = bi.first(); b != java.text.BreakIterator.DONE; b = bi.next()) u16.add(b);
            return toCp(s, u16);
        }
    }

    // ---------------- ICU4J ----------------
    static final class IcuBreaker implements Breaker {
        public int[] breaks(String kind, String s) {
            com.ibm.icu.text.BreakIterator bi;
            com.ibm.icu.util.ULocale root = com.ibm.icu.util.ULocale.ROOT;
            switch (kind) {
                case "grapheme": bi = com.ibm.icu.text.BreakIterator.getCharacterInstance(root); break;
                case "word": bi = com.ibm.icu.text.BreakIterator.getWordInstance(root); break;
                case "sentence": bi = com.ibm.icu.text.BreakIterator.getSentenceInstance(root); break;
                case "line": bi = com.ibm.icu.text.BreakIterator.getLineInstance(root); break;
                default: throw new IllegalArgumentException("unsupported kind " + kind);
            }
            bi.setText(s);
            ArrayList<Integer> u16 = new ArrayList<>();
            for (int b = bi.first(); b != com.ibm.icu.text.BreakIterator.DONE; b = bi.next()) u16.add(b);
            return toCp(s, u16);
        }
    }

    static int[] toCp(String s, List<Integer> u16) {
        int[] out = new int[u16.size()];
        int pos = 0, cp = 0, k = 0;
        for (int b : u16) {
            if (b < pos) throw new IllegalStateException("non-monotonic boundary " + b);
            while (pos < b) {
                char c = s.charAt(pos);
                if (Character.isHighSurrogate(c) && pos + 1 < s.length() && Character.isLowSurrogate(s.charAt(pos + 1))) {
                    if (pos + 1 == b) throw new IllegalStateException("boundary inside surrogate pair at utf16 " + b);
                    pos += 2;
                } else pos += 1;
                cp++;
            }
            out[k++] = cp;
        }
        return out;
    }

    // Unicode version probes: first character newly assigned in each version.
    static String probeUnicode() {
        int[][] probes = { {0x061D, 14, 0}, {0x0CF3, 15, 0}, {0x2FFC, 15, 1}, {0x1C89, 16, 0}, {0x20C1, 17, 0} };
        String v = "<14.0";
        for (int[] p : probes)
            if (Character.getType(p[0]) != Character.UNASSIGNED) v = p[1] + "." + p[2];
        return v;
    }

    // ---------------- minimal JSON ----------------
    static final class P {
        final String t; int i = 0;
        P(String t) { this.t = t; }
        void ws() { while (i < t.length() && " \t\r\n".indexOf(t.charAt(i)) >= 0) i++; }
        Object val() {
            ws();
            if (i >= t.length()) throw new RuntimeException("eof");
            char c = t.charAt(i);
            if (c == '{') {
                i++; Map<String, Object> m = new HashMap<>(); ws();
                if (t.charAt(i) == '}') { i++; return m; }
                while (true) {
                    ws(); String k = str(); ws(); expect(':'); m.put(k, val()); ws();
                    if (t.charAt(i) == ',') { i++; continue; }
                    expect('}'); return m;
                }
            }
            if (c == '[') {
                i++; List<Object> l = new ArrayList<>(); ws();
                if (t.charAt(i) == ']') { i++; return l; }
                while (true) {
                    l.add(val()); ws();
                    if (t.charAt(i) == ',') { i++; continue; }
                    expect(']'); return l;
                }
            }
            if (c == '"') return str();
            if (t.startsWith("true", i)) { i += 4; return Boolean.TRUE; }
            if (t.startsWith("false", i)) { i += 5; return Boolean.FALSE; }
            if (t.startsWith("null", i)) { i += 4; return null; }
            int st = i;
            while (i < t.length() && "+-0123456789.eE".indexOf(t.charAt(i)) >= 0) i++;
            if (st == i) throw new RuntimeException("bad json at " + i);
            return Double.parseDouble(t.substring(st, i));
        }
        void expect(char c) { if (i >= t.length() || t.charAt(i) != c) throw new RuntimeException("expected " + c + " at " + i); i++; }
        String str() {
            expect('"'); StringBuilder sb = new StringBuilder();
            while (true) {
                char c = t.charAt(i++);
                if (c == '"') return sb.toString();
                if (c != '\\') { sb.append(c); continue; }
                char e = t.charAt(i++);
                switch (e) {
                    case 'n': sb.append('\n'); break; case 't': sb.append('\t'); break;
                    case 'r': sb.append('\r'); break; case 'b': sb.append('\b'); break;
                    case 'f': sb.append('\f'); break;
                    case 'u': sb.append((char) Integer.parseInt(t.substring(i, i + 4), 16)); i += 4; break;
                    default: sb.append(e);
                }
            }
        }
    }

    static String jstr(String s) {
        StringBuilder sb = new StringBuilder("\"");
        for (char c : s.toCharArray()) {
            if (c == '"' || c == '\\') sb.append('\\').append(c);
            else if (c < 0x20 || c > 0x7e) sb.append(String.format("\\u%04x", (int) c));
            else sb.append(c);
        }
        return sb.append('"').toString();
    }

    public static void main(String[] args) throws Exception {
        String mode = args.length > 0 ? args[0] : "jdk";
        Breaker br;
        String impl, uni;
        String jv = System.getProperty("java.vendor.version", System.getProperty("java.vendor"));
        String rt = System.getProperty("java.runtime.version");
        if (mode.equals("icu4j")) {
            br = new IcuBreaker();
            impl = "ICU4J " + com.ibm.icu.util.VersionInfo.ICU_VERSION + " com.ibm.icu.text.BreakIterator (ULocale.ROOT) on Java " + rt;
            { com.ibm.icu.util.VersionInfo u = com.ibm.icu.lang.UCharacter.getUnicodeVersion(); uni = u.getMajor() + "." + u.getMinor() + (u.getMilli() != 0 ? "." + u.getMilli() : ""); }
        } else {
            br = new JdkBreaker();
            impl = "java.text.BreakIterator (Locale.ROOT) " + jv + " " + rt;
            uni = probeUnicode();
        }
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in, StandardCharsets.UTF_8));
        PrintStream out = new PrintStream(new FileOutputStream(FileDescriptor.out), false, "UTF-8");
        String line;
        while ((line = in.readLine()) != null) {
            if (line.trim().isEmpty()) continue;
            StringBuilder sb = new StringBuilder();
            try {
                @SuppressWarnings("unchecked") Map<String, Object> req = (Map<String, Object>) new P(line).val();
                String op = String.valueOf(req.get("op"));
                if (op.equals("info")) {
                    sb.append("{\"impl\":").append(jstr(impl)).append(",\"unicode\":").append(jstr(uni))
                      .append(",\"java_unicode_probe\":").append(jstr(probeUnicode()))
                      .append(",\"kinds\":[\"grapheme\",\"word\",\"sentence\",\"line\"]}");
                } else if (op.equals("seg")) {
                    String kind = String.valueOf(req.get("kind"));
                    @SuppressWarnings("unchecked") List<Object> ss = (List<Object>) req.get("s");
                    sb.append("{\"r\":[");
                    for (int j = 0; j < ss.size(); j++) {
                        if (j > 0) sb.append(',');
                        try {
                            int[] b = br.breaks(kind, (String) ss.get(j));
                            sb.append('[');
                            for (int q = 0; q < b.length; q++) { if (q > 0) sb.append(','); sb.append(b[q]); }
                            sb.append(']');
                        } catch (Throwable e) {
                            sb.append(jstr("err:" + e.getClass().getSimpleName() + ": " + e.getMessage()));
                        }
                    }
                    sb.append("]}");
                } else {
                    sb.append("{\"error\":").append(jstr("unknown op " + op)).append('}');
                }
            } catch (Throwable e) {
                sb.setLength(0);
                sb.append("{\"error\":").append(jstr("bad request: " + e)).append('}');
            }
            out.print(sb); out.print('\n'); out.flush();
        }
    }
}
