#!/usr/bin/env python3
"""Unit tests for the defensive newc CPIO extractor."""
import tempfile
import unittest
from pathlib import Path
import struct

from audit_recovery_image import parse_android_boot_header, extract_service_stanza, unpack_newc, resolve_elf_dependency_graph, validate_android_factory_fstab, parse_fdt_properties, validate_init_imports, validate_mtk_init_config, validate_recovery_properties, validate_recovery_service_config, validate_service_config, validate_twrp_factory_fstab, validate_usb_init_config, validate_vold_imports, validate_dtbo_links, read_regular_text


def align4(value):
    return (value + 3) & ~3


def record(name, payload=b"", mode=0o100644, crc=False):
    name_bytes = name.encode("utf-8") + b"\0"
    fields = [
        1, mode, 0, 0, 1, 0, len(payload),
        0, 0, 0, 0, len(name_bytes),
        sum(payload) & 0xffffffff if crc else 0,
    ]
    magic = b"070702" if crc else b"070701"
    header = magic + b"".join(f"{value:08x}".encode("ascii") for value in fields)
    data = header + name_bytes
    data += b"\0" * (align4(len(data)) - len(data))
    data += payload
    data += b"\0" * (align4(len(data)) - len(data))
    return data


def archive(*records):
    return b"".join(records) + record("TRAILER!!!", mode=0)


class NewcExtractorTests(unittest.TestCase):
    def extract(self, data):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name) / "root"
        root.mkdir()
        return unpack_newc(data, root), root

    def assert_rejected(self, data, message_fragment):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "root"
            root.mkdir()
            with self.assertRaisesRegex(ValueError, message_fragment):
                unpack_newc(data, root)

    def test_valid_regular_file_and_nested_path(self):
        entries, root = self.extract(archive(
            record("etc/config", b"ok"),
            record("sbin/tool", b"binary", mode=0o100755),
        ))
        self.assertIn("etc/config", entries)
        self.assertEqual((root / "etc/config").read_bytes(), b"ok")
        self.assertEqual((root / "sbin/tool").read_bytes(), b"binary")
        self.assertEqual((root / "sbin/tool").stat().st_mode & 0o777, 0o755)

    def test_crc_archive(self):
        entries, root = self.extract(archive(record("crc.txt", b"checksum", crc=True)))
        self.assertIn("crc.txt", entries)
        self.assertEqual((root / "crc.txt").read_bytes(), b"checksum")

    def test_bad_magic_rejected(self):
        data = bytearray(archive(record("ok")))
        data[0:6] = b"BADBAD"
        self.assert_rejected(bytes(data), "invalid CPIO magic")

    def test_missing_name_nul_rejected(self):
        data = bytearray(archive(record("x")))
        data[110 + 1] = ord("z")
        self.assert_rejected(bytes(data), "not NUL-terminated")

    def test_truncated_payload_rejected(self):
        data = record("payload", b"123456")
        self.assert_rejected(data[:align4(110 + len(b"payload\0")) + 2], "payload exceeds archive")

    def test_checksum_mismatch_rejected(self):
        data = bytearray(archive(record("crc.txt", b"checksum", crc=True)))
        payload_offset = align4(110 + len(b"crc.txt\0"))
        data[payload_offset] ^= 1
        self.assert_rejected(bytes(data), "CRC mismatch")

    def test_missing_trailer_rejected(self):
        self.assert_rejected(record("no-trailer"), "TRAILER!!! entry is missing")

    def test_parent_traversal_rejected(self):
        self.assert_rejected(archive(record("../outside")), "unsafe CPIO path")

    def test_absolute_path_rejected(self):
        self.assert_rejected(archive(record("/outside")), "unsafe CPIO path")

    def test_embedded_nul_in_name_rejected(self):
        self.assert_rejected(archive(record("safe" + chr(0) + "alias")), "embedded NUL")

    def test_repeated_separator_path_rejected(self):
        self.assert_rejected(archive(record("etc//config")), "unsafe CPIO path")

    def test_dot_component_path_rejected(self):
        self.assert_rejected(archive(record("etc/./config")), "unsafe CPIO path")

    def test_duplicate_entry_rejected(self):
        self.assert_rejected(
            archive(record("same", b"one"), record("same", b"two")),
            "duplicate CPIO path",
        )

    def test_symlink_parent_escape_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "root"
            root.mkdir()
            data = archive(
                record("pivot", b"../outside", mode=0o120777),
                record("pivot/file", b"must-not-write"),
            )
            with self.assertRaisesRegex(ValueError, "escapes extraction root"):
                unpack_newc(data, root)
            self.assertFalse((Path(temp) / "outside" / "file").exists())


    def test_truncated_header_rejected(self):
        self.assert_rejected(b"070701", "truncated CPIO header")

    def test_invalid_hex_field_rejected(self):
        data = bytearray(archive(record("file")))
        data[6] = ord("g")
        self.assert_rejected(bytes(data), "invalid CPIO hex field")

    def test_zero_name_length_rejected(self):
        data = bytearray(archive(record("file")))
        data[94:102] = b"00000000"
        self.assert_rejected(bytes(data), "invalid CPIO name length")

    def test_trailer_payload_rejected(self):
        self.assert_rejected(record("TRAILER!!!", b"junk", mode=0), "non-empty payload")

    def test_nonzero_data_after_trailer_rejected(self):
        self.assert_rejected(archive(record("file")) + b"\\x01", "non-zero data follows")

    def test_unsupported_file_type_rejected(self):
        self.assert_rejected(
            archive(record("unsupported", mode=0o030644)),
            "unsupported CPIO file type",
        )

    def test_symlink_is_materialized_as_symlink(self):
        entries, root = self.extract(
            archive(record("target", b"contents"), record("link", b"target", mode=0o120777))
        )
        self.assertIn("link", entries)
        self.assertTrue((root / "link").is_symlink())
        self.assertEqual((root / "link").read_text(), "contents")

    def test_regular_file_cannot_be_used_as_parent(self):
        self.assert_rejected(
            archive(record("node", b"file"), record("node/child", b"data")),
            "parent path is not a directory",
        )

    def test_explicit_directory_is_materialized(self):
        entries, root = self.extract(archive(record("empty", mode=0o040755)))
        self.assertIn("empty", entries)
        self.assertTrue((root / "empty").is_dir())

    def test_directory_entry_after_implicit_parent_is_accepted(self):
        entries, root = self.extract(archive(
            record("nested/file", b"data"),
            record("nested", mode=0o040755),
        ))
        self.assertIn("nested", entries)
        self.assertTrue((root / "nested").is_dir())
        self.assertEqual((root / "nested/file").read_bytes(), b"data")

    def test_symlink_target_with_nul_is_rejected(self):
        self.assert_rejected(
            archive(record("link", b"target\\0suffix", mode=0o120777)),
            "invalid CPIO symlink target",
        )


