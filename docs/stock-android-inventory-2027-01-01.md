# Stock Android inventory: TAB-A05-BA1 / 2027-01-01

Collection source: user-provided output from `scripts/collect_stock_android_inventory.sh`.
Collection time: 2027-01-01 23:43:03 JST.
This is a point-in-time snapshot of the tablet in its current stock booted Android environment. HOME-resolution follow-up observations are recorded separately with their own date below.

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

The original inventory command returned:
`android/com.android.internal.app.ResolverActivity`, with `isDefault=false`.

Do not assume that the ResolverActivity line means Launcher3 is missing or broken. Subsequent read-only HOME checks were performed on 2027-01-02 and are recorded below.

### Follow-up read-only HOME checks (2027-01-02)

Before the user selected Quickstep, `adb shell pm resolve-activity --brief -a android.intent.action.MAIN -c android.intent.category.HOME` returned `android/com.android.internal.app.ResolverActivity` with `isDefault=false`.

The following packages were returned by `pm list packages -e`:
- `com.android.launcher3`
- `com.saradabar.cpadcustomizetool`
- `jp.co.benesse.touch.setuplogin`

None of those three were returned by the matching `pm list packages -d` query, so none was observed as disabled by that check.

Installed package resolver data from `dumpsys package` showed:
- `com.android.launcher3/.Launcher`: MAIN with HOME and DEFAULT categories (also MONKEY and LAUNCHER_APP).
- `com.saradabar.cpadcustomizetool/.view.activity.CheckActivity`: MAIN with APPLICATION_PREFERENCES action and LAUNCHER, DEFAULT, and HOME categories.
- `jp.co.benesse.touch.setuplogin/.MainActivity`: HOME and DEFAULT categories appeared in the package dump's preferred-activity section, with `mAlways=false`.

The visible HOME chooser labels reported by the user were Quickstep, Setup Login, and カスタマイズツール. The exact mapping of the visible Quickstep label to a package has not been independently matched.

After the user selected Quickstep, the tablet displayed Benesse's 「スタート」 screen. The user then reported that pressing HOME returned to 「スタート」 rather than reopening the three-item chooser.

A fresh post-selection query on 2027-01-02 returned:
```
priority=0 preferredOrder=0 match=0x108000 specificIndex=-1 isDefault=true
com.android.launcher3/.Launcher
```
This establishes that Android now resolves HOME to `com.android.launcher3/.Launcher` and marks the match as default.

While the Benesse 「スタート」 screen was visible, the user ran:
```
adb shell dumpsys activity activities | grep -E 'mResumedActivity|topResumedActivity'
adb shell dumpsys window | grep -E 'mCurrentFocus|mFocusedApp'
```
Both the resumed activity and focused application/window identified `com.android.launcher3/.Launcher`:
- `mResumedActivity: ActivityRecord{... com.android.launcher3/.Launcher ...}`
- `mFocusedApp` referenced the same Launcher3 ActivityRecord.
- `mCurrentFocus` was `com.android.launcher3/com.android.launcher3.Launcher`.

Thus, the currently visible 「スタート」 screen is being presented while Launcher3's own Launcher Activity is resumed and focused; no separate Benesse Activity was shown as the foreground activity in this snapshot. The exact degree of vendor customization of the Launcher3 UI is not yet known.

### Launcher3 APK metadata (2027-01-02)

The user ran `pm path com.android.launcher3` and received:
```
package:/system/priv-app/MtkLauncher3QuickStep/MtkLauncher3QuickStep.apk
```
Package metadata from `dumpsys package com.android.launcher3`:
- `codePath=/system/priv-app/MtkLauncher3QuickStep`
- `resourcePath=/system/priv-app/MtkLauncher3QuickStep`
- `versionCode=28`
- `minSdk=28`
- `targetSdk=28`
- `versionName=9`
- `firstInstallTime=2009-01-01 00:00:00`
- `lastUpdateTime=2009-01-01 00:00:00`

