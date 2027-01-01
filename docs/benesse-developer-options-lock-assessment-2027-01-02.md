# Developer Options password gate: source assessment (2027-01-02)

Target: TAB-A05-BA1 / CTZ / Android 9 / build 01.01.000.

## Result

The available public CPad Customize Tool source indicates that the password gate is tied to a Benesse-specific Android framework extension, not merely to an ordinary application preference or a plaintext password file.

Evidence in the public source:
- `Common.java` references `android.os.BenesseExtension` and checks whether the framework exposes a password-check method.
- The tool's developer-settings UI is conditional on the Android developer-settings state and Benesse-specific setup state.
- The tool declares the vendor permission `jp.co.benesse.dcha.permission.ACCESS_SYSTEM` and the privileged Android setting permission `WRITE_SECURE_SETTINGS`.
- The bundled DchaService AIDL interface exposes device-management functions such as preferred HOME selection, app install/uninstall, setup status, reboot, and navigation-bar visibility. It does not declare a password-retrieval method.

Source links:
- https://github.com/Kobold831/CPadCustomizeTool/blob/main/app/src/main/java/com/saradabar/cpadcustomizetool/util/Common.java
- https://github.com/Kobold831/CPadCustomizeTool/blob/main/app/src/main/java/com/saradabar/cpadcustomizetool/view/flagment/UtilFragment.java
- https://github.com/Kobold831/CPadCustomizeTool/blob/main/app/src/main/AndroidManifest.xml
- https://github.com/Kobold831/CPadCustomizeTool/blob/main/svc/src/main/aidl/jp/co/benesse/dcha/dchaservice/IDchaService.aidl

## Implications

- A generic password-finder APK or copying a folder onto the tablet is not a credible way to recover this credential: the public source points to a framework/vendor check, and the exposed service interface does not provide a password-read operation.
- The public CPad Customize Tool repository currently declares version 2.9.0, but the version installed on the tablet has not been confirmed. Do not assume source behavior exactly matches the installed build.
- SetupLogin is documented as an initial-state app-install flow using a Benesse test-environment file. Its documentation does not describe developer-password recovery.
  - https://github.com/Kobold831/SetupLogin/blob/master/docs/README.md
- Existing observations of locked bootloader and green verified boot remain unchanged. No conclusion about password removability can be drawn from those boot-state values alone.

## Next decision

Stop pursuing generic password recovery applications and do not factory-reset solely to try to remove this gate. Continue with a clean separation between:
1. ordinary, user-facing customization already exposed by the installed stock apps;
2. features that require the vendor's privileged DchaService / framework permission path;
3. changes requiring security-control bypass or protected system modification, which are outside this project phase.

No device state was changed for this assessment. This is a static source review only.
