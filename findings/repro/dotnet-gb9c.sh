#!/bin/sh
# .NET 10 StringInfo: Indic conjunct (GB9c) not implemented -- KNOWN, dotnet/runtime#111546.
# Uses the project harness, which calls the public APIs
#   StringInfo.GetNextTextElementLength / StringInfo.GetTextElementEnumerator.
# Expected (GraphemeBreakTest-16.0.0, rule [9.3]): U+0915 U+094D U+0924 is one cluster -> [0,3].
H="$(dirname "$0")/../../harness/jvm-dotnet-php/build/dotnet/seg_dotnet"
for mode in stringinfo tee; do
  printf '%s\n' '{"op":"info"}' '{"op":"seg","kind":"grapheme","s":["क्त","क््त","क्̀त"]}' \
    | DOTNET_CLI_TELEMETRY_OPTOUT=1 "$H" "$mode"
done
