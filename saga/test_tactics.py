"""Regression tests for role-aware tactical decisions."""
import os
import struct
import unittest

from harness import Harness
from emu import Emu
from unicorn.m68k_const import UC_M68K_REG_A1, UC_M68K_REG_D1, UC_M68K_REG_D3, UC_M68K_REG_D4


def scenario(number):
    rom = os.environ.get(
        'WARSONG_TEST_ROM',
        os.path.join(os.path.dirname(__file__), '..', 'out', 'Warsong Saga.gen'),
    )
    h = Harness(rom)
    h.start_scenario(number)
    h.r.run(300)
    if not h.finish_dialogs() or h.scenario() != number - 1:
        raise RuntimeError(f'scenario {number} did not start')
    return h


class MissionRole(unittest.TestCase):
    def test_wounded_soldierless_runner_keeps_its_goal(self):
        h = scenario(8)
        ram = h.ram()
        runner = next(u for u in h.units() if u['char'] == 25)
        for hp, enemy_near in ((5, False), (5, True), (6, True)):
            with self.subTest(hp=hp, enemy_near=enemy_near):
                e = Emu(h.r._rom.raw)
                e.uc.mem_write(0xFF0000, ram)
                ptr = h.group_ptr(runner['g'], ram) & 0xFFFF
                e.uc.mem_write(0xFF0000 + ptr + 3, bytes([hp]))
                for slot in range(1, 16):
                    ptr = h.l(0xFF517C + runner['g'] * 64 + slot * 4, ram) & 0xFFFF
                    if ptr:
                        e.uc.mem_write(0xFF0000 + ptr + 2, bytes([ram[ptr + 2] | 2, 0]))
                if enemy_near:
                    hero = h.group_ptr(0, ram) & 0xFFFF
                    x, y = ram[hero + 11], ram[hero + 12]
                    e.uc.mem_write(0xFF317C + 2 * (x + 64 * y), b'\xff\xff')
                    e.uc.mem_write(0xFF0000 + hero + 11, bytes([runner['x'] - 1, runner['y']]))
                    e.uc.mem_write(0xFF317C + 2 * (runner['x'] - 1 + 64 * runner['y']), b'\x00\x00')
                e.setw(0xFFF028, runner['x'])
                e.setw(0xFFF02A, runner['y'])
                decision = e.call(0x1AB5E)
                self.assertEqual((decision['d1'], decision['d2']), (4, 4))


class Approach(unittest.TestCase):
    def test_far_approach_walks_around_terrain_dearer_than_a_move(self):
        h = scenario(2)
        ram = h.ram()
        rom = h.r._rom.raw
        e = Emu(rom)
        e.uc.mem_write(0xFF0000, ram)
        types = h.l(0xFFB086, ram)
        actor = cheap = wall = None
        for group in range(8, 16):
            ptr = h.group_ptr(group, ram) & 0xFFFF
            if not ptr:
                continue
            rec = e.call(0xB61E, regs={UC_M68K_REG_D1: ram[ptr]})['a0']
            move = e.w(rec + 0xA)
            costs = {t: e.w(rec + 0x28 + 2 * (rom[types + t] & 0x1F)) for t in range(128)}
            cheap = next((t for t, c in costs.items() if c == 1), None)
            wall = next((t for t, c in costs.items() if move < c < 0xFFFF), None)
            if cheap is not None and wall is not None:
                actor = group
                break
        self.assertIsNotNone(actor)
        e.uc.mem_write(0xFF317C, b'\xff' * 8192)
        for group in range(16):
            for slot in range(16):
                ptr = h.l(0xFF517C + group * 64 + slot * 4, ram) & 0xFFFF
                if ptr and (group, slot) not in ((0, 0), (actor, 0)):
                    e.uc.mem_write(0xFF0000 + ptr + 2, bytes([ram[ptr + 2] | 2, 0]))
        width, height = e.w(0xFFB08A), e.w(0xFFB08C)
        for y in range(height):
            row = bytearray([cheap] * width)
            if y == 30:
                row = bytearray([wall] * width)
                row[3] = cheap
            e.uc.mem_write(0xFFB0E4 + 64 * y, bytes(row))
        for group, x, y in ((actor, 20, 29), (0, 20, 45)):
            ptr = h.group_ptr(group, ram) & 0xFFFF
            e.uc.mem_write(0xFF0000 + ptr + 11, bytes([x, y]))
            e.uc.mem_write(0xFF317C + 2 * (x + 64 * y), bytes([group, 0]))
        e.uc.mem_write(0xFF7D80, b'\0' * 16)
        e.uc.mem_write(0x7C00, b'\xff' * 64)
        e.setw(0xFFF028, 20)
        e.setw(0xFFF02A, 29)
        e.call(0x1A0D2, regs={UC_M68K_REG_A1: 0x7C00, UC_M68K_REG_D3: actor, UC_M68K_REG_D4: 0})
        path = struct.unpack('>32H', e.rd(0x7C00, 64))
        end = path.index(0xFFFF)
        self.assertGreater(end, 2)
        self.assertLess(path[end - 2], 20)