class InitServiceStanzaTests(unittest.TestCase):
    def test_multiline_stanza_preserves_real_newlines(self):
        lines = [
            "service keymaster-3-0 /sbin/keymaster",
            "    class late_start",
            "    user root",
            "    seclabel u:r:recovery:s0",
            "on property:crypto.ready=1",
            "    start keymaster-3-0",
        ]
        stanza = extract_service_stanza(lines, "keymaster-3-0", "/sbin/keymaster")
        self.assertEqual(
            stanza,
            "service keymaster-3-0 /sbin/keymaster\n"
            "    class late_start\n"
            "    user root\n"
            "    seclabel u:r:recovery:s0",
        )
        self.assertIn("\n    seclabel", stanza)

    def test_next_service_terminates_current_stanza(self):
        lines = [
            "service first /sbin/first",
            "    user root",
            "service second /sbin/second",
            "    seclabel u:r:recovery:s0",
        ]
        stanza = extract_service_stanza(lines, "first", "/sbin/first")
        self.assertNotIn("seclabel", stanza)

    def test_next_action_terminates_current_stanza(self):
        lines = [
            "service first /sbin/first",
            "    user root",
            "on boot",
            "    start first",
        ]
        stanza = extract_service_stanza(lines, "first", "/sbin/first")
        self.assertNotIn("start first", stanza)

    def test_missing_service_returns_none(self):
        self.assertIsNone(
            extract_service_stanza(["service other /sbin/other"], "wanted", "/sbin/wanted")
        )


