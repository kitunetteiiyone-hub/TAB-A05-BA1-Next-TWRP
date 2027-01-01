# TAB-A05-BA1 static recovery audit: completion criteria

## Scope and safety boundary

This checklist defines when the repository-side static audit is complete. It does not certify that a recovery image can boot on the physical tablet, and it does not authorize bootloader unlocking, bypassing verified boot, flashing, partition writes, or other device-modifying operations.

Target identity must remain exact: TAB-A05-BA1 / CTZ, Android 9, build 01.01.000. Results from CTX or another build are not interchangeable.

## Required audit coverage

1. Android boot header
   - Validate magic, minimum header length, expected page size, and kernel/ramdisk segment bounds.
2. CPIO archive
   - Validate header fields, magic, names, payload bounds, alignment, CRC, trailer, and trailing data.
   - Reject unsafe paths, duplicate entries, path collisions, symlink-parent traversal, and unsafe symlink reads.
   - Materialize only the file types the audit actually needs.
3. FDT and DTBO
   - Validate FDT header, block bounds/alignment, reserve map, token structure, node/property uniqueness, root structure, and end marker.
   - Check DTBO external fixups against base symbols and required panel/touch compatibles.
4. Ramdisk configuration
   - Check required files, init imports, service declarations/start commands, USB configuration, board properties, VINTF/HIDL context, and factory fstab protections.
5. ELF dependency graph
   - Check all required starting ELF files and recursively reachable shared-library dependencies using the configured search order.
6. Audit execution
   - Report malformed input as a clear failure rather than silently accepting it.
   - Keep the audit workflow isolated from recovery-image build workflows.

## Exit criteria

The repository-side static audit is considered complete only when all of the following hold:

- Each required coverage area above has an implementation and at least one relevant positive and negative test.
- Security-sensitive parser boundaries and path-handling cases have regression tests.
- The complete unit-test suite and Python bytecode compilation pass on the isolated audit branch.
- The latest CI run is inspected and confirmed successful; a queued or running job is not a pass.
- Remaining limitations are explicitly listed. No claim of physical-device boot or runtime compatibility is made without direct, supported evidence.

Once these criteria pass, stop expanding the test suite unless a concrete defect, uncovered required check, or new piece of CTZ 01.01.000 evidence is found. Do not add speculative tests indefinitely.

## Known external limitations

- Static tests do not prove the recovery image boots or that touchscreen, decryption, Wi-Fi, or other hardware works in recovery.
- The tablet has previously reported a locked bootloader and verified-boot green state; no fastboot device was detected in the recorded inspection.
- A passing audit does not change those device-side constraints.
- Physical-device validation remains a separate, unresolved stage and is not part of the static-audit completion claim.

## Latest verified result (2027-01-01)

The isolated audit workflow completed successfully on commit
`134825aec323306979f883395ffa45d271a32fa9` (run
[53151219014](https://github.com/kitunetteiiyone-hub/TAB-A05-BA1-Next-TWRP/actions/runs/53151219014)).

- Unit tests: 112 passed.
- Python bytecode compilation: passed.
- Existing CTZ recovery artifact download: passed.
- Static image audit: passed.
- Recovery image: 16,777,216 bytes; ramdisk entries: 507; recursive ELF objects: 85.
- DTBO external fixups: 44/44; base FDT symbols: 186.
- MTK HAL closure, HIDL/VINTF, init imports, ADB path, TrustZone rule, boot properties, and `/factory` protections: passed.
- The workflow downloaded an existing artifact from run `53138784350`; it did not build a new recovery image.

This closes the repository-side static-audit checklist for the audited artifact and parser revision. It does not establish physical-device bootability or runtime hardware compatibility. The artifact's provenance remains the earlier build recorded in its build metadata; the current audit commit did not produce that image.
