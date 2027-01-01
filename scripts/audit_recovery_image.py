#!/usr/bin/env python3
"""Static validation for the TAB-A05-BA1 Android 9 recovery image."""
import argparse
import lzma
import re
import struct
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path, PurePosixPath

PARTITION_LIMIT = 16 * 1024 * 1024
PAGE_SIZE_EXPECTED = 2048
FDT_MAGIC = b"\xd0\x0d\xfe\xed"
CORE_ELFS = [
    "sbin/android.hardware.keymaster@3.0-service",
    "sbin/android.hardware.keymaster@3.0-impl.so",
    "sbin/libkeymaster3device.so",
    "sbin/libpuresoftkeymasterdevice.so",
    "sbin/android.hardware.gatekeeper@1.0-service",
    "sbin/android.hardware.gatekeeper@1.0-impl.so",
    "sbin/hwservicemanager",
    "sbin/servicemanager",
    "sbin/ueventd",
    "sbin/adbd",
    "sbin/recovery",
    "vendor/lib64/hw/keystore.mt8168.so",
    "vendor/lib64/hw/gatekeeper.mt8168.so",
    "vendor/lib64/libtz_uree.so",
]
REQUIRED = CORE_ELFS + [
    "sbin/ld.config.txt",
    "sbin/linker64",
    "sbin/permissive.sh",
    "init.rc",
    "init.recovery.ldconfig.rc",
    "init.recovery.mksh.rc",
    "init.recovery.usb.rc",
    "init.recovery.service.rc",
    "init.recovery.vold_decrypt.rc",
    "init.recovery.vold_decrypt.keymaster-3-0.rc",
    "init.recovery.vold_decrypt.hwservicemanager.rc",
    "init.recovery.vold_decrypt.servicemanager.rc",
    "ueventd.mt8168.rc",
    "prop.default",
    "plat_hwservice_contexts",
    "vendor/manifest.xml",
]
SEARCH_DIRS = ["sbin", "system/lib64", "vendor/lib64", "odm/lib64"]
START_ELFS = CORE_ELFS


def align(value, boundary):
    return (value + boundary - 1) // boundary * boundary



def parse_android_boot_header(blob):
    """Validate the Android boot header and return kernel/ramdisk segment bounds."""
    if len(blob) < 40:
        raise ValueError("truncated Android boot image header")
    if blob[:8] != b"ANDROID!":
        raise ValueError("Android boot image magic not found")
    kernel_size, = struct.unpack_from("<I", blob, 8)
    ramdisk_size, = struct.unpack_from("<I", blob, 16)
    page_size, = struct.unpack_from("<I", blob, 36)
    if page_size != PAGE_SIZE_EXPECTED:
        raise ValueError(f"unexpected page size {page_size}")
    ramdisk_offset = align(page_size + kernel_size, page_size)
    ramdisk_end = ramdisk_offset + ramdisk_size
    if ramdisk_end > len(blob):
        raise ValueError("ramdisk segment exceeds image bounds")
    return kernel_size, ramdisk_size, page_size, ramdisk_offset, ramdisk_end