class InitServiceValidationTests(unittest.TestCase):
    def setUp(self):
        self.specs = {
            "hwservicemanager": "/sbin/hwservicemanager",
            "keymaster-3-0": "/sbin/keymaster",
        }
        self.starts = ("start hwservicemanager", "start keymaster-3-0")
        self.valid_lines = [
            "service hwservicemanager /sbin/hwservicemanager",
            "    seclabel u:r:recovery:s0",
            "service keymaster-3-0 /sbin/keymaster",
            "    seclabel u:r:recovery:s0",
            "on boot",
            "    start hwservicemanager",
            "    start keymaster-3-0",
        ]

    def test_valid_service_configuration(self):
        self.assertEqual(
            validate_service_config(self.valid_lines, self.specs, self.starts),
            [],
        )

    def test_missing_service_is_reported(self):
        lines = [line for line in self.valid_lines if not line.startswith("service keymaster")]
        lines = [line for line in lines if "seclabel" not in line or "hwservicemanager" in line]
        errors = validate_service_config(lines, self.specs, self.starts)
        self.assertIn("missing service declaration: keymaster-3-0", errors)

    def test_wrong_service_label_is_reported(self):
        lines = list(self.valid_lines)
        lines[3] = "    seclabel u:r:init:s0"
        errors = validate_service_config(lines, self.specs, self.starts)
        self.assertIn("unexpected service label for keymaster-3-0", errors)

    def test_missing_start_command_is_reported(self):
        lines = [line for line in self.valid_lines if "start keymaster-3-0" not in line]
        errors = validate_service_config(lines, self.specs, self.starts)
        self.assertIn("missing service start command: start keymaster-3-0", errors)


    def test_comments_do_not_satisfy_required_start(self):
        lines = [
            line for line in self.valid_lines
            if line.strip() != "start keymaster-3-0"
        ]
        lines.append("# start keymaster-3-0")
        errors = validate_service_config(lines, self.specs, self.starts)
        self.assertIn("missing service start command: start keymaster-3-0", errors)

    def test_start_command_must_match_exact_line(self):
        lines = list(self.valid_lines)
        lines = [
            "    start keymaster-3-0-extra" if line.strip() == "start keymaster-3-0" else line
            for line in lines
        ]
        errors = validate_service_config(lines, self.specs, self.starts)
        self.assertIn("missing service start command: start keymaster-3-0", errors)

    def test_start_command_allows_trailing_comment(self):
        lines = [
            "    start keymaster-3-0 # start keymaster after crypto is ready"
            if line.strip() == "start keymaster-3-0" else line
            for line in self.valid_lines
        ]
        self.assertEqual(validate_service_config(lines, self.specs, self.starts), [])

    def test_service_stanza_preserves_comments_and_blank_lines(self):
        lines = [
            "service keymaster-3-0 /sbin/keymaster",
            "    # keep this comment",
            "",
            "    seclabel u:r:recovery:s0",
            "on boot",
        ]
        stanza = extract_service_stanza(lines, "keymaster-3-0", "/sbin/keymaster")
        self.assertIn("# keep this comment", stanza)
        self.assertIn("\n\n", stanza)


class InitImportValidationTests(unittest.TestCase):
    def setUp(self):
        self.expected = (
            "/init.recovery.usb.rc",
            "/init.recovery.${ro.hardware}.rc",
        )
        self.entries = {
            "init.recovery.usb.rc": 0,
            "init.recovery.mt8168.rc": 0,
        }

    def test_all_imports_and_targets_resolve(self):
        main_init = (
            "import /init.recovery.usb.rc\n"
            "import /init.recovery.${ro.hardware}.rc\n"
        )
        self.assertEqual(
            validate_init_imports(main_init, self.expected, self.entries, "mt8168"),
            [],
        )

    def test_missing_import_directive_is_reported(self):
        errors = validate_init_imports(
            "import /init.recovery.usb.rc",
            self.expected,
            self.entries,
            "mt8168",
        )
        self.assertIn("missing init import: /init.recovery.${ro.hardware}.rc", errors)

    def test_missing_import_target_is_reported(self):
        entries = {"init.recovery.usb.rc": 0}
        main_init = (
            "import /init.recovery.usb.rc\n"
            "import /init.recovery.${ro.hardware}.rc"
        )
        errors = validate_init_imports(main_init, self.expected, entries, "mt8168")
        self.assertIn("init import target missing from ramdisk: init.recovery.mt8168.rc", errors)

    def test_stale_import_is_reported(self):
        main_init = (
            "import /init.recovery.usb.rc\n"
            "import /init.recovery.${ro.hardware}.rc\n"
            "import /init.recovery.logd.rc"
        )
        errors = validate_init_imports(
            main_init, self.expected, self.entries, "mt8168",
            ("/init.recovery.logd.rc",),
        )
        self.assertIn("stale optional init import remains: /init.recovery.logd.rc", errors)


class MtkInitValidationTests(unittest.TestCase):
    def setUp(self):
        self.valid = "\n".join((
            "symlink /vendor/manifest.xml /system_root/system/manifest.xml",
            "on property:init.svc.hwservicemanager=running && property:crypto.ready=1",
            "start hwservicemanager",
            "setprop crypto.ready 1",
        ))

    def test_valid_mtk_init_config(self):
        self.assertEqual(validate_mtk_init_config(self.valid), [])

    def test_missing_vintf_handoff_is_reported(self):
        text = self.valid.replace(
            "symlink /vendor/manifest.xml /system_root/system/manifest.xml", ""
        )
        errors = validate_mtk_init_config(text)
        self.assertTrue(any("VINTF" in error or "symlink" in error for error in errors))

    def test_missing_crypto_ready_trigger_is_reported(self):
        text = self.valid.replace(
            "on property:init.svc.hwservicemanager=running && property:crypto.ready=1", ""
        )
        errors = validate_mtk_init_config(text)
        self.assertTrue(any("crypto.ready=1" in error for error in errors))

    def test_missing_hwservicemanager_start_is_reported(self):
        text = self.valid.replace("start hwservicemanager", "")
        errors = validate_mtk_init_config(text)
        self.assertTrue(any("start hwservicemanager" in error for error in errors))

    def test_qualcomm_trigger_is_rejected(self):
        errors = validate_mtk_init_config(
            self.valid + "\nvendor.sys.listeners.registered"
        )
        self.assertIn("Qualcomm TEE-listener trigger remains in the MTK init file", errors)


