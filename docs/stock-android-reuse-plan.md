# Stock Android reuse: first-pass inventory

Target: TAB-A05-BA1 / CTZ / Android 9 / build 01.01.000.

## Purpose

Before recommending launcher replacement, app installation, or a specific lightweight app set, collect the device's actual package and system state. Existing evidence establishes the hardware and locked/verified boot state, but does not yet establish which launcher, browser, Google services, installer, or file manager are present.

## One-shot read-only collection

From the repository root on the Mac:

```bash
chmod +x scripts/collect_stock_android_inventory.sh
./scripts/collect_stock_android_inventory.sh
```

The script writes a timestamped text report in the current directory. It requires one authorized ADB device. It only reads properties, package lists, feature declarations, storage status, and selected settings; it does not install, remove, enable, disable, or modify anything.

If ADB is not already authorized, do not assume this script can enable it. Use the tablet's normal Android UI to authorize USB debugging where available.

## What the report answers

- Exact model/build identity, Android SDK level, and security patch.
- Available RAM and free space on `/data` and shared storage.
- Current HOME activity resolution (the active launcher candidate).
- User-installed packages.
- Presence of Google Play services/Play Store, Chrome/WebView, launchers, DocumentsUI, and common file/media apps.
- Declared Android system features.
- Current developer-settings and ADB toggles, read without changing them.

## Decision sequence after collection

1. Identify the actual HOME handler and whether another launcher is already installed.
2. Establish whether Play Store and Google Play services are present and functional; package presence alone is not proof of sign-in or service health.
3. Check free internal storage before choosing apps.
4. Prefer Android 9-compatible, low-resource apps from reputable sources. Do not sideload an APK until its package identity, Android minimum SDK, provenance, and signature can be checked.
5. Test ordinary app installation and default-app selection through Android's supported UI only.
6. Keep the stock boot chain intact. This plan does not involve bootloader changes, root, recovery deployment, partition writes, or factory reset.

## Current evidence and unknowns

Already observed: Android 9 / SDK-era system, MT8168A, 4 GB RAM, 16 GB storage, 1920×1200 display, Mali-G52 MC1, NVT touch and separate NVT pen input. ADB recognition has worked previously.

Not yet evidenced in the repository: installed package inventory, resolved HOME activity, Google Play availability/functionality, browser/WebView versions, free storage at the time of reuse, and ordinary app-install behavior.

## Reporting rule

Treat this inventory as a snapshot, not a permanent device property. Redact any account names or personal app information before publishing the report. Classify conclusions as runtime-observed, source-derived, inferred, or unverified.


## First actual inventory (2027-01-01)

See [stock-android-inventory-2027-01-01.md](stock-android-inventory-2027-01-01.md) for the sanitized runtime snapshot.

Key results:
- About 3.0 GB MemAvailable and 11 GB free under /data at collection time.
- Launcher3, AOSP browser, DocumentsUI, and a vendor Chromium WebView package are installed.
- No Google / GMS / Play Store package was returned by the package-name filters.
- HOME resolved to Android ResolverActivity with isDefault=false, likely because no preferred HOME handler is selected. Launcher3 exists; the installed CPad Customize Tool may also expose a HOME activity.
- Security patch is 2021-11-05. Keep sensitive sign-ins off the device until browser/WebView versions and security posture are checked.

## Next low-risk checks

- Query installed package version metadata and WebView provider version using read-only ADB.
- Confirm HOME-capable activities without changing defaults.
- In the CPad Customize Tool, inspect the ordinary UI only; do not enable device-owner, uninstall-blocking, or persistent-ADB functions.
- Compare Android 9-compatible launchers before choosing one. Grace Launcher is a plausible tablet-oriented candidate (Android 9+, tablet layout support, no Internet permission); Hex Launcher is a smaller/minimalist alternative (Android 8+, no Internet capability). Validate exact release artifacts and compatibility before installing.
