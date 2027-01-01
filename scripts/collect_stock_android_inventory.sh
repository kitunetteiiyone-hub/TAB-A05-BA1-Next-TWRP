#!/usr/bin/env bash
# Read-only inventory for TAB-A05-BA1 stock Android.
# This script only queries ADB; it does not change device settings or files.
set -euo pipefail

if ! command -v adb >/dev/null 2>&1; then
  echo "ERROR: adb was not found. Install Android platform-tools first." >&2
  exit 1
fi

state="$(adb get-state 2>/dev/null || true)"
if [[ "$state" != "device" ]]; then
  echo "ERROR: No single authorized ADB device is ready (adb get-state: ${state:-none})." >&2
  echo "Connect the tablet, enable USB debugging if available, and accept its authorization prompt." >&2
  exit 1
fi

out="${1:-TAB-A05-BA1-stock-inventory-$(date +%Y%m%d-%H%M%S).txt}"
{
  echo "TAB-A05-BA1 Stock Android read-only inventory"
  echo "Collected: $(date -Is 2>/dev/null || date)"
  echo "Host: $(uname -srm)"
  echo
  echo "=== Device identity / OS ==="
  adb shell getprop ro.product.manufacturer
  adb shell getprop ro.product.model
  adb shell getprop ro.product.device
  adb shell getprop ro.build.version.release
  adb shell getprop ro.build.version.sdk
  adb shell getprop ro.build.display.id
  adb shell getprop ro.build.fingerprint
  adb shell getprop ro.build.version.security_patch
  echo
  echo "=== Hardware / memory ==="
  adb shell getprop ro.hardware
  adb shell getprop ro.board.platform
  adb shell cat /proc/meminfo | head -n 12
  echo
  echo "=== Storage ==="
  adb shell df -h /data /sdcard 2>&1
  echo
  echo "=== Home / launcher resolution ==="
  adb shell cmd package resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.HOME 2>&1 || true
  echo
  echo "=== Third-party packages ==="
  adb shell pm list packages -3 2>&1
  echo
  echo "=== Selected system packages (Google / browser / file / launcher / store) ==="
  adb shell pm list packages 2>&1 | grep -Ei 'google|gms|vending|chrome|browser|webview|launcher|documentsui|filemanager|gallery|youtube|drive' || true
  echo
  echo "=== Available system features ==="
  adb shell pm list features 2>&1
  echo
  echo "=== Relevant settings (read-only) ==="
  for key in development_settings_enabled adb_enabled; do
    printf 'global.%s=' "$key"
    adb shell settings get global "$key" 2>&1
  done
  for key in user_setup_complete install_non_market_apps; do
    printf 'secure.%s=' "$key"
    adb shell settings get secure "$key" 2>&1
  done
  echo
  echo "=== Package installer / account-related packages ==="
  adb shell pm list packages 2>&1 | grep -Ei 'packageinstaller|permissioncontroller|account|sync|setupwizard' || true
  echo
  echo "=== Notes ==="
  echo "This report is read-only. Review it before sharing; it may reveal installed app names."
} > "$out"

echo "Inventory saved to: $out"