class RecoveryServiceAndPropertyTests(unittest.TestCase):
    def test_recovery_service_points_to_expected_binary(self):
        self.assertEqual(
            validate_recovery_service_config("service recovery /sbin/recovery\n    class main"),
            [],
        )

    def test_wrong_recovery_binary_is_reported(self):
        errors = validate_recovery_service_config("service recovery /system/bin/recovery")
        self.assertTrue(any("/sbin/recovery" in error for error in errors))

    def test_required_board_properties(self):
        props = "ro.boot.hardware=mt8168\nro.board.platform=mt8168\n"
        self.assertEqual(validate_recovery_properties(props), [])

    def test_wrong_or_missing_board_property_is_reported(self):
        props = "ro.boot.hardware=mt8168\nro.board.platform=mt6893\n"
        errors = validate_recovery_properties(props)
        self.assertIn("ro.board.platform=mt8168 missing from recovery properties", errors)

    def test_property_substring_does_not_satisfy_exact_match(self):
        props = "xro.boot.hardware=mt8168\nro.board.platform=mt8168"
        errors = validate_recovery_properties(props)
        self.assertIn("ro.boot.hardware=mt8168 missing from recovery properties", errors)


class FactoryFstabProtectionTests(unittest.TestCase):
    def setUp(self):
        self.expected = (
            "/init.recovery.usb.rc",
            "/init.recovery.${ro.hardware}.rc",
        )
        self.entries = {
            "init.recovery.usb.rc": 0,
            "init.recovery.mt8168.rc": 0,
        }

    def test_android_factory_row_without_autoformat(self):
        text = "# comment\n/dev/block/by-name/factory /factory ext4 ro wait,check"
        self.assertEqual(validate_android_factory_fstab(text, "fstab.mt8168"), [])

    def test_android_factory_autoformat_is_rejected(self):
        text = "/dev/block/by-name/factory /factory ext4 rw wait,autoformat"
        errors = validate_android_factory_fstab(text, "fstab.mt8168")
        self.assertIn("/factory autoformat remains in fstab.mt8168", errors)

    def test_android_duplicate_factory_rows_are_rejected(self):
        row = "/dev/block/by-name/factory /factory ext4 ro wait"
        errors = validate_android_factory_fstab(row + "\n" + row, "recovery.fstab")
        self.assertIn("expected exactly one /factory row in recovery.fstab", errors)

    def test_twrp_factory_entry_is_protected(self):
        self.assertEqual(
            validate_twrp_factory_fstab("/factory ext4 /dev/block/by-name/factory flags=display"),
            [],
        )

    def test_twrp_wipeable_factory_entry_is_rejected(self):
        errors = validate_twrp_factory_fstab(
            "/factory ext4 /dev/block/by-name/factory flags=wipeingui"
        )
        self.assertIn("/factory is exposed as wipeable/formattable in TWRP fstab", errors)


    def test_commented_import_does_not_satisfy_requirement(self):
        main_init = (
            "# import /init.recovery.usb.rc\n"
            "import /init.recovery.${ro.hardware}.rc"
        )
        errors = validate_init_imports(main_init, self.expected, self.entries, "mt8168")
        self.assertIn("missing init import: /init.recovery.usb.rc", errors)

    def test_import_name_substring_does_not_satisfy_requirement(self):
        main_init = (
            "import /init.recovery.usb.rc.extra\n"
            "import /init.recovery.${ro.hardware}.rc"
        )
        errors = validate_init_imports(main_init, self.expected, self.entries, "mt8168")
        self.assertIn("missing init import: /init.recovery.usb.rc", errors)


class UsbInitValidationTests(unittest.TestCase):
    def test_valid_usb_adb_configuration(self):
        text = (
            "on property:sys.usb.config=adb && property:sys.usb.configfs=1\n"
            "    start adbd"
        )
        self.assertEqual(validate_usb_init_config(text), [])

    def test_commented_adbd_start_is_rejected(self):
        text = (
            "on property:sys.usb.config=adb && property:sys.usb.configfs=1\n"
            "    # start adbd"
        )
        errors = validate_usb_init_config(text)
        self.assertIn("recovery ADB start adbd command missing", errors)

    def test_partial_trigger_does_not_match(self):
        text = (
            "on property:sys.usb.config=adb && property:sys.usb.configfs=1-extra\n"
            "    start adbd"
        )
        errors = validate_usb_init_config(text)
        self.assertIn("recovery ADB USB startup trigger missing", errors)


