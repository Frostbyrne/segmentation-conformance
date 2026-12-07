#!/usr/bin/env bash
# Build/pin the jvm-dotnet-php harness family. Re-runnable; vendor/ and build/ are regenerable.
#   Java : Temurin 21 JDK (pinned, sha256) -> java.text.BreakIterator + ICU4J (pinned jar, sha256)
#          also java.text on the system JDK 26 (/usr/lib/jvm/java-26-openjdk) if present
#   .NET : system SDK (net10.0) -> System.Globalization.StringInfo (grapheme only)
#   PHP  : system php + bundled ext/intl (loaded with -d extension=intl; no php.ini change)
set -euo pipefail
cd "$(dirname "$0")"
TEMURIN_VER=21.0.13.1+2
TEMURIN_URL="https://github.com/adoptium/temurin21-binaries/releases/download/jdk-21.0.13.1%2B2/OpenJDK21U-jdk_x64_linux_hotspot_21.0.13.1_2.tar.gz"
TEMURIN_SHA256=bb8a93f9ae6e7a693b2b721e85dbeff26ae1a77447985a8d7afcdd9c7cf6222e
ICU4J_VER=79.1
ICU4J_SHA256=28b292e60d0d00c496bae88a15b2615f89f781be13670aeac9dc90f189570e07
NICE="nice -n 19"
export DOTNET_CLI_TELEMETRY_OPTOUT=1 DOTNET_NOLOGO=1
mkdir -p vendor build/java

fetch() { # url out sha
  if [ ! -f "$2" ]; then curl -fsSL "$1" -o "$2.part" && mv "$2.part" "$2"; fi
  echo "$3  $2" | sha256sum -c - >/dev/null || { echo "sha256 mismatch $2"; sha256sum "$2"; exit 1; }
}

# --- Temurin 21 (~560 MB extracted; tarball deleted after extraction) ---
if [ ! -x vendor/jdk-$TEMURIN_VER/bin/javac ]; then
  df -h /home
  fetch "$TEMURIN_URL" vendor/temurin21.tar.gz $TEMURIN_SHA256
  tar -xzf vendor/temurin21.tar.gz -C vendor && rm -f vendor/temurin21.tar.gz
fi
fetch https://repo1.maven.org/maven2/com/ibm/icu/icu4j/$ICU4J_VER/icu4j-$ICU4J_VER.jar vendor/icu4j-$ICU4J_VER.jar $ICU4J_SHA256

# --- Java harness (compiled once with --release 21; runs on JDK 21 and 26) ---
$NICE vendor/jdk-$TEMURIN_VER/bin/javac -J-XX:ActiveProcessorCount=1 --release 21 -nowarn \
  -cp vendor/icu4j-$ICU4J_VER.jar -d build/java java/Seg.java

# --- .NET harness ---
$NICE dotnet publish dotnet/seg_dotnet.csproj -c Release -o build/dotnet -p:UseAppHost=true -nologo -v q >/dev/null
rm -rf dotnet/bin dotnet/obj

# --- PHP: check intl loads ---
php -n -d extension=intl -r 'exit(class_exists("IntlBreakIterator") && function_exists("grapheme_str_split") ? 0 : 1);' \
  || echo "WARNING: php ext/intl not loadable; php-* impls will fail"
echo "built: $(ls build/java) $(ls build/dotnet/seg_dotnet)"
