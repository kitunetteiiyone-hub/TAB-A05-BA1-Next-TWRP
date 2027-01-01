# Stock Android inventory: TAB-A05-BA1 / 2027-01-01

Collection source: user-provided output from `scripts/collect_stock_android_inventory.sh`.
Collection time: 2027-01-01 23:43:03 JST.
This is a point-in-time snapshot of the tablet in its current stock booted Android environment.

## Identity

- Manufacturer: Panasonic
- Model / device: TAB-A05-BA1
- Android: 9 (SDK 28)
- Build: 01.01.000 release-keys
- Fingerprint: `Panasonic/TAB-A05-BA1/TAB-A05-BA1:9/01.01.000/01.01.000:user/release-keys`
- Security patch: 2021-11-05
- Hardware / board platform: mt8168

## Memory and storage snapshot

- MemTotal: 3,959,932 kB
- MemAvailable: 3,025,680 kB
- `/data`: 11G total, 140M used, 11G available (2%)
- `/storage/emulated`: backed by `/data/media`; same reported capacity/usage.

Values are transient; do not treat them as permanent capacity or performance guarantees.

## Installed packages

Third-party packages returned by `pm list packages -3`:
- `com.saradabar.cpadcustomizetool`
- `jp.co.benesse.touch.setuplogin`

Selected system packages:
- `com.android.documentsui`
- `com.android.browser`
- `com.android.launcher3`
- `com.android.gallery3d`
- `com.sts.tottori.chromium.webview`

No package matching the collector's Google / GMS / Play Store filters was returned. This is evidence that Google Play Store and Google Play services were not present under the expected package names in this snapshot; it does not prove that every possible Google component is absent.

## HOME resolution

The HOME resolution command returned:
`android/com.android.internal.app.ResolverActivity`, with `isDefault=false`.

The stock `com.android.launcher3` package is installed. The installed CPad Customize Tool package name matches the namespace documented by its public project. Its project manifest includes an activity with MAIN, LAUNCHER, and HOME intent categories, which is a plausible second HOME candidate. The exact set of HOME handlers on the installed app version has not yet been independently queried. Most likely, Android has no selected preferred HOME app and is routing HOME selection through ResolverActivity.

Do not assume that the ResolverActivity line means Launcher3 is missing or broken.

## Web and files

- AOSP browser package: `com.android.browser`
- WebView provider package identified by the collector: `com.sts.tottori.chromium.webview`
- DocumentsUI package: `com.android.documentsui`

The WebView provider's actual version and patch level were not collected. The presence of package names alone does not establish that current websites or sign-ins work reliably.

## Hardware/software feature declarations

The system reports touchscreen/multitouch, Wi-Fi, Bluetooth/BLE, camera, microphone, audio output, USB host/accessory, Vulkan, OpenGL ES 3.2, app widgets, and WebView support.

## Settings snapshot

- `global.development_settings_enabled=1`
- `global.adb_enabled=1`
- `secure.user_setup_complete=1`
- `secure.install_non_market_apps=1`

These are recorded values only. Do not change settings merely because a value is enabled.

## Practical conclusions

1. Hardware resources are not immediately constrained by this snapshot: about 3.0 GB MemAvailable and about 11 GB free on `/data`.
2. Google Play Store / GMS were not detected by the collector. Do not plan around Play Store availability.
3. The existing AOSP Launcher3, browser, WebView, and DocumentsUI packages are present.
4. HOME has no preferred default in the current snapshot. Clarify HOME candidates and select a normal launcher through Android's UI if/when needed.
5. Security patch level is old (2021-11-05). Treat this as an offline/low-risk-use tablet unless supported updates or a modern browser/WebView are verified. Avoid entering sensitive account credentials until browser/WebView support and security are assessed.
6. The CPad Customize Tool has broad settings/system-UI functions according to its public project documentation. For the reuse phase, inspect existing UI options without enabling device-owner, uninstall-blocking, persistent-ADB, or other privileged-management functions.

## Evidence labels

- Runtime-observed: the values and packages above, as returned by the user's device on 2027-01-01.
- Source-derived: CPad Customize Tool's public documentation describes system UI/navigation and system settings customization, its built-in WebView browser, and learning/normal mode. Its manifest marks its CheckActivity as a HOME-capable activity.
- Inferred: HOME ResolverActivity likely indicates no preferred HOME handler, with Launcher3 and CPad Customize Tool being plausible candidates.
- Unverified: installed CPad Customize Tool version; actual HOME candidate list; WebView version/provider health; whether browser and installer can access the modern web; Play Store/GMS absence beyond the filter patterns.