class VoldImportValidationTests(unittest.TestCase):
    def setUp(self):
        self.required = (
            "/init.recovery.vold_decrypt.keymaster-3-0.rc",
            "/init.recovery.vold_decrypt.hwservicemanager.rc",
        )
        self.entries = {
            "init.recovery.vold_decrypt.keymaster-3-0.rc": 0,
            "init.recovery.vold_decrypt.hwservicemanager.rc": 0,
        }
        self.config = (
            "import /init.recovery.vold_decrypt.keymaster-3-0.rc\n"
            "import /init.recovery.vold_decrypt.hwservicemanager.rc"
        )

    def test_all_vold_imports_resolve(self):
        self.assertEqual(validate_vold_imports(self.config, self.required, self.entries), [])

    def test_missing_vold_import_is_reported(self):
        text = "import /init.recovery.vold_decrypt.keymaster-3-0.rc"
        errors = validate_vold_imports(text, self.required, self.entries)
        self.assertIn(
            "vold-decrypt import missing: /init.recovery.vold_decrypt.hwservicemanager.rc",
            errors,
        )

    def test_missing_vold_import_target_is_reported(self):
        entries = {"init.recovery.vold_decrypt.keymaster-3-0.rc": 0}
        errors = validate_vold_imports(self.config, self.required, entries)
        self.assertIn(
            "vold-decrypt import target missing: /init.recovery.vold_decrypt.hwservicemanager.rc",
            errors,
        )

    def test_commented_vold_import_is_rejected(self):
        text = (
            "# import /init.recovery.vold_decrypt.keymaster-3-0.rc\n"
            "import /init.recovery.vold_decrypt.hwservicemanager.rc"
        )
        errors = validate_vold_imports(text, self.required, self.entries)
        self.assertIn(
            "vold-decrypt import missing: /init.recovery.vold_decrypt.keymaster-3-0.rc",
            errors,
        )


def make_fdt(structure, strings=b"compatible\0"):
    reserve_map = bytes(16)  # terminating zero address/size pair
    struct_offset = 40 + len(reserve_map)
    strings_offset = align4(struct_offset + len(structure))
    padding = bytes(strings_offset - struct_offset - len(structure))
    total = strings_offset + len(strings)
    header = struct.pack(
        ">10I",
        0xD00DFEED, total, struct_offset, strings_offset, 40,
        17, 16, 0, len(strings), len(structure),
    )
    return header + reserve_map + structure + padding + strings


def fdt_node_property(value=b"demo\0"):
    structure = struct.pack(">I", 1) + b"\0\0\0\0"
    structure += struct.pack(">III", 3, len(value), 0) + value
    structure += b"\0" * ((-len(value)) % 4)
    structure += struct.pack(">II", 2, 9)
    return structure


class ElfDependencyGraphTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for rel in ("sbin/app", "sbin/liba.so", "vendor/lib64/libb.so"):
            path = self.root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"fixture")
        self.entries = {
            "sbin/app": 0,
            "sbin/liba.so": 0,
            "vendor/lib64/libb.so": 0,
        }

    def reader(self, mapping):
        def read(path):
            return mapping.get(path.relative_to(self.root).as_posix())
        return read

    def test_recursive_dependencies_resolve_in_search_order(self):
        info = self.reader({
            "sbin/app": (["liba.so"], None),
            "sbin/liba.so": (["libb.so"], "liba.so"),
            "vendor/lib64/libb.so": ([], "libb.so"),
        })
        visited, missing, unreadable = resolve_elf_dependency_graph(
            self.entries, self.root, ["sbin/app"], ["sbin", "vendor/lib64"], info
        )
        self.assertEqual(visited, {"sbin/app", "sbin/liba.so", "vendor/lib64/libb.so"})
        self.assertEqual(missing, [])
        self.assertEqual(unreadable, [])

    def test_missing_dependency_is_reported_as_edge(self):
        info = self.reader({"sbin/app": (["libmissing.so"], None)})
        visited, missing, unreadable = resolve_elf_dependency_graph(
            self.entries, self.root, ["sbin/app"], ["sbin"], info
        )
        self.assertEqual(visited, {"sbin/app"})
        self.assertEqual(missing, [("sbin/app", "libmissing.so")])
        self.assertEqual(unreadable, [])

    def test_unreadable_start_elf_is_reported(self):
        info = self.reader({})
        visited, missing, unreadable = resolve_elf_dependency_graph(
            self.entries, self.root, ["sbin/app"], ["sbin"], info
        )
        self.assertEqual(visited, {"sbin/app"})
        self.assertEqual(unreadable, ["sbin/app"])
        self.assertEqual(missing, [])

    def test_internal_relative_symlink_start_elf_resolves(self):
        app = self.root / "sbin/app"
        app.unlink()
        app.symlink_to("../init")
        (self.root / "init").write_bytes(b"init binary")
        self.entries["init"] = 0
        info = self.reader({"init": ([], None)})
        visited, missing, unreadable = resolve_elf_dependency_graph(
            self.entries, self.root, ["sbin/app"], ["sbin"], info
        )
        self.assertEqual(visited, {"sbin/app"})
        self.assertEqual(unreadable, [])
        self.assertEqual(missing, [])

    def test_internal_absolute_symlink_is_root_relative(self):
        app = self.root / "sbin/app"
        app.unlink()
        app.symlink_to("/system/bin/app")
        target = self.root / "system/bin/app"
        target.parent.mkdir(parents=True)
        target.write_bytes(b"init binary")
        self.entries["system/bin/app"] = 0
        info = self.reader({"system/bin/app": ([], None)})
        visited, missing, unreadable = resolve_elf_dependency_graph(
            self.entries, self.root, ["sbin/app"], ["sbin"], info
        )
        self.assertEqual(visited, {"sbin/app"})
        self.assertEqual(unreadable, [])
        self.assertEqual(missing, [])

    def test_symlink_escape_is_rejected_without_reading_target(self):
        app = self.root / "sbin/app"
        app.unlink()
        app.symlink_to("../../outside")
        def fail_if_outside_root(path):
            if not path.is_relative_to(self.root):
                raise AssertionError("unsafe symlink target must not reach the ELF reader")
            return None
        visited, missing, unreadable = resolve_elf_dependency_graph(
            self.entries, self.root, ["sbin/app"], ["sbin"], fail_if_outside_root
        )
        self.assertEqual(visited, {"sbin/app"})
        self.assertEqual(unreadable, ["sbin/app"])
        self.assertEqual(missing, [])

    def test_search_directory_order_is_preserved(self):
        (self.root / "vendor/lib64/liba.so").parent.mkdir(parents=True, exist_ok=True)
        (self.root / "vendor/lib64/liba.so").write_bytes(b"second")
        self.entries["vendor/lib64/liba.so"] = 0
        info = self.reader({
            "sbin/app": (["liba.so"], None),
            "sbin/liba.so": ([], "liba.so"),
            "vendor/lib64/liba.so": ([], "liba.so"),
        })
        visited, missing, unreadable = resolve_elf_dependency_graph(
            self.entries, self.root, ["sbin/app"], ["vendor/lib64", "sbin"], info
        )
        self.assertIn("vendor/lib64/liba.so", visited)
        self.assertNotIn("sbin/liba.so", visited)
        self.assertEqual(missing, [])
        self.assertEqual(unreadable, [])

    def test_soname_fallback_finds_library_outside_search_dirs(self):
        info = self.reader({
            "sbin/app": (["libb.so"], None),
            "vendor/lib64/libb.so": ([], "libb.so"),
        })
        visited, missing, unreadable = resolve_elf_dependency_graph(
            self.entries, self.root, ["sbin/app"], ["sbin"], info
        )
        self.assertIn("vendor/lib64/libb.so", visited)
        self.assertEqual(missing, [])
        self.assertEqual(unreadable, [])

    def test_dependency_cycles_terminate(self):
        info = self.reader({
            "sbin/app": (["liba.so"], None),
            "sbin/liba.so": (["app"], "liba.so"),
        })
        visited, missing, unreadable = resolve_elf_dependency_graph(
            self.entries, self.root, ["sbin/app"], ["sbin"], info
        )
        self.assertEqual(visited, {"sbin/app", "sbin/liba.so"})
        self.assertEqual(missing, [])
        self.assertEqual(unreadable, [])


