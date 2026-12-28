"""Regression tests use synthetic saves, with no game data or emulator."""
import struct
import tempfile
import unittest
from pathlib import Path

import save_converter as sc


def synthetic_save():
    # Choose a page at which all three script layouts differ.
    script, page, positions = next(
        (int(key), int(p), offsets)
        for key, (_, pages) in sc.PAGES.items()
        for p, offsets in pages.items()
        if len(set(offsets)) == 3
    )
    slot = bytearray(sc.STRIDE)
    slot[:8] = b"SKP_0049"
    slot[16:18] = b"\xb0\xa1"
    for offset, value in (
        (0xF5E, script), (0x1730, script), (0x2D7E, page),
        (0x1062, positions[0]), (0x106E, positions[0] - 1),
    ):
        struct.pack_into("<H", slot, offset, value)
    struct.pack_into("<I", slot, 8, sc.checksum(slot))
    return bytes(slot) * 2 + bytes(sc.STRIDE * 2), positions


class ConverterTests(unittest.TestCase):
    def test_roundtrip(self):
        raw, positions = synthetic_save()
        for tail in (b"", bytes([255]) * sc.RAW,
                     b"|<--Snip above here".ljust(106, b"\0") + b"|-DESMUME SAVE-|"):
            data = raw + tail
            for mode in ("voice", "chart", "original"):
                data, _ = sc.convert(data, mode)
                self.assertEqual(sc.u16(data, 0x1062), positions[sc.MODES[mode]])
                self.assertEqual(sc.convert(data, mode)[0], data)
            self.assertEqual(data, raw + tail)

    def test_reject_bad_mirror_or_checksum(self):
        raw, _ = synthetic_save()
        broken = bytearray(raw)
        for offset in (0, sc.STRIDE):
            broken[offset + 1000] ^= 1
            with self.assertRaises(ValueError):
                sc.convert(broken, "chart")

    def test_backup_and_no_overwrite(self):
        raw, _ = synthetic_save()
        with tempfile.TemporaryDirectory() as folder:
            src = Path(folder) / "game.sav"
            src.write_bytes(raw)
            dst, backup, _, changed = sc.write_copy(src, "chart")
            self.assertTrue(changed)
            self.assertEqual(backup.read_bytes(), raw)
            with self.assertRaises(FileExistsError):
                sc.write_copy(src, "voice", dst)
            self.assertEqual(src.read_bytes(), raw)
            self.assertEqual(dst.read_bytes(), sc.convert(raw, "chart")[0])

    def test_backup_failure_stops_output(self):
        raw, _ = synthetic_save()
        with tempfile.TemporaryDirectory() as folder:
            src = Path(folder) / "game.sav"
            src.write_bytes(raw)
            (src.parent / "999_Save_Backups").touch()
            with self.assertRaises(OSError):
                sc.write_copy(src, "voice")
            self.assertFalse((src.parent / "game_voice.sav").exists())
            self.assertEqual(src.read_bytes(), raw)
