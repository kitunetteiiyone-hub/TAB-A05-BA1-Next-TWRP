# Real-device display and input observations — 2027-01-01

Target: Benesse Challenge Pad Next / Panasonic TAB-A05-BA1 (CTZ), Android 9 build 01.01.000.

These observations were collected from the running Android system through read-only ADB commands on 2027-01-01. Device serial numbers and transport identifiers are intentionally omitted.

## Confirmed observations

### Built-in display

- Android reports one built-in display: 1920 × 1200 logical and physical dimensions.
- Supported display mode: 1920 × 1200 at approximately 60 Hz (60.000004 Hz in DisplayManager; approximately 60 Hz in SurfaceFlinger).
- Density: 240 dpi logical density setting; physical density reported as 160 × 160 dpi by framework diagnostics.
- Display type is BUILT_IN / INTERNAL.
- At the moment of collection, DisplayManager and SurfaceFlinger reported the display power state as OFF. This is a transient power state, not evidence that the panel is absent or nonfunctional; the framework still reported a valid internal display and its dimensions/mode.
- SurfaceFlinger reported an ARM Mali-G52 MC1 GPU and OpenGL ES 3.2 (Bifrost r16p0 driver string).

### Touchscreen

- Android InputReader identifies the touchscreen as `NVTCapacitiveTouchScreen`.
- Input event node: `/dev/input/event2`.
- It is classified as an internal direct multi-touch device associated with the built-in display.
- Logical coordinate range: X 0–1919, Y 0–1199.
- Raw multitouch axes: X 0–1920, Y 0–1200; slots 0–9 (up to 10 tracking slots exposed by the input device).
- Pressure range: 0–1000.
- Android reports the associated IDC path as `/system/usr/idc/NVTCapacitiveTouchScreen.idc`.

### Pen / stylus

- Android separately identifies `NVTCapacitivePen`.
- Input event node: `/dev/input/event3`.
- It is classified as a stylus-capable direct input device and associated with the built-in display.
- Raw axes: X 0–3840, Y 0–2400; pressure 0–4095; distance 0–1; tilt axes −60 to +60.
- Android maps the raw pen coordinates to the 1920 × 1200 display using 0.5 scaling and reports tilt support.
- Android reports the associated IDC path as `/system/usr/idc/NVTCapacitivePen.idc`.

### Other input

- The hardware key device is identified as `mtk-kpd`, exposing Home, Volume Down, Volume Up, and Power.
- `ACCDET` exposes headset/jack-related switch events and media/voice keys.

## Implications for the CTZ recovery device tree

- The runtime touchscreen name is consistent with a Novatek/NVT touch implementation. The existing recovery DTBO audit already checks for the `mediatek,cap_touch` and `novatek,NVT-ts` compatible strings; this is now corroborated by a real-device input observation at the framework level.
- The presence of a separate `NVTCapacitivePen` input device is additional evidence that pen input exists in the stock Android input stack. It does not yet prove that the recovery kernel/ramdisk exposes pen input correctly.
- The display geometry and refresh rate are now verified from the running device rather than inferred only from product specifications.
- The observations do **not** identify which physical LCD panel variant is fitted. The recovery DTBO contains both AUO and KD WUXGA in-cell panel compatibles; the current ADB output does not distinguish between them.
- The observations do **not** prove that the recovery image boots, that the recovery kernel uses the same panel/touch driver configuration, or that recovery touch/pen operation works.

## Evidence classification

| Item | Status |
|---|---|
| 1920 × 1200 built-in display geometry | Runtime-observed |
| Approximately 60 Hz display mode | Runtime-observed |
| Mali-G52 MC1 / GLES 3.2 | Runtime-observed |
| Novatek-named touchscreen input device | Runtime-observed |
| 10 multitouch slots exposed | Runtime-observed |
| Separate NVT stylus input device and tilt axes | Runtime-observed |
| Exact physical LCD manufacturer/panel variant (AUO vs KD) | Unresolved |
| Recovery touchscreen operation | Untested |
| Recovery pen/stylus operation | Untested |

## Next useful development task

Correlate the exact stock kernel/device-tree panel selection and the recovery DTBO's AUO/KD alternatives with additional read-only source/artifact evidence. Do not choose a panel variant solely from the Android logical display dimensions. Preserve both candidates until the physical variant is established.


## Recovery image layout and embedded panel DTBO inspection — 2027-01-01

The successful CI #51 artifact was downloaded and inspected as a static file. No image was booted or written to the tablet.

### Android boot-image segment accounting