class SafeRamdiskReadTests(unittest.TestCase):
    def test_regular_file_is_read(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "config.rc").write_text("on boot")
            self.assertEqual(read_regular_text(root, "config.rc"), "on boot")

    def test_symlink_leaf_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "root"
            root.mkdir()
            outside = Path(temp) / "outside"
            outside.write_text("do not read")
            (root / "config.rc").symlink_to(outside)
            with self.assertRaisesRegex(ValueError, "refusing to follow ramdisk symlink"):
                read_regular_text(root, "config.rc")

    def test_symlink_parent_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "root"
            root.mkdir()
            outside = Path(temp) / "outside"
            outside.mkdir()
            (outside / "config.rc").write_text("do not read")
            (root / "link").symlink_to(outside, target_is_directory=True)
            with self.assertRaisesRegex(ValueError, "refusing to follow ramdisk symlink"):
                read_regular_text(root, "link/config.rc")

    def test_parent_traversal_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            with self.assertRaisesRegex(ValueError, "unsafe ramdisk file path"):
                read_regular_text(root, "../outside")


class AndroidBootHeaderTests(unittest.TestCase):
    def make_image(self, length=4100):
        blob = bytearray(length)
        blob[:8] = b"ANDROID!"
        struct.pack_into("<I", blob, 8, 1)
        struct.pack_into("<I", blob, 16, 4)
        struct.pack_into("<I", blob, 36, 2048)
        return bytes(blob)

    def test_valid_header_returns_segment_bounds(self):
        result = parse_android_boot_header(self.make_image())
        self.assertEqual(result, (1, 4, 2048, 4096, 4100))

    def test_truncated_header_rejected(self):
        with self.assertRaisesRegex(ValueError, "truncated Android boot image header"):
            parse_android_boot_header(b"ANDROID!")

    def test_invalid_magic_rejected(self):
        with self.assertRaisesRegex(ValueError, "Android boot image magic"):
            parse_android_boot_header(b"NOTBOOT!" + self.make_image()[8:])

    def test_unexpected_page_size_rejected(self):
        blob = bytearray(self.make_image())
        struct.pack_into("<I", blob, 36, 4096)
        with self.assertRaisesRegex(ValueError, "unexpected page size 4096"):
            parse_android_boot_header(bytes(blob))

    def test_ramdisk_out_of_bounds_rejected(self):
        blob = bytearray(self.make_image(4099))
        with self.assertRaisesRegex(ValueError, "ramdisk segment exceeds image bounds"):
            parse_android_boot_header(bytes(blob))

    def test_kernel_size_that_pushes_ramdisk_past_image_is_rejected(self):
        blob = bytearray(self.make_image())
        struct.pack_into("<I", blob, 8, 0xffffffff)
        with self.assertRaisesRegex(ValueError, "ramdisk segment exceeds image bounds"):
            parse_android_boot_header(bytes(blob))