def unpack_newc(data, root):
    entries = {}
    pos = 0
    trailer_seen = False
    root_resolved = root.resolve()

    while pos < len(data):
        if pos + 110 > len(data):
            raise ValueError(f"truncated CPIO header at offset {pos}")
        hdr = data[pos:pos + 110]
        if hdr[:6] not in (b"070701", b"070702"):
            raise ValueError(f"invalid CPIO magic at offset {pos}: {hdr[:6]!r}")
        try:
            fields = [int(hdr[6 + i * 8:14 + i * 8], 16) for i in range(13)]
        except ValueError as exc:
            raise ValueError(f"invalid CPIO hex field at offset {pos}") from exc

        mode, filesize, namesize = fields[1], fields[6], fields[11]
        if namesize < 1:
            raise ValueError(f"invalid CPIO name length at offset {pos}")
        pos += 110
        name_end = pos + namesize
        if name_end > len(data):
            raise ValueError(f"CPIO name exceeds archive at offset {pos}")
        name_bytes = data[pos:name_end]
        if name_bytes[-1:] != b"\0":
            raise ValueError(f"CPIO name is not NUL-terminated at offset {pos}")
        if b"\0" in name_bytes[:-1]:
            raise ValueError(f"CPIO name contains an embedded NUL at offset {pos}")
        name = name_bytes[:-1].decode("utf-8", "surrogateescape")
        pos = align(name_end, 4)
        if pos > len(data):
            raise ValueError("CPIO name padding exceeds archive")

        payload_end = pos + filesize
        if payload_end > len(data):
            raise ValueError(f"CPIO payload exceeds archive for {name!r}")
        payload = data[pos:payload_end]
        pos = align(payload_end, 4)
        if pos > len(data):
            raise ValueError(f"CPIO payload padding exceeds archive for {name!r}")

        if hdr[:6] == b"070702" and (sum(payload) & 0xffffffff) != fields[12]:
            raise ValueError(f"CPIO CRC mismatch for {name!r}")

        if name == "TRAILER!!!":
            if filesize != 0:
                raise ValueError("CPIO trailer has a non-empty payload")
            trailer_seen = True
            break

        clean = name
        while clean.startswith("./"):
            clean = clean[2:]
        raw_parts = clean.split("/")
        parts = PurePosixPath(clean).parts
        if (
            not clean or clean.startswith("/") or "\\" in clean
            or any(part in ("", ".", "..") for part in raw_parts)
            or "/".join(parts) != clean
        ):
            raise ValueError(f"unsafe CPIO path: {name!r}")
        if clean in entries:
            raise ValueError(f"duplicate CPIO path: {clean!r}")

        path = root / clean
        parent_resolved = path.parent.resolve()
        if not parent_resolved.is_relative_to(root_resolved):
            raise ValueError(f"CPIO path escapes extraction root: {name!r}")

        # Never traverse an archive-created symlink or a non-directory ancestor.
        ancestor = root
        for component in PurePosixPath(clean).parts[:-1]:
            ancestor = ancestor / component
            if ancestor.is_symlink() or (ancestor.exists() and not ancestor.is_dir()):
                raise ValueError(f"CPIO parent path is not a directory: {name!r}")

        try:
            path.parent.mkdir(parents=True, exist_ok=True)
        except FileExistsError as exc:
            raise ValueError(f"CPIO parent path is not a directory: {name!r}") from exc

        file_type = mode & 0o170000
        if file_type == 0o040000:
            if path.is_symlink() or (path.exists() and not path.is_dir()):
                raise ValueError(f"CPIO path collides with an existing entry: {name!r}")
            path.mkdir(parents=True, exist_ok=True)
            path.chmod(mode & 0o777)
        elif path.is_symlink() or path.exists():
            raise ValueError(f"CPIO path collides with an existing entry: {name!r}")
        elif file_type == 0o120000:
            if not payload or b"\\0" in payload:
                raise ValueError(f"invalid CPIO symlink target for {name!r}")
            target = payload.decode("utf-8", "surrogateescape")
            path.symlink_to(target)
        elif file_type == 0o100000:
            path.write_bytes(payload)
            path.chmod(mode & 0o777)
        elif file_type not in (0o010000, 0o020000, 0o060000, 0o140000):
            raise ValueError(f"unsupported CPIO file type for {name!r}: {file_type:o}")
        entries[clean] = mode

    if not trailer_seen:
        raise ValueError("CPIO TRAILER!!! entry is missing")
    if any(data[pos:]):
        raise ValueError("non-zero data follows CPIO trailer")
    return entries



