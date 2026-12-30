#!/system/bin/sh
# Generates a patched copy of the SKU disable list (drops the com.oplus.blur entry)
# and bind-mounts it over the original before PackageManagerService scans priv-app.
MODDIR=${0%/*}
SRC=/my_stock/etc/config/app_v2.xml
PATCHED="$MODDIR/app_v2.xml"

i=0
while [ ! -f "$SRC" ] && [ $i -lt 100 ]; do
    sleep 0.1
    i=$((i + 1))
done

if [ ! -f "$SRC" ]; then
    log -t blurmod "source $SRC missing, abort"
    exit 0
fi

if ! grep -q 'pkg="com.oplus.blur"' "$SRC"; then
    log -t blurmod "com.oplus.blur entry already absent, nothing to do"
    exit 0
fi

sed '/pkg="com\.oplus\.blur"/d' "$SRC" > "$PATCHED" 2>/dev/null
if [ ! -s "$PATCHED" ]; then
    log -t blurmod "failed to generate patched xml, abort"
    exit 0
fi

chcon u:object_r:system_file:s0 "$PATCHED" 2>/dev/null

if ! mount --bind "$PATCHED" "$SRC" 2>/dev/null; then
    if ! mount -o bind "$PATCHED" "$SRC" 2>/dev/null; then
        log -t blurmod "bind mount failed, abort"
        exit 0
    fi
fi

if grep -q 'pkg="com.oplus.blur"' "$SRC"; then
    log -t blurmod "WARN bind mount active but entry still visible"
else
    log -t blurmod "OK app_v2.xml patched; com.oplus.blur will be installed as priv-app"
fi
