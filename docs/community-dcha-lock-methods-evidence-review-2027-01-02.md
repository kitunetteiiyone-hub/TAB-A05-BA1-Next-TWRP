# Community-reported Dcha lock methods — evidence review (2027-01-02)

## Scope

This note records three community-reported approaches mentioned for the TAB-A05-BA1 / CTZ family. It is an evidence review, not an execution guide. No tool was downloaded, installed, run, or tested on the tablet.

## 1. BypassDchaLock repository

GitHub repository search found:

- Repository: https://github.com/s1204IT/BypassDchaLock
- Owner: s1204IT
- Visibility: public
- Default branch: main
- Repository size reported by GitHub search: 1800 KB
- Archived: yes

What could be verified in this review:
- The repository exists and is archived.
- GitHub repository search did not return indexed code matches for `DchaState`, `BenesseExtension`, `BypassDchaLock`, or `DchaLock`.
- A commit search for the term `BypassDchaLock` within the repository returned no results.
- The GitHub contents fetch for the guessed `README.md` path returned 404. This does not establish that the repository has no README; the path/content API lookup was unresolved.

What remains unverified:
- Whether the repository explicitly targets TAB-A05-BA1 / CTZ.
- Source code, APK provenance, signing certificate, build instructions, dependencies, required permissions, and exact changes to DchaState or other system state.
- Whether the project still works on Android 9 build 01.01.000.
- Whether any reported success applies to this hardware/build rather than another Challenge Pad generation.

Assessment:
- The existence of the repository is confirmed, but the claim that it is a working CTZ-specific tool is not yet independently verified.
- Do not treat the repository name or community report as proof of compatibility, safety, or effectiveness.
- Do not run the APK or reproduce steps that bypass the device's password/security gate. Further review should remain static and provenance-focused.

## 2. Timing method after factory reset

Community report describes a timing-sensitive sequence around the initial setup UI and a physical reset control.

Assessment:
- No primary source or reproducible evidence has been established in this review.
- Reported success is anecdotal and potentially device/build-specific.
- It involves a factory reset and a race/timing condition, so it is not a sensible first-line route for this project.
- No reset or timing experiment was performed or recommended.

## 3. EasyBLU and CPad-family tools

GitHub repository search found an `emtee40/EasyBLU` repository, but the available code-search results did not expose enough source or documentation to establish its purpose, supported hardware, or current compatibility.

The existing public CPadCustomizeTool source review remains relevant:
- It references BenesseExtension password-check functionality.
- The inspected DchaService AIDL did not expose a password retrieval API.
- This source review does not establish the installed tool version or exact runtime behavior on the user's tablet.

Do not assume EasyBLU, CPadCustomizeTool, and BypassDchaLock are interchangeable; they may target different layers and device generations.

## Project decision

The new community information is worth tracking, but it does not yet justify changing the practical plan. The strongest verified next step remains the ordinary Android UI check for user-level app installation. This can improve day-to-day usability without depending on password recovery or an unverified bypass.

If more evidence becomes available, prioritize:
1. Confirming the exact repository source tree and release provenance.
2. Establishing supported device/build identifiers from documentation and source metadata.
3. Static review of declared permissions, privileged APIs, state changes, and build reproducibility.
4. Separating source-level claims from device-tested results.

No instructions for password bypass, privileged state manipulation, factory-reset timing, or bootloader/security circumvention are included.

## Sources

- BypassDchaLock repository: https://github.com/s1204IT/BypassDchaLock
- EasyBLU repository: https://github.com/emtee40/EasyBLU
- CPadCustomizeTool source: https://github.com/Kobold831/CPadCustomizeTool