def read_regular_text(root, relative_path):
    """Read a ramdisk text file without following archive-created symlinks."""
    relative = PurePosixPath(relative_path)
    if relative.is_absolute() or any(part in ("", ".", "..") for part in relative.parts):
        raise ValueError(f"unsafe ramdisk file path: {relative_path!r}")
    path = root
    for part in relative.parts:
        path = path / part
        if path.is_symlink():
            raise ValueError(f"refusing to follow ramdisk symlink: {relative_path!r}")
    if not path.is_file():
        raise ValueError(f"ramdisk text file is missing or not regular: {relative_path!r}")
    return path.read_text(errors="replace")


def extract_service_stanza(lines, service_name, executable):
    """Return one init service stanza with real newline separators, or None."""
    declaration = f"service {service_name} {executable}"
    start = next(
        (i for i, line in enumerate(lines) if line.strip() == declaration),
        None,
    )
    if start is None:
        return None
    end = next(
        (
            i for i in range(start + 1, len(lines))
            if lines[i].startswith("service ") or lines[i].startswith("on ")
        ),
        len(lines),
    )
    return "\n".join(lines[start:end])






def validate_vold_imports(vold_init, required_imports, entries):
    """Require each vold-decrypt init import and its ramdisk target."""
    directives = {
        line.split("#", 1)[0].strip()
        for line in vold_init.splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    }
    errors = []
    for import_path in required_imports:
        if f"import {import_path}" not in directives:
            errors.append(f"vold-decrypt import missing: {import_path}")
        elif import_path.lstrip("/") not in entries:
            errors.append(f"vold-decrypt import target missing: {import_path}")
    return errors


def validate_usb_init_config(usb_init):
    """Require the configfs ADB trigger and an explicit adbd start command."""
    directives = {
        line.split("#", 1)[0].strip()
        for line in usb_init.splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    }
    errors = []
    trigger = "on property:sys.usb.config=adb && property:sys.usb.configfs=1"
    if trigger not in directives:
        errors.append("recovery ADB USB startup trigger missing")
    if "start adbd" not in directives:
        errors.append("recovery ADB start adbd command missing")
    return errors


def validate_init_imports(main_init, expected_imports, entries, hardware, stale_imports=()):
    """Return missing, unresolved, and stale init import errors."""
    errors = []
    directives = {
        line.split("#", 1)[0].strip()
        for line in main_init.splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    }
    for import_path in expected_imports:
        if f"import {import_path}" not in directives:
            errors.append(f"missing init import: {import_path}")
            continue
        resolved = import_path.replace("${ro.hardware}", hardware).lstrip("/")
        if resolved not in entries:
            errors.append(f"init import target missing from ramdisk: {resolved}")
    for stale_import in stale_imports:
        if f"import {stale_import}" in directives:
            errors.append(f"stale optional init import remains: {stale_import}")
    return errors


def validate_android_factory_fstab(fstab_text, fstab_name):
    """Require one /factory Android fstab row and forbid autoformat."""
    rows = [
        line.split()
        for line in fstab_text.splitlines()
        if line.strip() and not line.lstrip().startswith("#")
        and len(line.split()) >= 5 and line.split()[1] == "/factory"
    ]
    if len(rows) != 1:
        return [f"expected exactly one /factory row in {fstab_name}"]
    flags = ",".join(rows[0][3:])
    if "autoformat" in flags.split(","):
        return [f"/factory autoformat remains in {fstab_name}"]
    return []


def validate_twrp_factory_fstab(fstab_text):
    """Require one protected /factory TWRP fstab row."""
    rows = [
        line.split()
        for line in fstab_text.splitlines()
        if line.strip() and not line.lstrip().startswith("#")
        and len(line.split()) >= 4 and line.split()[0] == "/factory"
    ]
    if len(rows) != 1:
        return ["expected exactly one /factory entry in etc/twrp.fstab"]
    flags = rows[0][3]
    if "wipeingui" in flags or "formattable" in flags:
        return ["/factory is exposed as wipeable/formattable in TWRP fstab"]
    return []


def validate_recovery_service_config(service_rc):
    """Check that the generated init service launches the recovery binary."""
    if "service recovery /sbin/recovery" not in service_rc:
        return ["generated recovery service does not point to /sbin/recovery"]
    return []


