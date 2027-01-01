# Grace Launcher 1.3.2 install-readiness review — TAB-A05-BA1 (2027-01-02)

## Decision

Grace Launcher 1.3.2 remains the best first launcher candidate for this Android 9 tablet, but it is **not yet approved for installation**. The remaining gate is the tablet's ordinary Android package-install path and a deliberate review of the app's declared permissions.

## Verified compatibility

- Package: `com.galaxyrio.gracelauncher`
- Release: 1.3.2 (version code 19), listed by F-Droid as added 2026-12-23.
- Minimum Android: 9.0 / API 28, matching the tablet's Android 9 baseline.
- ABIs: arm64-v8a, armeabi-v7a, x86, x86_64; arm64-v8a is available for this device family.
- Release notes explicitly mention initial tablet/foldable layout support.
- F-Droid identifies the build as signed by the original developer and corresponding to the published source tarball.
- Project README says Android 9 (API 28) or later and that official builds are available from GitHub Releases and F-Droid.
- The app states that it has no ads/tracking and does not request Internet permission.

## Permission review

The current F-Droid listing includes permissions/capabilities beyond the minimum concept of displaying a home screen, including access related to hidden profiles, widgets, package visibility, calendar, contacts, status bar expansion, usage statistics, package deletion requests, biometrics, alarms, and optional integrations.

Implications:
- No Internet permission is a useful privacy property, but it does not make every other permission automatically necessary or harmless.
- During setup, decline optional access that is not needed for the intended home-screen use.
- Calendar/notification-related features should remain disabled unless deliberately wanted.
- Do not grant usage access, contact/calendar access, hidden-profile access, or other special access merely because the app requests it. First confirm the feature being enabled and why it needs that access.
- A normal launcher trial must not involve Device Owner, privileged service APIs, ADB, or system-package modification.

## Distribution and update trade-off

F-Droid's listing warns that direct APK installation does not provide its normal update notifications and recommends its client. This creates a practical choice only after the tablet's standard installer path is known:
- If the tablet allows a normal user-level install, use the official F-Droid distribution/client flow and review each permission prompt.
- If installation is blocked by a device policy, record the exact visible message and stop; do not attempt to defeat the policy.
- Do not use third-party APK mirrors or repackaged copies.

## Rollback

Keep the existing Launcher3 package untouched. If Grace is installed and Android's ordinary HOME chooser offers it, select it only through that chooser. If the experience is unsuitable, return to the existing stock HOME choice. Do not disable or uninstall Launcher3.

## Current blockers / unknowns

1. Whether this tablet's normal package installer permits user-level APK installation.
2. Whether the Benesse environment restricts the installer or source-specific install permission.
3. Whether the tablet's Settings UI exposes the ordinary default-home chooser.
4. Whether Grace Launcher behaves correctly with the tablet's 1920x1200 display and vendor System UI.

No APK has been downloaded or installed. This is source/metadata review only, not a device test.

## Sources

- F-Droid package listing: https://f-droid.org/packages/com.galaxyrio.gracelauncher/
- F-Droid reproducibility status: https://verification.f-droid.org/unsigned/packages/com.galaxyrio.gracelauncher/
- Official source README: https://github.com/Galaxy-rio/GraceLauncher/blob/master/README.md
- F-Droid distribution note: package listing above (direct APK vs client guidance).

## Next shortest step

Ask for one device-side observation only: open Settings > Apps & notifications > Special app access > Install unknown apps, and report which apps are listed and whether any source is already allowed. Do not change a switch and do not install anything during this check.
