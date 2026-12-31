# TAB-A05-BA1 (CTZ) TWRP device tree

Android 9 / Panasonic TAB-A05-BA1 (device codename used by this tree: `a05ba`).

## Build

The GitHub Actions workflow builds `recovery.img` using the Android 9 minimal TWRP manifest and the TeamWin Android 9 recovery source. The CTZ local manifest is installed before `repo sync`.

The first build is uploaded as a workflow artifact. It is not published as a Release and is not automatically flashed to a device.

## Device-specific notes

- `/data` is ext4 with block-based encryption (FDE); the recovery fstab must remain consistent with the stock partition layout.
- The recovery partition is 16 MiB. The workflow rejects an image larger than that limit.
- The actual bootloader state is not assumed to be unlocked. Build properties must not claim that it is.
- `patch/twrp.patch` is a legacy patch and must not be applied; it contains old forced-format behavior.

## Sources

- Original device-tree source: https://github.com/Maitani-Sakura/android_device_sts-tottori_a05ba
- Kernel source: https://github.com/coara-chocomaru/mt8168_a05ba_kernel
- TWRP Android 9 manifest: https://github.com/minimal-manifest-twrp/platform_manifest_twrp_omni/tree/twrp-9.0