class EscortPriority(unittest.TestCase):
    def test_escort_prioritizes_threat_near_injured_hero(self):
        h = scenario(14)
        h.set_turn(2)
        for _ in range(120):
            h.r.run(4, 'C') if h.in_dialog() else h.r.run(4)
            h.r.run(16)
        ram = h.ram()
        for hero_hp, expected in ((10, (27, 20)), (5, (22, 20))):
            with self.subTest(hero_hp=hero_hp):
                e = Emu(h.r._rom.raw)
                e.uc.mem_write(0xFF0000, ram)
                for group in range(16):
                    for slot in range(16):
                        ptr = h.l(0xFF517C + group * 64 + slot * 4, ram) & 0xFFFF
                        if not ptr:
                            continue
                        x, y = ram[ptr + 11], ram[ptr + 12]
                        e.uc.mem_write(0xFF317C + 2 * (x + 64 * y), b'\xff\xff')
                        if (group, slot) not in ((0, 0), (3, 0), (8, 0), (9, 0)):
                            e.uc.mem_write(0xFF0000 + ptr + 2, bytes([ram[ptr + 2] | 2, 0]))
                for group, x, y in ((0, 20, 20), (3, 29, 20), (8, 27, 20), (9, 22, 20)):
                    ptr = h.group_ptr(group, ram) & 0xFFFF
                    self.assertNotEqual(ptr, 0)
                    e.uc.mem_write(0xFF0000 + ptr + 11, bytes([x, y]))
                    e.uc.mem_write(0xFF317C + 2 * (x + 64 * y), bytes([group, 0]))
                    if group == 0:
                        e.uc.mem_write(0xFF0000 + ptr + 3, bytes([hero_hp]))
                e.setw(0xFFF028, 29)
                e.setw(0xFFF02A, 20)
                decision = e.call(0x1AB5E)
                self.assertEqual((decision['d1'], decision['d2']), expected)

    def test_learned_melee_evaluation_changes_commander_and_soldier_target(self):
        h = scenario(14)
        h.set_turn(2)
        for _ in range(120):
            h.r.run(4, 'C') if h.in_dialog() else h.r.run(4)
            h.r.run(16)
        ram = h.ram()
        rom = h.r._rom.raw
        marker = rom.index(b'SAGANN01')
        evaluator = struct.unpack_from('>I', rom, marker + 8)[0]
        for side in ('ally', 'enemy'):
            for slot in (0, 1):
                for enabled in (False, True):
                    with self.subTest(side=side, slot=slot, enabled=enabled):
                        self.check_learned_target(h, ram, rom, evaluator, side, slot, enabled)

    def check_learned_target(self, h, ram, rom, evaluator, side, slot, enabled):
        e = Emu(rom)
        e.uc.mem_write(0xFF0000, ram)
        actor = 3 if side == 'ally' else 8
        targets = (8, 9) if side == 'ally' else (0, 3)
        keep = {(0, 0), (actor, 0), (actor, slot), (targets[0], 0), (targets[1], 0)}
        for group in range(16):
            for member in range(16):
                ptr = h.l(0xFF517C + group * 64 + member * 4, ram) & 0xFFFF
                if not ptr:
                    continue
                x, y = ram[ptr + 11], ram[ptr + 12]
                e.uc.mem_write(0xFF317C + 2 * (x + 64 * y), b'\xff\xff')
                if (group, member) not in keep:
                    e.uc.mem_write(0xFF0000 + ptr + 2, bytes([ram[ptr + 2] | 2, 0]))
        positions = [(actor, 0, 29, 19 if slot else 20, 34),
                     (targets[0], 0, 28, 20, 1), (targets[1], 0, 29, 21, 97)]
        if side == 'ally':
            positions.append((0, 0, 20, 20, None))
        if slot:
            positions.append((actor, 1, 29, 20, 65))
        for group, member, x, y, cls in positions:
            ptr = h.l(0xFF517C + group * 64 + member * 4, ram) & 0xFFFF
            self.assertNotEqual(ptr, 0)
            e.uc.mem_write(0xFF0000 + ptr + 11, bytes([x, y]))
            e.uc.mem_write(0xFF317C + 2 * (x + 64 * y), bytes([group, member]))
            if cls is not None:
                e.uc.mem_write(0xFF0000 + ptr, bytes([cls]))
        if not enabled:
            e.uc.mem_write(evaluator, bytes.fromhex('70004e75'))
        e.setw(0xFFF028, 29)
        e.setw(0xFFF02A, 20)
        decision = e.call(0x1AB5E)
        expected = (28, 20) if enabled else (29, 21)
        self.assertEqual((decision['d1'], decision['d2']), expected)


if __name__ == '__main__':
    unittest.main()
