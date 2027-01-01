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
