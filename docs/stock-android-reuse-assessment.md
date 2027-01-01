# Stock Android reuse assessment — TAB-A05-BA1 / CTZ

Status: planning and read-only inventory stage (2027-01-01).
Target: Panasonic / Benesse TAB-A05-BA1, CTZ, Android 9, build 01.01.000.
This document concerns ordinary use of the installed stock OS. It does not require bootloader changes, root, recovery boot, partition writes, or factory reset.

## Verified baseline

- Android 9, build 01.01.000; security patch 2021-11-05.
- ADB was recognized in a previous session; shell UID 2000 (unprivileged).
- Bootloader / verified boot were observed locked / green.
- 4 GB RAM, 16 GB internal storage, 1920×1200 display.
- ARM Mali-G52 MC1; OpenGL ES 3.2.
- NVT touchscreen and separate NVT pen input are exposed by the stock Android input stack. Pen axes include pressure and tilt.
- The user previously reported the stock app drawer included Camera, Calendar, Gallery, Files, Music, Voice Recorder, Clock, Settings, Contacts, and Quickstep. This is a remembered UI observation, not a fresh package inventory.
- Google Play Store, Google Play services, and the active WebView provider have not yet been conclusively inventoried.

## Immediate objective

Collect only the information needed to decide whether the existing stock installation can serve as a useful general Android tablet. Do not re-run hardware investigations already documented in `DEVICE-OBSERVATIONS-2027-01-01.md`.

## One-pass, read-only ADB inventory

Run this on the Mac only when the tablet is already booted normally and ADB authorization is available. It only reads package metadata, system properties, current HOME resolution, WebView selection, and storage capacity. It does not install, remove, enable, disable, or modify anything.

```bash
adb devices
adb shell getprop ro.build.fingerprint
adb shell getprop ro.build.version.release
adb shell getprop ro.build.version.security_patch
adb shell pm list packages -3
adb shell pm list packages | grep -Ei 'com.google.android.gms|com.android.vending|webview|browser|launcher|documentsui|filemanager'
adb shell cmd package resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.HOME
adb shell dumpsys webviewupdate | grep -Ei 'current|package|valid|fallback'
adb shell df -h /data /storage/emulated/0
adb shell cat /proc/meminfo | head -n 8
adb shell dumpsys package com.google.android.gms | grep -m 4 -Ei 'versionName|versionCode|codePath'
adb shell dumpsys package com.android.vending | grep -m 4 -Ei 'versionName|versionCode|codePath'
```

If `grep` or an optional diagnostic is unavailable, omit that line; do not install tools to make the inventory work. Do not paste account identifiers, serial numbers, Wi-Fi details, or other private data. Package names and version information are sufficient.

## Decision sequence after inventory

1. **App installation path:** determine whether Play Store is present and usable; otherwise assess ordinary, reputable APK distribution and Android 9 compatibility. Do not assume that a package being installed means its service still works.
2. **Home screen:** identify the current HOME package and whether Android's normal app settings allow choosing another installed launcher. Prefer reversible Settings UI changes.
3. **Web:** identify the actual WebView provider and browser package. Check current browser support for Android 9 before recommending a browser; do not assume the latest release supports it.
4. **Files and media:** verify the stock file manager, PDF handling, local audio/video playback, and USB file transfer before adding replacements.
5. **Pen and accessories:** use stock apps/settings to verify pressure/tilt behavior, keyboard/mouse support, and rotation. Do not infer app-level pen support solely from kernel input axes.
6. **Storage/performance:** use measured free space and memory data to choose lightweight apps; avoid broad debloating or removing system packages.
7. **Deliverable:** produce a short tested setup list, separating confirmed features, likely-compatible apps, and unverified items.

## Guardrails

- All device-side inspection in this phase is read-only.
- Prefer built-in Settings and reversible user-level choices.
- Do not use ADB to disable or remove system packages as a first-line optimization.
- No bootloader bypass, root, unsigned recovery boot, partition writes, flashing, wiping, or factory reset.
- Keep the target exact: CTZ / TAB-A05-BA1 / Android 9 / 01.01.000.