def validate_recovery_properties(prop_default):
    """Check the board identity properties expected by this recovery build."""
    errors = []
    for key, value in (
        ("ro.boot.hardware", "mt8168"),
        ("ro.board.platform", "mt8168"),
    ):
        if not re.search(rf"^{re.escape(key)}={re.escape(value)}$", prop_default, re.MULTILINE):
            errors.append(f"{key}={value} missing from recovery properties")
    return errors


def validate_mtk_init_config(init_rc):
    """Return errors for MTK VINTF handoff and crypto-service readiness wiring."""
    errors = []
    required = (
        "symlink /vendor/manifest.xml /system_root/system/manifest.xml",
        "on property:init.svc.hwservicemanager=running && property:crypto.ready=1",
        "start hwservicemanager",
        "setprop crypto.ready 1",
    )
    for fragment in required:
        if fragment not in init_rc:
            errors.append(f"MTK init configuration missing: {fragment}")
    if "vendor.sys.listeners.registered" in init_rc:
        errors.append("Qualcomm TEE-listener trigger remains in the MTK init file")
    return errors


def validate_service_config(lines, service_specs, required_starts):
    """Return human-readable init service configuration errors."""
    errors = []
    for service_name, executable in service_specs.items():
        stanza = extract_service_stanza(lines, service_name, executable)
        if stanza is None:
            errors.append(f"missing service declaration: {service_name}")
        elif "seclabel u:r:recovery:s0" not in stanza:
            errors.append(f"unexpected service label for {service_name}")
    commands = {
        line.split("#", 1)[0].strip()
        for line in lines
        if line.strip() and not line.lstrip().startswith("#")
    }
    for command in required_starts:
        if command not in commands:
            errors.append(f"missing service start command: {command}")
    return errors