- Image size: 16,777,216 bytes (16 MiB); SHA-256: `b0fa12bf129c86a38ac878c2216027505a53d42175aaf85ea0a5b4b196429a56`.
- Android boot-image page size: 2,048 bytes.
- Kernel segment: 8,381,098 bytes, starting at offset 2,048.
- LZMA ramdisk segment: 8,176,053 bytes, starting at offset 8,384,512 and ending at offset 16,560,565.
- The embedded recovery DTBO FDT begins at offset 16,562,240; the embedded FDT total size is 101,453 bytes. The source `prebuilt/dtbo.img` is 101,517 bytes (the image contains the FDT payload with its boot-image placement/alignment context).
- The image has 216,651 bytes after the end of the ramdisk segment. The image still exactly fills the configured 16 MiB partition capacity; the padding/DTBO area is not spare capacity for a larger image.

### Ramdisk size profile

- LZMA ramdisk payload: 8,176,053 bytes; decompressed newc CPIO: 40,330,752 bytes.
- CPIO inventory: 507 entries, including 281 regular files; summed regular-file payload: 40,262,855 bytes.
- Largest regular files by uncompressed payload include `sbin/libclang_rt.ubsan_standalone-aarch64-android.so` (2,924,944 bytes), `init` (2,146,568), `sbin/adbd` (1,760,792), `sbin/linker64` (1,742,480), `sbin/charger` (1,487,680), `sbin/libcrypto.so` (1,190,792), and `sbin/libc.so` (1,126,600).
- The `sbin` tree accounts for 33,881,853 bytes of regular-file payload. These are uncompressed CPIO sizes, not the marginal compressed-image savings obtainable by deleting a file.
- The large UBSan runtime is a size-review candidate only. Do not remove it without tracing its link/runtime dependencies and confirming the build remains correct; this inspection alone does not establish that it is unused.

### Embedded recovery DTBO panel candidates

- The exact DTBO embedded in the CI #51 image contains both `mediatek,auo_wuxga_incell_dsi` under `/fragment@0/__overlay__/panel@0` and `mediatek,kd_wuxga_incell_dsi` under `/fragment@0/__overlay__/panel@1`.
- Both nodes are defined in the same overlay fragment. Their presence confirms that this recovery DTBO carries both panel candidate descriptions; it does not identify which panel is physically fitted or establish which panel driver will bind at runtime.
- The embedded base FDT and DTBO passed the existing static external-fixup audit (44 fixups resolved against 186 base symbols). This validates structural symbol resolution only, not panel selection, overlay application by the bootloader, or display operation.
- The exact physical AUO-versus-KD module remains unresolved. Preserve both candidates; do not choose or remove one based only on this DTBO inspection.

### Evidence classification and next static check

- CI #51 image segment sizes, hashes, ramdisk inventory and panel-node strings: directly verified from the downloaded build artifact.
- Physical panel variant and recovery display operation: unverified.
- Next useful source-only check: inspect the matching kernel panel driver and its probe/selection logic for these two compatible strings, then correlate any available stock runtime log/property evidence. Do not infer physical selection from compatible-string presence alone.


## Matching kernel LCM configuration source review — 2027-01-01

The public kernel source referenced by this repository's README was inspected at `coara-chocomaru/mt8168_a05ba_kernel` (the checked repository tree includes the MT8168 4.14 source).

- `arch/arm64/configs/a05ba_defconfig` sets `CONFIG_MTK_LCM=y` and `CONFIG_CUSTOM_KERNEL_LCM="auo_wuxga_incell_dsi"`.
- The same defconfig leaves `CONFIG_MTK_LCM_DEVICE_TREE_SUPPORT` unset (disabled).
- `drivers/misc/mediatek/lcm/Makefile` selects the driver directory from `CONFIG_CUSTOM_KERNEL_LCM`.
- `drivers/misc/mediatek/lcm/mt65xx_lcm_list.c` includes `auo_wuxga_incell_dsi_lcm_drv` under `#if defined(AUO_WUXGA_INCELL_DSI)`.
- The source file `drivers/misc/mediatek/lcm/auo_wuxga_incell_dsi/auo_wuxga_incell_dsi.c` registers the compatible `mediatek,auo_wuxga_incell_dsi`. A matching `kd_wuxga_incell_dsi` LCM driver directory/source was not found in the checked kernel repository tree.

### Interpretation

This is stronger software-configuration evidence in favor of the AUO LCM path than the mere presence of both compatible strings in the recovery DTBO. The kernel defconfig explicitly selects the AUO driver, while its LCM device-tree-support option is disabled. The KD panel node in the DTBO therefore cannot by itself be treated as proof that the kernel selects or uses a KD driver.

Evidence classification: **source-configured AUO driver** (directly observed in the public kernel source); **physical AUO panel fitted** (not directly verified); **runtime driver binding and recovery display operation** (unverified). The public kernel source is a referenced source repository, not independently proven here to be byte-for-byte the exact source revision used to produce the prebuilt kernel. Keep the physical panel identity formally unresolved until matching stock runtime evidence or a physical module identifier is available.