class DtboLinkValidationTests(unittest.TestCase):
    def test_all_required_links_and_compatibles_pass(self):
        base = {("/__symbols__", "lcd0"): b"/lcd@0"}
        required = (
            "mediatek,auo_wuxga_incell_dsi",
            "mediatek,kd_wuxga_incell_dsi",
            "mediatek,cap_touch",
            "novatek,NVT-ts",
        )
        overlay = {("/__fixups__", "lcd0"): b"/fragment@0:target:0"}
        overlay[("/panel", "compatible")] = b"\0".join(x.encode() for x in required) + b"\0"
        self.assertEqual(validate_dtbo_links(base, overlay), (1, 1))

    def test_unresolved_fixup_is_rejected(self):
        base = {("/__symbols__", "lcd0"): b"/lcd@0"}
        overlay = {("/__fixups__", "missing"): b"/fragment@0"}
        with self.assertRaisesRegex(ValueError, "unresolved DTBO external fixups"):
            validate_dtbo_links(base, overlay)

    def test_missing_compatible_is_rejected(self):
        base = {("/__symbols__", "lcd0"): b"/lcd@0"}
        overlay = {("/__fixups__", "lcd0"): b"/fragment@0"}
        overlay[("/panel", "compatible")] = b"mediatek,auo_wuxga_incell_dsi\0"
        with self.assertRaisesRegex(ValueError, "DTBO panel/touch compatibles missing"):
            validate_dtbo_links(base, overlay)

    def test_empty_symbol_or_fixup_tables_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "base FDT symbols or DTBO external fixups"):
            validate_dtbo_links({}, {("/__fixups__", "lcd0"): b"x"})


