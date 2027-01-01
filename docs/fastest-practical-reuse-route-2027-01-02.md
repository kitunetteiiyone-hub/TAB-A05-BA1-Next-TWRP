# Fastest practical reuse route — TAB-A05-BA1 (2027-01-02)

## Objective

Maximize everyday, general-purpose Android use on the existing TAB-A05-BA1 with the fewest steps. Do not spend time repeating completed static audits or repeatedly troubleshooting the same USB/ADB symptom.

## Current facts that determine the route

- Device: TAB-A05-BA1 / CTZ, Android 9, build 01.01.000, MT8168A, 4 GB RAM, 16 GB storage.
- Boot chain was observed locked with verified boot green. No supported, verified route to replace the OS or boot an unsigned recovery has been established.
- The previously built TWRP image has passed repository-side static checks, but has not been booted on this device. It is not a practical next step while the boot chain remains locked.
- macOS currently sees the tablet as USB MTP. The observed interface tuple is FF/FF/00, not AOSP ADB's FF/42/01; no ADB device appears in `adb devices`. Repeating ADB server restarts or the same filtered IORegistry query is not a useful next step.
- The Developer Options screen is password-gated and unavailable to the user. Do not make progress depend on reopening it or recovering/bypassing that password.
- Android resolves HOME to `com.android.launcher3/.Launcher`, and the visible Benesse 「スタート」 screen is running in that Launcher3 Activity.
- The stock installation includes Files / DocumentsUI, Settings, an AOSP browser, and a vendor Chromium WebView package. Google Play Store/GMS were not found by the prior package-name filters; functionality is unverified.
- The previous inventory found approximately 11 GB free on /data and about 3 GB MemAvailable at that time.

## Shortest route, in priority order

### A. Prove ordinary app installation (highest value)

Use the existing Android UI and Files app to determine whether a normal user-level APK installation is allowed. This is a one-time capability check, not a recommendation to install arbitrary APKs. If Android presents an ordinary package-installer confirmation, the normal install path is available; if it is blocked by a Benesse policy or permission gate, record the exact user-visible message and stop there.

Do not use ADB, privileged service APIs, device-owner functions, or policy bypasses for this check. Do not install an unknown APK merely to test the path.

### B. Establish a usable home screen

Because Launcher3 is already the resolved HOME activity, first inspect whether the stock Settings UI exposes a normal default-home selection or whether the launcher itself has a standard app drawer / home-screen configuration. If a separate reputable launcher is already installed, test only the supported default-app chooser. Do not change system packages or privileged HOME preferences.

### C. Establish usable web and file handling

Check the installed browser and WebView version from ordinary app information screens where available. Treat Android 9 and the 2021-11-05 security patch as an old platform: do not use it for sensitive account sign-ins unless a supported, maintained browser/WebView combination can be verified. Test local PDF and media handling using existing Files / Gallery / Music apps before adding replacements.

### D. Add only essential, compatible apps

Only after A-C, choose a small set of Android 9-compatible apps from reputable publishers. Verify package identity, minimum Android version, signature/provenance, and current support before installation. Prefer apps that do not depend on Google Play services if those services remain absent. Keep the 16 GB storage budget in mind.

### E. Revisit OS-level modification only if new evidence changes feasibility

Do not spend more time on recovery image build/audit work unless a new, legitimate and supported device-side boot path is established. The existing image is an audited research artifact, not a deployable upgrade. Do not flash, wipe, format, unlock, root, or modify protected partitions.

## Immediate user action needed

None for this planning step. The next device-side check should be requested only when the exact UI action and expected observation are ready. If ADB becomes available through an ordinary supported UI state, use one consolidated read-only inventory rather than a sequence of repetitive commands.

## Reporting discipline

For every step, state: (1) what was actually checked, (2) what it proves, (3) what remains unknown, and (4) the single highest-value next step. Never describe a static source review or CI pass as device freedom, a working recovery, or a successful OS replacement.
