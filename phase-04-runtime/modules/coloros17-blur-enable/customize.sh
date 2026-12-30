#!/system/bin/sh
# Install-time guard: refuse to install if the SKU list is not where we expect it.
if [ ! -f /my_stock/etc/config/app_v2.xml ]; then
    abort "! /my_stock/etc/config/app_v2.xml not found - module not applicable to this device"
fi
if ! grep -q 'pkg="com.oplus.blur"' /my_stock/etc/config/app_v2.xml; then
    ui_print "- com.oplus.blur entry already absent; module will be a no-op"
fi
ui_print "- will patch /my_stock/etc/config/app_v2.xml at post-fs-data"