class FdtParserTests(unittest.TestCase):
    def test_valid_fdt_property(self):
        blob = make_fdt(fdt_node_property())
        size, props = parse_fdt_properties(blob)
        self.assertEqual(size, len(blob))
        self.assertEqual(props[("/", "compatible")], b"demo\0")

    def test_nonempty_root_node_name_rejected(self):
        structure = struct.pack(">I", 1) + b"root\\0\\0\\0"
        structure += struct.pack(">II", 2, 9)
        with self.assertRaisesRegex(ValueError, "root node name must be empty"):
            parse_fdt_properties(make_fdt(structure))

    def test_missing_root_node_rejected(self):
        with self.assertRaisesRegex(ValueError, "incomplete FDT structure"):
            parse_fdt_properties(make_fdt(struct.pack(">I", 9)))

    def test_property_outside_root_node_rejected(self):
        structure = struct.pack(">III", 3, 1, 0) + b"x\\0\\0\\0"
        structure += struct.pack(">I", 9)
        with self.assertRaisesRegex(ValueError, "property outside root node"):
            parse_fdt_properties(make_fdt(structure))

    def test_multiple_root_nodes_rejected(self):
        structure = struct.pack(">I", 1) + bytes(4)
        structure += struct.pack(">I", 2)
        structure += struct.pack(">I", 1) + bytes(4)
        structure += struct.pack(">II", 2, 9)
        with self.assertRaisesRegex(ValueError, "multiple FDT root nodes"):
            parse_fdt_properties(make_fdt(structure))

    def test_truncated_header_rejected(self):
        with self.assertRaisesRegex(ValueError, "truncated FDT header"):
            parse_fdt_properties(b"short")

    def test_invalid_magic_rejected(self):
        blob = bytearray(make_fdt(fdt_node_property()))
        blob[0:4] = b"NOPE"
        with self.assertRaisesRegex(ValueError, "invalid FDT magic"):
            parse_fdt_properties(bytes(blob))

    def test_total_size_beyond_input_rejected(self):
        blob = bytearray(make_fdt(fdt_node_property()))
        struct.pack_into(">I", blob, 4, len(blob) + 20)
        with self.assertRaisesRegex(ValueError, "invalid FDT total size"):
            parse_fdt_properties(bytes(blob))

    def test_structure_offset_inside_header_rejected(self):
        blob = bytearray(make_fdt(fdt_node_property()))
        struct.pack_into(">I", blob, 8, 36)
        with self.assertRaisesRegex(ValueError, "invalid FDT structure offset"):
            parse_fdt_properties(bytes(blob))

    def test_reserve_map_offset_alignment_rejected(self):
        blob = bytearray(make_fdt(fdt_node_property()))
        struct.pack_into(">I", blob, 16, 41)
        with self.assertRaisesRegex(ValueError, "invalid FDT reserve-map offset"):
            parse_fdt_properties(bytes(blob))

    def test_unterminated_reserve_map_rejected(self):
        blob = bytearray(make_fdt(fdt_node_property()))
        struct.pack_into(">Q", blob, 40, 1)
        with self.assertRaisesRegex(ValueError, "unterminated FDT reserve map"):
            parse_fdt_properties(bytes(blob))

    def test_reserve_map_overlap_with_structure_rejected(self):
        blob = bytearray(make_fdt(fdt_node_property()))
        struct.pack_into(">I", blob, 8, 48)
        with self.assertRaisesRegex(ValueError, "FDT reserve map overlaps structure"):
            parse_fdt_properties(bytes(blob))

    def test_overlapping_structure_and_strings_rejected(self):
        blob = bytearray(make_fdt(fdt_node_property()))
        struct_offset = struct.unpack_from(">I", blob, 8)[0]
        struct.pack_into(">I", blob, 12, struct_offset)
        with self.assertRaisesRegex(ValueError, "FDT structure and strings blocks overlap"):
            parse_fdt_properties(bytes(blob))

    def test_property_name_offset_rejected(self):
        structure = struct.pack(">I", 1) + b"\0\0\0\0"
        structure += struct.pack(">III", 3, 1, 99) + b"x\0\0\0"
        structure += struct.pack(">II", 2, 9)
        blob = make_fdt(structure)
        with self.assertRaisesRegex(ValueError, "invalid FDT property-name offset"):
            parse_fdt_properties(blob)

    def test_duplicate_property_rejected(self):
        structure = struct.pack(">I", 1) + b"\0\0\0\0"
        for _ in range(2):
            structure += struct.pack(">III", 3, 1, 0) + b"x\0\0\0"
        structure += struct.pack(">II", 2, 9)
        with self.assertRaisesRegex(ValueError, "duplicate FDT property"):
            parse_fdt_properties(make_fdt(structure))

    def test_duplicate_node_path_rejected(self):
        structure = struct.pack(">I", 1) + b"\0\0\0\0"
        for _ in range(2):
            structure += struct.pack(">I", 1) + b"child\0\0\0"
            structure += struct.pack(">I", 2)
        structure += struct.pack(">II", 2, 9)
        with self.assertRaisesRegex(ValueError, "duplicate FDT node path"):
            parse_fdt_properties(make_fdt(structure))

    def test_unknown_structure_token_rejected(self):
        structure = struct.pack(">II", 1, 0) + struct.pack(">I", 77)
        blob = make_fdt(structure)
        with self.assertRaisesRegex(ValueError, "unknown FDT structure token"):
            parse_fdt_properties(blob)


    def test_nonzero_data_after_fdt_end_rejected(self):
        blob = make_fdt(fdt_node_property() + b"\x01")
        with self.assertRaisesRegex(ValueError, "non-zero data follows FDT_END"):
            parse_fdt_properties(blob)

    def test_unbalanced_end_node_rejected(self):
        blob = make_fdt(struct.pack(">I", 2))
        with self.assertRaisesRegex(ValueError, "unbalanced FDT end-node"):
            parse_fdt_properties(blob)

    def test_unterminated_node_name_rejected(self):
        blob = make_fdt(struct.pack(">I", 1) + b"node")
        with self.assertRaisesRegex(ValueError, "unterminated FDT node name"):
            parse_fdt_properties(blob)

    def test_truncated_property_header_rejected(self):
        structure = struct.pack(">I", 1) + b"\0\0\0\0" + struct.pack(">I", 3)
        blob = make_fdt(structure)
        with self.assertRaisesRegex(ValueError, "truncated FDT property header"):
            parse_fdt_properties(blob)

    def test_truncated_property_value_rejected(self):
        structure = struct.pack(">I", 1) + b"\0\0\0\0"
        structure += struct.pack(">III", 3, 5, 0) + b"x"
        blob = make_fdt(structure)
        with self.assertRaisesRegex(ValueError, "FDT property exceeds structure block"):
            parse_fdt_properties(blob)

    def test_unterminated_property_name_rejected(self):
        structure = struct.pack(">I", 1) + b"\0\0\0\0"
        structure += struct.pack(">III", 3, 1, 0) + b"x\0\0\0"
        structure += struct.pack(">II", 2, 9)
        blob = make_fdt(structure, b"compatible")
        with self.assertRaisesRegex(ValueError, "unterminated FDT property name"):
            parse_fdt_properties(blob)

    def test_incomplete_node_structure_rejected(self):
        structure = struct.pack(">II", 1, 0) + struct.pack(">I", 9)
        blob = make_fdt(structure)
        with self.assertRaisesRegex(ValueError, "incomplete FDT structure"):
            parse_fdt_properties(blob)


if __name__ == "__main__":
    unittest.main(verbosity=2)
