#!/usr/bin/env bash
# Host-side smoke test for the read-only Stock Android inventory collector.
set -euo pipefail

root="$(cd "$(dirname "$0")/.." && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
mkdir -p "$tmp/bin"

cat > "$tmp/bin/adb" <<'FAKE_ADB'
#!/usr/bin/env bash
set -euo pipefail
printf '%s\n' "$*" >> "$ADB_CALL_LOG"
if [[ "$1" == "get-state" ]]; then
  echo device
  exit 0
fi
if [[ "$1" == "shell" ]]; then
  shift
  case "$*" in
    "getprop ro.product.manufacturer") echo Panasonic ;;
    "getprop ro.product.model") echo TAB-A05-BA1 ;;
    "getprop ro.product.device") echo TAB-A05-BA1 ;;
    "getprop ro.build.version.release") echo 9 ;;
    "getprop ro.build.version.sdk") echo 28 ;;
    "getprop ro.build.display.id") echo 01.01.000 ;;
    "getprop ro.build.fingerprint") echo Panasonic/TAB-A05-BA1/TAB-A05-BA1:9/01.01.000/01.01.000:user/release-keys ;;
    "getprop ro.build.version.security_patch") echo 2021-11-05 ;;
    "getprop ro.hardware") echo mt8168 ;;
    "getprop ro.board.platform") echo mt8168 ;;
    "cat /proc/meminfo") printf 'MemTotal: 3900000 kB\nMemFree: 100000 kB\n' ;;
    "df -h /data /sdcard") printf 'Filesystem Size Used Avail Use%% Mounted on\n/dev/block/data 10G 4G 6G 40%% /data\n' ;;
    "cmd package resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.HOME") echo com.example.launcher/.HomeActivity ;;
    "pm list packages -3") echo package:com.example.notes ;;
    "pm list packages") printf 'package:com.google.android.gms\npackage:com.android.chrome\npackage:com.android.documentsui\n' ;;
    "pm list features") echo feature:android.hardware.touchscreen ;;
    "settings get global development_settings_enabled") echo 1 ;;
    "settings get global adb_enabled") echo 1 ;;
    "settings get secure user_setup_complete") echo 1 ;;
    "settings get secure install_non_market_apps") echo null ;;
    *) echo "unexpected fake adb call: $*" >&2; exit 2 ;;
  esac
  exit 0
fi
echo "unexpected fake adb invocation: $*" >&2
exit 2
FAKE_ADB
chmod +x "$tmp/bin/adb"

export PATH="$tmp/bin:$PATH"
export ADB_CALL_LOG="$tmp/adb-calls.log"
report="$tmp/inventory.txt"
bash "$root/scripts/collect_stock_android_inventory.sh" "$report"

grep -q 'TAB-A05-BA1 Stock Android read-only inventory' "$report"
grep -q 'Panasonic/TAB-A05-BA1' "$report"
grep -q 'com.example.launcher/.HomeActivity' "$report"
grep -q 'package:com.google.android.gms' "$report"
grep -q 'package:com.example.notes' "$report"

# Reject any command family that could alter device state.
if grep -Eiq '(^| )(install|uninstall|enable|disable|clear|grant|revoke|reset-permissions|set-install-location|put|delete|write|flash|erase|format|reboot|remount|mount|umount|push|pull|sideload|root|unroot|backup|restore)( |$)|(^| )setprop( |$)|(^| )su( |$)|(^| )fastboot( |$)' "$ADB_CALL_LOG"; then
  echo "FAIL: mutating or privileged ADB command detected" >&2
  cat "$ADB_CALL_LOG" >&2
  exit 1
fi

echo "PASS: inventory collector smoke test; only read-only ADB queries were issued."