def dynamic_info(path):
    proc = subprocess.run(
        ["readelf", "-d", str(path)],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if proc.returncode != 0:
        return None
    needed = re.findall(r"Shared library: \[(.*?)\]", proc.stdout)
    soname = re.search(r"Library soname: \[(.*?)\]", proc.stdout)
    return needed, soname.group(1) if soname else None


def resolve_ramdisk_regular_file(root, relative_path, max_symlinks=40):
    """Resolve a ramdisk path while interpreting absolute links inside the ramdisk."""
    relative = PurePosixPath(relative_path)
    if relative.is_absolute() or any(part in ("", ".", "..") for part in relative.parts):
        return None
    root = root.resolve()
    pending = list(relative.parts)
    resolved_parts = []
    followed = 0
    while pending:
        part = pending.pop(0)
        if part in ("", "."):
            continue
        if part == "..":
            if not resolved_parts:
                return None
            resolved_parts.pop()
            continue
        resolved_parts.append(part)
        candidate = root.joinpath(*resolved_parts)
        if candidate.is_symlink():
            followed += 1
            if followed > max_symlinks:
                return None
            target = candidate.readlink()
            if target.is_absolute():
                resolved_parts = []
            else:
                resolved_parts.pop()
            pending = list(target.parts[1:] if target.is_absolute() else target.parts) + pending
            continue
        if pending and candidate.exists() and not candidate.is_dir():
            return None
    result = root.joinpath(*resolved_parts)
    if not result.is_relative_to(root) or result.is_symlink() or not result.is_file():
        return None
    return result


def resolve_elf_dependency_graph(entries, root, start_elfs, search_dirs, info_reader=dynamic_info):
    """Resolve reachable ELF dependencies using the configured directory order."""
    sonames = {}
    for rel in entries:
        path = root / rel
        if path.is_symlink() or not path.is_file():
            continue
        info = info_reader(path)
        if info and info[1]:
            sonames.setdefault(info[1], []).append(rel)

    queue = list(start_elfs)
    visited = set()
    missing_edges = []
    unreadable = []
    while queue:
        rel = queue.pop(0)
        if rel in visited:
            continue
        visited.add(rel)
        elf_path = resolve_ramdisk_regular_file(root, rel)
        if elf_path is None:
            unreadable.append(rel)
            continue
        info = info_reader(elf_path)
        if info is None:
            unreadable.append(rel)
            continue
        needed, _ = info
        for dep in needed:
            candidates = []
            for directory in search_dirs:
                candidate = f"{directory}/{dep}"
                if candidate in entries and resolve_ramdisk_regular_file(root, candidate):
                    candidates.append(candidate)
            if not candidates and dep in sonames:
                candidates = sonames[dep]
            if not candidates:
                missing_edges.append((rel, dep))
            else:
                candidate = candidates[0]
                if candidate not in visited:
                    queue.append(candidate)
    return visited, missing_edges, unreadable


def parse_fdt_properties(data):
    if len(data) < 40:
        raise ValueError("truncated FDT header")
    (
        magic, total_size, off_struct, off_strings, off_reserve,
        _version, _last_comp, _boot_cpuid, size_strings, size_struct,
    ) = struct.unpack_from(">10I", data, 0)
    if magic != 0xD00DFEED:
        raise ValueError("invalid FDT magic")
    if total_size < 40 or total_size > len(data):
        raise ValueError(f"invalid FDT total size {total_size}")
    if off_reserve < 40 or off_reserve >= total_size or off_reserve % 8:
        raise ValueError("invalid FDT reserve-map offset")
    if off_struct < 40 or off_struct % 4:
        raise ValueError("invalid FDT structure offset")
    if off_strings < 40 or off_strings % 4:
        raise ValueError("invalid FDT strings offset")
    if off_struct + size_struct > total_size:
        raise ValueError("FDT structure block exceeds total size")
    if off_strings + size_strings > total_size:
        raise ValueError("FDT strings block exceeds total size")
    if (off_struct < off_strings + size_strings
            and off_strings < off_struct + size_struct):
        raise ValueError("FDT structure and strings blocks overlap")

    reserve_end = off_reserve
    reserve_terminated = False
    while reserve_end + 16 <= total_size:
        address, size = struct.unpack_from(">QQ", data, reserve_end)
        reserve_end += 16
        if address == 0 and size == 0:
            reserve_terminated = True
            break
    if not reserve_terminated:
        raise ValueError("unterminated FDT reserve map")
    reserve_range = (off_reserve, reserve_end)
    for block_start, block_end, label in (
        (off_struct, off_struct + size_struct, "structure"),
        (off_strings, off_strings + size_strings, "strings"),
    ):
        if block_start < reserve_range[1] and reserve_range[0] < block_end:
            raise ValueError(f"FDT reserve map overlaps {label} block")

    structure = data[off_struct:off_struct + size_struct]
    strings = data[off_strings:off_strings + size_strings]
    props = {}
    stack = []
    seen_nodes = set()
    root_seen = False
    pos = 0
    ended = False
    while pos + 4 <= len(structure):
        token, = struct.unpack_from(">I", structure, pos)
        pos += 4
        if token == 1:  # FDT_BEGIN_NODE
            end = structure.find(b"\0", pos)
            if end < 0:
                raise ValueError("unterminated FDT node name")
            node_name = structure[pos:end].decode("utf-8", "replace")
            if not stack:
                if root_seen:
                    raise ValueError("multiple FDT root nodes")
                if node_name:
                    raise ValueError("FDT root node name must be empty")
                root_seen = True
            stack.append(node_name)
            node_path = "/" + "/".join(part for part in stack if part)
            if node_path in seen_nodes:
                raise ValueError(f"duplicate FDT node path {node_path}")
            seen_nodes.add(node_path)
            pos = align(end + 1, 4)
        elif token == 2:  # FDT_END_NODE
            if not stack:
                raise ValueError("unbalanced FDT end-node token")
            stack.pop()
        elif token == 3:  # FDT_PROP
            if not stack:
                raise ValueError("FDT property outside root node")
            if pos + 8 > len(structure):
                raise ValueError("truncated FDT property header")
            length, nameoff = struct.unpack_from(">II", structure, pos)
            pos += 8
            if nameoff >= len(strings):
                raise ValueError("invalid FDT property-name offset")
            name_end = strings.find(b"\0", nameoff)
            if name_end < 0:
                raise ValueError("unterminated FDT property name")
            name = strings[nameoff:name_end].decode("utf-8", "replace")
            if pos + length > len(structure):
                raise ValueError("FDT property exceeds structure block")
            value = structure[pos:pos + length]
            pos = align(pos + length, 4)
            path = "/" + "/".join(part for part in stack if part)
            key = (path, name)
            if key in props:
                raise ValueError(f"duplicate FDT property {name!r} at {path}")
            props[key] = value
        elif token == 4:  # FDT_NOP
            continue
        elif token == 9:  # FDT_END
            ended = True
            if any(structure[pos:]):
                raise ValueError("non-zero data follows FDT_END")
            break
        else:
            raise ValueError(f"unknown FDT structure token {token}")
    if not ended or stack or not root_seen:
        raise ValueError("incomplete FDT structure")
    return total_size, props


def validate_dtbo_links(base_props, overlay_props):
    """Validate DTBO external fixups and required panel/touch compatibles."""
    base_symbols = {name for (path, name) in base_props if path == "/__symbols__"}
    overlay_fixups = {name for (path, name) in overlay_props if path == "/__fixups__"}
    if not base_symbols or not overlay_fixups:
        raise ValueError("base FDT symbols or DTBO external fixups are missing")
    missing = sorted(overlay_fixups - base_symbols)
    if missing:
        raise ValueError("unresolved DTBO external fixups: " + ", ".join(missing))
    compatibles = {
        item.decode("utf-8", "replace")
        for (path, name), value in overlay_props.items()
        if name == "compatible"
        for item in value.split(bytes([0])) if item
    }
    required = {
        "mediatek,auo_wuxga_incell_dsi",
        "mediatek,kd_wuxga_incell_dsi",
        "mediatek,cap_touch",
        "novatek,NVT-ts",
    }
    missing_compatibles = sorted(required - compatibles)
    if missing_compatibles:
        raise ValueError("DTBO panel/touch compatibles missing: " + ", ".join(missing_compatibles))
    return len(base_symbols), len(overlay_fixups)


def audit_embedded_dtbo(blob, page_size, kernel_size, ramdisk_end):
    kernel_end = page_size + kernel_size
    if kernel_end > len(blob):
        raise ValueError("kernel segment exceeds image bounds")
    decompressor = zlib.decompressobj(16 + zlib.MAX_WBITS)
    try:
        decompressor.decompress(blob[page_size:kernel_end])
    except zlib.error as exc:
        raise ValueError(f"gzip kernel decompression failed: {exc}") from exc
    if not decompressor.eof:
        raise ValueError("gzip kernel stream did not terminate")
    base_fdt = decompressor.unused_data
    if not base_fdt.startswith(FDT_MAGIC):
        raise ValueError("embedded base FDT not found after compressed kernel")
    _, base_props = parse_fdt_properties(base_fdt)

    overlay_offset = blob.find(FDT_MAGIC, ramdisk_end)
    if overlay_offset < 0:
        raise ValueError("recovery DTBO FDT not found after ramdisk")
    overlay_size, overlay_props = parse_fdt_properties(blob[overlay_offset:])

    base_symbol_count, fixup_count = validate_dtbo_links(base_props, overlay_props)
    return base_symbol_count, fixup_count, overlay_size


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("image", type=Path)
    image = parser.parse_args().image
    size = image.stat().st_size
    if size > PARTITION_LIMIT:
        raise SystemExit(f"FAIL: image {size} bytes exceeds {PARTITION_LIMIT}")
    blob = image.read_bytes()
    try:
        kernel_size, ramdisk_size, page_size, ramdisk_offset, ramdisk_end = (
            parse_android_boot_header(blob)
        )
    except ValueError as exc:
        raise SystemExit(f"FAIL: {exc}")
    try:
        cpio = lzma.decompress(
            blob[ramdisk_offset:ramdisk_end], format=lzma.FORMAT_ALONE
        )
    except lzma.LZMAError as exc:
        raise SystemExit(f"FAIL: ramdisk LZMA decompression failed: {exc}")

    with tempfile.TemporaryDirectory(prefix="ctz-ramdisk-") as tmp:
        root = Path(tmp)
        entries = unpack_newc(cpio, root)
        missing = [path for path in REQUIRED if path not in entries]
        if missing:
            raise SystemExit(
                "FAIL: required ramdisk entries missing: " + ", ".join(missing)
            )

        main_init = read_regular_text(root, "init.rc")
        expected_imports = (
            "/init.recovery.ldconfig.rc",
            "/init.recovery.mksh.rc",
            "/init.recovery.usb.rc",
            "/init.recovery.service.rc",
            "/init.recovery.vold_decrypt.rc",
            "/init.recovery.\u0024{ro.hardware}.rc",
        )
        import_errors = validate_init_imports(
            main_init,
            expected_imports,
            entries,
            "mt8168",
            ("/init.recovery.logd.rc", "/init.recovery.nano.rc"),
        )
        if import_errors:
            raise SystemExit("FAIL: " + "; ".join(import_errors))

        # Guard against accidental factory-partition autoformat.
        for fstab_rel in ("etc/recovery.fstab", "fstab.mt8168"):
            if fstab_rel not in entries:
                raise SystemExit(f"FAIL: expected recovery fstab missing: {fstab_rel}")
            fstab_text = read_regular_text(root, fstab_rel)
            factory_errors = validate_android_factory_fstab(fstab_text, fstab_rel)
            if factory_errors:
                raise SystemExit("FAIL: " + "; ".join(factory_errors))

        twrp_fstab = read_regular_text(root, "etc/twrp.fstab")
        twrp_factory_errors = validate_twrp_factory_fstab(twrp_fstab)
        if twrp_factory_errors:
            raise SystemExit("FAIL: " + "; ".join(twrp_factory_errors))

        vold_init = read_regular_text(root, "init.recovery.vold_decrypt.rc")
        vold_import_errors = validate_vold_imports(
            vold_init,
            (
                "/init.recovery.vold_decrypt.keymaster-3-0.rc",
                "/init.recovery.vold_decrypt.hwservicemanager.rc",
                "/init.recovery.vold_decrypt.servicemanager.rc",
            ),
            entries,
        )
        if vold_import_errors:
            raise SystemExit("FAIL: " + "; ".join(vold_import_errors))

        usb_init = read_regular_text(root, "init.recovery.usb.rc")
        usb_errors = validate_usb_init_config(usb_init)
        if usb_errors:
            raise SystemExit("FAIL: " + "; ".join(usb_errors))

        init_rc = read_regular_text(root, "init.recovery.mt8168.rc")
        mtk_init_errors = validate_mtk_init_config(init_rc)
        if mtk_init_errors:
            raise SystemExit("FAIL: " + "; ".join(mtk_init_errors))
        service_specs = {
            "hwservicemanager": "/sbin/hwservicemanager",
            "servicemanager": "/sbin/servicemanager",
            "keymaster-3-0": "/sbin/android.hardware.keymaster@3.0-service",
            "gatekeeper-1-0": "/sbin/android.hardware.gatekeeper@1.0-service",
        }
        init_errors = validate_service_config(
            init_rc.splitlines(),
            service_specs,
            ("start keymaster-3-0", "start gatekeeper-1-0", "start servicemanager"),
        )
        if init_errors:
            raise SystemExit("FAIL: " + "; ".join(init_errors))

        recovery_service = read_regular_text(root, "init.recovery.service.rc")
        recovery_service_errors = validate_recovery_service_config(recovery_service)
        if recovery_service_errors:
            raise SystemExit("FAIL: " + "; ".join(recovery_service_errors))

        prop_default = read_regular_text(root, "prop.default")
        property_errors = validate_recovery_properties(prop_default)
        if property_errors:
            raise SystemExit("FAIL: " + "; ".join(property_errors))

        cmdline = blob[64:64 + 512].split(b"\0", 1)[0]
        extra_cmdline = blob[608:608 + 1024].split(b"\0", 1)[0]
        boot_cmdline = (cmdline + b" " + extra_cmdline).decode("ascii", "replace")
        if not re.search(r"(?:^|\s)androidboot.hardware=mt8168(?:\s|$)", boot_cmdline):
            raise SystemExit("FAIL: androidboot.hardware=mt8168 missing from boot image command line")
        if not re.search(r"(?:^|\s)androidboot.selinux=permissive(?:\s|$)", boot_cmdline):
            raise SystemExit("FAIL: recovery SELinux permissive boot argument missing")
        if not re.search(r"(?:^|\s)androidboot.dtbo_idx=0(?:\s|$)", boot_cmdline):
            raise SystemExit("FAIL: expected androidboot.dtbo_idx=0 selection missing")
        try:
            base_symbol_count, fixup_count, overlay_size = audit_embedded_dtbo(
                blob, page_size, kernel_size, ramdisk_end
            )
        except (ValueError, struct.error, zlib.error) as exc:
            raise SystemExit(f"FAIL: embedded base-FDT/DTBO audit failed: {exc}") from exc


        vendor_manifest = read_regular_text(root, "vendor/manifest.xml")
        for hal in ("android.hardware.keymaster", "android.hardware.gatekeeper"):
            if hal not in vendor_manifest:
                raise SystemExit(f"FAIL: vendor VINTF manifest missing {hal}")

        hwservice_contexts = read_regular_text(root, "plat_hwservice_contexts")
        for interface in (
            "android.hardware.keymaster::IKeymasterDevice",
            "android.hardware.gatekeeper::IGatekeeper",
        ):
            if interface not in hwservice_contexts:
                raise SystemExit(f"FAIL: missing HIDL service context for {interface}")

        ueventd_mtk = read_regular_text(root, "ueventd.mt8168.rc")
        if not re.search(r"^/dev/trustzone\s+0660\s+system\s+drmrpc$", ueventd_mtk, re.MULTILINE):
            raise SystemExit("FAIL: MT8168 TrustZone ueventd permission rule missing")

        config = read_regular_text(root, "sbin/ld.config.txt")
        if "namespace.default.search.paths  = /sbin" not in config:
            raise SystemExit("FAIL: linker config does not search /sbin")
        if "namespace.default.search.paths += /vendor/${LIB}" not in config:
            raise SystemExit("FAIL: linker config does not search vendor libraries")

        visited, missing_edges, unreadable = resolve_elf_dependency_graph(
            entries, root, START_ELFS, SEARCH_DIRS
        )
        if unreadable:
            raise SystemExit(
                "FAIL: required ELF is unreadable: " + ", ".join(unreadable)
            )

        if missing_edges:
            for source, dep in missing_edges:
                print(f"UNRESOLVED: {source} -> {dep}", file=sys.stderr)
            raise SystemExit("FAIL: unresolved ELF dependency edges")

    print(
        f"PASS: recovery.img size={size}; ramdisk entries={len(entries)}; "
        f"recursive ELF objects={len(visited)}"
    )
    print("PASS: MTK HAL closure, HIDL/VINTF, init imports, ADB path, TrustZone rule and boot properties present")
    print("PASS: /factory autoformat absent from recovery fstabs and not wipeable/formattable in TWRP fstab")
    print(f"PASS: embedded DTBO fixups resolved: {fixup_count}/{fixup_count}; base symbols={base_symbol_count}; overlay bytes={overlay_size}")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as exc:
        raise SystemExit(f"FAIL: {exc}") from exc
