"""Run the actual NDS mixer with synthetic registers and saves (optional unicorn)."""
import unittest
from pathlib import Path

import numpy as np
import resources
from mixer import BASE

try:
    import unicorn as uc
    from unicorn import arm_const as arm
except ImportError:
    uc = None


class VoiceTests(unittest.TestCase):
    def test_limiter_compensation(self):
        x = np.rint(16500 * np.sin(np.arange(4096) * 0.03))
        old = resources._limit_voice(x * 1.5)
        new = resources.boost_voice(x).astype(float)
        ratio = np.linalg.norm(new) / np.linalg.norm(old)
        self.assertAlmostEqual(ratio, 4 / 3, delta=0.02)

    def test_gain_and_peaks(self):
        x = np.arange(-32768, 32768, dtype=np.int32)
        y = resources.boost_voice(x)
        low = abs(x) <= 12288
        np.testing.assert_array_equal(resources.boost_voice(x[low]), 2 * x[low])
        self.assertTrue((np.diff(y.astype(int)) >= 0).all())
        self.assertLessEqual(abs(y.astype(int)).max(), 30976)


LEVEL = BASE + 240
SAVE = 0x235183C + 469 * 2


@unittest.skipUnless(uc, "Install unicorn to exercise ARM code")
class MixerTests(unittest.TestCase):
    def setUp(self):
        self.cpu = cpu = uc.Uc(uc.UC_ARCH_ARM, uc.UC_MODE_ARM)
        cpu.mem_map(0x2000000, 0x400000)
        for base in (0x4000000, 0x5000000, 0x6000000):
            cpu.mem_map(base, 0x10000)
        cpu.mem_write(BASE + 256, (Path(__file__).resolve().parents[1] / "mixer.arm").read_bytes())
        cpu.mem_write(LEVEL, bytes([38, 10, 10]))
        self.scan = 0
        self.keys = iter(())

        def read(cpu, access, addr, size, value, context):
            if addr == 0x4000006:
                val = self.scan
                self.scan ^= 192
            elif addr == 0x4000130:
                val = 255 ^ next(self.keys)
            else:
                return
            cpu.mem_write(addr, val.to_bytes(2, "little"))

        cpu.hook_add(uc.UC_HOOK_MEM_READ, read, begin=0x4000006, end=0x4000130)

    def call(self, offset, *keys):
        self.keys = iter(keys)
        cpu = self.cpu
        cpu.reg_write(arm.UC_ARM_REG_SP, 0x23FF000)
        cpu.reg_write(arm.UC_ARM_REG_LR, 0x2000000)
        cpu.emu_start(BASE + offset, 0x2000000, count=20000000)
        self.assertEqual(cpu.reg_read(arm.UC_ARM_REG_PC), 0x2000000)

    def test_curve(self):
        curve = []
        for n in range(101):
            self.cpu.mem_write(LEVEL, bytes([n]))
            self.cpu.reg_write(arm.UC_ARM_REG_R0, 256)
            self.cpu.reg_write(arm.UC_ARM_REG_R1, 0)
            self.call(256)
            curve.append(self.cpu.reg_read(arm.UC_ARM_REG_R0))
        self.assertEqual(curve, sorted(curve))
        self.assertEqual([curve[i] for i in (0, 38, 75, 100)], [0, 78, 107, 123])

    def test_legacy_and_resave(self):
        for old, new in [(0, 0), (15, 38), (30, 75)]:
            record = b"MX" + bytes([old, 8, 6, 201 ^ old ^ 8 ^ 6])
            self.cpu.mem_write(SAVE, b"".join(bytes([7, b]) for b in record))
            self.cpu.mem_write(LEVEL + 4, bytes(1))
            self.call(512, 4, 0, 1, 0)
            self.assertEqual(self.cpu.mem_read(LEVEL, 3), bytes([new, 8, 6]))
            saved = self.cpu.mem_read(SAVE, 12)
            self.assertEqual(saved[::2], bytes([7] * 6))
            self.assertEqual(saved[1::2][:3], b"MY" + bytes([new]))
            self.cpu.mem_write(LEVEL, bytes(5))
            self.call(512, 0)
            self.assertEqual(self.cpu.mem_read(LEVEL, 3), bytes([new, 8, 6]))

    def test_bad_checksum_preserved(self):
        invalid = b"M" + bytes([0, 89, 0, 100, 0, 8, 0, 9, 0, 0])
        self.cpu.mem_write(SAVE + 1, invalid)
        self.call(512, 4, 0, 1, 0)
        self.assertEqual(self.cpu.mem_read(LEVEL, 3), bytes([38, 10, 10]))
        self.assertEqual(self.cpu.mem_read(SAVE + 1, 11), invalid)

    def test_hold_release_cancel_and_limits(self):
        self.call(512, 4, 0, *([16] * 22), *([0] * 25), 1, 0)
        self.assertEqual(self.cpu.mem_read(LEVEL, 1)[0], 41)
        self.call(512, 4, 0, *([32] * 25), 2, 0)
        self.assertEqual(self.cpu.mem_read(LEVEL, 1)[0], 41)
        self.cpu.mem_write(LEVEL, bytes([99, 1, 8]))
        self.call(512, 4, 0, *([16] * 25), 128, *([32] * 25), 128, *([16] * 25), 1, 0)
        self.assertEqual(self.cpu.mem_read(LEVEL, 3), bytes([100, 0, 10]))
