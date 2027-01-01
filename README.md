# TAB-A05-BA1 (CTZ) recovery research

Device target: Benesse Challenge Pad Next / Panasonic TAB-A05-BA1, Android 9 build 01.01.000, MediaTek MT8168A.

This repository contains a source-built TWRP recovery image and a static compatibility audit. A successful CI build is **not** proof that the image boots or operates on the tablet.

## Current status

- The latest confirmed successful recovery build is CI run #45 from the maintained work branch.
- The image is exactly 16 MiB, equal to the reported recovery partition capacity; there is no size margin.
- Run #45 image SHA-256: `ca5040e21151641f4e63d5528cd553b5fe375f7d830096afa245a57ca75fdfcb` ([build log](https://github.com/kitunetteiiyone-hub/TAB-A05-BA1-Next-TWRP/actions/runs/53114525309)).
- The automated audit passed: 507 ramdisk entries, 85 ELF objects, `/factory` non-formatting checks, and 44/44 embedded base-FDT / recovery-DTBO fixup resolution.
- No on-device boot, recovery flash, bootloader unlock, root, display/touch/USB validation, TEE test, or /data decryption test has been completed.
- The tablet's bootloader was reported as locked and secure. No safe, verified non-writing boot route is established.
- The image must not be treated as ready to flash.

See the [detailed CTZ recovery audit](https://github.com/kitunetteiiyone-hub/TAB-A05-BA1-Next-TWRP/blob/work/ctz-0101000-twrp-safety/CTZ-RECOVERY-AUDIT.md).

## Build

The maintained workflow is `.github/workflows/build.yml`. It builds the Android 9 TWRP recovery source, checks the image size, runs the ramdisk/dependency audit, and uploads a short-lived workflow artifact. It does not flash a device.

The default branch's scheduled relay dispatches the maintained workflow on `work/ctz-0101000-twrp-safety`. Obsolete legacy workflows have been removed from the branch tips.

## Safety notes

- Do not apply old patches or any automatic format/wipe modifications. The unused legacy patch files have been removed from the branch tips.
- Do not write to recovery, boot, vbmeta, or user-data partitions as part of this repository's static audit.
- The current recovery fstabs omit `/factory` `autoformat`, and the TWRP fstab keeps `/factory` display-only. The audit does not authorize formatting or writing to that partition.
- Private signing material must not be committed. See [SECURITY.md](SECURITY.md) for the public-history key exposure note.
- Do not claim TWRP, root, or data decryption works until independently and safely demonstrated.

## Source references

- Original device-tree source: https://github.com/Maitani-Sakura/android_device_sts-tottori_a05ba
- Kernel source: https://github.com/coara-chocomaru/mt8168_a05ba_kernel
- TWRP Android 9 manifest: https://github.com/minimal-manifest-twrp/platform_manifest_twrp_omni/tree/twrp-9.0