### Clarification on the other KD-named LCM source

A broader path check also found `kd101n92_45ni_a003_dsi/kd101n92_45ni_a003_dsi.c` in the referenced kernel tree. It registers `mediatek,kd101n92_45ni_a003_dsi`, which is not the same compatible string as the recovery DTBO's `mediatek,kd_wuxga_incell_dsi`. The a05ba defconfig still selects only `auo_wuxga_incell_dsi` through `CONFIG_CUSTOM_KERNEL_LCM`. Do not conflate the separate KD101N92 driver with a KD WUXGA-incell driver or use its presence as proof of the fitted panel.


## UBSan runtime size-candidate dependency check — 2027-01-01

The 2,924,944-byte uncompressed ramdisk file `sbin/libclang_rt.ubsan_standalone-aarch64-android.so` was checked against the ELF dynamic dependencies in the extracted CI #51 ramdisk.

- The ramdisk contains 150 ELF files in the expanded inventory (the earlier automated audit's 85 count is its recursively resolved dependency-object count, not the raw ELF file count).
- Both `sbin/libkeymaster3device.so` and `vendor/lib64/libkeymaster3device.so` list `libclang_rt.ubsan_standalone-aarch64-android.so` in their direct `DT_NEEDED` entries.
- The Keymaster shared objects also have an undefined `__ubsan_handle_cfi_check_fail_abort` symbol, which the runtime provides.

Conclusion: the large UBSan runtime is **not an unused-file removal candidate** under the current Keymaster build. Removing it without changing and validating the Keymaster build would break a declared runtime dependency. Keep it. Any future size reduction should target components only after their complete dynamic/static dependency and boot-time role have been checked.


### Kernel binary identity cross-check

The kernel segment extracted from the CI #51 `recovery.img` is 8,381,098 bytes. Its Git blob SHA-1, computed using Git's `blob <length>\\0<content>` object framing, is `33f2bdede66e5d903ff63cdb752b210d5b736321`, exactly matching the `prebuilt/kernel` blob SHA reported by GitHub for this branch. This confirms that the recovery image contains the repository's current prebuilt kernel byte-for-byte. It does **not** prove which exact source commit or build environment produced that prebuilt binary; the source-config evidence above remains a separately referenced public-source comparison.


## Ramdisk file inventory and conservative size-candidate review — 2027-01-01

A fresh extraction of the exact CI #51 artifact was used to review the CPIO inventory, init imports/services, linker search paths and repeated payloads.

### Language resources

- The ramdisk contains 20 TWRP language XML files, totalling 1,011,816 bytes uncompressed.
- The English and Japanese XML files total 100,767 bytes; the other 18 language XML files total 911,049 bytes uncompressed.
- The generated properties set both `ro.product.locale=ja-JP` and `persist.sys.locale=ja-JP`. Japanese is therefore the configured locale; retaining Japanese and English is the conservative minimum candidate if a reduced-language build is later tested.
- The 911,049-byte figure is raw file payload, not predicted compressed-image savings. No language files have been removed. The actual LZMA output delta must be measured from a reproducible rebuild, and language fallback/selection must be tested before accepting a reduced set.

### Duplicate payloads and HAL dependencies

- Six payloads are byte-identical between `/sbin` and `/vendor/lib64[/hw]`: Gatekeeper and Keymaster implementation/HAL libraries, `gatekeeper.mt8168.so`, `keystore.mt8168.so`, `libkeymaster3device.so`, and `libtz_uree.so` (approximately 0.7 MiB of duplicated uncompressed payload).
- These are not classified as removable duplicates. The recovery linker configuration searches both `/sbin` and `/vendor/${LIB}`; the MT8168 recovery init starts Keymaster and Gatekeeper services, and the vendor HAL implementations have their own dependency paths. Identical content at two paths does not prove either path is unused.
- `etc/recovery.fstab` and `fstab.mt8168` are also byte-identical. The former is the conventional recovery fstab path and the latter is the platform-named copy; no removal is proposed without tracing all consumers.

### Other large payloads

- The largest non-ELF resources include the Japanese CJK font (709,712 bytes), binary SELinux file contexts (674,825), policy (387,957), TWRP landscape UI XML (198,281), Roboto Condensed font (125,332), and Droid Sans Mono font (108,128).
- The CJK font and Japanese language pack are retained because the image is configured for Japanese. SELinux policy/context and core UI/font resources are not size-only removal candidates.
- The inventory contains 150 ELF files. Init service definitions and the shared-library dependency graph show multiple recovery/HAL components are linked into the running configuration; no executable was designated safe to remove based on filename or apparent duplication alone.

### Result

The only plausible low-risk size experiment identified in this pass is a separate build retaining `en.xml` and `ja.xml` while excluding the other 18 locale files. This is an experiment, not an approved change; preserve the current full-language build as the baseline. No ramdisk contents or build settings were changed in this pass.


### Language-resource build provenance cross-check

The language inventory was correlated with the exact TWRP source revision in the build manifest (`TeamWin/android_bootable_recovery`, commit `90e5d9559065cfa8b2b9a5dbb1c5cb7a88f034fa`) and the CTZ device tree.

- CTZ `BoardConfig.mk` sets `TW_EXTRA_LANGUAGES := false` and `TW_DEFAULT_LANGUAGE := ja`.
- In that TWRP source revision, `gui/Android.mk` always adds `theme/common/languages` to `TWRP_RES`; it adds `theme/extra-languages/fonts` and `theme/extra-languages/languages` only when `TW_EXTRA_LANGUAGES=true`.
- The device tree separately carries `recovery/root/twres/languages/ja.xml` and `recovery/root/twres/fonts/NotoSansCJKjp-Regular.ttf`, matching the Japanese resources found in the artifact.
- Thus the other 18 locale XML files come from the common-language resource set, while Japanese is supplied by the device tree. The current false setting already excludes the extra Chinese locale/font set; it does not filter the common language set.
- No built-in locale-selection variable was found in the inspected TWRP GUI makefile section. A future ja/en-only experiment would require a narrowly scoped build-rule change or a verified post-copy filtering hook, followed by a full rebuild and UI-language validation. Do not assume changing `TW_EXTRA_LANGUAGES` alone will remove the 18 common locale files.

This narrows the possible size optimization to a source-controlled resource filtering experiment; no build-rule change has been made.


## Recovery image size and AVB partition padding — 2027-01-01

The exact Android build-system revision recorded in the CI #51 manifest is `TeamWin/android_build` at `0ae4675e7635505ac594cca1f12b6d922eab2a8d` (path `build/make`). Its `core/Makefile` recovery-image rule was inspected alongside the CTZ board configuration.

- CTZ `BoardConfig.mk` sets `BOARD_RECOVERYIMAGE_PARTITION_SIZE := 16777216` and `BOARD_AVB_ENABLE := true`.
- In the matching build-system `core/Makefile`, `build-recoveryimage-target` first runs `mkbootimg`, checks the image against the AVB-adjusted maximum, then invokes `avbtool add_hash_footer --image ... --partition_size $(BOARD_RECOVERYIMAGE_PARTITION_SIZE) --partition_name recovery` when AVB is enabled.
- The CI #51 artifact is exactly 16,777,216 bytes. This is consistent with AVB's hash-footer operation padding the output to the configured recovery partition size; it is not evidence that the unpadded boot image itself naturally occupies all 16 MiB.
- Consequently, reducing ramdisk resources may create more pre-footer headroom while the final AVB image remains exactly 16 MiB. The meaningful size metric for the language experiment is the pre-footer image/ramdisk payload and remaining AVB-adjusted capacity, not just the final file length.
- The workflow's current validation checks only that the final file is not larger than the partition. It does not itself pad the image.

Evidence classification: **AVB partition-size padding mechanism** (directly supported by the exact manifest-pinned build-system source and CTZ board flags); **CI #51 final image size** (measured from the downloaded artifact); **pre-footer size delta from locale filtering** (not yet measured).

## Common-language resource filtering feasibility — 2027-01-01

The exact TWRP GUI makefile at commit `90e5d9559065cfa8b2b9a5dbb1c5cb7a88f034fa` was inspected further.

- `gui/Android.mk` builds `TWRP_RES` with the entire `theme/common/languages` directory, then its `TWRP_RES_GEN` recipe recursively copies each listed resource directory into the recovery ramdisk using `cp -fr`.
- The makefile has no locale allow-list variable in the inspected resource-copy section. `TW_EXTRA_LANGUAGES` only controls the separate extra-language directories; it cannot select a subset of common languages.
- Therefore, a reliable ja/en-only experiment needs an explicit, narrowly scoped build-rule filter (or an equally deterministic pre-packaging resource filter) that retains `en.xml` and the device-tree-provided `ja.xml`. Merely changing `TW_EXTRA_LANGUAGES` is insufficient.
- The common-language resource-copy rule is a clear, source-level intervention point. No patch has been applied yet; the baseline branch and CI #51 artifact remain unchanged.

Next validation should compare the generated ramdisk inventory and compressed ramdisk byte count against CI #51, then verify that both Japanese and English language selection resources are present and parseable. The final AVB image size alone will not show the savings because of partition-size padding.