The APK path establishes that this is a preinstalled privileged system package, not an ordinary user-installed launcher. The `MtkLauncher3QuickStep` directory and APK name strongly suggest a MediaTek-specific Launcher3/QuickStep build, but the exact extent of vendor or Benesse changes is not determined by the path alone. The Android 9 SDK metadata is consistent with the tablet's Android 9 system. The 2009 install/update timestamps should be treated as package-manager metadata, not as reliable evidence of the actual installation date.

The CPad Customize Tool displayed options for System UI normal/study mode and navigation-bar visibility. Selecting the tool from the HOME chooser opened its settings screen, not a generic launcher desktop.

### USB enumeration and ADB visibility (2027-01-02 00:15 JST)

The user ran `ioreg -p IOUSB -w 0 -l` and reported the following device-level properties:
- USB product string: `TAB-A05-BA1`
- USB vendor string: `PANASONIC`
- `idVendor=3725` decimal = `0x0E8D`
- `idProduct=8200` decimal = `0x2008`
- `bDeviceClass=0`
- `bDeviceSubClass=0`
- `bDeviceProtocol=0`
- `bNumConfigurations=1`

macOS IORegistry showed the TAB-A05-BA1 under its USB 2.0 hub as an active `IOUSBHostDevice`, so physical USB enumeration is observed. In the same session, `adb version` returned Android Debug Bridge 1.0.41, version 37.0.3-16887417, installed at `/opt/homebrew/bin/adb`; `adb devices -l` returned an empty list.

The decimal USB IDs convert to VID:PID `0E8D:2008`. Debian's Android USB rules contain a generic MediaTek-family comment mapping `2008=mtp`, `200a=mtp,cdc,adb`, and `201d=mtp,adb` under a note for MT65xx/67xx devices. This is external generic device-rule evidence, not a model-specific TAB-A05-BA1 specification (the tablet's reported SoC is MT8168A). The ID is therefore a lead consistent with a non-ADB USB configuration, but does not by itself prove which interfaces this particular tablet exposes. Inspecting its actual interface descriptors is still necessary.

Earlier device inventory (2027-01-01 23:43 JST) recorded `global.adb_enabled=1`; that value is a snapshot from an earlier session and does not prove the ADB USB interface is currently being exposed. No changes to tablet settings were performed during this USB check.

Post-reboot retest (2027-01-02, shortly after 00:15 JST): the tablet had been restarted, then the user ran `adb start-server` and `adb devices -l`. The ADB server started, but the device list remained empty. The attempted package/Overlay commands were skipped by a shell guard because no device with state `device` was listed. This shows a reboot and ADB server restart did not restore ADB enumeration. The Mac-side IORegistry USB enumeration has not yet been rechecked after this reboot.

Post-reboot macOS USB inspection (2027-01-02 00:25 JST): `ioreg -p IOUSB -w 0` still showed `TAB-A05-BA1@01140000 <class IOUSBHostDevice ...>`, confirming the device continues to enumerate over USB after reboot. The displayed location suffix differed from the earlier `@01110000`, but this is only a USB topology/location change and does not establish an ADB state change. A subsequent command using `ioreg -p IOUSB -w 0 -l -r -n "TAB-A05-BA1"` returned the device-level `bNumConfigurations=1`, `idVendor=3725`, and `idProduct=8200` properties, but no `IOUSBHostInterface` or `bInterface*` descriptor lines. This command therefore did not expose the interface descriptor evidence needed to determine whether ADB is present. USB interface state remains undetermined.

Known access limitation: the user previously attempted to open Developer Options but encountered a password prompt and could not proceed. This was already established in an earlier conversation room. Treat the current Developer Options USB debugging state as unknown/inaccessible; do not ask the user to reopen that screen or attempt to bypass its password gate.

Additional user recollection about the timing (2027-01-02): the user clarified that the accidental tap was on the Benesse 「スタート」 control, not a separate control labelled 「はじめる」. They report that the screen visibly changed briefly after the tap, then they quickly returned. The user suspects this may be related to the subsequent ADB disappearance. This is a temporal clue only: no direct evidence yet proves that the Start action changed USB mode, disabled ADB, restarted a service, or caused the disconnect. Record as a hypothesis, not a diagnosis.

