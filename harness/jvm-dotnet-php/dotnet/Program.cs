// JSON-lines segmentation harness for .NET: System.Globalization.StringInfo (UAX #29 grapheme).
//   seg_dotnet stringinfo   -> StringInfo.GetNextTextElementLength
//   seg_dotnet tee          -> StringInfo.GetTextElementEnumerator (TextElementEnumerator)
// Boundaries in code points incl. 0 and len.
using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
using System.Text.Json;

static class Seg
{
    static List<int> U16Breaks(string mode, string s)
    {
        var b = new List<int> { 0 };
        if (mode == "tee")
        {
            var e = StringInfo.GetTextElementEnumerator(s);
            while (e.MoveNext())
            {
                int end = e.ElementIndex + ((string)e.Current).Length;
                b.Add(end);
            }
        }
        else
        {
            int pos = 0;
            while (pos < s.Length)
            {
                int n = StringInfo.GetNextTextElementLength(s.AsSpan(pos));
                if (n <= 0) throw new InvalidOperationException("zero-length element at " + pos);
                pos += n;
                b.Add(pos);
            }
        }
        return b;
    }

    static List<int> ToCp(string s, List<int> u16)
    {
        var o = new List<int>(u16.Count);
        int pos = 0, cp = 0;
        foreach (int b in u16)
        {
            if (b < pos) throw new InvalidOperationException("non-monotonic boundary " + b);
            while (pos < b)
            {
                if (char.IsHighSurrogate(s[pos]) && pos + 1 < s.Length && char.IsLowSurrogate(s[pos + 1]))
                {
                    if (pos + 1 == b) throw new InvalidOperationException("boundary inside surrogate pair at utf16 " + b);
                    pos += 2;
                }
                else pos += 1;
                cp++;
            }
            o.Add(cp);
        }
        return o;
    }

    static string ProbeUnicode()
    {
        // first character newly assigned in each version
        var probes = new (int cp, string v)[] { (0x061D, "14.0"), (0x0CF3, "15.0"), (0x2FFC, "15.1"), (0x1C89, "16.0"), (0x20C1, "17.0") };
        string ver = "<14.0";
        foreach (var p in probes)
            if (CharUnicodeInfo.GetUnicodeCategory(p.cp) != UnicodeCategory.OtherNotAssigned) ver = p.v;
        return ver;
    }

    static void Main(string[] args)
    {
        string mode = args.Length > 0 ? args[0] : "stringinfo";
        var stdin = new StreamReader(Console.OpenStandardInput(), new UTF8Encoding(false));
        var stdout = new StreamWriter(Console.OpenStandardOutput(), new UTF8Encoding(false)) { AutoFlush = false, NewLine = "\n" };
        string api = mode == "tee" ? "StringInfo.GetTextElementEnumerator" : "StringInfo.GetNextTextElementLength";
        string line;
        while ((line = stdin.ReadLine()) != null)
        {
            if (line.Trim().Length == 0) continue;
            var ms = new MemoryStream();
            try
            {
                using var doc = JsonDocument.Parse(line);
                var root = doc.RootElement;
                string op = root.GetProperty("op").GetString();
                using (var w = new Utf8JsonWriter(ms))
                {
                    w.WriteStartObject();
                    if (op == "info")
                    {
                        w.WriteString("impl", $"System.Globalization.{api} ({RuntimeInformation.FrameworkDescription}, runtime {Environment.Version})");
                        w.WriteString("unicode", ProbeUnicode());
                        w.WriteStartArray("kinds"); w.WriteStringValue("grapheme"); w.WriteEndArray();
                    }
                    else if (op == "seg")
                    {
                        string kind = root.GetProperty("kind").GetString();
                        w.WriteStartArray("r");
                        foreach (var el in root.GetProperty("s").EnumerateArray())
                        {
                            try
                            {
                                if (kind != "grapheme") throw new NotSupportedException("unsupported kind " + kind);
                                string s = el.GetString();
                                var cps = ToCp(s, U16Breaks(mode, s));
                                w.WriteStartArray();
                                foreach (int c in cps) w.WriteNumberValue(c);
                                w.WriteEndArray();
                            }
                            catch (Exception e) { w.WriteStringValue("err:" + e.GetType().Name + ": " + e.Message); }
                        }
                        w.WriteEndArray();
                    }
                    else w.WriteString("error", "unknown op " + op);
                    w.WriteEndObject();
                }
                stdout.Write(Encoding.UTF8.GetString(ms.ToArray()));
            }
            catch (Exception e)
            {
                stdout.Write(JsonSerializer.Serialize(new Dictionary<string, string> { ["error"] = "bad request: " + e.Message }));
            }
            stdout.Write('\n');
            stdout.Flush();
        }
    }
}
