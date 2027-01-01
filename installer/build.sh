#!/bin/bash
# LNG=_ua для украинской версии
# build.sh SRC OUT VERSION [test]  -> собирает установщик; test = отдельный AppId и ярлык
set -e
SRC=$1; OUT=$2; V=$3; I="$(dirname "$0")/pvzr$LNG.iss"; B="${ORIG:?папка с оригиналами: loc.bundle fonts.bundle catalog.bin preload.bundle}"
# SRC: *.patch из mkpatch.py, pvzpatch.exe и out/ с файлами, которые собрал pvzpatch (для контрольных сумм)
h(){ sha1sum "$1" | cut -c1-40; }; j(){ sed -E "s/.*\"$1\": \"([0-9a-f]{40})\".*/\1/" "$SRC/sprites.json"; }
if [ "$4" = test ]; then mkdir -p "$OUT"; sed -e 's/PVZREPLANTRU/PVZREPLTEST/' -e 's/PvZ Replanted RU — вернуть оригинал"; File/PvZR TEST"; File/' -e 's/PvZ Replanted UA — повернути оригінал"; File/PvZR TEST UA"; File/' -e 's/PvZ Replanted RU — вернуть оригинал.lnk/PvZR TEST.lnk/' -e 's/PvZ Replanted UA — повернути оригінал.lnk/PvZR TEST UA.lnk/' -e 's#lzma2/max#lzma2/fast#' "$I" > "$OUT/test_$V.iss"; I="$OUT/test_$V.iss"; fi
MSYS2_ARG_CONV_EXCL='*' "$LOCALAPPDATA/Programs/Inno Setup 6/ISCC.exe" /Qp "/DSrc=$(cygpath -w "$SRC")" "/DOut=$(cygpath -w "$OUT")" "/DAppVersion=$V" \
 /DO1=$(h "$B/loc.bundle") /DO2=$(h "$B/fonts.bundle") /DO3=$(h "$B/catalog.bin") /DO4=$(h "$B/preload.bundle") /DO5=$(j old) \
 /DN1=$(h "$SRC/out/loc.bundle") /DN2=$(h "$SRC/out/fonts.bundle") /DN3=$(h "$SRC/out/catalog.bin") /DN4=$(h "$SRC/out/preload.bundle") /DN5=$(j new) /DS5=$(h "$SRC/sprites.saved") "$(cygpath -w "$I")"
