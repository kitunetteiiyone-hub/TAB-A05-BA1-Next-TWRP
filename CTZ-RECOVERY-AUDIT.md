# CTZ Recovery Audit — TAB-A05-BA1 / 01.01.000

> **Current status (2027-01-02; latest confirmed successful build #59):** CI run #59 completed successfully on commit `8abf7bf098a9fbeb2db3accf98ad74dfdb4ac96c` (run ID `53138784350`; all 18 main job steps succeeded). The generated `recovery.img` is 16,777,216 bytes (exactly 16 MiB; no spare partition margin), SHA-256 `d02d5661047d06bdfeae129bde2ece9b54cf75cd8e8d0588862c29df12f8f947`. Artifact ZIP ID `18401925949` (16,678,049 bytes; SHA-256 `c387b3e7ecb40277ca1cd99f5f9686974a42594931a3a575b28ed5c1041beebb`) is retained until 2027-01-15 12:41:37 UTC. The README records 507 ramdisk entries, 85 recursive ELF objects, MTK HAL/HIDL/VINTF/init/ADB/TrustZone static checks, `/factory` protection, and all 44/44 DTBO external fixups resolved against 186 base-FDT symbols. This confirms the CI build and static audit only. No real-device recovery boot, recovery flash, bootloader unlock, root, display/touch/USB recovery validation, TEE runtime test, or `/data` decryption test has been completed. The bootloader is still reported locked and secure, no safe verified non-writing boot route is established, and the image exactly fills the reported 16 MiB recovery partition.

## Device facts established

- Device: Benesse Challenge Pad Next, TAB-A05-BA1 (CTZ)
- Android 9, build 01.01.000
- SoC: MediaTek MT8168A
- Recovery partition: `/dev/block/mmcblk0p15`, maximum 16 MiB
- Bootloader reports `unlocked: no` and `secure: yes`
- `/data`: ext4 FDE; successful TWRP decryption/mount is not yet established
- Work branch: `work/ctz-0101000-twrp-safety`
- Latest successfully built image commit: `8abf7bf098a9fbeb2db3accf98ad74dfdb4ac96c` (CI run #59; run ID `53138784350`). Earlier CI runs listed below are historical.

## CI build #3

- [GitHub Actions run #53021452362](https://github.com/kitunetteiiyone-hub/TAB-A05-BA1-Next-TWRP/actions/runs/53021452362)
- All 13 CI steps succeeded.
- Artifact: `CTZ-TWRP-recovery-59e72a99bc558bdb8ce392a2a3c9d61eefccadc5`
- `recovery.img`: 16,777,216 bytes (exactly 16 MiB; equal to the reported partition limit)
- SHA-256: `5e9dae8059edc8e995e3fde9eed384286e780707be4313444ee3d76500c168f7`
- Android boot image magic `ANDROID!` confirmed.

## Historical baseline — first two passes (2027-01-01)

> The findings in this initial pass are historical. Later sections below supersede the preliminary fstab, init-import and MTP assessments.

### Confirmed
- [x] Boot image header is readable; page size is 2048 bytes.
- [x] Embedded kernel segment is 8,381,098 bytes and its SHA-256 is `44c33cf207f165fc88379ef09151a5c715e3e7e92e787801061a82f7abf567cf`, exactly matching the previously recorded stock kernel hash.
- [x] Ramdisk segment is LZMA-compressed and decompresses successfully; the resulting CPIO archive extracts successfully (507 manifest entries).
- [x] An appended FDT/DTB blob is present after the ramdisk. Its header is valid (FDT version 17, total size 101,453 bytes); strings include MediaTek MT8168 platform/device compatibles.
- [x] `etc/twrp.fstab` maps /data to the userdata by-name path and declares `encryptable=` pointing to the metadata by-name path. This is a configuration declaration, not proof that decryption works.
- [x] The recovery binary contains the `TW_EXCLUDE_MTP := true` marker and the user-facing `no_mtp=MTP support not included` string. No MTP-named executable or file was found in the extracted ramdisk.
- [x] Build log explicitly reports that the device tree uses a prebuilt kernel binary rather than building kernel source.
- [x] The core recovery and ADB executables are ARM64 ELF files; their expected ramdisk paths exist.
- [x] The main recovery service points to `/sbin/recovery`, which is present in the ramdisk.

### Findings requiring resolution
- **Missing optional init imports:** `init.rc` imports `/init.recovery.logd.rc` and `/init.recovery.nano.rc`, but neither file is present in the extracted ramdisk. This may only disable optional logging/editor services, but it needs confirmation against the Android 9 init behavior and build configuration.
- **Factory partition protection:** `etc/recovery.fstab` contains a `factory` ext4 entry with the `autoformat` option. Separately, `etc/twrp.fstab` exposes `/factory` with `display=factory` and does not explicitly set `wipeingui=0`. It is not yet proven which path is used by each recovery component, so this is a **potential data-loss hazard**, not a confirmed formatting event. Before any real-device test, confirm fstab precedence and disable automatic formatting / GUI wiping for factory if applicable.
- **MTP residue:** MTP-related triggers and configfs setup remain in `init.recovery.usb.rc` and `init.recovery.mt8168.rc`. The normal USB default is set to `adb`; the MTP branches are conditional. This is residue to clean up or validate, not by itself proof of a boot failure.
- **Partition capacity:** the image is exactly 16 MiB, equal to the reported partition limit. It has no spare partition capacity. Any future additions must be size-checked.
- **DTB/DTBO:** the DTB is present and identifies MT8168-related compatibles, but full board-specific DTBO/overlay matching and runtime hardware operation remain unverified.
- **Kernel:** the image uses the known stock prebuilt kernel, not a newly built kernel. This is useful for compatibility, but kernel changes are outside this build.

## Checklist

### Completed
- [x] Build Android 9 TWRP recovery image in CI
- [x] Validate image size against the 16 MiB partition limit
- [x] Verify recovery image SHA-256
- [x] Inspect boot image layout and extract ramdisk
- [x] Confirm embedded kernel hash matches the previously recorded stock kernel
- [x] Confirm appended MT8168-related FDT/DTB is structurally valid
- [x] Inspect TWRP fstab, MTP exclusion markers, core executable architecture and service paths

### Remaining limitations (not build blockers proven by current evidence)
- [ ] Confirm the CI guard passes on the rebuilt image after removal of /factory autoformat from every tracked recovery fstab copy. Runtime /factory mount behavior remains untested; keep it excluded from tests.
- [x] Resolve all 44 DTBO external fixup symbols against the 186-symbol base FDT embedded in the kernel segment; no missing symbols remain.
- [ ] Determine the physically fitted panel/touch variant and verify runtime driver operation; the DTBO contains both supported alternatives and does not identify which hardware is fitted.
- [ ] Verify that the bootloader applies the selected DTBO entry at runtime; static index/entry consistency is not proof of application.
- [ ] Obtain authoritative, version-matched kernel/TEE documentation or existing read-only evidence for /dev/trustzone, /dev/tzmem, UREE calls and Keymaster/Gatekeeper runtime behavior. Current evidence is static only.
- [ ] Runtime display, touch, physical USB/ADB transport, partition discovery and /data FDE decryption remain untested. No safe, verified non-writing boot route is established; no device-side test is authorized or proposed in this audit.
- [ ] Keep root/general-purpose OS work out of scope until compatibility and device operation can be established through an independently safe and authorized route.

### Closed at static/build level
- [x] Remove the two absent optional init imports (logd and nano); run #19 built successfully after the change.
- [x] Verify generated init.recovery.service.rc and /sbin/recovery service path through the CI ramdisk audit.
- [x] Check required init imports, MTK crypto service declarations, HIDL/VINTF handoff, hardware boot properties, TrustZone permission rule, ADB startup trigger and recursive ELF dependencies in the CI audit.
- [x] Trace TeamWin fstab selection: existing /etc/twrp.fstab is selected; /factory does not gain GUI wipe/format capability from its TWRP flags.
- [x] Retain MTP init hooks rather than removing shared USB gadget logic blindly; TWRP MTP support is excluded, while conditional init handlers remain present.
- [x] Parse DT table header, sole entry metadata, FDT structure, overlay fragment count and external/local fixup inventory.

## Constraints

- No bootloader unlock method has been verified.
- Do not proceed with recovery partition writes while the bootloader is reported locked.
- Do not reuse old destructive Format/Wipe or F2FS-changing branches.
- Do not describe TWRP as working on-device, or claim root access, until demonstrated by actual tests.

## Static audit — source-code cross-check (2027-01-01)

### Factory wipe visibility: previous concern narrowed
- Compared the device's `recovery/root/etc/twrp.fstab` entry for `/factory` with TeamWin's Android 9 `partition.cpp` flag handling.
- In the referenced TWRP source, `Wipe_Available_in_GUI` initializes to false. It is enabled by the `wipeingui` / `formattable` flag when true; the `factory` entry has neither flag. Therefore, the earlier wording that the missing `wipeingui=0` itself exposed a GUI wipe action was too strong and is corrected: **GUI wipe exposure is not demonstrated by this entry**.
- The Android-style `recovery.fstab` still contains `wait,check,autoformat` for `/factory`. The exact interaction between this file, the TWRP-specific fstab, and recovery init/fs_mgr on this build has not yet been established. Keep it as an unresolved boot/mount-time formatting concern, not a confirmed formatting action.
- Source used for the flag-semantics cross-check: TeamWin Android 9 `bootable/recovery/partition.cpp` (public source).

### Additional USB observation
- The MT8168 init file sets the initial USB configuration to `adb`; MTP property handlers remain present but are conditional. The TWRP build's MTP exclusion marker is present. This supports the conclusion that the remaining MTP lines are dormant under the default configuration, but does not prove every possible USB property transition is disabled.

### Next investigation
- Trace which fstab is loaded by the exact TeamWin Android 9 recovery build and whether the Android `autoformat` token is interpreted by any active recovery component.
- Until that is resolved, do not test factory mounting or formatting on the device.

## Update log

- 2027-01-01: CI build #3 succeeded; image structure, stock kernel hash, ramdisk extraction and MT8168-related FDT were confirmed.
- 2027-01-01: Second static pass checked init service paths and ARM64 binaries; found two absent optional imports and a factory autoformat / wipe-exposure concern requiring resolution before device testing.


## Static audit — fstab and USB control-flow trace (2027-01-01)

### Fstab selection clarified
- TeamWin Android 9 `twrp.cpp` explicitly selects `/etc/twrp.fstab` when that file exists; it falls back to `/etc/recovery.fstab` only when `twrp.fstab` is absent.
- This ramdisk contains both files, so the TWRP `PartitionManager` processes `/etc/twrp.fstab`, not the Android-style `/etc/recovery.fstab`.
- The `/factory` entry in the selected `twrp.fstab` has only `display=factory`; it has no `wipeingui`, `formattable`, or `wipeduringfactoryreset` flag. TeamWin Android 9 initializes wipe capability and GUI wipe availability to false and enables them only from explicit flags. Therefore, a TWRP GUI wipe/format action for `/factory` is **not enabled by this entry**.
- Separately, the Android recovery support code's `roots.cpp` loads the default Android fstab through `fs_mgr_read_fstab_default()`. The checked TWRP startup path does not pass the `recovery.fstab` text into its own `PartitionManager`; however, the complete runtime interaction between Android fs_mgr and this build's init/recovery startup has not been demonstrated. The `autoformat` token in the Android-style file is therefore retained as a **residual, unproven concern**, not evidence of an automatic format during normal TWRP startup.
- Practical disposition: keep `/factory` out of all device tests and do not mount, wipe, or format it. No code change is justified solely by the unproven token until the exact runtime path is established.

### USB/MTP control-flow corrected
- The MT8168 init file creates the configfs MTP function and contains property handlers for `mtp` and `mtp,adb`; the generic recovery USB init file also contains handlers for those properties.
- The device tree sets `TW_EXCLUDE_MTP := true`, and the built recovery binary advertises that MTP support is not included. Thus, the TWRP MTP implementation is excluded, but the init scripts still contain configuration paths that could be triggered if `sys.usb.config` is changed to an MTP value.
- It is inaccurate to call every remaining MTP init hook dormant solely because the initial USB configuration is ADB. The hooks are conditional, but remain present. This is a cleanup/robustness issue, not a demonstrated boot blocker. No device-side USB property switching should be attempted as part of the current audit.

### Current next steps
- [x] Trace TWRP's fstab selection in TeamWin Android 9 source.
- [x] Confirm the selected `twrp.fstab` does not grant GUI wipe/format capability to `/factory`.
- [x] Correct the MTP assessment to distinguish excluded TWRP MTP support from residual init property handlers.
- [ ] Decide whether to remove the unsupported MTP init handlers and rebuild; only do so if the edit can be made narrowly and verified against the 16 MiB limit.
- [ ] Finish init import/service and remaining ramdisk dependency audit.
- [ ] Continue researching a documented, evidence-backed non-writing boot path; no bootloader unlock or temporary boot method is established.

- 2027-01-01: TeamWin Android 9 source trace clarified fstab precedence: existing `/etc/twrp.fstab` is selected by TWRP. Factory GUI wipe exposure is not present in that entry. USB review found conditional MTP init hooks remain despite the TWRP MTP feature being excluded.


## Static audit — init/service dependency pass (2027-01-01)

### Init import and trigger flow
- [x] Read the device-tree `recovery/root/init.rc`, `init.recovery.mt8168.rc`, `init.recovery.usb.rc`, and all three vold-decrypt service fragments.
- [x] Confirmed `init.rc` imports `/init.recovery.${ro.hardware}.rc`; the device-specific file `init.recovery.mt8168.rc` exists in the ramdisk source tree. The actual value of `ro.hardware` at recovery init time still needs runtime confirmation.
- [x] Confirmed the base init sequence mounts configfs and FunctionFS for ADB, then the MT8168 file sets `sys.usb.config=adb` and controller `11201000.usb`. The dedicated USB init file starts adbd on the ADB property path.
- [x] Confirmed the MT8168 init file declares hwservicemanager, servicemanager, Gatekeeper 1.0 and Keymaster 3.0 service entries. Corresponding recovery `/sbin` service executables and keymaster/gatekeeper implementation libraries are present in the device-tree source.
- [x] Confirmed vold-decrypt init fragments are present and imported. They define `sys_vold`, system/vendor service-manager and Keymaster service stanzas. This establishes configuration presence only; it does not prove that every referenced runtime library, vendor HAL dependency, permission or service registration succeeds.
- [x] Confirmed `/factory` is not mounted by an explicit mount command in the shown device-specific init file. The Android-style fstab's `autoformat` token remains a separate unresolved concern described above.

### Findings / disposition
- The two imports previously identified as absent from the extracted ramdisk source list (`init.recovery.logd.rc` and `init.recovery.nano.rc`) are not referenced by any device-specific service stanza inspected here. They appear to be optional generic recovery integrations, but whether the Android 9 init parser merely logs and skips a missing import on this exact build has not been proven from the image's boot log. Keep this as a low-priority build/runtime verification item rather than claiming it is harmless.
- The init tree contains extensive MTP configfs and property-handler paths, despite `TW_EXCLUDE_MTP := true`. The default property is ADB. Removing the MTP paths from both USB init files is not justified as a blind cleanup: those files also implement ADB and MTK USB gadget state transitions. No edit was made.
- The recovery source tree contains the device-specific init fragments and service executables described above. The full transitive dependency closure of vendor HAL binaries/libraries and SELinux labels has not yet been established. Static file presence is not proof of runtime service health.
- No source change or rebuild was made during this pass because no narrow, demonstrably safe change was identified.

### Checklist update
- [x] Inspect device-specific init imports and service declarations.
- [x] Verify presence of the referenced MT8168 recovery service executables in the source tree.
- [x] Trace the default ADB USB initialization path.
- [ ] Confirm generic optional import handling from the exact Android 9 init implementation or boot log.
- [ ] Resolve transitive vendor HAL/library dependencies and SELinux contexts for crypto services.
- [ ] Establish a documented non-writing boot route; still not established.

- 2027-01-01: Init/service dependency pass completed at source-tree level. No device test or flash was performed; no code change was warranted.


## Bootloader path research checkpoint (2027-01-01)

- Public community material exists for this exact device family describing a bootloader-unlock route. It is not a non-writing or temporary-boot route: it involves changing security-related device state, and the documented unlock stage is data-erasing. The public material also does not establish that the route is compatible with this tablet's exact installed build (01.01.000) and present factory state.
- Therefore this route is recorded only as a research lead, **not** as an approved procedure. No exploit, FRP change, unlock command, factory image, or partition write was executed or prepared.
- The currently observed bootloader state remains `unlocked: no`, `secure: yes`. Until a version-matched, independently verified recovery path and rollback plan exist, the TWRP image remains build-validated only.
- This research does not change the earlier conclusion: no safe non-writing boot path has been established.

- 2027-01-01: Bootloader research found community claims specific to the CTZ family, but no verified non-writing path. Classified as destructive/security-state-changing and left unexecuted.


## Static audit — latest CI artifact and build configuration (2027-01-01)

### CI build #10
- [GitHub Actions run #53032580421](https://github.com/kitunetteiiyone-hub/TAB-A05-BA1-Next-TWRP/actions/runs/53032580421) completed successfully.
- All build, image-validation, and artifact-upload steps succeeded.
- Artifact: `CTZ-TWRP-recovery-528fdf276b74b098428c785f45f6d97181771d28` (artifact ID `18357763765`); archive size 16,673,336 bytes; not expired at the time of inspection.
- This is a successful repeat build of the same device tree. It is not an on-device boot test and does not establish bootloader unlock, root, or data decryption.

### Build workflow maintenance
- The workflow previously ran on every push to the work branch, including audit-only Markdown edits.
- Added a `paths-ignore` rule for `CTZ-RECOVERY-AUDIT.md` so future audit documentation updates do not unnecessarily trigger full Android source sync and recovery builds.
- The workflow file change itself may trigger one validation build; subsequent audit-only commits should not.

### Configuration review notes
- `BoardConfig.mk` enables `TW_INCLUDE_CRYPTO := true` and uses `BOARD_VNDK_VERSION := current`, while `ALLOW_MISSING_DEPENDENCIES := true` is set for the minimal-manifest build. A successful link/build therefore cannot be treated as proof that every vendor crypto/keymaster dependency is present or loadable on the tablet.
- The recovery init tree includes Keymaster 3.0 and Gatekeeper 1.0 service declarations. Their presence is not proof of successful HAL registration, vendor library compatibility, or FDE password handling.
- The next crypto audit must establish the exact executable-to-library dependency closure for the recovery Keymaster/Gatekeeper services and identify any unresolved vendor-only libraries. Do not infer decryption support from the `TW_INCLUDE_CRYPTO` build flag alone.

### Checklist update
- [x] Record successful repeat CI build and artifact metadata.
- [x] Prevent audit-only Markdown updates from triggering expensive rebuilds.
- [ ] Complete crypto/HAL executable and shared-library dependency closure.
- [ ] Establish a version-matched, documented non-writing boot path.
- [ ] Perform real-device checks only after a safe boot route is independently established.

- 2027-01-01: CI build #10 succeeded. Workflow updated to ignore audit-only edits; crypto dependency closure and all device-side tests remain pending.

## Static audit — Keymaster dependency closure (2027-01-01)

### Latest repeat-build artifact
- Run #10 completed successfully. The downloaded artifact contains a 16,777,216-byte recovery.img (exact 16 MiB).
- SHA-256 of this run's image: 4311e34a0b692bf5d6a16b8bbc12b0a12cc9e337b18e1f7ca7e6ff5c64527857.
- This is a separate build output from run #3; do not reuse run #3's image hash for this artifact.
- No later Actions run was present at the time of this audit. Audit-only Markdown edits are excluded from the build workflow by paths-ignore.

### Keymaster/Gatekeeper static dependency finding
- TW_INCLUDE_CRYPTO := true is enabled in BoardConfig.mk.
- The extracted ramdisk contains the Keymaster 3.0 and Gatekeeper 1.0 service executables and MT8168 vendor implementation libraries.
- ELF DT_NEEDED inspection found that vendor/lib64/hw/android.hardware.keymaster@3.0-impl.so and vendor/lib64/libkeymaster3device.so require libpuresoftkeymasterdevice.so.
- That library is not present anywhere in the extracted recovery ramdisk. The distinct libsoftkeymasterdevice.so is present, but it is not a substitute for the separately named libpuresoftkeymasterdevice.so.
- Android 9's Keymaster build definitions list libpuresoftkeymasterdevice as a shared dependency of libkeymaster3device and the Keymaster 3.0 implementation. This corroborates the ELF dependency observation.
- Because the build uses ALLOW_MISSING_DEPENDENCIES=true, successful CI compilation does not prove this runtime dependency closure is complete.
- Disposition: probable Keymaster runtime dependency gap; actual load failure is not yet demonstrated. The system partition is not bundled as a populated /system/lib64 tree in the recovery ramdisk, so no in-ramdisk copy currently satisfies this dependency. Do not claim hardware Keymaster or /data decryption works.

### System-vold fallback distinction
- The generic imported init.recovery.vold_decrypt.rc declares sys_vold at /system/bin/vold and a vendor Keymaster service at /vendor/bin/hw/android.hardware.keymaster@3.0-service; those exact paths are not present in the extracted ramdisk.
- The device-specific init instead declares Keymaster and Gatekeeper services using the existing /sbin/ executables.
- The device BoardConfig.mk does not set TW_CRYPTO_USE_SYSTEM_VOLD; TeamWin documents this option as an explicit switch for the system-vold fallback. Therefore, the missing generic system-vold executable path is not currently evidence that the default native TWRP crypto path is broken. Keep the distinction explicit.
- The generic system-vold service definitions are disabled/one-shot. Their presence in init files does not mean they are started automatically.

### Next steps
- [x] Inspect ELF dependencies for the Keymaster 3.0 and Gatekeeper 1.0 executables and vendor implementation libraries.
- [x] Compare the required Keymaster shared libraries with files actually present in the extracted ramdisk.
- [ ] Determine the smallest correct way to supply libpuresoftkeymasterdevice.so and its transitive dependencies without exceeding the 16 MiB recovery partition.
- [ ] Recalculate image size before any rebuild; current image already occupies the full 16 MiB partition limit.
- [ ] Only after the dependency closure is complete, evaluate runtime Keymaster registration and FDE decryption through a verified non-writing boot path.

- 2027-01-01: Keymaster dependency audit identified an absent libpuresoftkeymasterdevice.so requirement in the current ramdisk. No code or image was changed; this is recorded as an unresolved likely crypto/HAL blocker pending a size-safe correction.

## Scheduled CI automation setup (2027-01-01)

- Added `.github/workflows/ctz-scheduled-build.yml` to the repository default branch (`yoko`). It runs weekly at Monday 03:17 JST and can also be manually dispatched from the Actions tab.
- The relay uses the repository's `GITHUB_TOKEN` with `actions: write` to dispatch `.github/workflows/build.yml` against `work/ctz-0101000-twrp-safety`. The maintained build workflow on that branch already supports `workflow_dispatch`.
- The relay does not access the tablet, flash partitions, unlock the bootloader, or alter device data. It only asks GitHub Actions to run the existing CI build.
- The legacy `yoko` build workflow was given path exclusions for workflow-only maintenance commits so adding/updating the scheduler does not start that specific legacy build.
- **Unexpected side effect:** the push to the default branch triggered six other pre-existing workflows in that branch. Their current jobs are on GitHub-hosted runners and, at the last check, were still in the initial cleanup stage; their listed steps build/sign images and upload artifacts, not write to the physical tablet. These were not part of the intended CTZ scheduler. No cancellation action is available through the connected GitHub tools in this session; inspect/cancel these runs from the repository Actions page if desired:
  - [Run 53042456433](https://github.com/kitunetteiiyone-hub/TAB-A05-BA1-Next-TWRP/actions/runs/53042456433)
  - [Run 53042456315](https://github.com/kitunetteiiyone-hub/TAB-A05-BA1-Next-TWRP/actions/runs/53042456315)
  - [Run 53042456283](https://github.com/kitunetteiiyone-hub/TAB-A05-BA1-Next-TWRP/actions/runs/53042456283)
  - [Run 53042456257](https://github.com/kitunetteiiyone-hub/TAB-A05-BA1-Next-TWRP/actions/runs/53042456257)
  - [Run 53042456236](https://github.com/kitunetteiiyone-hub/TAB-A05-BA1-Next-TWRP/actions/runs/53042456236)
  - [Run 53042456215](https://github.com/kitunetteiiyone-hub/TAB-A05-BA1-Next-TWRP/actions/runs/53042456215)
- The relay workflow is confirmed active. The scheduled first run is Monday 2027-01-04 at 03:17 JST (GitHub may delay scheduled starts). The first dispatch has not yet been tested end-to-end.
- This automation only schedules/rebuilds the current recovery image. It does not autonomously resolve the outstanding Keymaster dependency gap or establish a safe bootloader path. Those still require reviewed code changes and evidence; no self-modifying AI loop has been enabled.


## Keymaster dependency packaging attempt (2027-01-01)

- Added `libpuresoftkeymasterdevice` to `TARGET_RECOVERY_DEVICE_MODULES` in `device.mk`.
- Added `$(TARGET_OUT_SHARED_LIBRARIES)/libpuresoftkeymasterdevice.so` to `TW_RECOVERY_ADDITIONAL_RELINK_LIBRARY_FILES`, following the established TWRP recovery packaging pattern.
- Change commit: `4e49fda94a3e48c5a0a4f5dfac79a7daa46adca2`.
- CI run: [53043190265](https://github.com/kitunetteiiyone-hub/TAB-A05-BA1-Next-TWRP/actions/runs/53043190265), queued at the time of this update.
- This is a packaging hypothesis, not yet a verified fix. After CI completes, inspect the actual ramdisk for the library and its complete ELF dependency closure, then check final image size against the 16 MiB partition limit.
- No image has been flashed or booted. No tablet-side changes were made.


## Keymaster packaging attempt result (2027-01-01)

- CI run [53043190265](https://github.com/kitunetteiiyone-hub/TAB-A05-BA1-Next-TWRP/actions/runs/53043190265) completed successfully on commit `4e49fda94a3e48c5a0a4f5dfac79a7daa46adca2`; all 13 build/validation/upload steps passed.
- Artifact: `CTZ-TWRP-recovery-4e49fda94a3e48c5a0a4f5dfac79a7daa46adca2` (artifact ID `18364516150`).
- Extracted image size: 16,777,216 bytes (exactly 16 MiB); SHA-256: `7d4664add0b85bde1db38452777bb4ecfe422d9f30bca9a476dc898c0c486d93`.
- The ramdisk was decompressed and extracted successfully. The new `libpuresoftkeymasterdevice.so` is **still absent** from the ramdisk. Build log confirms that the module was compiled and installed to `out/target/product/a05ba/system/lib64/libpuresoftkeymasterdevice.so`, but it was not copied into the recovery ramdisk by the current configuration.
- ELF inspection confirms both `vendor/lib64/libkeymaster3device.so` and `vendor/lib64/hw/android.hardware.keymaster@3.0-impl.so` still declare `libpuresoftkeymasterdevice.so` in `DT_NEEDED`. The original missing runtime dependency is therefore **not fixed** by this attempt.
- The image remains exactly at the 16 MiB partition limit, so simply copying another library into the ramdisk would exceed the current capacity unless other contents are reduced or the packaging/compression layout changes.
- The configuration pattern is used by other TWRP device trees, but this CTZ build did not produce the intended ramdisk result. Do not treat the generic pattern as proof of compatibility here.
- Disposition: retain the source change for now as a buildable but ineffective packaging attempt; next investigate why the relink variable did not populate the ramdisk and identify a size-neutral/safe packaging route. No device write, flash, unlock, or boot test was performed.


## Android 9 relink-variable compatibility correction (2027-01-01)

- Follow-up source inspection found the reason the prior Keymaster packaging attempt did not copy the library into the ramdisk: the pinned TeamWin Android 9 `prebuilt/Android.mk` does not reference `TW_RECOVERY_ADDITIONAL_RELINK_LIBRARY_FILES`.
- In this exact Android 9 source branch, the supported extension point is `TW_RECOVERY_ADDITIONAL_RELINK_FILES`; `prebuilt/Android.mk` appends that variable to `RELINK_SOURCE_FILES` and invokes `prebuilt/relink.sh` to copy/relink the specified files into recovery `/sbin` (see TeamWin source: https://github.com/TeamWin/android_bootable_recovery/blob/android-9.0/prebuilt/Android.mk#L321-L428 and https://github.com/TeamWin/android_bootable_recovery/blob/android-9.0/prebuilt/relink.sh).
- Corrected `device.mk` to use `TW_RECOVERY_ADDITIONAL_RELINK_FILES` while retaining `TARGET_RECOVERY_DEVICE_MODULES += libpuresoftkeymasterdevice`.
- Correction commit: `27bf6376a66fc1d45091cb24c502373f91b6278e`.
- Validation build [53096790699](https://github.com/kitunetteiiyone-hub/TAB-A05-BA1-Next-TWRP/actions/runs/53096790699) was queued at the time of this update. Its result must be checked in the actual image: expected library placement is `/sbin/libpuresoftkeymasterdevice.so`.
- Even if the library is copied successfully, the resulting image must remain at or below 16,777,216 bytes. The previous image already filled the entire 16 MiB partition, so size validation is a hard gate.
- This is a source-supported correction, not yet a confirmed runtime fix. No tablet-side operation, flash, unlock or boot test was performed.


## Corrected Keymaster relink build result (2027-01-01)

- CI run [53096790699](https://github.com/kitunetteiiyone-hub/TAB-A05-BA1-Next-TWRP/actions/runs/53096790699) completed successfully on commit `27bf6376a66fc1d45091cb24c502373f91b6278e`; all 13 workflow steps passed.
- Artifact: `CTZ-TWRP-recovery-27bf6376a66fc1d45091cb24c502373f91b6278e` (artifact ID `18384792350`).
- Extracted recovery image: exactly 16,777,216 bytes (16 MiB); SHA-256 `c81ca71d60aaf246cf3b1fce229a98788b386dc901ecc8c4d8ff79515564074c`.
- Ramdisk decompression and CPIO extraction succeeded. The expected `libpuresoftkeymasterdevice.so` is now present at `/sbin/libpuresoftkeymasterdevice.so` (the previous attempt lacked it).
- ELF `DT_NEEDED` inspection of `libpuresoftkeymasterdevice.so`, `libkeymaster3device.so`, and the Keymaster 3.0 implementation found each direct dependency by basename in the extracted recovery ramdisk. In particular, both Keymaster 3.0 libraries' `libpuresoftkeymasterdevice.so` dependency is now satisfied in the image. This is a static packaging/dependency check, not proof of runtime linker success or successful FDE decryption.
- The final image still fits the recovery partition exactly, at the full 16 MiB limit. There is no remaining size margin.
- Disposition: the previously identified missing-library packaging issue is resolved at the image-content level. Remaining validation includes recovery boot/runtime service startup, correct linker search/SELinux behavior, and actual encrypted `/data` decryption. Those cannot be claimed from CI alone. No image was flashed or booted; no bootloader unlock or tablet-side modification was performed.


## Static audit — Keymaster linker paths and init activation (2027-01-01)

### Linker configuration: positive result
- Inspected the latest extracted CI artifact (run #53096790699), not just the source tree.
- `init.recovery.ldconfig.rc` exports `LD_CONFIG_FILE=/sbin/ld.config.txt` during the `fs` action.
- The ramdisk's `/sbin/ld.config.txt` defines a non-isolated legacy default namespace. Its search paths include `/sbin`, `/system/lib64`, `/vendor/lib64`, and `/odm/lib64`.
- The main recovery `init.rc` also exports `LD_LIBRARY_PATH=/sbin:/system/lib64:/vendor/lib64`.
- The Keymaster 3.0 service executable and implementation libraries are in `/sbin`; the vendor HAL copies are in `/vendor/lib64` and `/vendor/lib64/hw`. The pure-software Keymaster library is in `/sbin`.
- This makes the previously observed direct dependency locations consistent with the configured linker search paths. It is materially stronger than merely finding same-named files in the archive.
- `readelf -d` on the Keymaster service and implementation libraries showed ordinary `DT_NEEDED` entries and no explicit `RPATH` or `RUNPATH`; the configured default search paths are therefore relevant.
- **Limit:** this is a static configuration check. It does not execute Android's linker, prove namespace/config parsing at runtime, validate every transitive dependency of every loaded library, or prove SELinux allows the service to load.

### Keymaster service activation: one real uncertainty and one stale fallback
- The active device-specific service is declared as `keymaster-3-0 /sbin/android.hardware.keymaster@3.0-service` in `init.recovery.mt8168.rc`.
- It is marked `disabled` and is started only by the trigger `on property:vendor.sys.listeners.registered=true`. The same file sets `crypto.ready=1` on `on init`; its `crypto.ready=0` action stops Keymaster, Gatekeeper and servicemanager.
- No text init file in the extracted ramdisk sets `vendor.sys.listeners.registered`. A service binary or framework component could set it, so this is **unresolved**, not proof the trigger can never fire. The next check should identify the property setter in the pinned Android 9 / TeamWin source or runtime logs.
- The imported generic vold-decrypt fragment separately defines `ven_keymaster-3-0` at `/vendor/bin/hw/android.hardware.keymaster@3.0-service`. That executable path is absent from the extracted ramdisk; the source tree and artifact instead contain the recovery service at `/sbin/android.hardware.keymaster@3.0-service`.
- The generic `ven_keymaster-3-0` service is `disabled` and `oneshot`, and no init trigger in the extracted ramdisk starts it. `TW_CRYPTO_USE_SYSTEM_VOLD` is not enabled in this device tree. Disposition: this looks like an unused generic system-vold fallback stanza, not the active native TWRP Keymaster service. Do not add a second binary just to satisfy this dormant path unless a later source trace proves the fallback is required.
- SELinux file-context rules include the stock vendor Keymaster service path, but the actual recovery service is launched from `/sbin` with an explicit recovery seclabel. Static context-file presence does not prove runtime access or HAL registration.

### Checklist update
- [x] Inspect the actual artifact's linker config and its init export.
- [x] Compare configured linker search paths with the Keymaster library locations.
- [x] Distinguish the active `/sbin` Keymaster service from the disabled generic `/vendor/bin/hw` fallback.
- [ ] Identify who sets `vendor.sys.listeners.registered=true` in the exact Android 9 TWRP recovery flow.
- [ ] Inspect complete transitive dependencies for the Keymaster service and all libraries it loads, not only direct `DT_NEEDED` names.
- [ ] Validate relevant SELinux policy and runtime service registration; cannot be established from archive inspection alone.

- 2027-01-01: Linker search paths are statically consistent with the current Keymaster library placement. The primary remaining source-level uncertainty is the property trigger that starts the device-specific Keymaster service. The generic vendor Keymaster service path is absent but appears to be an unused disabled system-vold fallback. No source or device changes were made.


## Static audit — recursive Keymaster/Gatekeeper ELF closure (2027-01-01)

### Result from the latest extracted artifact
- Recursively traversed the ELF `DT_NEEDED` graph starting from:
  - `/sbin/android.hardware.keymaster@3.0-service`
  - `/sbin/android.hardware.keymaster@3.0-impl.so`
  - `/sbin/libkeymaster3device.so`
  - `/sbin/libpuresoftkeymasterdevice.so`
  - `/sbin/android.hardware.gatekeeper@1.0-service`
  - `/sbin/android.hardware.gatekeeper@1.0-impl.so`
- 26 ELF objects were reached through the dependency graph, including the HIDL, hardware, Keymaster, Gatekeeper, crypto, C++ runtime and Bionic libraries.
- Every dependency edge resolved to an available library in the configured recovery search directories, with one special case: `libc.so` and `libdl.so` list `ld-android.so`, and the included `/sbin/linker64` declares SONAME `ld-android.so`. This is the expected dynamic-linker identity, not a missing ordinary shared library.
- `libkeymaster3device.so` exists in both `/sbin` and `/vendor/lib64`. Because `/sbin` is the first configured default search path, the recovery copy is the first candidate for unqualified lookup. The exact linker behavior still needs runtime confirmation.
- No unresolved ordinary `DT_NEEDED` library was found in this recursive static pass.

### What this proves — and what it does not
- The previous audit only checked direct dependencies by basename. This pass extends the check recursively through the reachable Keymaster/Gatekeeper ELF graph and accounts for the Bionic linker SONAME.
- Combined with the `LD_CONFIG_FILE` export and the configured `/sbin` + `/vendor/lib64` search paths, there is now good static evidence that the recovery image contains the expected shared-library closure.
- It still does not prove that Android's linker accepts every object at runtime, that the chosen duplicate library is ABI-compatible, that HIDL services register, that the relevant SELinux transitions/permissions succeed, or that the hardware Keymaster can decrypt this tablet's FDE metadata.
- The property trigger `vendor.sys.listeners.registered=true` remains the main unresolved activation question for the device-specific Keymaster/Gatekeeper services. A repository text search did not identify a setter in the device tree or the checked TeamWin recovery repositories; a runtime component may still set it.

### Checklist update
- [x] Recursively inspect Keymaster/Gatekeeper ELF dependencies in the actual CI artifact.
- [x] Account for the `ld-android.so` SONAME provided by `/sbin/linker64`.
- [x] Compare the closure with the exported linker configuration.
- [ ] Trace the `vendor.sys.listeners.registered` property setter and service activation order.
- [ ] Establish runtime linker, HIDL registration, SELinux and FDE decryption behavior through an independently verified safe boot route.

- 2027-01-01: Recursive static ELF audit found no unresolved ordinary shared-library dependency across 26 reached ELF objects. Runtime loading and Keymaster activation remain unverified. No source, image, or tablet state was changed.


## Static audit — Keymaster activation trigger platform mismatch (2027-01-01)

### New high-priority concern
- The only device-specific start trigger found for `keymaster-3-0`, `gatekeeper-1-0`, and `servicemanager` is `on property:vendor.sys.listeners.registered=true`.
- The extracted recovery image contains no `qseecomd` executable or QSEE service. It is a MediaTek MT8168 recovery image; the relevant vendor security library visible in the ramdisk is `libtz_uree.so`.
- The extracted `vendor_property_contexts` file is an empty placeholder, and no text init/property file in the ramdisk sets `vendor.sys.listeners.registered`.
- AOSP Qualcomm device init files use `vendor.sys.listeners.registered` as a wait condition specifically around qseecomd/TEE-listener initialization (example: https://android.googlesource.com/device/google/crosshatch/+/master/init.hardware.rc). This is evidence that the property is strongly associated with a Qualcomm QSEE initialization pattern; it is **not** proof that MediaTek cannot set it by another route.
- No property setter was identified in the CTZ device-tree text files or the checked TeamWin recovery repositories. A proprietary binary could still set it, but none of the visible CTZ recovery init fragments starts a QSEE daemon.
- Consequence if the property never becomes true: the device-specific Keymaster and Gatekeeper service declarations remain `disabled`; the recovery's `hwservicemanager` is started separately, but the service declarations will not be started by this trigger. This would likely prevent the intended native crypto HAL from registering.
- Disposition: **high-priority suspected activation bug**, not yet confirmed. Do not blindly replace the trigger with `on init` or `crypto.ready=1`: the correct MTK TEE readiness condition and required service ordering must be established first. No source edit was made.

### Next research steps
- [ ] Inspect the exact MTK Keymaster 3.0 implementation and its dynamic-loading strings/imports for UREE/TEE dependencies.
- [ ] Check the stock TAB-A05-BA1 vendor init files and property context for any legitimate setter of `vendor.sys.listeners.registered` or an MTK-specific readiness property.
- [ ] Determine the intended startup order for `hwservicemanager`, `servicemanager`, Keymaster and Gatekeeper from the Android 9 TWRP source and MTK implementation.
- [ ] Only then make a narrow init trigger correction, rebuild, and validate image size and ramdisk contents. Runtime service registration remains unprovable without a safe boot path.

- 2027-01-01: Found a likely Qualcomm-specific property trigger in the MTK recovery init. Classified as a high-priority suspected activation bug and left unchanged pending evidence of the correct MediaTek readiness condition.


## Static audit — MTK Keymaster activation correction and CI guard (2027-01-01)

### Evidence leading to the change
- A binary/text scan of the latest previously successful recovery artifact found the literal `vendor.sys.listeners.registered` only in `init.recovery.mt8168.rc`; it did not appear in any other ramdisk file or binary string.
- The stock-derived MT8168 init files inspected in this device tree do not declare qseecomd or set this property. The ramdisk's `vendor_property_contexts` is an empty placeholder.
- Qualcomm AOSP init examples use this property as a qseecomd / TEE-listener readiness signal (for example, https://android.googlesource.com/device/google/crosshatch/+/master/init.hardware.rc). This does not establish the exact MediaTek property mechanism, but makes the copied Qualcomm-style trigger unsuitable without evidence that the MTK recovery can set it.
- In the previous init file, Keymaster, Gatekeeper and servicemanager were disabled and their only explicit start trigger depended on that property. This was a plausible reason those services might never start in recovery.

### Source correction
- Replaced the Qualcomm-style trigger with a combined Android init condition:
  `on property:init.svc.hwservicemanager=running && property:crypto.ready=1`
- This waits for the already-declared hwservicemanager service to reach its running state and for the existing recovery `crypto.ready=1` signal before starting Keymaster, Gatekeeper and servicemanager.
- Existing `crypto.ready=0` stop behavior is unchanged.
- Change commit: `2698d1986291bbb56fa7f80a6ea464e171d86365`.
- This is a reasoned init-flow correction, not yet proven by a real boot. Runtime HAL registration and FDE decryption remain unverified. If the MTK TEE implementation requires an additional vendor daemon or readiness condition, that still needs to be identified.

### Regression guard added
- Added `scripts/audit_recovery_image.py` to unpack the Android boot image, decompress the LZMA ramdisk, parse its CPIO entries, require the Keymaster/Gatekeeper payload and linker config, and recursively check the ELF dependency graph using `readelf`.
- The script also asserts the MTK Keymaster activation trigger and checks that the old Qualcomm listener property is absent.
- Added a CI step to run this script after image-size validation. The workflow explicitly installs `binutils` for `readelf` and ignores script-only commits to avoid unnecessary full Android builds.
- Script commit: `119c32ca5eff6753510e77cbbbcc3fb6bd189366`; follow-up trigger assertion commit: `c72beee7d1ef84efa6392f7550dc3fd18018953e`; workflow commit: `7037cf1c2b2cacc32b3da34ec513fc727d5a5967`.
- The script was locally tested against the previous successful artifact and passed: 16,777,216-byte image, 507 ramdisk entries, 27 recursively reached ELF objects, required payload and linker config present.
- New validation build after the init correction: [GitHub Actions run 53099543584](https://github.com/kitunetteiiyone-hub/TAB-A05-BA1-Next-TWRP/actions/runs/53099543584). At the time of this update it was queued; a preceding run for the script-only commit was still in progress and should be treated as superseded/cancelled by concurrency handling. Confirm the final run result before considering the init change build-validated.

### Checklist update
- [x] Remove the unsupported Qualcomm-style property trigger from the MTK recovery init.
- [x] Gate crypto service startup on hwservicemanager running plus recovery crypto readiness.
- [x] Add repeatable CI checks for ramdisk content, linker paths and recursive Keymaster/Gatekeeper ELF dependencies.
- [ ] Confirm the new CI build and static audit step pass.
- [ ] Confirm runtime HIDL service registration and /data FDE decryption through a verified safe boot path.

- 2027-01-01: Updated MTK crypto service activation logic and added an automated CI regression check. No tablet-side operation, flash, unlock, wipe or format was performed.


## Static audit — MediaTek TEE linkage behind Keymaster and Gatekeeper (2027-01-01)

### New artifact-level findings
- Re-inspected the extracted run #53096790699 artifact with `readelf`, symbol tables and strings.
- The Keymaster 3.0 HIDL implementation `/vendor/lib64/hw/android.hardware.keymaster@3.0-impl.so` imports `hw_get_module_by_class` and contains the fallback message “Could not find any keystore module, using software-only implementation.” This means its hardware module selection is dynamic; inspecting only the HIDL implementation's direct `DT_NEEDED` list is insufficient to assess the actual MediaTek TEE path.
- The ramdisk contains `/vendor/lib64/hw/keystore.mt8168.so`. Its SONAME is `keystore.mt8168.so`, and its `DT_NEEDED` list explicitly includes `libtz_uree.so`. Its strings identify it as a “Keymaster MTEE based HAL” and include UREE call names.
- The matching `/vendor/lib64/libtz_uree.so` exports UREE secure-memory/session functions and references `/dev/trustzone` and `/dev/tzmem`.
- Gatekeeper's `/vendor/lib64/hw/gatekeeper.mt8168.so` also has a direct `DT_NEEDED` dependency on `libtz_uree.so`; its undefined symbols include `UREE_CreateSession`, `UREE_TeeServiceCall`, shared-memory registration and session-close calls.
- `ueventd.mt8168.rc` contains a device-node rule for `/dev/trustzone` with mode `0660`, owner `system`, group `drmrpc`.
- Therefore, the MediaTek UREE library is not merely an unrelated vendor library: it is directly required by the MT8168 Keymaster hardware module and Gatekeeper module. The Keymaster HIDL implementation appears to discover/load the module through Android's hardware-module API. This is strong static evidence of the intended MTEE route, but not proof that the module is actually selected or that TEE calls succeed in recovery.

### Important limits / unresolved checks
- The recovery ramdisk's `prop.default` confirms `ro.board.platform=mt8168`, but the effective `ro.hardware` value used by `hw_get_module_by_class` at recovery runtime has not yet been independently established. Confirm that the module lookup resolves to `keystore.mt8168.so` in this environment.
- The `/dev/trustzone` ueventd mode/owner/group rule is present. The effective SELinux label and whether the recovery service domain is allowed to access the node have not been proven; absence of a matching plain-text line alone is not conclusive because compiled contexts are also present.
- The manifest advertises Android Keymaster 3.0 and Gatekeeper 1.0, as well as vendor MediaTek keymanage and keymaster-attestation interfaces. The recovery tree has the Android Keymaster/Gatekeeper implementation libraries discussed above, but no separately named MediaTek keymanage or keymaster-attestation service executable/init fragment was found by path scan. Treat those extra manifest declarations as unverified/inherited entries, not proof that those optional services are needed for FDE.
- Do not add a new UREE daemon or invent another readiness property. The evidence currently points to in-process UREE calls through the MTK Keymaster/Gatekeeper modules; the exact required startup/SELinux conditions still need source-level confirmation.

### Next research steps
- [ ] Verify the exact Android 9 `hw_get_module_by_class` search rules and effective `ro.hardware` value for this recovery build.
- [ ] Trace the MTK Keymaster module's UREE calls and check whether `/dev/trustzone` and `/dev/tzmem` require any additional init/device setup beyond the existing ueventd rule.
- [ ] Inspect compiled SELinux file contexts and recovery policy access for the TrustZone device node.
- [ ] After the current CI run completes, inspect its new artifact and repeat the image/ramdisk checks against the updated init trigger.
- [ ] Keep runtime HAL registration and /data FDE decryption marked unverified until a genuinely safe boot test is available.

- 2027-01-01: Found the MTK MTEE Keymaster/Gatekeeper linkage in the actual previously successful artifact. This refines the earlier dependency assessment: Keymaster's UREE dependency is reached through the dynamically selected `keystore.mt8168.so` module, not through a direct `DT_NEEDED` edge from `libkeymaster3device.so`. No device-side operation was performed.


## Static audit — HAL module resolution and TrustZone device access (2027-01-01)

### HAL module selection: strong positive result
- Re-examined the previously extracted run #53096790699 artifact's actual `prop.default`, file layout and Keymaster hardware module.
- Recovery properties include `ro.board.platform=mt8168` and `ro.boot.hardware=mt8168`. `ro.product.board` is `TAB-A05-BA1`; no explicit `ro.hardware` entry appears in `prop.default`.
- The artifact contains `/vendor/lib64/hw/keystore.mt8168.so`, the expected 64-bit module filename for the MT8168 variant. The module has a direct `DT_NEEDED` dependency on `libtz_uree.so`, which is present at `/vendor/lib64/libtz_uree.so`.
- Android 9 libhardware's `hw_get_module_by_class()` checks variant properties in order (`ro.hardware`, `ro.product.board`, `ro.board.platform`, `ro.arch`) and searches the standard vendor/system/odm HAL directories. Since the product-board variant does not match a present module but `ro.board.platform=mt8168` does, the configured properties and artifact layout provide a coherent route to `keystore.mt8168.so`.
- This is a strong static match between the module-selection algorithm, properties and packaged module. The actual runtime property set and successful `dlopen()` are still not proven without recovery logs.

### TrustZone node and SELinux: permission configuration exists, label is generic
- `ueventd.mt8168.rc` explicitly configures `/dev/trustzone` as mode `0660`, owner `system`, group `drmrpc`.
- The merged text `file_contexts` has a general `/dev(/.*)? -> u:object_r:device:s0` rule and no specific `/dev/trustzone` or `/dev/tzmem` rule. The compiled file-context table shows the same generic device mapping. The policy contains a `tee_device` type, but the inspected context mapping does not assign it to this node.
- The recovery init declares `set_permissive` as a oneshot service with no `disabled` option. Its script invokes `setenforce 0`; the main init later executes `class_start default` on the boot event, which is the default service class. Thus the image is designed to switch SELinux to permissive during startup. This reduces the likelihood that an SELinux denial alone blocks UREE access, but it also means the recovery policy is intentionally non-enforcing. It is not a substitute for verifying the node exists, has the expected DAC permissions, and that the UREE ioctl/session calls work.
- There is a possible startup-order race to verify: the MT8168 init starts `hwservicemanager` during `on init`, whereas the permissive helper is started through `class_start default` on `on boot`. Android 9 defers the one-time property-trigger evaluation until the boot event has completed; nevertheless, actual process start timing and AVC logs are not available from static inspection. Do not assume the permissive transition precedes every crypto HAL operation.

### Init trigger syntax and current CI
- Android 9 init supports combining property triggers with `&&`, and publishes `init.svc.<service>` states such as `running`; the chosen trigger syntax is valid for the pinned Android 9 init language.
- The trigger still needs runtime verification: a successful build cannot prove that the action fires, that the Keymaster/Gatekeeper HIDL services register, or that FDE decryption succeeds.
- CI run [53099543584](https://github.com/kitunetteiiyone-hub/TAB-A05-BA1-Next-TWRP/actions/runs/53099543584) remains in progress at the latest check; Android source synchronization is the active step. It is building commit `2698d1986291bbb56fa7f80a6ea464e171d86365`. The later audit-only commit does not change the build source and is excluded from build triggers.

### Checklist update
- [x] Match the MT8168 board-platform property to the packaged `keystore.mt8168.so` HAL module.
- [x] Confirm the module's UREE dependency and the presence of `libtz_uree.so`.
- [x] Confirm the TrustZone node's ueventd mode/owner/group rule.
- [x] Confirm Android 9 supports the combined property-trigger syntax.
- [ ] Verify runtime HAL module selection and successful UREE session calls.
- [ ] Verify actual SELinux mode and AVC behavior during crypto service startup.
- [ ] Verify Keymaster/Gatekeeper HIDL registration and encrypted /data decryption through a verified safe boot route.

- 2027-01-01: Static HAL lookup path is now consistent with the MT8168 module packaged in the artifact. TrustZone node DAC setup exists; SELinux maps it generically and recovery is configured to become permissive. Runtime TEE access remains untested. No source init change or device-side operation was made.


## Static audit — Optional MTK attestation helper dynamically loaded by Keymaster (2027-01-01)

### Finding from ARM64 disassembly
- Inspected `keystore.mt8168.so` beyond its ELF `DT_NEEDED` list using ARM64 disassembly.
- The module contains a function that calls `dlopen("liburee_meta_drmkeyinstall_v2.so", RTLD_NOW)`, then resolves the symbols `get_encrypt_drmkey` and `free_encrypt_drmkey` with `dlsym()`.
- That loader is called from a code path that subsequently constructs a `keymaster::AttestKeyRequest` and invokes its `SetKeyMaterial()` method. The surrounding strings refer to importing an attestation keybox and retrieving an encrypted attestation key.
- `liburee_meta_drmkeyinstall_v2.so` is **not present** in the extracted recovery ramdisk. It is also not listed among the current device-tree recovery payload paths.
- Public MediaTek-derived proprietary file lists package this library with DRM-related vendor components, which is consistent with an attestation/DRM helper rather than a normal ELF dependency of the Keymaster service. This cross-device evidence is contextual only; it does not prove the exact TAB-A05-BA1 vendor partition contents.

### Impact assessment
- The missing helper is dynamically loaded, not declared in the module's `DT_NEEDED` table. It is reached through the Keymaster attestation request path, not by the ordinary module-load path itself.
- Current best assessment: **hardware key attestation / DRM-keybox support may be unavailable in this recovery image** unless the helper is available from a mounted stock vendor partition at runtime. This does not, by itself, establish that ordinary Keymaster operations needed for FDE password processing are broken.
- Do not copy the helper blindly into the image: the current recovery image is already exactly 16 MiB, equal to the reported partition limit. A size-neutral packaging strategy and exact device-matched binary provenance would be required.
- The TWRP fstab declares a vendor mount point, but the helper's presence in the tablet's original vendor partition has not been independently inspected. Do not assume the partition will be mounted or that the library will be available to this recovery service.
- No change was made to the recovery image or source based on this finding.

### Checklist update
- [x] Identify the dynamic `dlopen()` target and its two dynamically resolved function names.
- [x] Trace the loader call into the Keymaster attestation-request code path.
- [x] Confirm the helper is absent from the currently extracted recovery ramdisk.
- [ ] Determine whether the exact stock TAB-A05-BA1 vendor partition contains this helper and whether the recovery service can resolve it when needed.
- [ ] Keep attestation support separate from the FDE-decryption acceptance criteria; verify FDE operations independently through a safe runtime test.

- 2027-01-01: Found a missing dynamically loaded helper specific to the Keymaster attestation/DRM-keybox path. Classified as a likely optional attestation limitation, not a confirmed FDE blocker. No image or tablet state was changed.


## Static audit — TWRP vold fallback and MTK service separation (2027-01-01)

### Service-fragment cross-check
- [x] Read all three imported generic vold-decrypt service fragments and the device-specific MT8168 init file.
- The generic fragments define `sys_vold`, `sys_hwservicemanager`, `sys_servicemanager`, and `ven_keymaster-3-0`. These names are distinct from the device-specific `hwservicemanager`, `servicemanager`, `keymaster-3-0`, and `gatekeeper-1-0` service names.
- The generic vold-decrypt services are declared `disabled`; no matching explicit `start sys_vold`, `start sys_hwservicemanager`, or `start ven_keymaster-3-0` was found in the inspected device-specific init file.
- `BoardConfig.mk` enables `TW_INCLUDE_CRYPTO := true` but does not define `TW_CRYPTO_USE_SYSTEM_VOLD`. TeamWin Android 9 only compiles its system-vold fallback path when that macro is defined. Therefore, the imported generic service fragments are present in the init parse tree, but this build is not configured to invoke the TWRP system-vold fallback from its crypto path.
- Disposition: no service-name collision was found. The generic disabled service stanzas are not evidence that two competing Keymaster/HwServiceManager instances will automatically start. Keep the device-specific MTK HAL path as the intended FDE path; runtime operation is still unverified.
- Source cross-check: TeamWin Android 9 `partitionmanager.cpp` gates the system-vold fallback under `TW_CRYPTO_USE_SYSTEM_VOLD`; the corresponding code invokes `vold_decrypt()` only after the direct cryptfs password attempt fails.

### Android 9 init trigger semantics
- [x] Compared the combined property trigger with the Android 9 init documentation/source.
- Android 9 supports actions with multiple property triggers joined by `&&`. A property-trigger action is checked during initial boot after the `boot` event completes, and is re-evaluated when either watched property changes while the other already matches.
- The current MTK init sequence starts `hwservicemanager` and sets `crypto.ready=1` in its `on init` action. The combined trigger waits for `init.svc.hwservicemanager=running` and `crypto.ready=1`; either ordering of those two property updates can satisfy it.
- Disposition: the trigger syntax and property-observation logic are valid for Android 9. This does not prove that the service binaries start successfully, that HIDL registration succeeds, or that the TEE responds.

### TrustZone node permissions
- [x] Confirmed the recovery ramdisk contains `ueventd.mt8168.rc` with `/dev/trustzone 0660 system drmrpc`.
- No explicit `/dev/tzmem` override exists in that file. Android ueventd defaults device nodes to root:root mode 0600 when no matching rule applies; the Keymaster and Gatekeeper init services run as root. The actual creation and accessibility of `/dev/tzmem` still depend on the exact kernel driver's uevent behavior and must be verified on-device or from the matching kernel source.
- The available device tree uses a prebuilt kernel, and its source-level driver behavior has not yet been tied conclusively to the installed 4.14.87 kernel. Do not add a speculative permission rule without evidence that the node exists and needs it.

### Current disposition
- [x] Confirmed no generic-vs-MTK init service-name collision in the imported fragments.
- [x] Confirmed system-vold fallback is not enabled by the current BoardConfig macro settings.
- [x] Confirmed Android 9 supports the current combined property trigger.
- [x] Confirmed an explicit TrustZone node permission rule is packaged.
- [ ] Verify actual ueventd selection of the MT8168 rule and creation/access of TrustZone device nodes.
- [ ] Verify Keymaster/Gatekeeper process startup and HIDL registration at runtime.
- [ ] Verify FDE password processing and successful /data mount on the exact tablet.
- [ ] Complete remaining init-import, compiled policy, display/touch, and boot-path checks.

- 2027-01-01: Source-level crypto service separation and Android 9 init trigger semantics checked. No source change was justified; no device-side operation was performed.


## Static audit — recovery ueventd hardware selection and optional imports (2027-01-01)

### MT8168 ueventd configuration selection
- [x] Verified the Android 9 init boot-property export code maps `ro.boot.hardware` to `ro.hardware` (defaulting to `unknown` only when the boot property is absent).
- The recovery property set already contains `ro.boot.hardware=mt8168`; therefore Android 9 init derives `ro.hardware=mt8168` before starting ueventd. Android 9 ueventd then parses `/ueventd.rc`, optional vendor/odm rules, and `/ueventd.${ro.hardware}.rc`.
- The ramdisk contains `/ueventd.mt8168.rc`, with the explicit `/dev/trustzone 0660 system drmrpc` rule. Thus the device-specific permission file has a valid property-derived selection path; this is stronger than the earlier path-presence-only finding.
- No explicit `/dev/tzmem` rule is present. The default ueventd node mode is root:root 0600, and the Keymaster/Gatekeeper services run as root. Node existence and exact kernel uevent behavior remain unverified because this build uses a prebuilt kernel.

### Missing optional init imports
- [x] Cross-checked Android 9 init parser/import behavior for missing imported files.
- The parser logs an error when an imported file cannot be read, but the import parser continues processing the remaining imports; the missing file does not by itself abort init startup.
- The two imports previously absent from the extracted ramdisk, `init.recovery.logd.rc` and `init.recovery.nano.rc`, are not referenced by the inspected device-specific crypto or USB service definitions. Their absence therefore appears limited to optional logging/editor integration. This does not prove logging is fully functional; it narrows the concern from a possible boot blocker to an optional-feature omission.
- The source tree's `init.rc` also imports `init.recovery.service.rc`, which is generated/provided by the generic TWRP build rather than tracked as a device-tree file. The current CI artifact must be checked to confirm the generated file is present.

### Disposition
- [x] Confirmed Android 9 property propagation supports loading the MT8168 ueventd rules.
- [x] Narrowed missing logd/nano imports to non-fatal optional imports under the Android 9 parser.
- [ ] Verify the generated `init.recovery.service.rc` in the current build artifact.
- [ ] Confirm actual /dev/trustzone and /dev/tzmem node creation and UREE access on-device or against the exact kernel source.
- [ ] Keep all runtime crypto and hardware operation checks pending until a safe, verified boot path exists.

- 2027-01-01: Resolved the static selection path for the MT8168 ueventd file and narrowed missing optional imports using Android 9 init source. No device-side operation was performed.


## Static audit — core recovery service dependency closure (artifact run #13, 2027-01-01)

- Re-opened the exact run #13 artifact (`53096790699`, artifact `18384792350`) and extracted its 16 MiB recovery image independently.
- Confirmed the generated `init.recovery.service.rc` is present in the actual ramdisk and declares `service recovery /sbin/recovery`; the corresponding `/sbin/recovery` executable is present.
- Confirmed the actual ramdisk includes `/sbin/hwservicemanager`, `/sbin/servicemanager`, `/sbin/ueventd` (symlink to `/init`), `/sbin/adbd`, and `/sbin/permissive.sh`.
- Expanded an independent ELF dependency traversal to include the Keymaster and Gatekeeper services, hwservicemanager, servicemanager, ueventd, adbd, and recovery. It reached 74 ELF objects with no unresolved ordinary `DT_NEEDED` edges in this artifact.
- Image facts re-confirmed: 16,777,216 bytes, 2048-byte page size, 507 CPIO entries, SHA-256 `c81ca71d60aaf246cf3b1fce229a98788b386dc901ecc8c4d8ff79515564074c`.
- Important limitation: run #13 predates the corrected MTK init trigger, so this artifact is evidence for file presence and dependency closure only. It is not evidence that the current trigger works. Run #16 is the build that must validate the corrected trigger.
- The CI audit script has now been extended to require the core recovery service binaries and generated recovery service file, check the MT8168 hardware property and TrustZone ueventd rule, and include those executables in the recursive ELF dependency audit. This script change still needs a fresh CI run; the currently active run #16 began before the script extension.

- 2027-01-01: Core recovery service closure independently checked on run #13 artifact. No tablet-side operation was performed.


## Static audit — early hardware identity correction and dynamic MTK HAL closure (2027-01-01)

### Correction to the earlier ueventd conclusion
- The earlier note that `ro.boot.hardware=mt8168` in `prop.default` necessarily causes `ro.hardware=mt8168` before ueventd starts was too strong and is corrected here.
- Android 9 `init.cpp` calls `process_kernel_cmdline()` and `export_kernel_boot_props()` before `property_load_boot_defaults()`. The latter loads `/prop.default` in recovery. Therefore, if the bootloader does not provide `androidboot.hardware=mt8168` on the kernel command line, init may set `ro.hardware=unknown` before the later `prop.default` file supplies `ro.boot.hardware=mt8168`. A read-only `ro.hardware` value is not safely repaired by that later property file.
- Android 9 ueventd selects `/ueventd.${ro.hardware}.rc`, and the main recovery init imports `/init.recovery.${ro.hardware}.rc`. Thus early hardware identity is required for both the MT8168 ueventd permissions and the device-specific init services.
- No previous terminal evidence establishes that the tablet bootloader supplies `androidboot.hardware=mt8168`; the current built image header also lacked that argument. Do not rely on an unverified bootloader addition.

### Source correction
- Added `BOARD_KERNEL_CMDLINE += "androidboot.hardware=mt8168"` to `BoardConfig.mk`. This causes the boot image itself to carry the platform identity, which Android 9 init converts to `ro.boot.hardware` and then `ro.hardware` before queuing `early-init`.
- This is a build-time correction only. It has not yet been validated in a newly built image or by reading the live recovery properties. The next CI run must verify the boot header contains the argument.

### Dynamic MTK HAL dependency audit
- Re-inspected the run #16 artifact's `plat_hwservice_contexts`: it contains HIDL context mappings for `android.hardware.keymaster::IKeymasterDevice` and `android.hardware.gatekeeper::IGatekeeper`.
- The run #16 ramdisk includes `vendor/lib64/hw/keystore.mt8168.so`, `vendor/lib64/hw/gatekeeper.mt8168.so`, and `vendor/lib64/libtz_uree.so`. These are dynamically selected/loaded vendor components and were not all reached from the HIDL implementation's ordinary `DT_NEEDED` edges.
- An expanded independent dependency traversal starting from the previous core recovery/HAL set plus these three MTK vendor components reached 85 ELF objects with no unresolved ordinary `DT_NEEDED` edges in the run #16 artifact.
- The CI audit script now requires these vendor components, starts recursive dependency checks from them, verifies both HIDL context mappings, checks `ro.board.platform=mt8168`, and asserts the boot-image command line contains `androidboot.hardware=mt8168`.
- These are static package/loader checks. They do not prove that the running kernel creates the required TEE device nodes, that UREE calls succeed, or that FDE decryption works.

### Current validation state
- Run #16 (commit `2698d1986291bbb56fa7f80a6ea464e171d86365`) succeeded with the corrected MTK init trigger; image SHA-256 `70795e5c34da6eda3a5bbddd30cd60937651f991ffa9f86db27115ca53b30421`.
- Run #17 was started to test the earlier expanded service audit, but the subsequent BoardConfig change supersedes it.
- Run #18 (commit `2cc230fb055488bdfafc444c29c72e413c5ffc08`) is the validation build for the early hardware identity correction and expanded dynamic MTK HAL audit.
- No tablet-side operation, unlock, flash, wipe, or format was performed.

- 2027-01-01: Corrected the hardware-property ordering assessment and added an explicit MT8168 kernel command-line identity plus static checks for dynamically selected vendor HAL modules.


## Static audit — UREE device-node usage distinction (run #16 artifact, 2027-01-01)

- Inspected the dynamic undefined-symbol tables of the packaged `vendor/lib64/hw/keystore.mt8168.so` and `vendor/lib64/hw/gatekeeper.mt8168.so`.
- Both modules import the normal UREE session/shared-memory calls (`UREE_CreateSession`, `UREE_RegisterSharedmemWithTag`, `UREE_TeeServiceCall`, `UREE_UnregisterSharedmem`, and `UREE_CloseSession`).
- Neither module imports `UREE_ReleaseTzmem` or `UREE_AppendTzmem`. Those names and the `/dev/tzmem` path occur in the general `libtz_uree.so` library, but their mere presence in that library does not establish that the Keymaster/Gatekeeper paths used for ordinary FDE operations call them.
- Current disposition: `/dev/trustzone` is the directly evidenced device-node requirement for the packaged MTK HAL path and has a specific ueventd permission rule. `/dev/tzmem` remains an optional/unverified library capability, not a demonstrated FDE blocker. The exact stock 4.14.87 kernel driver source is still unavailable, so do not claim the node is created or required.
- No source or device change was made for this finding.

- 2027-01-01: Distinguished optional TZMEM APIs from the UREE calls actually imported by the Keymaster/Gatekeeper vendor modules.


## Static audit — embedded base FDT bootargs and recovery overlay (run #16 artifact, 2027-01-01)

- Parsed the FDT embedded inside the prebuilt kernel segment. Its root compatible is `mediatek,mt8168`; its `/chosen/bootargs` contains `androidboot.hardware=mt8168`.
- Parsed the separate FDT appended after the ramdisk. It is an overlay-style tree with `/fragment@.../__overlay__` nodes and board-specific entries including MT8168 audio, display panels, Novatek touchscreen, camera, charger and sensors. This is consistent with the intended recovery DTBO payload.
- This narrows the early-hardware-identity risk: the prebuilt kernel's embedded base FDT already carries the MT8168 boot argument. However, the run #16 Android boot header itself did not carry `androidboot.hardware=mt8168`, and the exact LK merge/override behavior between the kernel FDT bootargs and boot-image header command line has not been demonstrated.
- The explicit `BOARD_KERNEL_CMDLINE += "androidboot.hardware=mt8168"` addition is retained as a deterministic, redundant safeguard. The run #18 build must confirm that the header now contains it. Duplicate identical values are intentional; no conflicting value is introduced.
- This remains static FDT inspection, not proof that the bootloader selects/applies the expected base FDT and overlay at runtime.

- 2027-01-01: Confirmed the stock prebuilt kernel segment includes an MT8168 base FDT with the correct hardware bootarg, and the recovery image includes a separate MT8168-oriented overlay tree.


## Static audit — ADB recovery USB startup path (run #16 artifact, 2027-01-01)

- Confirmed the ramdisk contains `init.recovery.usb.rc` and the `/sbin/adbd` executable.
- The MT8168 init file mounts configfs, sets `sys.usb.configfs=1`, selects controller `11201000.usb`, and sets `sys.usb.config=adb`.
- The generic recovery USB init file starts adbd when `sys.usb.config=adb` and `sys.usb.configfs=1`; after FunctionFS reports ready, it links the ADB function and binds the UDC.
- `prop.default` also sets `persist.sys.usb.config=adb`. The default path therefore converges on ADB without requiring the user to switch USB mode.
- MTP-related init branches remain conditional in both USB init files, but the TWRP MTP implementation is excluded and the default configuration is ADB. No MTP cleanup was made because the same init files also implement the working ADB path.
- This is a source/ramdisk control-flow check only. It does not prove that the physical USB controller, cable, host driver or live ADB transport works on the tablet.

- 2027-01-01: ADB startup path traced through MT8168 configfs setup and the recovery USB property triggers.


## Static audit — VINTF manifest handoff to hwservicemanager (run #16 artifact, 2027-01-01)

- Confirmed the ramdisk contains `/vendor/manifest.xml`.
- The MT8168 init action creates the symlink `/system_root/system/manifest.xml -> /vendor/manifest.xml` using the init `symlink target linkpath` command form. The target file exists in the same ramdisk.
- The vendor manifest advertises Android Keymaster HIDL 3.0 (`IKeymasterDevice/default`) and Gatekeeper HIDL 1.0 (`IGatekeeper/default`), matching the two device-specific service declarations.
- This provides a coherent manifest path for hwservicemanager to read the device's HIDL declarations. It does not prove successful service registration or that all other inherited vendor manifest entries have implementations in recovery.
- The additional MediaTek `keymanage` and `keymaster_attestation` manifest entries remain unimplemented/unverified in the recovery tree and are not assumed necessary for ordinary FDE password processing.

- 2027-01-01: Confirmed the vendor VINTF manifest file and its init-created handoff symlink are present and target the expected Keymaster/Gatekeeper HIDL interfaces.


## Static audit — complete init import inventory (run #16 artifact, 2027-01-01)

- Enumerated every `import` directive in the extracted ramdisk's `.rc` files.
- All three imports from `init.recovery.vold_decrypt.rc` resolve to present files.
- In the main `init.rc`, the ldconfig, mksh, USB, generated recovery service, vold-decrypt and MT8168-specific imports all resolve to present ramdisk files.
- Exactly two main-init imports do not resolve: `/init.recovery.logd.rc` and `/init.recovery.nano.rc`. The corresponding files are absent from the actual image; nano is explicitly excluded by the device build configuration.
- Android 9 init continues parsing after an import read failure, so these are non-fatal, but they create avoidable boot-log noise. Planned cleanup: remove only those two stale import lines, retain all functional imports, and add an import-integrity assertion to the CI audit script. This cleanup will be rebuilt and checked after run #18 completes.

- 2027-01-01: Complete ramdisk import inventory confirmed two stale optional imports and no other unresolved import targets.


## Build-log warning review — run #16 (2027-01-01)

- Reviewed the completed run #16 build log rather than relying only on the green job conclusion.
- The recovery build completed successfully; no compiler error, linker undefined reference, failed Ninja target, or unresolved build dependency was found in the scanned log.
- Non-fatal warnings observed:
  - `BOARD_SEPOLICY_VERS` is not explicitly set, so the Android 9 build defaults it to the current platform policy version. No policy compilation failure occurred.
  - Duplicate build rules were reported for the generic charger `battery_fail.png` and `system/etc/mkshrc` targets. The build selected a final output and completed; these are not demonstrated recovery boot blockers.
  - The kernel is intentionally supplied as a prebuilt image, so no kernel compilation occurs in this workflow.
- No change was made for these warnings because none currently has evidence of a functional defect. Keep the exact runtime policy and charger UI behavior unverified.

- 2027-01-01: Run #16 build log reviewed; warnings classified as non-fatal, with no build errors found.

## Static audit — prebuilt DTBO table and selection metadata (2027-01-01)

- Inspected the committed `prebuilt/dtbo.img` directly at the current branch head.
- File size is 101,517 bytes. Its Android DT table header is structurally valid: magic `0xd7b7ab1e`, total size 101,517, header size 32, entry size 32, one entry, entries offset 32, page size 2048, version 0.
- The sole entry has FDT payload size 101,453 bytes at offset 64, entry ID 0, revision 0; the payload begins with the standard FDT magic `0xd00dfeed`.
- The payload strings include MT8168-related audio, display-panel, touchscreen, camera, charger and sensor compatibles, including `mediatek,auo_wuxga_incell_dsi`, `mediatek,kd_wuxga_incell_dsi` and `mediatek,cap_touch`.
- `BoardConfig.mk` selects the committed prebuilt kernel and DTBO, sets `androidboot.dtbo_idx=0`, and enables `BOARD_INCLUDE_RECOVERY_DTBO`. The DT table's only entry is ID 0, so the static index/entry metadata is internally consistent.
- The prebuilt kernel blob is 8,381,098 bytes and its embedded printable strings include `mediatek,mt8168` and `androidboot.hardware=mt8168`. The audit history records that the kernel segment hash matches the previously recorded stock kernel hash.
- This confirms the DTBO container structure and intended index, not that the tablet's bootloader applies it, that the panel/touch hardware is an exact match, or that this prebuilt DTBO is byte-identical to a separately dumped stock DTBO. Those claims remain unverified without a trusted stock DTBO reference and runtime evidence.
- No device-side operation or source/build configuration change was made during this inspection.

## Static audit — DTBO overlay fragment and symbol-fixup inventory (2027-01-01)

- Parsed the sole FDT payload in the committed DT table rather than relying only on printable strings.
- The FDT structure contains 37 overlay fragments, plus both `/__fixups__` and `/__local_fixups__` metadata.
- External fixups reference base-tree symbols such as `odm`, `pio`, `afe`, `adsp_pcm`, `i2c0`–`i2c3`, `touch`, `ssusb`, `mmc0` and PMIC regulator symbols. This is an overlay intended to be resolved against a compatible base FDT symbol table; the standalone DTBO alone cannot prove that all target symbols exist in the actual runtime base tree.
- The display overlay includes two alternative panel compatibles: `mediatek,auo_wuxga_incell_dsi` and `mediatek,kd_wuxga_incell_dsi`. The touch overlay includes `mediatek,cap_touch` and `novatek,NVT-ts` nodes. Their presence does not establish which panel or touch controller is fitted/enabled on this specific tablet.
- The FDT has a non-empty fixup inventory and the expected fragment structure. The table's single entry ID 0 agrees with the configured `androidboot.dtbo_idx=0`.
- Remaining gap: no trusted stock DTBO dump or live base-FDT symbol inventory is available in the current evidence set. Exact overlay-to-device matching and successful bootloader application remain unverified.

## Static audit — factory fstab exposure and init mount-path inventory (2027-01-01)

- The packaged `/fstab.mt8168` and `/etc/recovery.fstab` are identical (same Git blob) and contain a `/factory` ext4 entry with `wait,check,autoformat`.
- The separate `/etc/twrp.fstab` entry for `/factory` contains only `flags=display=factory`; it does not declare `wipeingui`, `formattable`, or an explicit format action.
- The main `init.rc` contains no `mount_all` command; its only occurrence of the word `factory` is a comment describing property loading after filesystem mounts. An inventory of all nine packaged recovery `.rc` files found no `mount_all` directive or explicit reference to `fstab.mt8168` / `recovery.fstab`.
- The Android 9 TeamWin `partition.cpp` source includes the TWRP fstab-line parser (`Process_Fstab_Line`), but the static source check does not establish every code path by which the packaged Android fstab might be consumed by init or recovery libraries.
- Disposition: the Android fstab's `autoformat` flag remains a configuration hazard worth resolving, but current evidence does **not** demonstrate that it is executed during recovery startup. Do not treat the GUI-only TWRP entry as proof that every other consumer ignores the Android fstab. No device test or partition operation is authorized by this audit.
- References: TeamWin Android 9 `partition.cpp`: https://github.com/TeamWin/android_bootable_recovery/blob/android-9.0/partition.cpp ; device `recovery.fstab` and `twrp.fstab` are tracked in this repository.

## Final disposition for the current safe audit scope (2027-01-01)

### What is validated
- CI run #19 built the current recovery source configuration successfully and passed the image/ramdisk audit. The image is exactly 16 MiB, matching (not smaller than) the reported recovery partition capacity.
- The audit script checks the boot image structure, expected init imports and service declarations, MT8168 boot properties, SELinux boot argument, ADB startup path, vendor VINTF handoff, Keymaster/Gatekeeper HIDL contexts, required vendor ELF components and recursive ordinary ELF dependency closure.
- Static DTBO container and overlay metadata have been parsed. This is a structural consistency check only.
- TeamWin's TWRP fstab selection and /factory GUI wipe flags have been traced. The separate Android fstab autoformat question is not proven to execute, and is deliberately left as a residual uncertainty.
- The two missing optional imports were removed from the source and the resulting source revision passed CI run #19.

### What is not validated
- The tablet has not booted this image. No live display, touch, USB, ADB, partition, TEE, Keymaster, Gatekeeper or decryption behavior has been observed.
- The bootloader remains reported as locked and secure. No non-writing boot route is established.
- Static DTBO external-symbol resolution against the embedded base FDT is complete (44/44). Runtime bootloader application and physical panel/touch selection remain unresolved; the Android fstab autoformat token has been removed and CI-guarded.
- A successful CI build is not evidence that this recovery image can be started on the tablet or that it can decrypt /data.

### Stop condition
The safe, source-and-build audit is complete to the extent supported by the current repository and CI evidence. The remaining items require evidence unavailable from static repository inspection or would require device-security changes / device-side operations outside this audit's scope. Do not describe the tablet as recovered, unlocked, rooted, or running TWRP. Do not treat the image artifact as ready to flash.

## Repository safety cleanup and factory-partition guard (2027-01-01)

### Factory partition configuration
- Removed the Android fs_mgr `autoformat` token from all three tracked fstab copies: `etc/fstab.mt8168`, `recovery/root/etc/recovery.fstab`, and `recovery/root/fstab.mt8168`. The `/factory` row remains present with its existing wait/check behavior; this change removes automatic formatting behavior without deleting the mount declaration.
- Added an explanatory comment beside the `/factory` row in each copy. The three files remain aligned.
- Added CI checks that require exactly one `/factory` row in the packaged Android-style fstab files, reject `autoformat`, and reject `wipeingui` / `formattable` flags in the TWRP `/factory` entry.
- The Android-fstab consumer path is still not fully traced. The destructive option is removed regardless, but runtime mount behavior is not claimed as tested.

### Workflow and patch cleanup
- The default `yoko` branch previously contained an old `build.yml` that patched TWRP to format and wipe `/data` automatically on boot/mount failure, and uploaded generated images to Releases. This was replaced at the default-branch workflow path with the maintained safe build workflow in `workflow_dispatch` mode only. The scheduled relay remains and dispatches the maintained build on `work/ctz-0101000-twrp-safety`.
- Removed obsolete workflow files `1.yml`, `2.yml`, `22.yml`, `4.yml`, `n.yml`, `test91.yml`, and `test99.yml` from both branch tips. They included unrelated image-signing/test-key workflows and redundant legacy build pipelines. The active maintained workflow is `build.yml`; the default-branch relay is `ctz-scheduled-build.yml`.
- Removed the unused legacy patch files from both branch tips. In particular, `patch/twrp.patch` contained boot-time `/data` format/wipe behavior. None of these patches is applied by the maintained build.

### Signing-key exposure
- Removed `keys/recovery.pem` and bundled test-key PEM files from both branch tips, and added `.gitignore` rules to prevent re-adding private PEM/key files and local build outputs.
- `keys/recovery.pem` was a PEM private-key structure in this public repository. Its deletion from branch tips does **not** remove it from Git history, forks, clones, caches or prior downloads. Treat it as publicly exposed and compromised; do not use it for signing or trust decisions.
- Added `SECURITY.md` documenting this exposure. No Git history rewrite was attempted because it would rewrite public refs and disrupt clones/forks; that would require a separate deliberate decision.

### Validation status
- The fstab/script cleanup is committed on the maintained work branch. CI run #42 (commit `9cf5cd725120f742eddf3f2896e27911dce8300e`) was queued at the time of this update. Until it completes successfully, the new guard is source-reviewed but not CI-validated.
- README now states that the image is not tablet-tested and is not ready to flash. No device operation was performed.
### Workflow supply-chain pinning
- Pinned the maintained build workflow's third-party and first-party actions to immutable commit SHAs: `actions/checkout` `3d3c42e5aac5ba805825da76410c181273ba90b1`, `actions/setup-java` `d1374f8ac74474200d16ef8ecee22c7ae7a51880`, `actions/upload-artifact` `cf430e030ddbb5b0abf93d22962f4752f3646cd9`, `rokibhasansagar/slimhub_actions` `c2a6e4317d3de2b623ac7395b05e9d2149e8289b`, and `pierotofy/set-swap-space` `fc79b3f67fa8a838184ce84a674ca12238d2c761`.
- The current maintained workflow has read-only repository permissions, produces a temporary artifact, and contains no device flashing or release-publication step. The default-branch relay has only the Actions permission needed to dispatch the maintained workflow.
- Remaining reproducibility caveat: Android manifest branch `twrp-9.0` and the downloaded Google repo launcher are not pinned by digest in the workflow. The exact synced manifest is saved as a CI artifact for each successful run.
## Cross-check against the original public device-tree repository (2027-01-01)

- The original repository named in the README now resolves to `Hiiragi-Miu/android_device_sts-tottori_a05ba`. Its `prebuilt/kernel` and `prebuilt/dtbo.img` Git blobs are different from the current maintained branch's files.
- The original tree's kernel history labels its May 2024 prebuilt as a self-built kernel. The current tree's kernel and DTBO were uploaded in May 2026. Therefore, the original tree is useful as historical device-tree context, but its binaries are not a trusted stock reference for the current prebuilt files.
- The earlier recorded byte-level comparison between the current kernel segment and the separately recorded stock-kernel hash remains a distinct evidence item. It does not establish the provenance or exact stock identity of the current DTBO.
- The original `BoardConfig.mk` included a future-dated `2099-12-31` security patch value, AVB vbmeta flags `3`, and an AOSP test-key recovery signing path. The maintained branch does not carry those settings: its platform/vendor patch level is `2021-11-05`, the test-key path and flags are absent, and bundled signing-key files have been removed from branch tips.
- The original TWRP-style `recovery.fstab` exposed `/factory` only as a display entry; the newer Android-style fstab copies in the current tree had an `autoformat` token. That token has now been removed from the maintained recovery fstab copies and is guarded by the image audit.
- This comparison is repository-to-repository evidence only. Neither repository's DTBO is thereby proven identical to the tablet's live stock DTBO or its runtime base FDT.
## Recovery property-file inclusion and MTK crypto-library string check (run #19 artifact)

- `BoardConfig.mk` includes `system.prop` through `TARGET_SYSTEM_PROP`; `TARGET_VENDOR_PROP` remains commented out. Accordingly, the run #19 ramdisk contains the MTK recovery properties in `prop.default`, including `ro.boot.hardware=mt8168`, `ro.board.platform=mt8168`, `ro.mediatek.chip_ver=S01`, `ro.mediatek.platform=MT8168`, and security patch `2021-11-05`. The separate repository `vendor.prop` is not packaged in the recovery ramdisk.
- Inspected printable strings in the packaged `keystore.mt8168.so`, `gatekeeper.mt8168.so`, `libtz_uree.so`, and `libkeymaster3device.so`. The scan found UREE/TrustZone interfaces and normal build-property strings, but no literal references to `ro.vendor.mtk_in_house_tee_support` or `ro.mtk_key_manager_support`.
- This is a bounded static strings check, not proof that no indirect or dynamically constructed property dependency exists. No property-file change was justified from this evidence; TEE/HAL runtime behavior remains unverified.
## Version-adjacent MT8168 kernel-source cross-check (GPL release 01.03.000)

- Found the public TAB-A05-BA1 GPL/LGPL source repository `s1204IT/CTZ_GPL_LGPL_Src`. Its README identifies OS build 01.03.000, so it is not the exact 01.01.000 source release used by this tablet, but its kernel Makefile reports Linux 4.14.87, matching the kernel version previously observed on the target.
- Its `a05ba_defconfig` sets `CONFIG_MTK_IN_HOUSE_TEE_SUPPORT=y`; `drivers/misc/mediatek/Makefile` builds `mtee/` when that option is enabled. The MTEE driver source defines the device class name `trustzone` and calls `class_create()` / `device_create()` for it. This provides version-adjacent source support for the recovery's `/dev/trustzone` ueventd rule.
- The same source's `mtee/tz_mem.c` has `MTEE_TZMEM_ENABLE` commented out around the optional TZMEM block-device implementation. This supports the earlier distinction that `/dev/tzmem` may not be created by this MTEE path. The packaged Keymaster and Gatekeeper modules do not import `UREE_ReleaseTzmem` or `UREE_AppendTzmem`; their observed UREE imports are session/shared-memory and TEE-call operations. Thus `/dev/tzmem` is not established as a normal FDE prerequisite.
- The `a05ba_defconfig` selects both `auo_wuxga_incell_dsi` and `kd_wuxga_incell_dsi` in `CONFIG_CUSTOM_KERNEL_LCM`. The `a05ba.dts` overlay describes both panel compatibles and both touch alternatives (`mediatek,cap_touch` at I2C3 address 0x38 and `novatek,NVT-ts` at address 0x62), consistent with the alternatives found in the current DTBO.
- Caution: this adjacent-release `a05ba.dts` sets `&touch` `tpd-resolution = <1920 1080>`, whereas the target tablet's recorded display specification is 1920×1200. Do not copy this touch geometry into the current tree or treat the 01.03.000 source as proof of the 01.01.000 panel/touch selection.
- This source does not resolve the current DTBO's entire external symbol set or prove that the 01.01.000 bootloader uses this exact base FDT. Runtime TEE, display, touch and `/data` decryption remain untested.
- References: `https://github.com/s1204IT/CTZ_GPL_LGPL_Src` (`README.txt`, `kernel-4.14/Makefile`, `arch/arm64/configs/a05ba_defconfig`, `drivers/misc/mediatek/Makefile`, `drivers/misc/mediatek/mtee/tz_mod.c`, `drivers/misc/mediatek/mtee/tz_mem.c`, `arch/arm64/boot/dts/mediatek/a05ba.dts`).
- Additional limitation from the same driver: `tz_client_init()` calls `KREE_InitTZ()` and logs/warns on failure, but proceeds to create the `trustzone` class/device node afterward. Therefore, a visible `/dev/trustzone` node alone would not prove that the secure-world session initialized or that Keymaster/Gatekeeper requests succeed.
## Direct inspection of the prebuilt kernel segment in CI artifact run #19

- Extracted the kernel segment from the run #19 `recovery.img`. The segment is gzip-compressed; decompression yields an ARM64 Linux `Image` whose embedded version string is `Linux version 4.14.87+` (build timestamp shown in the binary: 2022-12-08).
- The decompressed kernel contains the strings `[MTEE_MOD]`, `trustzone`, `mtk_tz`, and `tz_client_init: TZ Failed %d`. Together with the version-adjacent GPL source's `class_create(..., "trustzone")` / `device_create(..., "trustzone")` implementation, this is strong static evidence that the exact prebuilt kernel contains the MediaTek MTEE driver and is expected to expose `/dev/trustzone` when the driver initializes.
- No `tzmem` string was found in the decompressed kernel. This agrees with the adjacent 01.03.000 source's disabled `MTEE_TZMEM_ENABLE` block-device implementation, but a strings scan cannot prove the absence of every possible alternate node provider.
- The kernel segment hash still matches the separately recorded stock-kernel hash from prior device inspection. This is artifact-level static evidence only: no live `/dev/trustzone` node, successful `KREE_InitTZ()`, secure-world response, HIDL registration, or FDE decryption has been observed.
## Exact base-FDT / recovery-DTBO fixup resolution (run #19 artifact)

- Parsed both FDT payloads directly from the run #19 `recovery.img`: the base FDT appended to the gzip-compressed kernel segment and the recovery DTBO payload appended after the ramdisk.
- The embedded base FDT has 186 entries in `/__symbols__`. The recovery DTBO has 44 external entries in `/__fixups__`.
- **All 44 of 44 external fixup symbols resolve** against the embedded base FDT symbol table; the missing-symbol set is empty. This includes `odm`, `pio`, `afe`, `adsp_pcm`, `i2c0`–`i2c3`, `touch`, `ssusb`, `mmc0`/`mmc1`, `u2port0`, `u3phy0`, UART labels, and all referenced PMIC regulator labels.
- The overlay's display nodes use `mediatek,auo_wuxga_incell_dsi` and `mediatek,kd_wuxga_incell_dsi`; its I2C3 touch nodes use `mediatek,cap_touch` and `novatek,NVT-ts`. The overlay's relevant target fragments and fixups are structurally resolvable against this exact embedded base FDT.
- This closes the earlier *static symbol-resolution* gap for the current kernel+DTBO pair. It still does not prove the bootloader applies the overlay at boot, which panel/touch variant is physically fitted, or that display/touch drivers work at runtime.
### Automated DTBO guard
- Extended `scripts/audit_recovery_image.py` to extract the base FDT appended to the gzip kernel, locate the recovery DTBO FDT after the ramdisk, parse both FDT structures, require every external overlay fixup to resolve against `/__symbols__`, require the four expected panel/touch compatibles, and require `androidboot.dtbo_idx=0`.
- CI run #45 succeeded and executed this parser against the rebuilt image. The automated guard is now CI-validated: the generated image passed the base-FDT/DTBO fixup resolution check (44/44), the expected panel/touch compatible checks, and the `androidboot.dtbo_idx=0` check. Runtime application and physical hardware selection remain unverified.
### Default-branch BoardConfig alignment
- The default `yoko` branch had an additional `androidboot.vbmeta.device_state=unlocked` kernel command-line property that was absent from the maintained work branch. Replaced the default-branch `BoardConfig.mk` with the maintained configuration, removing that false unlocked-state declaration and aligning the hardware identity, security patch level and MTP exclusion settings. No bootloader state was changed; the tablet remains reported as locked.

## Read-only comparison with the physical Android installation (2027-01-01)

The tablet was connected over ADB in its normal Android 9 session and reported the following properties:

- Model/device: `TAB-A05-BA1`; fingerprint `Panasonic/TAB-A05-BA1/TAB-A05-BA1:9/01.01.000/01.01.000:user/release-keys`.
- Android release: `9`; security patch: `2021-11-05`.
- Boot state properties: `ro.boot.flash.locked=1`, `ro.boot.verifiedbootstate=green`, `ro.boot.vbmeta.device_state=locked`.
- Crypto properties: `ro.crypto.state=encrypted`, `ro.crypto.type=block`.
- ADB shell identity: `uid=2000(shell)`; no root access was observed.
- By-name links resolve `boot` to `mmcblk0p14`, `recovery` to `mmcblk0p15`, `dtbo` to `mmcblk0p18`, and `userdata` to `mmcblk0p32`, matching the partition map already used for static work.
- `/proc/mounts` showed `/data` mounted as ext4 on `/dev/block/dm-2` with read/write mount options, while `/vendor` was mounted read-only on `/dev/block/dm-1`. This confirms Android has brought up its encrypted data mapping in the normal OS; it does not establish that a separate recovery environment can decrypt it.
- `fastboot devices -l` returned no device while Android was running. This is expected for the current ADB session and does not test fastboot-mode enumeration.

Partition-size reads through the attempted `/sys/class/block/.../size` paths returned no values (errors had been suppressed in that command), and reading `/proc/partitions` as the ADB shell was explicitly denied. Therefore, no new raw partition byte counts are claimed from this session. The existing recovery-partition capacity remains based on the earlier established 16 MiB partition evidence.

These observations are read-only Android-side evidence only. No bootloader state was changed and no partition write, recovery boot, wipe, format, or root operation was performed.

### Android-side `/data` capacity observation

- A later read-only ADB check ran `df -h /data` successfully. Android reported `/dev/block/dm-2` mounted at `/data`, total displayed size approximately 11G, used approximately 140M, and available approximately 11G (2% used).
- Attempts to read per-partition sysfs `size` values for `mmcblk0p14`, `mmcblk0p15`, `mmcblk0p18`, and `mmcblk0p32` were denied by Android's shell permissions. This is an access-control result, not evidence that those block devices are absent.
- The `df` figure describes the mounted encrypted userdata filesystem, not the raw recovery partition. It does not change the separately established 16 MiB recovery-partition capacity or the exact-16-MiB image-size warning.


## Additional real-device input and framebuffer observations — 2027-01-01

A second read-only ADB collection inspected the stock IDC files and framebuffer sysfs path.

### Input configuration files

- `/system/usr/idc/NVTCapacitiveTouchScreen.idc` exists and contains:
  - `touch.deviceType = touchScreen`
  - `touch.orientationAware = 1`
  - `touch.size.calibration = none`
  - `touch.orientation.calibration = none`
- `/system/usr/idc/NVTCapacitivePen.idc` exists and contains the same four settings.
- These IDC files are minimal Android InputReader configuration. They do not identify the physical LCD panel or the exact Novatek controller model.

### Framebuffer sysfs path

- `/sys/class/graphics/fb0/device` is a symlink to `../../../soc:mtkfb@0`.
- This ties the stock framebuffer device to the MediaTek `mtkfb` platform device.
- The following attributes were not readable through the current ADB shell context: `/sys/class/graphics/fb0/name`, `modes`, `virtual_size`, and `device/uevent`. The command tested readability before attempting to read them. This is a permission/visibility limitation; it does not establish that the attributes or panel information do not exist.

### Updated evidence assessment

- Display geometry/refresh rate: runtime-observed (1920 × 1200, approximately 60 Hz).
- Touchscreen and pen identities/axes: runtime-observed (NVT input devices).
- Stock framebuffer platform association: runtime-observed (`soc:mtkfb@0`).
- Exact physical LCD module / AUO-versus-KD selection: still unresolved.
- Recovery display, touchscreen and pen operation: still untested.

Do not infer the exact panel variant from the `mtkfb` symlink or the generic IDC contents. Preserve both panel candidates until stronger, build-matched evidence identifies the selected module.


## Recovery display/input configuration correction — 2027-01-01

A comparison of the live Android properties, the current build configuration, and the public TAB-A05-BA1 device-tree baseline found three configuration discrepancies.

- Stock Android reports `ro.sf.lcd_density=240`; the prior recovery BoardConfig used `TARGET_SCREEN_DENSITY := 213`. The maintained branch now uses 240.
- SurfaceFlinger identifies the GPU as `Mali-G52 MC1`; the prior BoardConfig said `Mali-G52 MP1`. The maintained branch now uses the runtime-observed MC1 label.
- The prior BoardConfig used `RECOVERY_TOUCHSCREEN_SWAP_Y` and `RECOVERY_TOUCHSCREEN_FLIP_XY`. These do not match the commonly documented TWRP touch-transform variables. The maintained branch now uses `RECOVERY_TOUCHSCREEN_SWAP_XY` and `RECOVERY_TOUCHSCREEN_FLIP_Y`, matching the public TAB-A05-BA1 device-tree baseline.

The change is committed as `635c7ce433678c7917b26191b835c7604564a9ad`. GitHub Actions run #48 was queued for this commit when recorded.

These are configuration corrections supported by the stock runtime output and the public device-tree baseline. The build result is still pending, and none of these changes has been runtime-validated inside TWRP. In particular, the selected transform has not yet been tested with recovery input events; do not report touch operation as confirmed.



## CI build #48 — CTZ configuration build (2027-01-01)

- Workflow run: [#48](https://github.com/kitunetteiiyone-hub/TAB-A05-BA1-Next-TWRP/actions/runs/53126917352)
- Config/device-tree commit: `635c7ce433678c7917b26191b835c7604564a9ad`
- Workflow build job: completed successfully; all 17 job steps succeeded.
- End-to-end observed duration: approximately 19 minutes 50 seconds; `mka recoveryimage` step: approximately 13 minutes 10 seconds.
- `recovery.img`: 16,777,216 bytes (exactly the 16 MiB recovery partition limit).
- `recovery.img` SHA-256: `3b52cedd92d5d88145b47a17c866b20e4826bfd4af59ac9bffba6f8d5477bcc1`.
- Artifact: `CTZ-TWRP-recovery-635c7ce433678c7917b26191b835c7604564a9ad`; artifact ID `18396868019`; ZIP size 16,677,284 bytes.
- Artifact ZIP SHA-256: `0825c0ffafeb84fec62878f136b6d4bc4715deb7564619d0d6be3372106557f0`.
- Artifact expiry: 2027-01-15 11:00:23 UTC.
- Audit output: 507 ramdisk entries, 85 recursive ELF objects; MTK HAL closure, HIDL/VINTF, init imports, ADB path, TrustZone rule and boot properties present; `/factory` is not autoformatted and is not wipeable/formattable in the TWRP fstab; all 44 DTBO external fixups resolve against 186 base symbols.
- Interpretation: this is another successful reproducible CI build and static audit. It does not establish that the image boots on the tablet or that any hardware/TEE/decryption function works at runtime.


## Read-only device checkpoint after Benesse app removal (2027-01-02)

A subsequent normal-Android ADB session confirmed the following without changing partition or boot state:

- `adb shell id` reported `uid=2000(shell)` and SELinux context `u:r:shell:s0`; no root identity was obtained.
- Boot properties were `ro.boot.flash.locked=1`, `ro.boot.verifiedbootstate=green`, and `ro.boot.vbmeta.device_state=locked`.
- `ro.build.system_root_image=true`.
- The exposed by-name partition map includes `system -> /dev/block/mmcblk0p28`, `vendor -> /dev/block/mmcblk0p29`, `recovery -> /dev/block/mmcblk0p15`, and `userdata -> /dev/block/mmcblk0p32`. No separate `product` by-name entry appeared in either `/dev/block/by-name` or `/dev/block/platform/bootdevice/by-name`.
- The filtered `/proc/mounts` output showed `/vendor` mounted read-only from `/dev/block/dm-1`. The command filtered for exact mountpoints `/system`, `/system_root`, `/product`, and `/vendor`; because the root mount `/` was not included in that filter, the output does **not** establish the full system-as-root mount topology. A complete unfiltered mount table and `df`/canonical-path inspection are still needed before describing where `/system/product` is mounted.
- The user-0 package query showed `com.rosan.dhizuku`, `com.android.launcher3`, and `com.saradabar.cpadcustomizetool`; no `jp.co.benesse.*` package appeared. `com.panasonic.sanyo.ts.touchpanelfwupdate` remains and is a Panasonic package, not classified as Benesse.
- Dhizuku remains Device Owner for user 0. The default HOME resolver remains `com.android.launcher3/.Launcher`.
- The DchaService APK still exists at `/system/product/priv-app/DchaService/DchaService.apk` (78,327 bytes), even though it has been removed for user 0.

These observations confirm the normal Android-side package state and security properties only. They do not establish a writable system/product mount, root access, a bootloader-unlock route, a safe temporary recovery boot path, or permission to write any partition. Do not attempt recovery flashing or system/product modification based on this checkpoint.


## Complete read-only mount topology checkpoint (2027-01-02)

A complete, unfiltered `/proc/mounts` inspection and path/capacity checks were performed in the normal Android session. No mount, remount, write, package mutation, or partition operation was performed by these commands.

### Confirmed layout

- The root filesystem is mounted as `/dev/root` at `/`, filesystem type `ext4`, with mount option `ro`.
- `df -h / /system /system/product` reports the same filesystem device (`/dev/root`), the same displayed capacity (1.2G), and the same usage figures for all three paths. This confirms that `/system` and `/system/product` are directories inside the root filesystem, not separate mounted filesystems.
- `readlink -f` returned `/system`, `/system/product`, and `/system/product/priv-app` unchanged. These paths are not symlink redirects in the observed namespace.
- `/vendor` is a separate `ext4` filesystem on `/dev/block/dm-1`, mounted `ro`; `df` reports 381M total, 273M used, approximately 100M available.
- `/system/product/priv-app/DchaService/DchaService.apk` remains present, 78,327 bytes.
- The filename search for `*benesse*.apk` returned no matches. This is only a filename-based result and does **not** prove no Benesse package APK remains: for example, the known DchaService APK has no "benesse" substring in its filename.
- The mount table also shows Android itself has `/factory` mounted read-write at the time of observation. This was not initiated by the investigation. Do not manually mount, remount, wipe, format, or otherwise test `/factory`.

### Interpretation and remaining uncertainty

- Together with `ro.build.system_root_image=true`, the root-at-`/` layout is consistent with system-as-root. `/system/product` resides inside the root filesystem, and there is no separate product mount in the observed mount table.
- The underlying block-device / device-mapper chain behind `/dev/root` has **not** yet been identified. The by-name `system` link previously resolved to `/dev/block/mmcblk0p28`, but the evidence collected so far does not prove whether `/dev/root` directly aliases that partition or is backed by a dm-verity mapping. Do not equate the two until the device-mapper slave mapping is inspected.
- The root filesystem is mounted read-only and the ADB shell remains UID 2000 with no root. There is no demonstrated route to modify the filesystem from the current session.
- The absence of a separate product mount means physical deletion of product APKs, if ever technically possible, would be a modification of the system-root image/filesystem rather than a standalone product partition operation. No modification is proposed or authorized at this stage.

### Next read-only evidence

- Resolve `/dev/root` with `ls -l` and `readlink -f`.
- Inspect the names and slave devices of any `/dev/block/dm-*` mappings, especially the mapping backing `/`.
- Inspect `/proc/cmdline` and relevant read-only block sysfs metadata, if accessible.
- Use Package Manager's `pm list packages -u -f` output to enumerate packages known to the system even when removed for user 0, and match their APK paths. A separate APK-directory inventory can supplement this.
- Preserve the current locked/green state, Dhizuku Device Owner, Launcher3 default HOME, and all existing backups. No boot/recovery/system/data/vbmeta writes.


## Read-only residual Benesse APK inventory and root-device inspection (2027-01-02)

A subsequent ADB read-only inspection used `pm list packages -u -f` and listed APK files below the stock system app directories.

### Benesse packages still represented by system APKs

The package manager reported these five packages and their system APK paths, even though they had been uninstalled for user 0:

- `jp.co.benesse.dcha.setupwizard` — `/system/product/app/DchaSetupWizard/DchaSetupWizard.apk`
- `jp.co.benesse.touch.sbox` — `/system/product/app/TouchSbox/TouchSbox.apk`
- `jp.co.benesse.dcha.systemsettings` — `/system/product/priv-app/DchaSystemSettings/DchaSystemSettings.apk`
- `jp.co.benesse.dcha.databox` — `/system/product/app/DchaDataBox/DchaDataBox.apk`
- `jp.co.benesse.dcha.dchaservice` — `/system/product/priv-app/DchaService/DchaService.apk`

The APK inventory under `/system/app`, `/system/priv-app`, `/system/product/app`, and `/system/product/priv-app` found these five Benesse APK paths and no additional Benesse-named APK among the displayed files. `jp.co.benesse.touch.setuplogin` was not present in the package query; its earlier APK was in `/data/app`, so its absence from these system directories is consistent with the earlier removal. This inventory is bounded to the queried package names and directories; it is not a proof that no Benesse-related component exists elsewhere under a different package name.

### Root block-device inspection: incomplete

- The attempted command `adb shell ls -l /dev/root /dev/block/dm-*` was stopped by the Mac's local zsh with `no matches found` before the intended remote wildcard could be evaluated. It yielded no device-side evidence.
- `readlink -f /dev/root` returned `/dev/root`. This only indicates it did not resolve through a symlink; it does not identify the underlying block-device mapping.
- The remote `/sys/block/dm-*/dm/name` and slave-device wildcard loops found no matching paths in that invocation. The sysfs block layout still needs direct directory enumeration.
- Reading `/proc/cmdline` as the ADB shell was denied (`Permission denied`). No permission bypass was attempted.

### Interpretation

The system-side app inventory now establishes that five Benesse system APKs remain under the root filesystem's `/system/product` directory. They are not a separate product partition: the previous complete mount table and `df` evidence showed `/`, `/system`, and `/system/product` all on the same read-only `/dev/root` ext4 filesystem. This advances the physical-removal inventory but does not make physical removal possible from the current shell session.

The tablet remains reported with bootloader locked, verified boot green, and ADB UID 2000. No root access, writable root filesystem, unlocked boot path, or verified safe recovery boot path has been established. No file or partition was modified.

### Next read-only step

Enumerate `/dev/root`, `/dev/block`, `/sys/block`, `/sys/class/block`, and `/sys/dev/block` with the remote wildcard quoted inside the complete `adb shell '...'` argument so that Mac zsh cannot expand it. Capture device-node major/minor and match it to sysfs block-device links. Do not write to, remount, or alter any block device.


## Device-mapper sysfs enumeration checkpoint (2027-01-02)

A read-only ADB command enumerated the visible block and sysfs paths.

- Block nodes `/dev/block/dm-0`, `dm-1`, and `dm-2` exist with major/minor numbers 253:0, 253:1, and 253:2 respectively.
- `/sys/dev/block/253:0`, `253:1`, and `253:2` resolve to the virtual block devices dm-0, dm-1, and dm-2.
- The previously observed mount table identifies dm-1 as `/vendor` and dm-2 as `/data`. dm-0 is therefore a plausible candidate for the root filesystem mapping, but no direct mount-table association between dm-0 and `/` has yet been demonstrated.
- `/dev/root` does not exist as a device node in the inspected `/dev` namespace, although `/proc/mounts` and `df` identify the root filesystem source label as `/dev/root`. Treat that label as the filesystem's reported source string, not proof of a corresponding node.
- The first sysfs enumeration did not expose readable `dev`, `uevent`, `dm/name`, or `slaves` contents through its conditional checks. The actual sysfs directories and permissions need direct inspection.
- The Mac-side zsh wildcard issue was avoided by quoting the full remote shell command. No partition or filesystem writes were performed.

### Next read-only inspection

Inspect the direct sysfs target directories for dm-0/dm-1/dm-2, including their `dev`, `uevent`, `dm/name`, `dm/uuid`, and `slaves` entries; inspect the corresponding `/sys/dev/block/253:x` targets and block-node metadata. If device-mapper slave data remains unavailable, retain dm-0 as an unconfirmed root candidate rather than infer a physical backing partition. Continue to preserve the locked/green boot state and do not remount or write any filesystem.


## Device-mapper sysfs access restriction checkpoint (2027-01-02)

A second read-only inspection attempted to inspect the concrete sysfs directories for `dm-0`, `dm-1`, and `dm-2`.

- `/sys/dev/block/253:0`, `253:1`, and `253:2` resolve to `/sys/devices/virtual/block/dm-0`, `dm-1`, and `dm-2`, respectively.
- Direct `ls -la` of each `/sys/devices/virtual/block/dm-N` returned `Permission denied` for the ADB shell. As a result, the attempted `dev`, `uevent`, `dm/name`, `dm/uuid`, and `slaves` reads were not available. This is an observed access-control boundary, not evidence that those sysfs entries are absent.
- `/dev/block/by-name/system` resolves to `/dev/block/mmcblk0p28`.
- The root filesystem still appears in `/proc/mounts` and `df` with source label `/dev/root`, while no `/dev/root` device node exists in the inspected namespace. The root mount's major/minor has not yet been collected from `/proc/self/mountinfo` or `stat`.
- dm-0 remains a plausible root-mapping candidate because dm-1 and dm-2 are already accounted for by `/vendor` and `/data`, but this is not proven. No backing-device relationship between dm-0 and `mmcblk0p28` is claimed.

### Next read-only fallback

Use `/proc/self/mountinfo` to obtain the major:minor pair for the root mount and compare it with 253:0, then use `stat` on `/`, `/system`, `/system/product`, `/vendor`, and `/data` as an independent cross-check. This may establish which visible device-mapper node backs the root mount even though sysfs internals are restricted. If it does, the lower-level dm slave mapping remains unresolved unless another permitted read-only source exposes it.

No privilege escalation, permission bypass, remount, or block-device operation was attempted.


## Root mount device-number confirmation (2027-01-02)

A read-only `/proc/self/mountinfo` and `stat` inspection established the root mount's device-mapper identity.

- The root mount row in `/proc/self/mountinfo` reports major:minor `253:0`, filesystem type `ext4`, source label `/dev/root`, and mount option `ro`.
- The `/vendor` mount row reports `253:1`; the `/data` mount row reports `253:2`.
- `stat -c "device=%d hex=%D"` reported `fd00` for `/`, `/system`, and `/system/product`; `fd01` for `/vendor`; and `fd02` for `/data`. These values correspond to major/minor 253:0, 253:1, and 253:2 respectively.
- This confirms that `/`, `/system`, and `/system/product` share the `dm-0` filesystem; `/vendor` is on `dm-1`; and `/data` is on `dm-2`.
- Combined with the prior result that `/system/product` is not a separate mount, the five remaining Benesse system APKs are on the read-only root filesystem represented by `dm-0`.
- The underlying slave device(s) of `dm-0` remain unknown because direct sysfs inspection of `/sys/devices/virtual/block/dm-0` is denied to the ADB shell. The known by-name `system` link targets `/dev/block/mmcblk0p28`, but no direct evidence yet proves whether dm-0 maps that partition directly or through a verified/verity device-mapper target.
- No filesystem, partition, or boot state was modified.

### Next scope

The root mount is now identified as dm-0, so do not repeat mountinfo/stat checks unless new evidence contradicts them. Further read-only work should focus on (a) available non-privileged properties or logs that identify the dm-0 target and its relationship to the system partition, and (b) mapping Benesse package components/dependencies to establish what the general Android environment still needs. Do not attempt to inspect inaccessible sysfs paths by changing permissions or bypassing the shell security boundary.


## Root mountinfo and stat cross-check (2027-01-02)

A further read-only check used `/proc/self/mountinfo` and `stat`.

- The root mount entry is mount ID 15, parent ID 0, major:minor `253:0`, root `/`, mountpoint `/`, filesystem `ext4`, source label `/dev/root`, and read-only.
- The vendor mount entry is major:minor `253:1`, filesystem `ext4`, source `/dev/block/dm-1`, read-only.
- The data mount entry is major:minor `253:2`, filesystem `ext4`, source `/dev/block/dm-2`, read-write.
- `stat` reported device number decimal 64768 / hex `fd00` for `/`, `/system`, and `/system/product`; decimal 64769 / hex `fd01` for `/vendor`; and decimal 64770 / hex `fd02` for `/data`. These correspond exactly to major:minor 253:0, 253:1, and 253:2.
- This independently confirms that the root filesystem is mounted from dm-0, vendor from dm-1, and data from dm-2. The five inventoried Benesse APKs in `/system/product` are on dm-0.
- The lower-level device-mapper target type and backing block device for dm-0 are still unknown: sysfs internals are inaccessible to the current ADB shell. The system by-name entry resolves to `/dev/block/mmcblk0p28`, but that alone does not prove the dm-0 backing relationship.
- No device state was changed.

### Next investigation

Cross-check read-only boot properties related to AVB/verity and locate stock fstab files under the visible `/vendor/etc` and `/system/etc` trees. This may show whether the system partition is configured for dm-verity/AVB and how Android expects it to be mounted. Preserve the distinction between configuration evidence and direct runtime mapping evidence; no remount or block-device access is required.


## AVB state and recovery-only fstab interpretation (2027-01-02)

The normal Android session reported these read-only boot properties:

- `ro.boot.avb_version=1.1`
- `ro.boot.vbmeta.avb_version=1.1`
- `ro.boot.vbmeta.device_state=locked`
- `ro.boot.vbmeta.digest=c799897fb0275983156e1334c9c2372f0fab7e476eac9911bbec55c1a4fe9b84`
- `ro.boot.vbmeta.hash_alg=sha256`
- `ro.boot.vbmeta.invalidate_on_error=yes`
- `ro.boot.vbmeta.size=6208`
- `ro.boot.verifiedbootstate=green`
- `ro.boot.veritymode=enforcing`
- `ro.build.system_root_image=true`

The stock `/vendor/etc/fstab.mt8168` contains:
`/dev/block/platform/bootdevice/by-name/system / ext4 ro wait,recoveryonly`
and a vendor entry also marked `recoveryonly`. Neither entry has an explicit `verify` or `avb` flag.

### Important fstab qualification from Android 9 source

The Android 9 AOSP `fs_mgr_mount_all()` implementation explicitly skips entries carrying `MF_RECOVERYONLY` during normal `mount_all` processing. The `recoveryonly` flag is parsed as a distinct fs_mgr flag. Therefore, the system-to-root line in this particular vendor fstab must **not** be treated as proof of how the normal Android boot mounted the live root filesystem. It is a recovery-only fstab entry in the normal mount_all path; the actual Android root mount path must be established from the relevant boot/init configuration or bootloader/kernel path.
- Android 9 flag parsing: https://android.googlesource.com/platform/system/core/+/android-9.0.0_r12/fs_mgr/fs_mgr_fstab.cpp
- Android fs_mgr mount_all skip for MF_RECOVERYONLY: https://android.googlesource.com/platform/system/core/+/429502d4da13efc904c23e820280e18bc3897e8e/fs_mgr/fs_mgr.c

### Interpretation

- AVB-related properties, locked device state, and green verified-boot state are directly observed. `veritymode=enforcing` is also directly observed.
- AOSP documentation describes AVB as the Verified Boot implementation for Android 8.0+ and dm-verity as the mechanism that can continuously verify large filesystem partitions. These facts make verified system storage a material constraint, but the current evidence does not reveal dm-0's target type or its underlying slave device.
- The root mount is confirmed as dm-0 (major:minor 253:0) by mountinfo/stat. The system by-name link resolves to mmcblk0p28. Their exact backing relationship is still unproven because dm sysfs internals are inaccessible to ADB shell.
- Do not infer from the recovery-only fstab line that normal Android uses fs_mgr's `avb` or `verify` fstab flag for this root mount. Do not modify or remount the system filesystem.

AOSP background references:
- https://source.android.com/docs/security/features/verifiedboot
- https://source.android.com/docs/security/features/verifiedboot/avb
- https://source.android.com/docs/security/features/verifiedboot/dm-verity

### Next read-only inspection

Inspect the live root's accessible `/init.rc`, any `/init.mt8168.rc` or root-level fstab candidates, plus read-only init/boot properties that might identify an early root mount source. Specifically distinguish a bootloader/kernel-provided system-as-root mount from a recovery fstab entry. No bootloader, vbmeta, boot, system, or data changes.

## Live init-file and fstab search checkpoint (2027-01-02)

A read-only search of the running Android filesystem produced these observations:

- The queried top-level paths `/init`, `/init.rc`, `/init.mt8168.rc`, `/init.hardware.rc`, and `/first_stage_ramdisk` were not reported by the shell check. This does not establish that the primary init configuration is absent: the Android 9 system-as-root layout may use `/system/etc/init/hw/init.rc`, which was not included in that top-level path check.
- The only regular file named `fstab*` found by the bounded search under `/` was `/vendor/etc/fstab.mt8168`.
- The inspected vendor init files include `/vendor/etc/init/hw/init.mt8168.rc`, `meta_init.rc`, `factory_init.rc`, and `multi_init.rc`.
- Grep output from `init.mt8168.rc` showed a commented-out legacy mount line at line 62: `# mount ext4 /dev/block/platform/bootdevice/by-name/system /system ro wait`; and an active `mount_all /vendor/etc/fstab.mt8168 ${ro.vendor.rc}multi_init.rc` at line 89.
- Grep also showed separate `mount_all /vendor/etc/fstab.mt8168 ...` calls in `meta_init.rc` and `factory_init.rc`. Their active selection and action triggers have not yet been established.
- The property-filter result did not include `ro.vendor.rc`, `ro.hardware`, `ro.boot.init_rc`, or `ro.boot.fstab_suffix`; these properties were not directly queried by name and may be empty or simply absent from the filter output.
- The stock fstab's system and vendor entries are both marked `recoveryonly`. Android 9 fs_mgr source skips `MF_RECOVERYONLY` entries during normal `fs_mgr_mount_all()`, and the Android 9 init README documents the first-stage mount path as a distinct mechanism. Thus the live root/vendor mounts should not be attributed to the ordinary second-stage `mount_all` call based solely on this vendor fstab.

### Android 9 source cross-check

- Android 9 init documentation says devices using first-stage mounting load system/vendor/odm init directories after the primary init config; legacy devices instead import `/init.${ro.hardware}.rc` and load init directories during `mount_all`. The `mount_all` command can also specify explicit rc import paths.
  Reference: https://android.googlesource.com/platform/system/core/+/android-9.0.0_r48/init/
- Android 9 `init_first_stage.cpp` reads the fstab from the device tree via `fs_mgr_read_fstab_dt()`, mounts those entries in first stage, and contains separate VBoot 1 and VBoot 2 paths. The VBoot 2 path reads device-tree vbmeta partition metadata and uses AVB setup when the fstab entry is marked AVB.
  Reference: https://android.googlesource.com/platform/system/core/+/android-9.0.0_r48/init/init_first_stage.cpp
- Android fs_mgr skips recovery-only entries during normal mount_all processing.
  Reference: https://android.googlesource.com/platform/system/core/+/48a348183f5f4478ca5b0ca2059fa829648fc090/fs_mgr/fs_mgr.c

### Working hypothesis, not yet a device-specific conclusion

The observed `dm-0` root mount, AVB 1.1 / locked / green properties, enforcing verity mode, and recovery-only system/vendor fstab entries are consistent with an early system/vendor mount path in which the real normal-boot mapping is established before the vendor `mount_all` action. A device-tree fstab/AVB description is a plausible candidate. However, no live device-tree fstab or vbmeta node has yet been read, and the actual primary init path is not yet confirmed. Keep this as a hypothesis until the next read-only inspection.

### Next read-only inspection

Query exact values for `ro.vendor.rc`, `ro.hardware`, `ro.boot.init_rc`, and `ro.boot.fstab_suffix`; inspect `/system/etc/init/hw/init.rc`; inspect the relevant init.mt8168/meta/factory mount_all surrounding lines; and list the live device-tree nodes under `/proc/device-tree/firmware/android/fstab` and `/proc/device-tree/firmware/android/vbmeta` if readable. These checks should identify whether the device-tree fstab supplies the system root and whether AVB VBoot 2 is selected. No write, remount, or boot-state transition.

## Init-stage and Device Tree access checkpoint (2027-01-02)

A new read-only device query returned:

- `ro.hardware=mt8168`.
- `ro.vendor.rc`, `ro.boot.init_rc`, and `ro.boot.fstab_suffix` returned empty values.
- `ro.boot.avb_version=1.1` remains set.
- `/system/etc/init/hw/init.rc` does not exist at that exact path. The earlier top-level check also did not list `/init` or `/init.rc`; this does not identify the primary init script, which may be supplied from the boot ramdisk and is not necessarily retained at the same visible path after the system root is active.
- `/vendor/etc/init/hw/init.mt8168.rc` has an `on fs` action that calls `mount_all /vendor/etc/fstab.mt8168`. Its nearby older direct system-to-/system mount command is commented out.
- The same `mount_all` line in `init.mt8168.rc` uses no explicit rc import path. Since `ro.vendor.rc` is empty, the `${ro.vendor.rc}multi_init.rc` expression seen in the `meta_init.rc` and `factory_init.rc` variants resolves to `multi_init.rc`; those are separate factory/meta init scripts and are not established as the normal boot path.
- The stock fstab still marks both `/` (system) and `/vendor` entries `recoveryonly`. Android 9 AOSP `fs_mgr_mount_all()` skips entries flagged `MF_RECOVERYONLY`, so the `on fs` mount_all action does not explain the already-mounted normal-boot root and vendor filesystems. It can still process other entries such as userdata/cache according to their flags.
- Listing `/proc/device-tree/firmware/android/fstab` and `/proc/device-tree/firmware/android/vbmeta` returned `Permission denied`; no permission bypass was attempted.

### AOSP Android 9 cross-check

- Android 9 init documentation distinguishes devices that mount system/vendor in first stage from legacy devices. First-stage devices load `/system/etc/init`, `/vendor/etc/init`, and `/odm/etc/init` after the primary init configuration; legacy devices import `/init.${ro.hardware}.rc` and later load those directories during `mount_all`. It also notes explicit rc paths on `mount_all` are used for factory and other non-standard boot modes. Reference: https://android.googlesource.com/platform/system/core/+/android-9.0.0_r48/init/
- The Android 9 `fs_mgr_mount_all()` implementation skips entries flagged `MF_RECOVERYONLY`. Reference: https://android.googlesource.com/platform/system/core/+/c8183af/fs_mgr/fs_mgr.c

### Updated assessment

The live root is confirmed as dm-0. The `on fs` vendor `mount_all` call cannot be the operation that mounts the root or vendor entries from this fstab during normal boot, because both are marked `recoveryonly`. The evidence therefore favors an earlier mount mechanism for system/root and vendor. Device Tree first-stage mounting is a plausible explanation and is consistent with Android 9 architecture, but the actual Device Tree fstab could not be read, and the primary init file/path has not been identified. This remains an evidence-backed working hypothesis, not a confirmed device-specific boot trace.

### Next read-only step

Do not repeat the blocked `/proc/device-tree/firmware/android/*` reads. Check whether the alternate kernel-exported path `/sys/firmware/devicetree/base/firmware/android` is visible to the existing shell, and inspect only directory metadata / node names if readable. Also inspect `/system/etc/init` (not just `/system/etc/init/hw/init.rc`) and the exact `on fs` section of the currently active `init.mt8168.rc`. If the alternate Device Tree path is also denied, record the boundary and move on to static comparison against the kernel/DTB and build artifacts already available; do not attempt to bypass permissions.


## Static FDT/DTBO inspection from CI #59 artifact (2027-01-02)

The CI #59 artifact ZIP (artifact ID `18401925949`) was downloaded and its `recovery.img` was inspected locally without interacting with the tablet. The extracted image hash matched the recorded SHA-256 `d02d5661047d06bdfeae129bde2ece9b54cf75cd8e8d0588862c29df12f8f947`; image size remains exactly 16,777,216 bytes.

### Embedded base FDT

- The embedded base FDT was located at image offset 8,316,082 and its header reports a total size of 67,064 bytes.
- The base FDT contains `/firmware/android/fstab` with `compatible = "android,fstab"`, but that node has no child fstab entry nodes and no fstab entry properties in the parsed blob.
- The base FDT contains `/firmware/android/vbmeta` with `compatible = "android,vbmeta"` and `parts = "vbmeta,boot,system,vendor,recovery"`.
- The base FDT `/chosen/bootargs` string contains `console=tty0 console=ttyS0,921600n1 earlycon=uart8250,mmio32,0x11002000 vmalloc=496M androidboot.hardware=mt8168 firmware_class.path=/vendor/firmware loop.max_part=7`. This is the base FDT property in the recovery artifact; bootloader-appended or modified live boot arguments were not observed.

### Embedded recovery DTBO

- The recovery DTBO FDT was located at image offset 16,562,240 and its total FDT size is 101,453 bytes.
- The overlay contains one fragment targeting the base FDT's `fstab` phandle. Its `__overlay__` adds a `vendor` entry with `compatible = "android,vendor"`, `dev = "/dev/block/platform/soc/11230000.mmc/by-name/vendor"`, `type = "ext4"`, `mnt_flags = "ro"`, and `fsmgr_flags = "wait,avb"`.
- No `system` fstab entry is added by this recovery DTBO fragment. This explains the vendor AVB fstab entry in this recovery artifact, but does not reveal the normal-boot root mapping.
- The recovery BoardConfig kernel command line includes `androidboot.selinux=permissive`, `androidboot.vbmeta.invalidate_on_error=no`, and `androidboot.veritymode=ignore_corruption`. These are Recovery build settings and must not be confused with the live Android properties, which report locked/green and `veritymode=enforcing`. This difference is another reason the recovery image must not be flashed or treated as a normal-boot configuration.

### Evidence boundary

The tracked `prebuilt/kernel` is recorded in the README/audit as byte-for-byte matching the embedded stock kernel segment. The CI recovery image also embeds the tracked recovery DTBO. This provides a static view of the tracked kernel FDT and recovery DTBO pair, not a direct read of the bootloader's live, possibly modified runtime FDT or the current contents of the physical DTBO partition. The `/proc` and `/sys` Device Tree fstab/vbmeta nodes on the running tablet remain inaccessible to the ADB shell.

Therefore:
- The FDT's vbmeta partition list and the recovery DTBO's vendor `wait,avb` entry are confirmed at artifact/static level.
- The normal-boot root mount is confirmed as dm-0 by mountinfo/stat.
- The mapping from dm-0 to `mmcblk0p28`, the normal-boot AVB/dm-verity target type, and any runtime system fstab entry remain unresolved.
- Do not infer that the recovery DTBO's vendor-only fstab overlay is the complete live normal-boot Device Tree configuration.
- No device boot, flash, remount, file deletion, or partition operation was performed.

### Next analysis

Compare the tracked original `prebuilt/dtbo.img` and kernel blobs against the extracted artifact payloads where available, and review the Android 9 first-stage mount implementation against this device's documented boot sequence. Keep all device-side work read-only; do not attempt to bypass the sysfs/Device Tree permission boundary.

## Reassessment of system-as-root and AVB boot path (2027-01-02)

The CI #59 recovery artifact was further compared with AOSP's documented Android system-as-root behavior.

- The 8,381,098-byte kernel segment in the artifact independently hashes to `44c33cf207f165fc88379ef09151a5c715e3e7e92e787801061a82f7abf567cf`, matching the previously recorded stock kernel hash. The embedded base FDT is within this kernel segment.
- AOSP's system-as-root documentation states that the kernel mounts `system.img` at `/` using dm-verity. For Verified Boot v2 / AVB, the bootloader processes the system hashtree descriptor and passes the dm-verity parameters to the kernel command line. Reference: https://source.android.com/docs/core/architecture/partitions/system-as-root
- The live tablet reports AVB 1.1, locked device state, green verified-boot state, and `veritymode=enforcing`; mountinfo/stat confirms `/` is dm-0 (253:0); the system by-name partition is `mmcblk0p28`; and the base FDT lists `system` among `/firmware/android/vbmeta`'s `parts` property.
- The same base FDT's `firmware/android/fstab` node has no entry children in the CI recovery artifact. The embedded recovery DTBO adds a vendor entry only, with `fsmgr_flags=wait,avb`. This makes a plausible split: the system-as-root dm-verity mapping is established by the AVB bootloader/kernel path as dm-0, while vendor is an AVB fstab-mounted dm-1 device. The data mapping remains dm-2.
- This is now a better-supported working model than the earlier broad hypothesis that the system root itself is mounted by init first-stage fstab. The vendor mount may still be handled in an early stage. Do not describe the exact runtime sequence or dm table as proven.
- The live `/proc/cmdline` remains inaccessible to the shell, and sysfs dm internals remain denied; therefore the actual `root=/dev/dm-0` argument, dm-verity table, backing device relationship, hash-tree location, and AVB descriptor details are still not directly verified.
- The base FDT `/chosen/bootargs` observed in the artifact does not itself contain a `root=` or `dm=` argument. Bootloader-appended live arguments may differ, so this static property does not settle the question.

### Recovery-only boot arguments must not be confused with stock Android

The maintained TWRP `BoardConfig.mk` explicitly adds these kernel command-line values for the recovery build: `androidboot.selinux=permissive`, `androidboot.vbmeta.invalidate_on_error=no`, and `androidboot.veritymode=ignore_corruption`. The live Android session instead reports `veritymode=enforcing`, locked, and green. The recovery build's overrides are not evidence of stock Android boot settings and do not authorize use of this image. It remains untested, exactly 16 MiB, and not approved for flashing.

### Updated next action

Do not repeat the inaccessible Device Tree or dm sysfs reads. Continue static review of the documented AVB/system-as-root chain and inspect any already-accessible read-only boot properties only if they add new evidence. Maintain the distinction between confirmed facts (dm-0 root, AVB state, FDT vbmeta parts, vendor AVB overlay) and inferred boot sequence. Do not attempt system modification, remount, bootloader state change, or recovery flash.


## CI #59 artifact review and recovery-scope boundaries (2027-01-02)

The downloaded CI #59 ZIP was confirmed to contain five files: the 16 MiB `recovery.img`, the pinned repo manifest, build-info, SHA-256 record, and build log. The image hash matches the published audit record.

### Recovery build configuration is not stock Android configuration

- Maintained `BoardConfig.mk` sets `BOARD_BUILD_SYSTEM_ROOT_IMAGE := true`; this is a property of the TWRP recovery build target and must not be used alone as evidence about the stock OS. The live stock OS independently reports `ro.build.system_root_image=true`, which is separate runtime evidence.
- The recovery build command line adds `androidboot.selinux=permissive`, `androidboot.vbmeta.invalidate_on_error=no`, and `androidboot.veritymode=ignore_corruption`. The live Android session instead reports `veritymode=enforcing`, locked, and green. Do not transfer the recovery command-line assumptions to the installed OS.
- The recovery `recovery.fstab` lists system and vendor ext4 entries as `rw wait`; the TWRP-specific `twrp.fstab` lists `/system` with `backup=0;wipeingui=0` and `/factory` as display-only. This is static recovery configuration only, not a verified runtime mount behavior. It reinforces that the image must remain an untested research artifact and must not be flashed or used to modify partitions.
- `BOARD_AVB_ENABLE := true` is present in the recovery build configuration, but the configured recovery signing-key path/algorithm entries are commented out. This does not establish a valid signature trusted by the device boot chain.
- The image is exactly the 16 MiB partition limit. It has no spare capacity margin and has not passed real-device boot, display, touch, USB, TEE, or userdata-decryption validation.

### Bootloader and system-modification decision boundary

Physical deletion of the five remaining Benesse APKs would alter files on the live read-only dm-0 system-root filesystem. The device reports AVB 1.1, locked state, green verified boot, and enforcing verity. A modified system image cannot be presumed bootable or accepted by the current verified-boot chain. The current ADB shell has UID 2000 and no root, and no authorized, verified, non-destructive route for modifying/replacing the verified system image has been established.

Do not pursue exploit-based bypasses of bootloader/FRP or verified-boot protections, do not provide or store such procedures, and do not change the security state as part of this work. A security-state-changing route is not a safe non-writing recovery path. Until a legitimate, device/build-matched recovery and restoration path is independently established, keep system/boot/vbmeta/data unchanged.

### Safe continuation

Continue with read-only dependency and functional-state inventory for the five remaining Benesse packages, and static review of the maintained recovery source/artifact. Prefer demonstrating that ordinary Android operation no longer depends on these disabled packages before any future physical-removal decision. Preserve Dhizuku Device Owner and the Launcher3 HOME resolver. Never launch the Benesse Start/SetupWizard application.



## Read-only Benesse package dependency checkpoint (2027-01-02)

A read-only device inventory was collected with `dumpsys package` for the five remaining system APKs and a literal package-name search under `/system/etc` and `/vendor/etc`.

### User 0 install state

All five package records report `User 0: installed=false` and `stopped=true`:

- `jp.co.benesse.dcha.setupwizard`
- `jp.co.benesse.touch.sbox`
- `jp.co.benesse.dcha.systemsettings`
- `jp.co.benesse.dcha.databox`
- `jp.co.benesse.dcha.dchaservice`

This confirms that these packages are not installed for user 0 in Package Manager's per-user state. Their APKs and global package metadata remain present in the read-only system image. Registered component declarations in `dumpsys package` are manifest/package-manager metadata; they do not by themselves establish that a component is currently running or being used.

### Shared UIDs and permission ownership

The output identifies two distinct UID groupings:

- `setupwizard`, `touch.sbox`, and `databox` share the legacy Benesse shared UID `jp.co.benesse.dcha.apps.shareduserid` (UID 10053).
- `systemsettings` and `dchaservice` use `android.uid.system` (UID 1000) and are marked privileged product applications.

The following custom permission relationships are visible:

- `jp.co.benesse.dcha.permission.ACCESS_DATA` is defined by `DchaDataBox` as a signature permission; `TouchSbox` requests it.
- `jp.co.benesse.dcha.permission.ACCESS_SYSTEM` is defined by `DchaService`; `DchaSetupWizard` and `DchaSystemSettings` request it.
- `jp.co.benesse.dcha.permission.STOP_SERVICE` is defined by `DchaSetupWizard`; `DchaSystemSettings` requests it.

These permission definitions and UID relationships are a concrete package-level coupling. They make a simple APK-file deletion decision unsafe without further manifest, permission-whitelist, and runtime-dependency review.

### Component declarations visible in the package dump

- `DchaSetupWizard`: `IntroductionSettingActivity`, `StartWidget`; defines `STOP_SERVICE`.
- `TouchSbox`: registers `SboxProvider`.
- `DchaSystemSettings`: declares `StopServiceReceiver` for its STOP action; privileged/system UID package.
- `DchaDataBox`: declares a command receiver with WIPE and IMPORT_ENVIRONMENT categories; signature plugin, Sbox, PackageSignature, FileProvider, and KVS provider components are present in package metadata.
- `DchaService`: declares a boot receiver and a proxy service exposing UpdateTime/EmergencyLog actions plus DchaService; defines `ACCESS_SYSTEM`.

These are declarations from package metadata, not proof of active runtime use. In particular, no current process/service state was measured in this checkpoint.

### Configuration text search

A recursive case-insensitive text search for `jp.co.benesse.dcha` and `jp.co.benesse.touch` returned no matches under `/system/etc` and `/vendor/etc`.

Scope limitation: this search did not include `/system/product/etc`, `/odm/etc`, APK binary manifests/DEX, or all possible runtime-generated configuration. A no-match result in the two searched directories is not proof that no references exist elsewhere.

### Current assessment and safe next step

Keep all five APKs physically intact for now. Treat `DchaSystemSettings` and `DchaService` as highest-caution items because they are privileged packages assigned the Android system UID. Treat `DchaDataBox` as a permission/provider dependency point, not as a standalone removable utility. The setup wizard and Sbox also participate in Benesse-specific permission/shared-UID relationships.

Next read-only check: inspect current process/service/provider runtime state for Benesse components, and extend the text configuration search to `/system/product/etc` (plus `/odm/etc` if present). Do not disable, uninstall, alter permissions, or delete any additional package as part of this checkpoint.


## Runtime process/service/provider and product permission allowlist checkpoint (2027-01-02)

A read-only query was run against the connected device:

- `ps -A | grep -iE "benesse|dcha"`: no matching process lines.
- `dumpsys activity services` filtered for `jp.co.benesse` / `dcha`: no matching output.
- `dumpsys activity providers` filtered for the same patterns: no matching output.
- Recursive literal-text search under `/system/product/etc` and `/odm/etc`:
  - `/system/product/etc` exists and the only displayed match was `/system/product/etc/permissions/privapp-permissions-benesse.xml`, with entries naming `jp.co.benesse.dcha.dchaservice` and `jp.co.benesse.dcha.systemsettings`.
  - `/odm/etc` produced no matching output (the command did not separately establish whether it is absent, inaccessible, or simply contains no matching text).

Interpretation limits:
- Empty filtered process/service/provider output means no matching entries were observed by these commands at that time. It does not establish that the components have never run, that there are no indirect references, or that every possible Android service registry was checked.
- The allowlist file proves package-name references remain in the product permission configuration. The specific permission names and XML policy details have not yet been inspected. Do not infer which grants it contains from the filename or package entries alone.

Next read-only step: display `/system/product/etc/permissions/privapp-permissions-benesse.xml` in full and review the exact permission entries. Do not edit or remove the XML, alter package state, or delete APKs. Maintain current bootloader/AVB state and all existing preservation constraints.


## Benesse privileged permission allowlist contents checkpoint (2027-01-02)

The full contents of `/system/product/etc/permissions/privapp-permissions-benesse.xml` were displayed read-only.

The file has two package blocks:

### `jp.co.benesse.dcha.dchaservice`

The XML lists these privileged permissions:
`INSTALL_PACKAGES`, `CHANGE_COMPONENT_ENABLED_STATE`, `MASTER_CLEAR`, `SET_TIME_ZONE`, `MANAGE_USB`, `BATTERY_STATS`, `PACKAGE_USAGE_STATS`, `MOUNT_UNMOUNT_FILESYSTEMS`, `TETHER_PRIVILEGED`, `WRITE_SECURE_SETTINGS`, `MOVE_PACKAGE`, `BLUETOOTH_PRIVILEGED`, `SET_TIME`, `WRITE_APN_SETTINGS`, `MANAGE_USERS`, `CHANGE_CONFIGURATION`, `USER_ACTIVITY`, `REBOOT`, `MANAGE_DEVICE_ADMINS`, `OVERRIDE_WIFI_CONFIG`, `FORCE_STOP_PACKAGES`, `ACCESS_NOTIFICATIONS`, `STATUS_BAR`, and `DELETE_PACKAGES`.

### `jp.co.benesse.dcha.systemsettings`

The XML lists:
`MASTER_CLEAR`, `BATTERY_STATS`, `WRITE_APN_SETTINGS`, and `REBOOT`.

### Interpretation

This confirms the product image retains an explicit privileged-permission allowlist for the two Benesse packages that use Android system UID 1000 and are marked privileged product apps. The permissions include sensitive device-management capabilities (for example, package installation/deletion, factory reset, reboot, user/device-admin management, USB management, secure settings, and filesystem mount management).

The XML documents configured allowlist entries. It does not, by itself, prove that either package is currently running or that every listed permission is actively usable while the package is `installed=false` for user 0. Also, `dumpsys package` lists a large set of permissions associated with the shared `android.uid.system` UID; those grants must not all be attributed uniquely to either Benesse package. Keep XML entries, manifest requests, shared-UID grants, and per-user install state as separate facts.

No XML edits, permission changes, package changes, or filesystem writes were performed.

### Next read-only dependency check

Search the complete Package Manager dump for every requester/owner of the three custom permissions:
`jp.co.benesse.dcha.permission.ACCESS_DATA`,
`jp.co.benesse.dcha.permission.ACCESS_SYSTEM`, and
`jp.co.benesse.dcha.permission.STOP_SERVICE`.
This determines whether any non-Benesse package (including retained utility packages) references these permissions. Continue to preserve Dhizuku, CPad, Launcher3, and the Panasonic updater.


## Retained-package permission dependency checkpoint (2027-01-02)

Read-only `dumpsys package` queries were made for Dhizuku, CPad Customize Tool, Launcher3, and the Panasonic touch-panel firmware updater.

### Dhizuku and Launcher3

- `com.rosan.dhizuku`: the filtered output showed no requested permissions block entries matching the Benesse custom permission names or the selected Android permissions.
- `com.android.launcher3`: likewise, no matching Benesse custom permission request was shown.

This is limited to the filtered excerpt; it is not a complete manifest or runtime dependency audit.

### CPad Customize Tool

For `com.saradabar.cpadcustomizetool`:

- Installed at `/data/app`.
- Package UID 10055.
- Requests `jp.co.benesse.dcha.permission.ACCESS_SYSTEM`.
- The package dump shows `ACCESS_SYSTEM: granted=true`.
- It also shows `android.permission.WRITE_SECURE_SETTINGS: granted=true`.
- `installerPackageName=jp.co.benesse.dcha.dchaservice`.
- A `lastDisabledCaller: jp.co.benesse.dcha.dchaservice` field is present in the filtered output.

The custom `ACCESS_SYSTEM` permission is declared by the residual `DchaService` package in Package Manager metadata. Therefore there is a concrete declared-permission relationship between retained CPad and DchaService. Removing the DchaService package definition from the image could affect permission resolution/grant behavior for CPad; the exact Android 9 behavior after a hypothetical image rebuild has not been tested. Keep DchaService on the physical-removal hold list while CPad is to be retained.

The installer-package field is provenance metadata, not proof of a current runtime dependency. The meaning/context of `lastDisabledCaller` and which component state it records have not yet been established from the full package dump.

### Panasonic touch-panel updater

For `com.panasonic.sanyo.ts.touchpanelfwupdate`:

- It is located under `/system/app/TouchpanelFwUpdate`.
- It uses UID 1000 / `android.uid.system`.
- The filtered dump shows several permissions as granted, including the Benesse custom `ACCESS_DATA`, and the custom runtime permission state includes Benesse permission names.

Because this app shares the Android system UID, permission entries printed in a package dump can reflect shared-UID permission state and cannot automatically be attributed as permissions requested by the Panasonic package itself. The filtered excerpt did not include enough context to establish that Panasonic declares or functionally depends on any Benesse permission. Do not reclassify the Panasonic updater as a Benesse app, and do not remove or alter it.

### Current consequence

- Preserve Dhizuku and Launcher3; no Benesse custom permission request was visible in the filtered excerpt.
- Preserve CPad; it explicitly requests the DchaService-defined `ACCESS_SYSTEM` permission and has it granted.
- Preserve the Panasonic updater; its UID 1000 permission display is ambiguous and is not evidence of Benesse ownership/dependency by itself.
- Keep all five residual Benesse APKs and the privileged-permission XML physically intact pending further read-only analysis.

### Next read-only step

Inspect the complete relevant CPad package-dump context around requested permissions, install permissions, per-user state, `lastDisabledCaller`, and enabled/disabled components. Inspect the Package Manager permission registry for the owners and protection levels of `ACCESS_DATA`, `ACCESS_SYSTEM`, and `STOP_SERVICE`. No package, permission, XML, or filesystem changes.


## CPad permission state and storage-cleanup focus (2027-01-02)

The detailed CPad package dump confirms:

- `com.saradabar.cpadcustomizetool` is installed for user 0 (`installed=true`), not stopped, and its enabled state is `enabled=0` (default).
- It requests `jp.co.benesse.dcha.permission.ACCESS_SYSTEM`; the install-permission section reports it as granted.
- It also requests `com.rosan.dhizuku.permission.API`, in addition to `WRITE_SECURE_SETTINGS`.
- `installerPackageName=jp.co.benesse.dcha.dchaservice` is package installation provenance metadata.
- The per-user field `lastDisabledCaller=jp.co.benesse.dcha.dchaservice` corresponds to Package Manager's recorded caller for the last package enabled-state change (AOSP Pie `PackageSettingBase.setEnabled(..., callingPackage)` records that caller). It does not mean CPad is currently disabled; current `enabled=0` means the package's enabled setting is default.

The permission registry confirms:
- `ACCESS_DATA`: owner `jp.co.benesse.dcha.databox`, protection level `signature`.
- `ACCESS_SYSTEM`: owner `jp.co.benesse.dcha.dchaservice`, protection level `dangerous`.
- `STOP_SERVICE`: owner `jp.co.benesse.dcha.setupwizard`, protection level `dangerous`.

CPad requests and has `ACCESS_SYSTEM` granted. Keep this as a known package-level association, but do not spend further effort proving the semantics before measuring actual storage impact. Keep CPad itself installed and do not alter its permissions.

### Updated project emphasis: quantify storage before further dependency research

The user's immediate practical aim is to organize the tablet and avoid wasting storage, not to pursue physical deletion at any cost. Next step is a read-only size inventory of the five residual system APKs and the Benesse privileged-permission XML, alongside current `df` output for `/` and `/data`.

Important partition distinction: the previously observed root/system filesystem (`dm-0`, mounted read-only) and `/data` (`dm-2`, separately mounted read-write) are distinct filesystems. Removing bytes from the system image would not directly increase free space on `/data`, where user-installed apps and their data live. Report those capacity effects separately; do not present system-image free space as user-data free space.

No additional packages, permissions, XML files, or filesystem contents were changed in this checkpoint.


## Storage footprint and accidental-launch risk checkpoint (2027-01-02)

Read-only storage inventory results:

| Directory | `du -sk` |
|---|---:|
| `/system/product/app/DchaSetupWizard` | 544 KiB |
| `/system/product/app/TouchSbox` | 64 KiB |
| `/system/product/priv-app/DchaSystemSettings` | 692 KiB |
| `/system/product/app/DchaDataBox` | 100 KiB |
| `/system/product/priv-app/DchaService` | 116 KiB |
| **Total** | **1,516 KiB (~1.48 MiB)** |

The five APK payloads' reported file sizes sum to 1,243,453 bytes (~1.19 MiB); the directory totals also include the `oat` subdirectories and filesystem allocation. The privileged-permission XML is 2,214 bytes (~2.16 KiB).

Filesystem capacity at measurement time:
- Root/system filesystem `/`: 1,337,104 KiB total, 1,035,432 KiB used, 285,288 KiB available (~279 MiB), 79% used.
- User data `/data`: 11,868,572 KiB total, 163,340 KiB used, 11,557,776 KiB available (~11.0 GiB), 2% used.

Interpretation:
- These residual Benesse directories occupy only about 1.48 MiB of the read-only root/system filesystem.
- Removing them from a future system image would not directly increase free space on the separate `/data` filesystem.
- Given the modest system-space gain and the known CPad permission relationship with DchaService, do not prioritize physical deletion solely for storage savings.

Accidental-launch assessment:
- All five residual Benesse packages were previously observed with user 0 `installed=false` and `stopped=true`.
- This means they are not currently installed as user-facing apps for user 0 and are not ordinarily launchable from the normal app drawer/home surface. The SetupWizard's registered activity/widget metadata remains in the system package database, but that metadata does not make the package installed for user 0.
- This is a current-state assessment, not a permanent guarantee. A factory reset or re-provisioning may restore system packages to user 0. Continue not to launch the Benesse Start/SetupWizard manually.
- No package state or files were changed during this checkpoint.

Practical priority: leave the residual files alone for now. The present state already reduces ordinary accidental-launch risk, while the recoverable storage gain from deleting these system files is very small. Continue only with checks that improve day-to-day usability or identify genuinely unnecessary user-data usage.


## User-facing accidental-launch check (2027-01-02)

Read-only package/launcher/widget checks returned:

- `pm list packages --user 0 | grep -iE "benesse|dcha"`: no Benesse packages installed for user 0.
- HOME resolver: `com.android.launcher3/.Launcher`, reported as the default.
- MAIN + LAUNCHER activity query for user 0: no Benesse/Dcha activities returned.
- `dumpsys appwidget` filtered for Benesse/Dcha: no matching widget references.

Assessment: ordinary app-drawer and home-screen accidental launch risk is low in the current user-0 state. System APKs remain physically present, but no user-0 installed package or launcher activity was found. This is a current-state observation; it does not guarantee persistence after a factory reset/re-provisioning. Continue avoiding manual launch of Benesse Start/SetupWizard.

No package, launcher, widget, permission, or filesystem state was changed.

### Next read-only check

Inspect Device Policy Manager state to verify the current Device Owner and active administrators, preserving Dhizuku. Do not invoke any DPM mutation command or remove/disable an administrator.


## Device Policy Manager administrator-state checkpoint (2027-01-02)

Read-only `dumpsys device_policy` output confirms:

- Device Owner: `com.rosan.dhizuku/.server.DhizukuDAReceiver`
- Device Owner package: `com.rosan.dhizuku`
- Device Owner user ID: 0
- Enabled Device Admins for user 0 include:
  - `com.saradabar.cpadcustomizetool/.data.receiver.DeviceAdminReceiver` (UID 10055)
  - `com.rosan.dhizuku/.server.DhizukuDAReceiver` (UID 10057)
- No Benesse/Dcha administrator component appeared in the captured filtered output.

This is consistent with the preservation plan: Dhizuku remains Device Owner and CPad remains an enabled Device Admin. Do not remove, disable, or reconfigure either. The absence of Benesse in this filtered DPM output means no Benesse admin was observed in the displayed state; it is not evidence that Benesse packages or policy-related system files have been physically removed.

No Device Policy Manager state or package state was changed.

### Next phase: ordinary Android usability baseline

Benesse user-facing launch risk has been checked, and no Benesse Device Admin was observed. Move on from repeated Benesse dependency research to a read-only baseline of ordinary Android usability: default input method, default browser resolution, enabled/disabled user-0 packages relevant to core UI, and accessibility-service state. Avoid launching Benesse apps or changing defaults. Preserve Dhizuku Device Owner, CPad Device Admin, Launcher3 HOME, and the Panasonic updater.


## Ordinary Android usability baseline: HOME, browser, input, accessibility, core packages (2027-01-02)

Read-only checks returned:

- HOME resolves to `com.android.launcher3/.Launcher` and isDefault=true.
- Browser intent resolution for ACTION_VIEW + CATEGORY_BROWSABLE + `https://example.com` returned `No activity found`. At the moment there is no resolvable browser handler for that URL.
- Default input method: `jp.co.omronsoft.iwnnime.ml/.standardcommon.IWnnLanguageSwitcher`; the enabled input-method list contains the same IME.
- Accessibility: `accessibility_enabled=0`; `enabled_accessibility_services=null`.
- Core packages `com.android.settings`, `com.android.systemui`, `com.android.launcher3`, `com.android.packageinstaller`, `com.android.documentsui`, `com.android.providers.downloads`, and `com.android.provision` all have system APK paths and user-0 `installed=true` in the shown output.
- `com.google.android.packageinstaller` returned no path; the platform package installer is `com.android.packageinstaller`.
- Disabled packages for user 0: `com.android.quicksearchbox` and `com.android.browser`.

Interpretation:
- Browser functionality is currently absent from the intent-resolution point of view. `com.android.browser` is disabled for user 0, not shown as physically removed. This may be intentional; do not enable it or install a replacement without first inspecting current package metadata and the user's preference.
- QuickSearchBox is disabled. This does not imply web browsing is unavailable for every other app, but no browser handler was found by this check.
- Japanese input via the Omron iWnn IME is configured and enabled.
- Accessibility services are off; no enabled service list is configured.
- Core UI, settings, package installer, documents UI, and downloads provider are installed and active for user 0.
- No settings or package state were changed.

Next read-only step: inspect `com.android.browser` and `com.android.quicksearchbox` package metadata (APK path, User 0 state, launchable activities, APK size), and inventory any other installed browser candidates. Then decide whether the existing browser should remain disabled or a normal browser should be added; do not change anything before that decision.


## Existing browser package inventory (2027-01-02)

Read-only package inspection found:

- `com.android.browser` APK exists at `/system/app/MtkBrowser/MtkBrowser.apk`; versionName `9`, versionCode `28`, targetSdk 28, system app.
- User 0 state: `installed=true`, `hidden=false`, `suspended=false`, `enabled=2` (PackageManager COMPONENT_ENABLED_STATE_DISABLED). Thus it is present but disabled for user 0, explaining why the earlier browser intent resolution returned `No activity found`.
- `com.android.quicksearchbox` APK exists at `/system/app/QuickSearchBox/QuickSearchBox.apk`; versionName `9`, versionCode `28`; User 0 also `installed=true` and `enabled=2`.
- Browser/WebView candidate inventory found `com.sts.tottori.chromium.webview` at `/system/app/chromium_webview/chromium_webview.apk`. It is a WebView implementation candidate, not a standalone browser app. Active provider selection has not yet been checked.
- No browser was enabled or launched; no package state was changed.

Practical assessment: an existing system browser can likely be reused rather than installing another one, but first verify the active WebView provider and current WebView update-service status. Leave the browser disabled until user authorizes enabling it.


## WebView age and supported browser options (2027-01-02)

The active WebView provider is confirmed valid and enabled:
- `com.sts.tottori.chromium.webview`
- version `83.0.4103.106`
- current and preferred provider match
- fallback enabled, multiprocess enabled
- RELRO started 2 / finished 2
- provider package is installed/enabled for all users
- no disabled WebView package found

Security/support context checked against vendor documentation:
- Google announced Chrome 138 as the last Chrome release supporting Android 8 and Android 9; Chrome 139 moved to Android 10+ (announcement dated 2025-06-23).
- Google's current Chrome install/update help states Android 10+ is required.
- Mozilla's support article, updated 2026-04-18, says Firefox for Android supports Android 8.0 and later.

The tablet is Android 9. Therefore:
- Do not treat its stock MtkBrowser or Chromium WebView 83 as current secure browsing software.
- The old stock browser remains disabled; do not enable it as a security upgrade.
- Firefox for Android is a viable candidate based on its stated OS minimum, subject to Play Store/device compatibility and available updates.
- This does not fix the device's old Android security patch or the aged system WebView used by other apps.

Next read-only step: check whether Google Play Store (`com.android.vending`) is installed and enabled for user 0, and inspect its version/state. Do not install APKs from third-party sites or change browser settings at this step.


## Google Mobile Services presence check and Android 9 browser compatibility (2027-01-02)

The user ran `pm path` and filtered `dumpsys package` for:
- `com.android.vending` (Google Play Store)
- `com.google.android.gms` (Google Play services)
- `com.google.android.gsf` (Google Services Framework)

No APK paths or package/version/user-state records were returned for any of the three. The disabled-package query also returned no matching entries. This indicates these packages are not currently present as normal user-0 installed packages; a full `pm list packages -u` check has not yet been run to distinguish complete absence from retained package records uninstalled for user 0.

Official-source browser compatibility research:
- Mozilla Support (updated 2026-03-20) states Firefox for Android supports Android 8.0 and later.
- Mozilla's Firefox minimum-version announcement (2025-09-15) states Firefox 144 raises the minimum to Android 8.0.
- Google's Play Protect certification help explains that only Play Protect-certified devices are eligible to include licensed Google apps such as Google Play Store. The lack of Play packages alone does not prove the device's certification status.

For this Android 9 device, Firefox remains a potential browser candidate, subject to checking the official distribution route, CPU ABI compatibility, and whether a current release can install. No app has been downloaded or installed. Do not install Google Mobile Services as a workaround or use unofficial repackaged Google packages.

Next read-only step: use `pm list packages -u -f` to check if Play Store/GMS/GSF package records exist for other or uninstalled states, and list app-marketplace candidates already present. No package changes.


## Google services / marketplace final inventory and Firefox release candidate (2027-01-02)

The latest read-only query used `pm list packages -u -f` and found no records for:
- `com.android.vending`
- `com.google.android.gms`
- `com.google.android.gsf`

No disabled-package matches were found. The marketplace keyword search returned only `com.android.backupconfirm` because the generic token "store" matched the substring in "BackupRestoreConfirmation"; this is a false positive, not an app marketplace.

Device ABI list:
`arm64-v8a,armeabi-v7a,armeabi`.

Official Mozilla sources checked:
- Firefox for Android 162.0.2 release was offered on 2026-12-21; Mozilla's release notes list security fixes.
- Firefox 162.0 system requirements specify Android 8.0 or newer.
- Mozilla Support's device compatibility page states Firefox for Android supports Android 8.0+ and documents manual APK distribution from Mozilla's FTP archive.
- Mozilla's 2025 minimum-Android announcement says Android 8.0+ and that 32-bit ARM remains supported; this device advertises 64-bit ARM too.

Assessment:
- Android 9 and arm64 ABI meet Mozilla's stated OS/architecture baseline.
- Firefox 162.0.2 is the latest stable release found in this check as of 2027-01-02. Do not assume a later release without checking again.
- No Play Store or third-party app marketplace is present. An official Mozilla distribution route exists, but the exact arm64 release asset URL and signature/hash should be verified before download/install.
- Installing a browser would not update Android 9, the 2021-era security patch level, or the system WebView provider. Keep sensitive logins and high-risk activity off this old OS where possible.
- No APK was downloaded or installed, and no package settings changed.

Next step: verify the precise Mozilla-hosted Firefox 162.0.2 arm64 APK file metadata and any published integrity/signature information, then present the user with the install decision before any device modification. Do not source APKs from third-party mirrors.


## Mozilla Firefox 162.0.2 official arm64 APK HEAD verification (2027-01-02)

The user checked the exact Mozilla-hosted file URL with `curl -fIL`. Response:
- HTTP/2 200
- Content-Type: `application/vnd.android.package-archive`
- Last-Modified: `Mon, 21 Dec 2026 13:56:57 GMT`
- Content-Length: `139301019` bytes (about 132.8 MiB)

This confirms that the Mozilla FTP host currently serves a file at that exact path. The HEAD request did not download the APK; no file hash, APK signer, package metadata, or installation result has been verified yet.

Next step: download the APK to the Mac only (not the tablet), calculate SHA-256, and verify its APK signature/certificate with Android SDK `apksigner`. Also obtain the reference signing-certificate fingerprint from a Mozilla-controlled source before comparing. Do not install until the file integrity and signer are checked and the user separately chooses to install. Be aware the download is about 133 MiB.


## Mozilla Firefox APK download and signing-reference checkpoint (2027-01-02)

The user downloaded the Mozilla-hosted Firefox 162.0.2 arm64 APK to the Mac, not the tablet.

Observed:
- Local file: `~/Downloads/Firefox-162.0.2-arm64.apk`
- Size: `139301019` bytes, exactly matching the prior Mozilla-hosted HEAD response.
- SHA-256: `1443acb8c0fdb4eb47252d44baf71a9b3fb17506f58bbb731a1d748f60aad13d`
- The Mozilla-hosted `https://accounts.firefox.com/.well-known/assetlinks.json` response listed package `org.mozilla.firefox` with certificate SHA-256 fingerprint:
  `A7:8B:62:A5:16:5B:44:94:B2:FE:AD:9E:76:A2:80:D2:2D:93:7F:EE:62:51:AE:CE:59:94:46:B2:EA:31:9B:04`.
- The same assetlinks response listed a different fingerprint for `org.mozilla.fenix`; package name must be checked from the APK rather than inferred from the file naming.
- `apksigner` was not found under the previously checked Android SDK build-tools path, so APK signature verification remains pending.
- No APK was installed or transferred to the tablet.

Next step: inspect whether Java, Android CLI/sdkmanager, or apksigner already exists on the Mac. If necessary, install only the official Android SDK Build Tools via Google's SDK tooling, then run `apksigner verify --verbose --print-certs` and compare the APK signer fingerprint with Mozilla's official `org.mozilla.firefox` assetlinks fingerprint. Do not install on device until signature verification and package identity both match.


## Mac APK-signature verification tool availability checkpoint (2027-01-02)

The user's Mac tool discovery showed:
- Homebrew: `/opt/homebrew/bin/brew` (available).
- `java`: `/usr/bin/java` (command shim/path exists; runtime availability has not been verified with `java -version`).
- `keytool`: `/usr/bin/keytool` (command path exists; usable runtime has not yet been verified).
- `apksigner`, `sdkmanager`, and `android`: not found on PATH.
- Checked SDK roots (`~/Library/Android/sdk`, `~/Library/Android`, Homebrew command-line tools roots): no existing apksigner/sdkmanager/android binary found.

Homebrew's official cask catalogue currently lists `android-commandlinetools` for Apple Silicon, installed with `brew install --cask android-commandlinetools`. It requires Java; Homebrew lists `temurin@21` as a maintained JDK option. Google documents `apksigner` as part of Android SDK Build Tools and supports `verify --verbose --print-certs` for APK signer verification.

Next step: first test `java -version` and `/usr/libexec/java_home -V`. Install a JDK only if none is usable, then install Android command-line tools and an SDK Build Tools package containing apksigner. The Firefox APK remains on the Mac only and has not been installed or sent to the tablet.


## Java runtime availability and next host-tool installation (2027-01-02)

The user executed `java -version` and `/usr/libexec/java_home -V`; both reported "Unable to locate a Java Runtime." Therefore no usable JDK is currently installed, despite `/usr/bin/java` and `/usr/bin/keytool` shims existing.

Homebrew's current cask metadata:
- `temurin@21` provides an Apple Silicon aarch64 JDK 21 package.
- `android-commandlinetools` provides Google's Android SDK Command-line Tools and requires Java; its default SDK root is `$HOMEBREW_PREFIX/share/android-commandlinetools`.
- Google documents `android sdk` as the current package manager command and marks `sdkmanager` deprecated. The Command-line Tools package still includes sdkmanager for compatibility.
- Google lists `apksigner` under Android SDK Build Tools.

Next host-only sequence:
1. `brew install --cask temurin@21`
2. Verify `java -version` and `/usr/libexec/java_home -V`.
3. `brew install --cask android-commandlinetools`.
4. Verify `android --version`; list stable Build Tools with `android sdk list --all 'build-tools/*'`.
5. Select a listed stable version and install only that Build Tools package via `android sdk install build-tools/<listed-version>`.
6. Use its `apksigner` to verify the saved Firefox APK and compare signer certificate fingerprint against Mozilla's official assetlinks fingerprint already recorded.

No Java/SDK tools have yet been installed. Firefox APK remains stored on the Mac only; no tablet transfer or installation has occurred.


## Temurin JDK 21 installed successfully (2027-01-02)

The user installed Homebrew cask `temurin@21` successfully. Verified host output:
- `java -version`: OpenJDK 21.0.13.1 LTS, Temurin build 21.0.13.1+2.
- `/usr/libexec/java_home -V`: one matching arm64 JDK at `/Library/Java/JavaVirtualMachines/temurin-21.jdk/Contents/Home`.

Java prerequisite for Android Command-line Tools is now satisfied. Next host-only step: install `android-commandlinetools` via Homebrew, verify `android --version`, list available stable Android SDK Build Tools, install a selected Build Tools package, then verify the locally saved Firefox APK with `apksigner`. Do not install or transfer the APK to the tablet until signer verification and package identity are confirmed.


## Android Command-line Tools installed successfully (2027-01-02)

The user installed the Homebrew cask `android-commandlinetools` successfully.
- CLI version: `1.1.17205650`
- Homebrew SDK root: `/opt/homebrew/share/android-commandlinetools`
- `android` and `sdkmanager` binaries are linked in `/opt/homebrew/bin`.
- Java 21 arm64 (Temurin 21.0.13.1 LTS) was installed and verified in the preceding checkpoint.
- The CLI first-run notice describes usage metrics and supports `--no-metrics`; avoid enabling optional `android init` skills/resources because they are not needed for APK signature verification.
- No Android SDK Build Tools package has yet been listed or installed. No `apksigner` has yet been executed.
- Firefox APK remains on the Mac only, not installed/transferred to the tablet.

Next: list stable Build Tools packages using the Android CLI (with metrics disabled if supported), pick an available stable version, install that exact package only, then run `apksigner verify --verbose --print-certs` on the Firefox APK and compare package identity and signer fingerprint to the Mozilla-published `org.mozilla.firefox` certificate fingerprint. No tablet modification until the verification passes and user chooses to install.


## Android CLI Build Tools list filter correction (2027-01-02)

The first listing command was:
`android --no-metrics sdk list --all 'build-tools/.*'`
It returned no package matches. Current official Android CLI docs specify that the positional package pattern supports glob wildcards such as `platforms/*`, not regular-expression syntax. Therefore the empty result does not establish that no Build Tools packages are available; the previous filter was incorrect.

Correct next read-only command:
`android --no-metrics sdk list --all 'build-tools/*'`

No SDK packages were installed or changed by the failed listing. Once the available stable Build Tools versions are visible, select one exact version and install only that package.


## Android SDK Build Tools availability and selected stable version (2027-01-02)

The corrected Android CLI listing command `android --no-metrics sdk list --all 'build-tools/*'` returned available versions from 17.0.0 through 38.0.0-rc2.

The newest non-RC stable version in the returned list is `build-tools/37.0.0`. The 38.0.0 entries shown are release candidates only; do not select an RC for this verification task.

Next host-only action: install exactly `build-tools/37.0.0` through Android CLI. Then locate its `apksigner` binary and run signer verification on `~/Downloads/Firefox-162.0.2-arm64.apk`. No package installation on the tablet.


## Build Tools 37.0.0 installation output and apksigner path unresolved (2027-01-02)

The user ran `android --no-metrics sdk install build-tools/37.0.0`. The Android CLI downloaded Google's `build-tools_r37_macosx.zip` (78.1 MB) and reported successful unzip of `build-tools/37.0.0` (191.6 MB unpacked). No explicit error was shown.

A subsequent `find /opt/homebrew/share/android-commandlinetools -type f -name apksigner -print` returned no output. This does not prove the package failed: the SDK package install root may differ from the Homebrew command-line-tools cask location, or the binary may be exposed via another path/link.

Next diagnostic (read-only):
- Print `ANDROID_HOME` and `ANDROID_SDK_ROOT`.
- Ask Android CLI for the installed `build-tools/37.0.0` package state.
- Search likely SDK roots (`~/Library/Android/sdk`, `~/Library/Android`, `~/.android/sdk`, and Homebrew's `share/android-commandlinetools`) for `apksigner` and related files.
- Do not reinstall Build Tools unless package listing shows it did not install.
Firefox APK remains on Mac only; no tablet transfer or install.


## Build Tools 37.0.0 and apksigner location confirmed (2027-01-02)

The user's SDK inventory confirms:
- `ANDROID_HOME` and `ANDROID_SDK_ROOT` are not set in the current shell.
- Android CLI lists `build-tools/37.0.0` as Installed.
- SDK root used for the package is `/Users/mituba1/Library/Android/sdk`.
- Executable `/Users/mituba1/Library/Android/sdk/build-tools/37.0.0/apksigner` exists.
- Its JAR is `/Users/mituba1/Library/Android/sdk/build-tools/37.0.0/lib/apksigner.jar`.

The previous search under the Homebrew Command-line Tools cask root was simply pointed at the wrong SDK root. No additional install is needed.

Next: execute the discovered apksigner against `~/Downloads/Firefox-162.0.2-arm64.apk` using `verify --verbose --print-certs`; separately inspect the APK application ID using Build Tools `aapt dump badging` (or apkanalyzer). Compare the signer SHA-256 to Mozilla's official `org.mozilla.firefox` assetlinks certificate fingerprint recorded earlier. No tablet install/transfer yet.


## Firefox 162.0.2 APK signature and identity verified (2027-01-02)

The user ran Android SDK Build Tools 37.0.0 `apksigner verify --verbose --print-certs` on the Mac-downloaded Mozilla FTP APK.

Observed:
- Result: `Verifies`
- APK Signature Scheme v2: true
- v1/v3/v3.1/v3.2/v4: false (not required for this Android 9 target; v2 is supported by Android 7+)
- Number of signers: 1
- Signer DN: `CN=Release Engineering, OU=Release Engineering, O=Mozilla Corporation, L=Mountain View, ST=California, C=US`
- Signer certificate SHA-256: `a78b62a5165b4494b2fead9e76a280d22d937fee6251aece599446b2ea319b04`
- This matches the Mozilla-published `org.mozilla.firefox` assetlinks fingerprint recorded earlier:
  `A7:8B:62:A5:16:5B:44:94:B2:FE:AD:9E:76:A2:80:D2:2D:93:7F:EE:62:51:AE:CE:59:94:46:B2:EA:31:9B:04`.
- `aapt dump badging`: package `org.mozilla.firefox`, versionCode `2016202818`, versionName `162.0.2`, minSdk `26`, targetSdk `37`.

File integrity:
- Size: `139301019` bytes
- SHA-256: `1443acb8c0fdb4eb47252d44baf71a9b3fb17506f58bbb731a1d748f60aad13d`, unchanged from the download checkpoint and the Mozilla HEAD size.

Assessment:
- APK signature verifies cryptographically and signer fingerprint matches Mozilla's published certificate fingerprint for `org.mozilla.firefox`.
- Package identity and version match the expected Firefox release.
- Android 9 (API 28) is above the APK's minSdk 26, so package-level minimum OS requirement is met. The APK targets API 37; this does not set its minimum OS, but some newer behavior/features may not be available on Android 9.
- No tablet transfer or install has yet taken place.

Next: user may choose to install the verified APK using ADB. After installation, verify package state/version, default browser intent resolution, and launch only the normal Firefox app if the user explicitly wishes. Do not change the old MtkBrowser package or WebView provider. Note the Android 9 OS and WebView remain old and are not made secure/current by Firefox installation.


## Firefox installation completed successfully (2027-01-02)

The user installed the previously verified Mozilla Firefox 162.0.2 arm64 APK to the TAB-A05-BA1 using the explicitly selected ADB serial `0M1W0165382`.

Command result:
`Performing Streamed Install`
`Success`

The APK had previously passed apksigner v2 verification; signer certificate SHA-256 matched Mozilla's published `org.mozilla.firefox` assetlinks fingerprint; package identity was `org.mozilla.firefox`, versionName `162.0.2`, minSdk 26.

No evidence of changes to any other package or system partition. Browser app has not yet been launched and the package's installed state / browser intent resolution remain to be verified.

Next read-only verification:
- `pm path org.mozilla.firefox`
- `dumpsys package org.mozilla.firefox` for version and user-0 install/enabled state
- resolve ACTION_VIEW + CATEGORY_BROWSABLE + https URL for user 0
- ensure HOME still resolves to Launcher3
- ensure Dhizuku remains Device Owner
No further changes until this baseline is confirmed.


## Firefox post-install package and intent verification (2027-01-02)

The user ran read-only checks after ADB installation.

Observed:
- APK path: `/data/app/org.mozilla.firefox-scM74dOqSG1-c0qrgBxMdg==/base.apk`
- Package: `org.mozilla.firefox`
- versionCode: `2016202818`
- versionName: `162.0.2`
- minSdk: 26; targetSdk: 37
- User 0: `installed=true`, `hidden=false`, `suspended=false`, `stopped=true`, `notLaunched=true`, `enabled=0` (default enabled state).
- HTTPS BROWSABLE intent resolves by default to `org.mozilla.firefox/org.mozilla.fenix.IntentReceiverActivity`.
- HOME still resolves by default to `com.android.launcher3/.Launcher`.
- Device Owner remains `com.rosan.dhizuku/.server.DhizukuDAReceiver`, package `com.rosan.dhizuku`, User ID 0.

Assessment:
- Firefox is installed correctly and registered as the browser intent handler.
- `stopped=true` and `notLaunched=true` are expected because the app has not yet been opened; they are not an installation failure.
- Launcher3 HOME and Dhizuku Device Owner were preserved.
- No other package, policy, or system partition changes were indicated.

Next step: user can launch Firefox from the ordinary app drawer and confirm first-run setup/UI appears. Do not change HOME default or disable the existing MtkBrowser; leave it untouched. After confirming Firefox starts, optionally test a low-risk public page. Note the Android 9 OS and old system WebView remain outdated; Firefox app updates do not upgrade the OS.


## Firefox first launch success (2027-01-02)

The user reported that Firefox launched successfully when invoked directly with:
`adb -s 0M1W0165382 shell monkey -p org.mozilla.firefox 1`.

This confirms the installed Firefox package can start on the TAB-A05-BA1 Android 9 build. The earlier observation remains: the user-facing app list appeared to show only Settings, so Firefox's launcher-icon visibility is unresolved. Do not modify Launcher3 or its defaults; next read-only inspect Firefox's exported MAIN/LAUNCHER activity resolution and package enabled state if needed. HOME remains Launcher3 and Dhizuku Device Owner remains preserved from the preceding verification. No other changes were reported.


## Firefox first-run completion and search UI reached (2027-01-02)

The user reports pressing the Firefox first-run "Continue" control and reaching the browser's search screen. Combined with the earlier successful `monkey -p org.mozilla.firefox 1` launch, this confirms the app starts and progresses through initial onboarding to its usable search UI.

Not yet confirmed:
- Successful network navigation/page load.
- Whether Firefox appears in Launcher3's app drawer (the user earlier reported seeing only Settings in the app list). Direct launch works; do not modify Launcher3 to address icon visibility yet.

Next low-impact test: open a simple public HTTPS page such as `https://example.com` from Firefox's search/address field and verify it loads. Do not sign in to accounts or enter personal information during this test. Leave HOME default and all other package settings unchanged.


## Firefox HTTPS page-load smoke test completed (2027-01-02)

The user reported "確認完了" after being asked to open `https://example.com` from Firefox's search/address field. This is recorded as completion of the requested basic network/page-load check. No account sign-in or personal-data entry was requested. The exact rendered page/result was not separately described in the user's reply; treat this as a user-confirmed check, not a detailed network diagnostic.

Current Firefox status:
- Mozilla-signed Firefox 162.0.2 installed from verified arm64 APK.
- Direct launch succeeded.
- First-run Continue step completed; Firefox search UI reached.
- Basic HTTPS page check reported complete.

Remaining usability issue:
- User earlier reported the Launcher3 app list showed only Settings, with Firefox absent.
- Firefox direct launch works. Need a read-only Package Manager query for its MAIN/LAUNCHER activity and Launcher3 launcher activity inventory before attempting any icon placement or launcher changes.
- Do not alter HOME resolver or Launcher3 configuration.


## Firefox Launcher3 activity registration verified (2027-01-02)

Read-only Package Manager query for MAIN + LAUNCHER on user 0, restricted to `org.mozilla.firefox`, returned:
`org.mozilla.firefox/.App`

Package state:
- `installed=true`
- `hidden=false`
- `suspended=false`
- `stopped=false`
- `notLaunched=false`
- `enabled=0` (default enabled)
- no explicit enabled components shown.

Conclusion: Firefox is correctly registered with a MAIN/LAUNCHER activity and is enabled for user 0. The earlier report that the app list showed only Settings is therefore not explained by a missing launcher activity or disabled package. The remaining issue is likely the way the app list/drawer is being opened or Launcher3's displayed state/cache. Do not alter Launcher3 defaults, app data, or package state. Ask the user to return to the Launcher3 HOME screen and open the full app drawer (swipe upward from the home screen); if still not visible, request a screenshot/photo of the current screen before taking any further action.
