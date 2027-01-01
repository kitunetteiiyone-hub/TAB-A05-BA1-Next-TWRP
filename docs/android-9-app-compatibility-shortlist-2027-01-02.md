# Android 9 app compatibility shortlist — TAB-A05-BA1 (2027-01-02)

Target: TAB-A05-BA1 / CTZ, Android 9 / API 28, 4 GB RAM, 16 GB storage.
Purpose: shortlist practical user-level apps without relying on Google Play services or privileged device access.

## Findings

### Launcher candidates

| Candidate | Android requirement | Evidence / assessment | Decision |
|---|---:|---|---|
| Grace Launcher 1.3.2 | Android 9+ | F-Droid listing says free/open source, no ads or tracking, no Internet permission, and initial tablet/foldable layout support. Version 1.3.2 listed as added 2026-12-23, arm64-v8a included, built/signed by original developer and tied to source tarball. | Best first candidate for a tablet-style home screen, subject to install-path check. |
| Hex Launcher 1.4.12 | Android 8+ | F-Droid listing describes minimal/search-first launcher, no Internet capability, no ads/tracking. Version 1.4.12 listed 2026-09-22; built/signed by F-Droid. | Good lightweight fallback if Grace is too feature-heavy. |
| KISS Launcher 3.30.4 | Not confirmed in this review | Current F-Droid listing describes small (~2 MB), search-oriented launcher without Internet permission. Minimum SDK was not captured in the retrieved summary. | Do not select until exact minimum Android version is checked. |
| Text Launcher 1.4.1 | Android 4+ | Very small text-only launcher, but listing's latest version is from 2024-07-30. | Not preferred; age of release makes it a weaker first choice. |

### Browser candidate

**Firefox for Android** is the clearest current candidate from the official compatibility evidence:
- Mozilla states Android 8.0 or newer is supported for current Firefox Android and Firefox Focus.
- Mozilla's announced change to Android 8 minimum began with Firefox 144.
- This means Android 9 meets the stated OS minimum. It does not prove this tablet's vendor WebView is current or that every feature will work.
- The tablet's Android security patch is 2021-11-05. Treat the device as an old/unmaintained platform unless a newer OEM update is discovered. Avoid sensitive sign-ins and important account activity on it.

## Practical choice

1. First verify ordinary, user-level app installation from the existing Android UI. Do not install a random APK as a test.
2. If the normal installer permits a trusted app, Grace Launcher is the first home-screen trial. Keep Launcher3 available and use only Android's normal default-home chooser.
3. If Grace is unavailable or performs poorly, consider Hex Launcher.
4. Check the installed browser and WebView versions before deciding whether Firefox is necessary.
5. Do not bulk-install a launcher, browser, F-Droid client, and utilities all at once. Validate one app at a time and retain rollback to the stock launcher.

## Sources

- Mozilla Support, Android device compatibility: https://support.mozilla.org/ja/kb/will-firefox-work-my-mobile-device
- Mozilla, raising Firefox Android minimum to Android 8: https://blog.mozilla.org/futurereleases/2025/09/15/raising-the-minimum-android-version-for-firefox/
- F-Droid, Grace Launcher: https://f-droid.org/packages/com.galaxyrio.gracelauncher/
- F-Droid, Hex Launcher: https://f-droid.org/en/packages/com.mrmannwood.hexlauncher/
- F-Droid, KISS Launcher: https://f-droid.org/en/packages/fr.neamar.kiss/
- F-Droid, Text Launcher: https://f-droid.org/en/packages/ademar.textlauncher/

## Limitations

- This is compatibility research, not a live test on the tablet.
- The tablet's current ADB interface does not expose an ADB function in the observed USB interface subtree. No ADB-based package inspection or install is assumed.
- No APK has been downloaded or installed.
- Package identity, signing certificate, exact artifact architecture, minimum SDK and current support must be checked for the selected release before installation.
- No bootloader, root, recovery, partition, factory-reset, or privileged Benesse-service changes are part of this plan.