Post-reboot IOService interface observation (2027-01-02 00:27 JST): the user ran a filtered `ioreg -p IOService -w 0 -l` query. Under the `TAB-A05-BA1@01140000` USB device node, macOS showed a single registered child interface:
- `MTP@0 <class IOUSBHostInterface ...>`
- `bInterfaceNumber=0`
- `bInterfaceClass=255 (0xFF)`
- `bInterfaceSubClass=255 (0xFF)`
- `bInterfaceProtocol=0x00`
- Interface string: `MTP`

No second child interface for ADB appeared in the reported filtered subtree. Android Open Source Project's `adb.h` defines the ADB USB interface tuple as `ADB_CLASS=0xFF`, `ADB_SUBCLASS=0x42`, `ADB_PROTOCOL=0x01`; AOSP's USB host enumeration checks interface descriptors against these values. The observed MTP tuple (`FF/FF/00`) does not match the ADB tuple (`FF/42/01`). This makes the diagnosis substantially stronger: the currently exposed USB configuration appears to publish MTP but not the ADB function, which explains why the Mac ADB server lists no device. This does not establish why ADB stopped being exposed or whether the accidental Benesse 「スタート」 tap caused it.

The output is a filtered IORegistry view rather than a raw USB descriptor dump; describe the conclusion as "ADB interface not present in the observed IORegistry subtree", not as a complete forensic proof of all hidden/alternate configurations. The device reports only one USB configuration (`bNumConfigurations=1`) in prior observations, but do not infer more than the reported descriptors establish.

Next safe checks:
- Inspect the full IORegistry subtree and USB interface descriptors for TAB-A05-BA1 from macOS.
- If a normal USB notification is visible without entering protected settings, record its displayed USB mode; do not change it unless the device offers an ordinary supported option and the user understands the impact.
- Do not install drivers on macOS or modify device USB configuration based only on generic VID:PID mappings; first confirm the interface descriptors.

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
3. The existing Launcher3 package is confirmed at `/system/priv-app/MtkLauncher3QuickStep/MtkLauncher3QuickStep.apk`, with versionName 9 and SDK 28 metadata. It is a preinstalled privileged system package; whether its UI is specifically Benesse-customized remains unverified.
4. HOME is confirmed to resolve to `com.android.launcher3/.Launcher` with `isDefault=true` after Quickstep was selected. While the Benesse 「スタート」 screen was visible, Launcher3's own Activity was the resumed and focused Activity.
5. Security patch level is old (2021-11-05). Treat this as an offline/low-risk-use tablet unless supported updates or a modern browser/WebView are verified. Avoid entering sensitive account credentials until browser/WebView support and security are assessed.
6. The CPad Customize Tool has broad settings/system-UI functions according to its public project documentation. For the reuse phase, inspect existing UI options without enabling device-owner, uninstall-blocking, persistent-ADB, or other privileged-management functions.

## Evidence labels

- Runtime-observed: the Jan 1 inventory values and package names; Jan 2 package resolver outputs; HOME resolves to Launcher3 with `isDefault=true`; while 「スタート」 is visible, `com.android.launcher3/.Launcher` is the resumed and focused Activity; Launcher3 APK path and package metadata as returned by ADB.
- Source-derived: CPad Customize Tool's public documentation describes system UI/navigation and system settings customization, its built-in WebView browser, and learning/normal mode. Its CheckActivity is registered as a HOME-capable activity in the installed package dump.
- Inferred: Quickstep is likely the user-visible label for this Launcher3/QuickStep package; the Mtk-prefixed path suggests a MediaTek-specific build. Neither observation proves that Benesse modified Launcher3's UI.
- Unverified: exact UI/resource modifications in the installed Launcher3 APK; installed CPad Customize Tool version; WebView version/provider health; whether browser and installer can access the modern web; Play Store/GMS absence beyond the filter patterns.
