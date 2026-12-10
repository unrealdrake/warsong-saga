"""Regression tests for the first scenario's loss and escape conditions."""
import os
import struct
import tempfile
import unittest

from harness import Harness, BOOT, HIRE_DEPLOY
from emu import Emu
from asm68k import assemble
from unicorn import UC_HOOK_CODE
from unicorn.m68k_const import (UC_M68K_REG_A1, UC_M68K_REG_A2, UC_M68K_REG_D1, UC_M68K_REG_D2,
                               UC_M68K_REG_D3, UC_M68K_REG_D4)


RSEED = 2    # an RNG seed that draws the retreat branch of a lone commander in danger (25%)


class FirstScenarioConditions(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rom = os.environ.get(
            'WARSONG_TEST_ROM',
            os.path.join(os.path.dirname(__file__), '..', 'out', 'Warsong Saga.gen'),
        )
        cls.h = Harness(rom)
        cls.h.tokens(BOOT)
        cls.h.tokens(HIRE_DEPLOY)
        cls.h.r.run(300)
        if not cls.h.finish_dialogs() or cls.h.scenario() != 0:
            raise RuntimeError('first scenario did not start')
        cls.tmp = tempfile.TemporaryDirectory()
        cls.start = os.path.join(cls.tmp.name, 'start.st')
        cls.h.r.save(cls.start)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def setUp(self):
        self.h.r.load(self.start)

    def advance_events(self):
        for _ in range(120):
            self.h.r.run(4, 'C') if self.h.in_dialog() else self.h.r.run(4)
            self.h.r.run(16)
            if self.h.w(0xAEC8) or self.h.scenario():
                break

    def test_only_garett_dying_causes_defeat(self):
        for char in (0, 1, 2, 4, 5, 13):
            with self.subTest(char=char):
                self.h.r.load(self.start)
                ram = self.h.ram()
                unit = next(u for u in self.h.units() if u['char'] == char)
                ptr = self.h.group_ptr(unit['g'], ram) & 0xFFFF
                self.assertEqual(ram[ptr + 1], char)
                self.h.r.poke(0xFF0000 + ptr + 2, bytes([ram[ptr + 2] | 2, 0]))
                self.advance_events()
                self.assertEqual(self.h.w(0xAEC8), int(char == 0))
                self.assertEqual(self.h.scenario(), 0)

    def test_turn_sixteen_does_not_cause_defeat(self):
        self.h.r.pokew(0xFFAEB2, 16)
        self.advance_events()
        self.assertEqual(self.h.w(0xAEC8), 0)
        self.assertEqual(self.h.scenario(), 0)

    def test_first_scenario_objective_displays_garett_only(self):
        rom = self.h.r._rom.raw
        for site in (0x10CBE, 0x18E62):
            table = struct.unpack_from('>I', rom, site)[0]
            objective = struct.unpack_from('>I', rom, table)[0]
            end = rom.index(b'\xff', objective)
            self.assertEqual(rom[objective:end], b'Garett reaches south road\r\rGarett falls')

    def test_dead_garett_on_escape_tile_does_not_win(self):
        ram = self.h.ram()
        garett = next(u for u in self.h.units() if u['char'] == 0)
        ptr = self.h.group_ptr(garett['g'], ram) & 0xFFFF
        self.h.r.poke(0xFF0000 + ptr + 11, bytes([20, 30]))
        self.h.r.poke(0xFF0000 + ptr + 2, bytes([ram[ptr + 2] | 2, 0]))
        self.advance_events()
        self.assertEqual(self.h.w(0xAEC8), 1)
        self.assertEqual(self.h.scenario(), 0)

    def test_idle_wounded_commander_rests_when_no_target_exists(self):
        ram = self.h.ram()
        calais = next(u for u in self.h.units() if u['char'] == 2)
        e = Emu(self.h.r._rom.raw)
        e.uc.mem_write(0xFF0000, ram)
        for unit in self.h.units():
            if unit['g'] < 8:
                continue
            for slot in range(16):
                ptr = self.h.l(0xFF517C + unit['g'] * 64 + slot * 4, ram) & 0xFFFF
                if ptr and (unit['g'] != 9 or slot != 0):
                    e.uc.mem_write(0xFF0000 + ptr + 2, bytes([ram[ptr + 2] | 2, 0]))
        enemy = self.h.group_ptr(9, ram) & 0xFFFF
        e.uc.mem_write(0xFF0000 + enemy + 11, bytes([calais['x'] + 3, calais['y']]))
        commander = self.h.group_ptr(calais['g'], ram) & 0xFFFF
        e.uc.mem_write(0xFF0000 + commander + 3, b'\x08')
        e.setw(0xFFF028, calais['x'])
        e.setw(0xFFF02A, calais['y'])
        e.setw(0xFFF120, 0xFFFF)
        e.setw(0xFFF12A, 0xFFFF)
        entry = struct.unpack_from('>I', self.h.r._rom.raw, 0x1A0C8)[0]
        e.call(entry, regs={UC_M68K_REG_A1: 0xFF7C00,
                            UC_M68K_REG_D3: calais['g'], UC_M68K_REG_D4: 0})
        self.assertEqual(e.w(0xFFF120), 0xE)
        self.assertEqual(e.w(0xFFF12A), calais['g'])
        self.assertEqual(e.w(0xFFF126), calais['x'])
        self.assertEqual(e.w(0xFFF128), calais['y'])

        adjacent = 0xFF317C + 2 * (calais['x'] + 1 + 64 * calais['y'])
        e.uc.mem_write(0xFF0000 + enemy + 11, bytes([calais['x'] + 1, calais['y']]))
        e.uc.mem_write(adjacent, bytes([9, 0]))
        e.setw(0xFFF120, 0xFFFF)
        e.call(entry, regs={UC_M68K_REG_A1: 0xFF7C00,
                            UC_M68K_REG_D3: calais['g'], UC_M68K_REG_D4: 0})
        self.assertEqual(e.w(0xFFF120), 0xE)
        self.assertEqual(e.w(0xFFF12A), calais['g'])

    def test_soldierless_hold_commander_rests_without_moving(self):
        ram = self.h.ram()
        calais = next(u for u in self.h.units() if u['char'] == 2)
        e = Emu(self.h.r._rom.raw)
        e.uc.mem_write(0xFF0000, ram)
        for unit in self.h.units():
            for slot in range(16):
                ptr = self.h.l(0xFF517C + unit['g'] * 64 + slot * 4, ram) & 0xFFFF
                if ptr and ((unit['g'] == calais['g'] and slot != 0) or unit['g'] >= 8):
                    e.uc.mem_write(0xFF0000 + ptr + 2, bytes([ram[ptr + 2] | 2, 0]))
        commander = self.h.group_ptr(calais['g'], ram) & 0xFFFF
        e.uc.mem_write(0xFF0000 + commander + 3, b'\x08')
        e.setw(0xFFF028, calais['x'])
        e.setw(0xFFF02A, calais['y'])
        e.setw(0xFFF120, 0xFFFF)
        e.call(0x19D62, regs={UC_M68K_REG_A1: 0xFF7C00,
                              UC_M68K_REG_D1: calais['x'], UC_M68K_REG_D2: calais['y']})
        self.assertEqual(e.w(0xFF7C00), 0xFFFF)
        self.assertEqual(e.w(0xFFF120), 0xE)

    def test_trapped_enemy_commander_rests_when_wounded(self):
        ram = self.h.ram()
        enemy = next(u for u in self.h.units() if u['g'] == 9)
        x, y = enemy['x'], enemy['y']
        for hp, expected, soldiers in ((6, 0xE, False), (10, 0xFFFF, False), (6, 0xE, True)):
            with self.subTest(hp=hp, soldiers=soldiers):
                e = Emu(self.h.r._rom.raw)
                e.uc.mem_write(0xFF0000, ram)
                commander = self.h.group_ptr(enemy['g'], ram) & 0xFFFF
                e.uc.mem_write(0xFF0000 + commander + 3, bytes([hp]))
                if not soldiers:
                    for slot in range(1, 16):
                        ptr = self.h.l(0xFF517C + enemy['g'] * 64 + slot * 4, ram) & 0xFFFF
                        if ptr:
                            e.uc.mem_write(0xFF0000 + ptr + 2, bytes([ram[ptr + 2] | 2, 0]))
                            e.uc.mem_write(0xFF317C + 2 * (ram[ptr + 11] + 64 * ram[ptr + 12]), b'\xff\xff')
                for px, py in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    e.uc.mem_write(0xFFB0E4 + px + 64 * py, b'\x04')
                e.setl(0xFFAE6E, 0x12345678 + 2 * 21213)
                e.setw(0xFFF028, x)
                e.setw(0xFFF02A, y)
                e.setw(0xFFF120, 0xFFFF)
                e.setw(0xFFF12A, 0xFFFF)
                e.call(0x19D62, regs={UC_M68K_REG_A1: 0x7C00,
                                      UC_M68K_REG_D1: x, UC_M68K_REG_D2: y})
                self.assertEqual(e.w(0xFFF120), expected)
                if hp == 6:
                    self.assertEqual(e.w(0xFFF12A), enemy['g'])
                self.assertEqual(e.w(0x7C00), 0xFFFF)

    def test_soldierless_enemy_can_heal_retreat_or_attack(self):
        ram = self.h.ram()
        # 2026-12-09: a lone commander in danger rests at once in 75% (was 50%): seeds 2 and 5 draw the retreat
        # 2026-12-09 (2): at HP 1-3 he always rests (the user saw hurt commanders stand without healing)
        cases = ((1, 10, RSEED, 'heal'), (4, 10, RSEED, 'retreat'),
                 (1, 10, 1, 'heal'), (7, 1, 0, 'attack'), (7, 1, 1, 'heal'))
        for hp, foe_hp, seed, expected in cases:
            with self.subTest(hp=hp, foe_hp=foe_hp, seed=seed):
                e = Emu(self.h.r._rom.raw)
                e.uc.mem_write(0xFF0000, ram)
                e.uc.mem_write(0xFF317C, b'\xff' * 8192)
                for group in range(16):
                    for slot in range(16):
                        ptr = self.h.l(0xFF517C + group * 64 + slot * 4, ram) & 0xFFFF
                        if ptr and (group, slot) not in ((0, 0), (9, 0)):
                            e.uc.mem_write(0xFF0000 + ptr + 2, bytes([ram[ptr + 2] | 2, 0]))
                for group, x, health in ((9, 15, hp), (0, 16, foe_hp)):
                    ptr = self.h.group_ptr(group, ram) & 0xFFFF
                    e.uc.mem_write(0xFF0000 + ptr + 3, bytes([health]))
                    e.uc.mem_write(0xFF0000 + ptr + 11, bytes([x, 15]))
                    e.uc.mem_write(0xFF317C + 2 * (x + 64 * 15), bytes([group, 0]))
                for y in range(10, 21):
                    e.uc.mem_write(0xFFB0E4 + 10 + 64 * y, b'\x2c' * 11)
                e.uc.mem_write(0x7C00, b'\xff' * 64)
                e.setl(0xFFAE6E, 0x12345678 + seed * 21213)
                e.setw(0xFFF028, 15)
                e.setw(0xFFF02A, 15)
                e.setw(0xFFF120, 0xFFFF)
                e.call(0x19D62, regs={UC_M68K_REG_A1: 0x7C00,
                                      UC_M68K_REG_D1: 15, UC_M68K_REG_D2: 15})
                path = struct.unpack('>32H', e.rd(0x7C00, 64))
                end = path.index(0xFFFF)
                if expected == 'heal':
                    self.assertEqual(e.w(0xFFF120), 0xE)
                    self.assertEqual(e.w(0xFFF12A), 9)
                elif expected == 'retreat':
                    self.assertGreater(end, 2)
                    self.assertGreater(abs(path[end - 2] - 16) + abs(path[end - 1] - 15), 1)
                else:
                    self.assertEqual(path[end + 1:end + 3], (16, 15))

    def test_trapped_commander_treats_when_no_attack_is_possible(self):
        ram = self.h.ram()
        for hp in (1, 4, 7):
            with self.subTest(hp=hp):
                e = Emu(self.h.r._rom.raw)
                e.uc.mem_write(0xFF0000, ram)
                e.uc.mem_write(0xFF317C, b'\xff' * 8192)
                for group in range(16):
                    for slot in range(16):
                        ptr = self.h.l(0xFF517C + group * 64 + slot * 4, ram) & 0xFFFF
                        if ptr and (group, slot) not in ((0, 0), (9, 0)):
                            e.uc.mem_write(0xFF0000 + ptr + 2, bytes([ram[ptr + 2] | 2, 0]))
                for group, x in ((9, 15), (0, 16)):
                    ptr = self.h.group_ptr(group, ram) & 0xFFFF
                    e.uc.mem_write(0xFF0000 + ptr + 11, bytes([x, 15]))
                    e.uc.mem_write(0xFF317C + 2 * (x + 64 * 15), bytes([group, 0]))
                    if group == 9:
                        e.uc.mem_write(0xFF0000 + ptr + 3, bytes([hp]))
                for x, y in ((14, 15), (16, 15), (15, 14), (15, 16)):
                    e.uc.mem_write(0xFFB0E4 + x + 64 * y, b'\x04')
                e.uc.mem_write(0x1B258, bytes.fromhex('72ff4e75'))
                e.uc.mem_write(0x7C00, b'\xff' * 64)
                e.setl(0xFFAE6E, 0x12345678)
                e.setw(0xFFF028, 15)
                e.setw(0xFFF02A, 15)
                e.setw(0xFFF120, 0xFFFF)
                e.call(0x19D62, regs={UC_M68K_REG_A1: 0x7C00,
                                      UC_M68K_REG_D1: 15, UC_M68K_REG_D2: 15})
                self.assertEqual(e.w(0x7C00), 0xFFFF)
                self.assertEqual(e.w(0xFFF120), 0xE)
                self.assertEqual(e.w(0xFFF12A), 9)

    def test_idle_exit_hooks_preserve_attacks_soldiers_and_condition_codes(self):
        ram = self.h.ram()
        exits = ((0x19FDC, 'd0-d4/d6-d7/a0-a2'), (0x1A0BC, 'd0-d4/d6-d7/a0-a2'),
                 (0x1A2F8, 'd0-d4/a1-a2'), (0x1A3BE, 'd0-d4/a1-a2'))
        cases = ((0, 7, False, True), (0, 7, True, False),
                 (0, 10, False, False), (1, 7, False, False))
        for site, saved in exits:
            for slot, hp, attack, heal in cases:
                with self.subTest(site=hex(site), slot=slot, hp=hp, attack=attack):
                    e = Emu(self.h.r._rom.raw)
                    e.uc.mem_write(0xFF0000, ram)
                    ptr = self.h.l(0xFF517C + 9 * 64 + slot * 4, ram) & 0xFFFF
                    x, y = ram[ptr + 11], ram[ptr + 12]
                    e.uc.mem_write(0xFF0000 + ptr + 3, bytes([hp]))
                    e.setw(0xFFF028, x)
                    e.setw(0xFFF02A, y)
                    e.setw(0xFFF120, 0xFFFF)
                    e.uc.mem_write(0x7C00, b'\xff' * 64)
                    entry, _ = assemble(f'pea $7040.l\nmovem.l {saved},-(sp)\njmp ${site:x}.l', 0x7000)
                    continuation, _ = assemble('''
                        beq.w zero
                        move.w #0,$7bf0.l
                        rts
                    zero:
                        move.w #1,$7bf0.l
                        rts''', 0x7040)
                    attack_code = ('move.l #$0010000f,(a1)' if attack else
                                   'move.l #$ffffffff,(a1)')
                    fake, _ = assemble(f'{attack_code}\ncmpi.w #$ffff,(a1)\nrts', 0x1AF7C)
                    e.uc.mem_write(0x7000, entry)
                    e.uc.mem_write(0x7040, continuation)
                    e.uc.mem_write(0x1AF7C, fake)
                    e.call(0x7000, regs={UC_M68K_REG_A1: 0x7C00,
                                         UC_M68K_REG_D1: x, UC_M68K_REG_D2: y})
                    self.assertEqual(e.w(0xFFF120), 0xE if heal else 0xFFFF)
                    self.assertEqual(e.w(0x7C00), 16 if attack else 0xFFFF)
                    self.assertEqual(e.w(0x7BF0), int(not attack))

    def test_soldierless_enemy_actually_heals_in_emulator_phase(self):
        for hp in (1, 4, 7):
            with self.subTest(hp=hp):
                self.h.r.load(self.start)
                ram = self.h.ram()
                enemy = self.h.group_ptr(9, ram) & 0xFFFF
                x, y = ram[enemy + 11], ram[enemy + 12]
                for slot in range(1, 16):
                    ptr = self.h.l(0xFF517C + 9 * 64 + slot * 4, ram) & 0xFFFF
                    if ptr:
                        self.h.r.poke(0xFF0000 + ptr + 2, bytes([ram[ptr + 2] | 2, 0]))
                        self.h.r.poke(0xFF317C + 2 * (ram[ptr + 11] + 64 * ram[ptr + 12]), b'\xff\xff')
                for px, py in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    self.h.r.poke(0xFFB0E4 + px + 64 * py, b'\x04')
                self.h.r.poke(0xFF0000 + enemy + 3, bytes([hp]))
                self.assertTrue(self.h.end_phase())
                self.assertEqual(self.h.ram()[enemy + 3], min(hp + 3, 10))

    def test_left_enemy_approaches_when_direct_path_fails(self):
        ram = self.h.ram()
        enemy = next(u for u in self.h.units() if u['g'] == 9)
        calais = next(u for u in self.h.units() if u['char'] == 2)
        e = Emu(self.h.r._rom.raw)
        e.uc.mem_write(0xFF0000, ram)
        commander = self.h.group_ptr(calais['g'], ram) & 0xFFFF
        e.uc.mem_write(0xFF317C + 2 * (calais['x'] + 64 * calais['y']), b'\xff\xff')
        e.uc.mem_write(0xFF0000 + commander + 11, bytes([11, 9]))
        e.uc.mem_write(0xFF317C + 2 * (11 + 64 * 9), bytes([calais['g'], 0]))
        e.setw(0xFFF028, enemy['x'])
        e.setw(0xFFF02A, enemy['y'])
        e.setw(0xFFF120, 0xFFFF)
        e.call(0x19D62, regs={UC_M68K_REG_A1: 0x7C00,
                              UC_M68K_REG_D1: enemy['x'], UC_M68K_REG_D2: enemy['y']})
        steps = []
        for i in range(16):
            point = struct.unpack('>HH', e.rd(0x7C00 + 4 * i, 4))
            if point == (0xFFFF, 0xFFFF):
                break
            steps.append(point)
        self.assertGreater(len(steps), 1)
        self.assertLess(abs(steps[-1][0] - 11) + abs(steps[-1][1] - 9),
                        abs(enemy['x'] - 11) + abs(enemy['y'] - 9))

    def test_enemy_units_engage_nearby_troops_not_only_distant_commander(self):
        ram = self.h.ram()
        cases = ((0, 18, 'enemy', True), (1, 18, 'enemy', True),
                 (0, 22, 'enemy', False), (0, 18, 'ally', False), (0, 18, 'dead', False))
        for actor_slot, target_x, target_state, toward_troop in cases:
            with self.subTest(actor_slot=actor_slot, target_x=target_x, target_state=target_state):
                e = Emu(self.h.r._rom.raw)
                e.uc.mem_write(0xFF0000, ram)
                e.uc.mem_write(0xFF317C, b'\xff' * 8192)
                keep = {(0, 0), (1, 0), (1, 1), (9, 0), (9, 1)}
                for group in range(16):
                    for slot in range(16):
                        ptr = self.h.l(0xFF517C + group * 64 + slot * 4, ram) & 0xFFFF
                        if ptr and (group, slot) not in keep:
                            e.uc.mem_write(0xFF0000 + ptr + 2, bytes([ram[ptr + 2] | 2, 0]))
                positions = ((0, 0, 5, 15), (1, 0, 5, 16), (1, 1, target_x, 15),
                             (9, actor_slot, 15, 15), (9, 1 - actor_slot, 15, 17))
                for group, slot, x, y in positions:
                    ptr = self.h.l(0xFF517C + group * 64 + slot * 4, ram) & 0xFFFF
                    self.assertNotEqual(ptr, 0)
                    e.uc.mem_write(0xFF0000 + ptr + 11, bytes([x, y]))
                    e.uc.mem_write(0xFF317C + 2 * (x + 64 * y), bytes([group, slot]))
                if target_state == 'ally':
                    e.uc.mem_write(0xFF5E7C + 2, e.rd(0xFF5E7C + 9 * 2, 2))
                elif target_state == 'dead':
                    ptr = self.h.l(0xFF517C + 64 + 4, ram) & 0xFFFF
                    e.uc.mem_write(0xFF0000 + ptr + 2, bytes([ram[ptr + 2] | 2, 0]))
                for y in range(12, 19):
                    e.uc.mem_write(0xFFB0E4 + 4 + 64 * y, b'\x2c' * 21)
                e.uc.mem_write(0x7C00, b'\xff' * 64)
                e.setw(0xFFF028, 15)
                e.setw(0xFFF02A, 15)
                e.setw(0xFFF120, 0xFFFF)
                e.call(0x19D62, regs={UC_M68K_REG_A1: 0x7C00,
                                      UC_M68K_REG_D1: 15, UC_M68K_REG_D2: 15})
                path = struct.unpack('>32H', e.rd(0x7C00, 64))
                end = path.index(0xFFFF)
                self.assertGreater(end, 2)
                self.assertEqual(path[end - 2] > 15, toward_troop)

    def test_herald_engages_nearby_defenders_after_arriving(self):
        self.h.set_turn(5)
        for _ in range(150):
            self.h.r.run(4, 'C') if self.h.in_dialog() else self.h.r.run(4)
            self.h.r.run(16)
            if any(u['char'] == 28 for u in self.h.units()) and not self.h.in_dialog():
                break
        herald = next(u for u in self.h.units() if u['char'] == 28)
        e = Emu(self.h.r._rom.raw)
        e.uc.mem_write(0xFF0000, self.h.ram())
        e.uc.mem_write(0xFF317C + 2 * (herald['x'] + 64 * herald['y']), bytes([herald['g'], 0]))
        e.uc.mem_write(0x7C00, b'\xff' * 64)
        e.setw(0xFFF028, herald['x'])
        e.setw(0xFFF02A, herald['y'])
        e.setw(0xFFF120, 0xFFFF)
        e.call(0x19D62, regs={UC_M68K_REG_A1: 0x7C00,
                              UC_M68K_REG_D1: herald['x'], UC_M68K_REG_D2: herald['y']})
        if e.w(0xFFF120) == 0xFFFF:
            path = struct.unpack('>32H', e.rd(0x7C00, 64))
            end = path.index(0xFFFF)
            self.assertGreater(end, 2)
            sabra = next(u for u in self.h.units() if u['char'] == 4)
            self.assertLess(abs(path[end - 2] - sabra['x']) + abs(path[end - 1] - sabra['y']),
                            abs(herald['x'] - sabra['x']) + abs(herald['y'] - sabra['y']))

    def test_holding_commander_helps_a_friend_under_attack_when_healthy(self):
        ram = self.h.ram()
        for actor, friend_near, hp, helps in ((3, True, 10, True), (3, False, 10, False), (3, True, 6, False),
                                              (2, True, 10, False)):
            with self.subTest(actor=actor, friend_near=friend_near, hp=hp):
                e = Emu(self.h.r._rom.raw)
                e.uc.mem_write(0xFF0000, ram)
                e.uc.mem_write(0xFF317C, b'\xff' * 8192)
                for group in range(16):
                    for slot in range(16):
                        ptr = self.h.l(0xFF517C + group * 64 + slot * 4, ram) & 0xFFFF
                        if not ptr:
                            continue
                        if group == actor:
                            e.uc.mem_write(0xFF317C + 2 * (ram[ptr + 11] + 64 * ram[ptr + 12]),
                                           bytes([group, slot]))
                        elif (group, slot) not in ((0, 0), (9, 0)):
                            e.uc.mem_write(0xFF0000 + ptr + 2, bytes([ram[ptr + 2] | 2, 0]))
                tile = ram[0xB0E4 + 10 + 64 * 8]
                for y in range(5, 12):
                    e.uc.mem_write(0xFFB0E4 + 9 + 64 * y, bytes([tile]) * 13)
                friend = (16, 8) if friend_near else (21, 3)
                for group, (x, y) in ((0, friend), (9, (17, 8))):
                    ptr = self.h.group_ptr(group, ram) & 0xFFFF
                    e.uc.mem_write(0xFF0000 + ptr + 11, bytes([x, y]))
                    e.uc.mem_write(0xFF317C + 2 * (x + 64 * y), bytes([group, 0]))
                holder = self.h.group_ptr(actor, ram) & 0xFFFF
                hx, hy = ram[holder + 11], ram[holder + 12]
                self.assertEqual((ram[holder + 1], hx, hy), {3: (2, 10, 8), 2: (13, 19, 2)}[actor])
                e.uc.mem_write(0xFF0000 + holder + 3, bytes([hp, 0, 0, 0]))
                e.uc.mem_write(0xFF7D80, b'\0' * 16)
                e.uc.mem_write(0x7C00, b'\xff' * 64)
                e.setw(0xFFF028, hx)
                e.setw(0xFFF02A, hy)
                e.setw(0xFFF120, 0xFFFF)
                e.call(0x1A0D2, regs={UC_M68K_REG_A1: 0x7C00, UC_M68K_REG_D3: actor, UC_M68K_REG_D4: 0})
                path = struct.unpack('>32H', e.rd(0x7C00, 64))
                end = path.index(0xFFFF)
                if helps:
                    self.assertGreater(end, 2)
                    self.assertGreater(path[end - 2], 12)
                else:
                    self.assertTrue(end == 0 or abs(path[end - 2] - hx) + abs(path[end - 1] - hy) <= 2)

    def test_enemy_ignores_a_target_walled_off_for_its_class(self):
        ram = self.h.ram()
        rom = self.h.r._rom.raw
        e = Emu(rom)
        e.uc.mem_write(0xFF0000, ram)
        actor = self.h.group_ptr(9, ram) & 0xFFFF
        rec = e.call(0xB61E, regs={UC_M68K_REG_D1: ram[actor]})['a0']
        move = e.w(rec + 0xA)
        types = self.h.l(0xFFB086, ram)
        costs = {t: e.w(rec + 0x28 + 2 * (rom[types + t] & 0x1F)) for t in range(128)}
        cheap = next(t for t, c in costs.items() if c == 1)
        wall = next(t for t, c in costs.items() if c == 0xFFFF or c > move)
        e.uc.mem_write(0xFF317C, b'\xff' * 8192)
        for group in range(16):
            for slot in range(16):
                ptr = self.h.l(0xFF517C + group * 64 + slot * 4, ram) & 0xFFFF
                if ptr and (group, slot) not in ((0, 0), (1, 0), (9, 0)):
                    e.uc.mem_write(0xFF0000 + ptr + 2, bytes([ram[ptr + 2] | 2, 0]))
        for y in range(10, 21):
            e.uc.mem_write(0xFFB0E4 + 4 + 64 * y, bytes([cheap]) * 26)
        for x, y in ((9, 15), (11, 15), (10, 14), (10, 16)):
            e.uc.mem_write(0xFFB0E4 + x + 64 * y, bytes([wall]))
        for group, x in ((1, 10), (9, 13), (0, 27)):
            ptr = self.h.group_ptr(group, ram) & 0xFFFF
            e.uc.mem_write(0xFF0000 + ptr + 11, bytes([x, 15]))
            e.uc.mem_write(0xFF317C + 2 * (x + 64 * 15), bytes([group, 0]))
        e.uc.mem_write(0xFF7D80, b'\0' * 16)
        e.uc.mem_write(0x7C00, b'\xff' * 64)
        e.setw(0xFFF028, 13)
        e.setw(0xFFF02A, 15)
        e.setw(0xFFF120, 0xFFFF)
        e.call(0x1A0D2, regs={UC_M68K_REG_A1: 0x7C00, UC_M68K_REG_D3: 9, UC_M68K_REG_D4: 0})
        path = struct.unpack('>32H', e.rd(0x7C00, 64))
        end = path.index(0xFFFF)
        self.assertGreater(end, 2)
        self.assertGreater(path[end - 2], 13)

    def test_attacker_picks_the_attack_tile_out_of_reach_of_other_enemies(self):
        ram = self.h.ram()
        rom = self.h.r._rom.raw
        actor = self.h.group_ptr(9, ram) & 0xFFFF
        e0 = Emu(rom)
        e0.uc.mem_write(0xFF0000, ram)
        rec = e0.call(0xB61E, regs={UC_M68K_REG_D1: ram[actor]})['a0']
        types = self.h.l(0xFFB086, ram)
        costs = {t: e0.w(rec + 0x28 + 2 * (rom[types + t] & 0x1F)) for t in range(128)}
        cheap = next(t for t, c in costs.items() if c == 1)
        wall = next(t for t, c in costs.items() if c == 0xFFFF)
        for west_under_fire in (True, False):
            with self.subTest(west_under_fire=west_under_fire):
                e = Emu(rom)
                e.uc.mem_write(0xFF0000, ram)
                e.uc.mem_write(0xFF317C, b'\xff' * 8192)
                threat_x = 8 if west_under_fire else 22
                units = [((9, 0), (15, 11)), ((0, 0), (15, 15)),
                         ((1, 1), (threat_x, 14)), ((1, 2), (threat_x, 15)), ((1, 3), (threat_x, 16))]
                keep = {u for u, _ in units}
                for group in range(16):
                    for slot in range(16):
                        ptr = self.h.l(0xFF517C + group * 64 + slot * 4, ram) & 0xFFFF
                        if ptr and (group, slot) not in keep:
                            e.uc.mem_write(0xFF0000 + ptr + 2, bytes([ram[ptr + 2] | 2, 0]))
                for y in range(6, 24):
                    e.uc.mem_write(0xFFB0E4 + 2 + 64 * y, bytes([cheap]) * 28)
                for x, y in ((15, 14), (15, 16)):
                    e.uc.mem_write(0xFFB0E4 + x + 64 * y, bytes([wall]))
                for (group, slot), (x, y) in units:
                    ptr = self.h.l(0xFF517C + group * 64 + slot * 4, ram) & 0xFFFF
                    e.uc.mem_write(0xFF0000 + ptr + 11, bytes([x, y]))
                    e.uc.mem_write(0xFF317C + 2 * (x + 64 * y), bytes([group, slot]))
                e.uc.mem_write(0xFF0000 + actor + 6, b'\x00')
                e.uc.mem_write(0xFF7D80, b'\0' * 16)
                e.uc.mem_write(0x7C00, b'\xff' * 64)
                e.setw(0xFFF028, 15)
                e.setw(0xFFF02A, 11)
                e.setw(0xFFF120, 0xFFFF)
                e.call(0x1A0D2, regs={UC_M68K_REG_A1: 0x7C00, UC_M68K_REG_D3: 9, UC_M68K_REG_D4: 0})
                path = struct.unpack('>32H', e.rd(0x7C00, 64))
                end = path.index(0xFFFF)
                self.assertEqual((path[end - 2], path[end - 1]), (16, 15) if west_under_fire else (14, 15))
                self.assertEqual(path[end + 1:end + 3], (15, 15))

    def test_tiberon_rests_at_eight_hp_when_safe(self):
        ram = self.h.ram()
        tiberon = next(u for u in self.h.units() if u['char'] == 5)
        for soldiers in (False, True):
            with self.subTest(soldiers=soldiers):
                e = Emu(self.h.r._rom.raw)
                e.uc.mem_write(0xFF0000, ram)
                for unit in self.h.units():
                    for slot in range(16):
                        ptr = self.h.l(0xFF517C + unit['g'] * 64 + slot * 4, ram) & 0xFFFF
                        if ptr and ((not soldiers and unit['g'] == tiberon['g'] and slot != 0) or
                                    unit['g'] >= 8):
                            e.uc.mem_write(0xFF0000 + ptr + 2, bytes([ram[ptr + 2] | 2, 0]))
                commander = self.h.group_ptr(tiberon['g'], ram) & 0xFFFF
                e.uc.mem_write(0xFF0000 + commander + 3, b'\x08')
                e.setw(0xFFF028, tiberon['x'])
                e.setw(0xFFF02A, tiberon['y'])
                e.setw(0xFFF120, 0xFFFF)
                e.setw(0xFFF12A, 0xFFFF)
                e.call(0x19D62, regs={UC_M68K_REG_A1: 0x7C00,
                                      UC_M68K_REG_D1: tiberon['x'], UC_M68K_REG_D2: tiberon['y']})
                self.assertEqual(e.w(0x7C00), 0xFFFF)
                self.assertEqual(e.w(0xFFF120), 0xE)
                self.assertEqual(e.w(0xFFF12A), tiberon['g'])

    def test_tiberon_can_finish_a_nearby_weak_enemy_without_leaving_his_post(self):
        ram = self.h.ram()
        tiberon = next(u for u in self.h.units() if u['char'] == 5)
        cases = ((0, 3, 10, False, False, 0, False),
                 (1, 3, 10, False, False, 0, True),
                 (1, 3, 10, False, True, 0, True),
                 (1, 6, 10, False, False, 0, False),
                 (1, 3, 7, False, False, 0, False),
                 (1, 3, 10, True, False, 0, False),
                 (1, 3, 10, False, False, 2, False))
        for slot, hp, actor_hp, tower, soldiers, offset, expected in cases:
            with self.subTest(slot=slot, enemy_hp=hp, actor_hp=actor_hp, tower=tower, soldiers=soldiers, offset=offset):
                x, y = tiberon['x'] + offset, tiberon['y']
                e = Emu(self.h.r._rom.raw)
                e.uc.mem_write(0xFF0000, ram)
                keep = {(tiberon['g'], 0), (9, 0), (9, slot)}
                if soldiers:
                    own_slot = next(i for i in range(1, 16)
                                    if (p := self.h.l(0xFF517C + tiberon['g'] * 64 + i * 4, ram) & 0xFFFF)
                                    and (ram[p + 11], ram[p + 12]) not in ((x + 1, y), (x + 2, y)))
                    keep.add((tiberon['g'], own_slot))
                for unit in self.h.units():
                    for i in range(16):
                        ptr = self.h.l(0xFF517C + unit['g'] * 64 + i * 4, ram) & 0xFFFF
                        if ptr and (unit['g'], i) not in keep:
                            e.uc.mem_write(0xFF0000 + ptr + 2, bytes([ram[ptr + 2] | 2, 0]))
                            e.uc.mem_write(0xFF317C + 2 * (ram[ptr + 11] + 64 * ram[ptr + 12]), b'\xff\xff')
                enemy = self.h.l(0xFF517C + 9 * 64 + slot * 4, ram) & 0xFFFF
                e.uc.mem_write(0xFF317C + 2 * (ram[enemy + 11] + 64 * ram[enemy + 12]), b'\xff\xff')
                e.uc.mem_write(0xFF0000 + enemy + 3, bytes([hp]))
                e.uc.mem_write(0xFF0000 + enemy + 11, bytes([x + 2, y]))
                e.uc.mem_write(0xFF317C + 2 * (x + 2 + 64 * y), bytes([9, slot]))
                commander = self.h.group_ptr(tiberon['g'], ram) & 0xFFFF
                e.uc.mem_write(0xFF0000 + commander + 3, bytes([actor_hp]))
                if offset:
                    e.uc.mem_write(0xFF317C + 2 * (tiberon['x'] + 64 * y), b'\xff\xff')
                    e.uc.mem_write(0xFF0000 + commander + 11, bytes([x, y]))
                    e.uc.mem_write(0xFF317C + 2 * (x + 64 * y), bytes([tiberon['g'], 0]))
                calais = next(u for u in self.h.units() if u['char'] == 2)
                tile = ram[0xB0E4 + (calais['x'] + 1) + 64 * (calais['y'] + 1)] if tower else ram[0xB0E4 + x + 64 * y]
                e.uc.mem_write(0xFFB0E4 + x + 64 * y, bytes([tile]))
                e.uc.mem_write(0xFFB0E4 + x + 1 + 64 * y, bytes([tile]))
                e.setw(0xFFF028, x)
                e.setw(0xFFF02A, y)
                e.setw(0xFFF120, 0xFFFF)
                e.call(0x19D62, regs={UC_M68K_REG_A1: 0x7C00,
                                      UC_M68K_REG_D1: x, UC_M68K_REG_D2: y})
                words = struct.unpack('>32H', e.rd(0x7C00, 64))
                end = words.index(0xFFFF)
                attacking = words[end + 1:end + 3] == (x + 2, y)
                self.assertEqual(attacking, expected)
                if expected:
                    self.assertEqual((e.w(0x7C04), e.w(0x7C06)), (x + 1, y))

    def test_tiberon_treats_when_critical_before_attacking(self):
        ram = self.h.ram()
        tiberon = next(u for u in self.h.units() if u['char'] == 5)
        x, y = tiberon['x'], tiberon['y']
        for hp, soldiers in ((2, False), (2, True), (3, True), (4, True), (5, True),
                             (6, False), (6, True), (7, False), (7, True), (8, True)):
            with self.subTest(hp=hp, soldiers=soldiers):
                e = Emu(self.h.r._rom.raw)
                e.uc.mem_write(0xFF0000, ram)
                for unit in self.h.units():
                    for slot in range(16):
                        ptr = self.h.l(0xFF517C + unit['g'] * 64 + slot * 4, ram) & 0xFFFF
                        if ptr and ((unit['g'] == tiberon['g'] and slot != 0 and
                                     (not soldiers or slot != 2)) or
                                    (unit['g'] >= 8 and (unit['g'], slot) != (9, 0))):
                            e.uc.mem_write(0xFF0000 + ptr + 2, bytes([ram[ptr + 2] | 2, 0]))
                commander = self.h.group_ptr(tiberon['g'], ram) & 0xFFFF
                enemy = self.h.group_ptr(9, ram) & 0xFFFF
                e.uc.mem_write(0xFF0000 + commander + 3, bytes([hp]))
                e.uc.mem_write(0xFF317C + 2 * (ram[enemy + 11] + 64 * ram[enemy + 12]), b'\xff\xff')
                e.uc.mem_write(0xFF0000 + enemy + 11, bytes([x + 1, y]))
                e.uc.mem_write(0xFF317C + 2 * (x + 1 + 64 * y), bytes([9, 0]))
                e.setw(0xFFF028, x)
                e.setw(0xFFF02A, y)
                e.setw(0xFFF120, 0xFFFF)
                e.setw(0xFFF12A, 0xFFFF)
                e.call(0x19D62, regs={UC_M68K_REG_A1: 0x7C00,
                                      UC_M68K_REG_D1: x, UC_M68K_REG_D2: y})
                self.assertEqual(e.w(0xFFF120), 0xE if hp <= 7 else 0xFFFF)
                if hp <= 7:
                    self.assertEqual(e.w(0xFFF12A), tiberon['g'])
                self.assertEqual(e.w(0x7C00), 0xFFFF)
                if hp == 8:
                    self.assertEqual(e.rd(0x7C02, 4), struct.pack('>HH', x + 1, y))

    def test_wounded_hold_caster_still_uses_ranged_spell(self):
        ram = self.h.ram()
        calais = next(u for u in self.h.units() if u['char'] == 2)
        x, y = calais['x'], calais['y']
        for hp, expected in ((5, 0xE), (6, 1), (7, 1)):
            with self.subTest(hp=hp):
                e = Emu(self.h.r._rom.raw)
                e.uc.mem_write(0xFF0000, ram)
                for unit in self.h.units():
                    for slot in range(16):
                        ptr = self.h.l(0xFF517C + unit['g'] * 64 + slot * 4, ram) & 0xFFFF
                        if ptr and unit['g'] >= 8 and (unit['g'], slot) != (9, 0):
                            e.uc.mem_write(0xFF0000 + ptr + 2, bytes([ram[ptr + 2] | 2, 0]))
                commander = self.h.group_ptr(calais['g'], ram) & 0xFFFF
                enemy = self.h.group_ptr(9, ram) & 0xFFFF
                e.uc.mem_write(0xFF0000 + commander + 3, bytes([hp]))
                e.uc.mem_write(0xFF0000 + commander + 6, b'\x20')
                e.uc.mem_write(0xFF317C + 2 * (ram[enemy + 11] + 64 * ram[enemy + 12]), b'\xff\xff')
                e.uc.mem_write(0xFF0000 + enemy + 11, bytes([x + 3, y]))
                e.uc.mem_write(0xFF317C + 2 * (x + 3 + 64 * y), bytes([9, 0]))
                e.setw(0xFFF028, x)
                e.setw(0xFFF02A, y)
                e.setw(0xFFF120, 0xFFFF)
                e.call(0x19D62, regs={UC_M68K_REG_A1: 0x7C00,
                                      UC_M68K_REG_D1: x, UC_M68K_REG_D2: y})
                self.assertEqual(e.w(0xFFF120), expected)

    def test_calais_treats_at_five_hp_instead_of_attacking_a_soldier(self):
        ram = self.h.ram()
        calais = next(u for u in self.h.units() if u['char'] == 2)
        x, y = calais['x'], calais['y']
        e = Emu(self.h.r._rom.raw)
        e.uc.mem_write(0xFF0000, ram)
        for unit in self.h.units():
            for slot in range(16):
                ptr = self.h.l(0xFF517C + unit['g'] * 64 + slot * 4, ram) & 0xFFFF
                if ptr and ((unit['g'] == calais['g'] and slot not in (0, 2)) or
                            (unit['g'] >= 8 and (unit['g'], slot) not in ((9, 0), (9, 1)))):
                    e.uc.mem_write(0xFF0000 + ptr + 2, bytes([ram[ptr + 2] | 2, 0]))
        commander = self.h.group_ptr(calais['g'], ram) & 0xFFFF
        enemy = self.h.l(0xFF517C + 9 * 64 + 4, ram) & 0xFFFF
        e.uc.mem_write(0xFF0000 + commander + 3, b'\x05')
        e.uc.mem_write(0xFF317C + 2 * (ram[enemy + 11] + 64 * ram[enemy + 12]), b'\xff\xff')
        e.uc.mem_write(0xFF0000 + enemy + 11, bytes([x + 1, y]))
        e.uc.mem_write(0xFF317C + 2 * (x + 1 + 64 * y), bytes([9, 1]))
        e.setw(0xFFF028, x)
        e.setw(0xFFF02A, y)
        e.setw(0xFFF120, 0xFFFF)
        e.setw(0xFFF12A, 0xFFFF)
        e.call(0x19D62, regs={UC_M68K_REG_A1: 0x7C00,
                              UC_M68K_REG_D1: x, UC_M68K_REG_D2: y})
        self.assertEqual(e.w(0xFFF120), 0xE)
        self.assertEqual(e.w(0xFFF12A), calais['g'])
        self.assertEqual(e.w(0x7C00), 0xFFFF)

    def test_hold_calais_takes_nearby_free_tower_and_keeps_it(self):
        ram = self.h.ram()
        calais = next(u for u in self.h.units() if u['char'] == 2)
        x, y = calais['x'], calais['y']
        tower = (x + 1, y + 1)
        for soldiers, already_on_tower in ((True, False), (False, False), (True, True)):
            with self.subTest(soldiers=soldiers, already_on_tower=already_on_tower):
                e = Emu(self.h.r._rom.raw)
                e.uc.mem_write(0xFF0000, ram)
                for unit in self.h.units():
                    for slot in range(16):
                        ptr = self.h.l(0xFF517C + unit['g'] * 64 + slot * 4, ram) & 0xFFFF
                        if ptr and (unit['g'] >= 8 or
                                    (not soldiers and unit['g'] == calais['g'] and slot != 0)):
                            e.uc.mem_write(0xFF0000 + ptr + 2, bytes([ram[ptr + 2] | 2, 0]))
                px, py = tower if already_on_tower else (x, y)
                if already_on_tower:
                    ptr = self.h.group_ptr(calais['g'], ram) & 0xFFFF
                    e.uc.mem_write(0xFF0000 + ptr + 11, bytes([px, py]))
                    e.uc.mem_write(0xFF317C + 2 * (x + 64 * y), b'\xff\xff')
                    e.uc.mem_write(0xFF317C + 2 * (px + 64 * py), bytes([calais['g'], 0]))
                e.setw(0xFFF028, px)
                e.setw(0xFFF02A, py)
                e.setw(0xFFF120, 0xFFFF)
                e.call(0x19D62, regs={UC_M68K_REG_A1: 0x7C00,
                                      UC_M68K_REG_D1: px, UC_M68K_REG_D2: py})
                path = struct.unpack('>32H', e.rd(0x7C00, 64))
                end = path.index(0xFFFF)
                if already_on_tower:
                    self.assertEqual(end, 0)
                else:
                    self.assertGreaterEqual(end, 2)
                    self.assertEqual(path[end - 2:end], tower if soldiers else (x + 1, y))
                self.assertEqual(e.w(0xFFF120), 0xFFFF)

    def test_hold_calais_does_not_take_occupied_or_exposed_tower(self):
        ram = self.h.ram()
        calais = next(u for u in self.h.units() if u['char'] == 2)
        x, y = calais['x'], calais['y']
        for obstacle in ('occupied', 'enemy'):
            with self.subTest(obstacle=obstacle):
                e = Emu(self.h.r._rom.raw)
                e.uc.mem_write(0xFF0000, ram)
                for unit in self.h.units():
                    if unit['g'] < 8:
                        continue
                    for slot in range(16):
                        ptr = self.h.l(0xFF517C + unit['g'] * 64 + slot * 4, ram) & 0xFFFF
                        if ptr and (obstacle != 'enemy' or (unit['g'], slot) != (9, 0)):
                            e.uc.mem_write(0xFF0000 + ptr + 2, bytes([ram[ptr + 2] | 2, 0]))
                group, slot = (calais['g'], 2) if obstacle == 'occupied' else (9, 0)
                px, py = (x + 1, y + 1) if obstacle == 'occupied' else (x + 1, y + 2)
                ptr = self.h.l(0xFF517C + group * 64 + slot * 4, ram) & 0xFFFF
                e.uc.mem_write(0xFF317C + 2 * (ram[ptr + 11] + 64 * ram[ptr + 12]), b'\xff\xff')
                e.uc.mem_write(0xFF0000 + ptr + 11, bytes([px, py]))
                e.uc.mem_write(0xFF317C + 2 * (px + 64 * py), bytes([group, slot]))
                e.setw(0xFFF028, x)
                e.setw(0xFFF02A, y)
                e.setw(0xFFF120, 0xFFFF)
                e.call(0x19D62, regs={UC_M68K_REG_A1: 0x7C00,
                                      UC_M68K_REG_D1: x, UC_M68K_REG_D2: y})
                self.assertEqual(e.w(0x7C00), 0xFFFF)

    def test_soldierless_sabra_attacks_enemy_not_adjacent_garett(self):
        ram = self.h.ram()
        sabra = next(u for u in self.h.units() if u['char'] == 4)
        x, y = sabra['x'], sabra['y']
        e = Emu(self.h.r._rom.raw)
        e.uc.mem_write(0xFF0000, ram)
        e.uc.mem_write(0xFF317C, b'\xff' * 8192)
        for unit in self.h.units():
            for slot in range(16):
                ptr = self.h.l(0xFF517C + unit['g'] * 64 + slot * 4, ram) & 0xFFFF
                if ptr and (slot != 0 or unit['g'] not in (0, sabra['g'], 10)):
                    e.uc.mem_write(0xFF0000 + ptr + 2, bytes([ram[ptr + 2] | 2, 0]))
        for group, px, py in ((0, x - 1, y), (sabra['g'], x, y), (10, x, y + 1)):
            ptr = self.h.group_ptr(group, ram) & 0xFFFF
            e.uc.mem_write(0xFF0000 + ptr + 11, bytes([px, py]))
            e.uc.mem_write(0xFF317C + 2 * (px + 64 * py), bytes([group, 0]))
        ptr = self.h.group_ptr(sabra['g'], ram) & 0xFFFF
        e.uc.mem_write(0xFF0000 + ptr + 5, b'\x01')
        e.setw(0xFFF028, x)
        e.setw(0xFFF02A, y)
        e.call(0x19D62, regs={UC_M68K_REG_A1: 0xFF7C00,
                              UC_M68K_REG_D1: x, UC_M68K_REG_D2: y})
        self.assertEqual(e.rd(0xFF7C00, 8), struct.pack('>4H', 0xFFFF, x, y + 1, 0xFFFF))

    def test_sabra_engages_a_reachable_enemy_near_her_post(self):
        ram = self.h.ram()
        sabra = next(u for u in self.h.units() if u['char'] == 4)
        x, y = sabra['x'], sabra['y']
        for hp, tower, expected in ((10, False, True), (5, False, False), (10, True, False)):
            with self.subTest(hp=hp, tower=tower):
                e = Emu(self.h.r._rom.raw)
                e.uc.mem_write(0xFF0000, ram)
                for unit in self.h.units():
                    for slot in range(16):
                        ptr = self.h.l(0xFF517C + unit['g'] * 64 + slot * 4, ram) & 0xFFFF
                        if ptr and (unit['g'], slot) not in ((sabra['g'], 0), (10, 0), (10, 1)):
                            e.uc.mem_write(0xFF0000 + ptr + 2, bytes([ram[ptr + 2] | 2, 0]))
                            e.uc.mem_write(0xFF317C + 2 * (ram[ptr + 11] + 64 * ram[ptr + 12]), b'\xff\xff')
                actor = self.h.group_ptr(sabra['g'], ram) & 0xFFFF
                target = self.h.l(0xFF517C + 10 * 64 + 4, ram) & 0xFFFF
                e.uc.mem_write(0xFF0000 + actor + 3, bytes([hp]))
                e.uc.mem_write(0xFF317C + 2 * (ram[target + 11] + 64 * ram[target + 12]), b'\xff\xff')
                e.uc.mem_write(0xFF0000 + target + 3, b'\x03')
                e.uc.mem_write(0xFF0000 + target + 11, bytes([x + 2, y]))
                e.uc.mem_write(0xFF317C + 2 * (x + 2 + 64 * y), bytes([10, 1]))
                calais = next(u for u in self.h.units() if u['char'] == 2)
                tiberon = next(u for u in self.h.units() if u['char'] == 5)
                tile = (ram[0xB0E4 + calais['x'] + 1 + 64 * (calais['y'] + 1)] if tower
                        else ram[0xB0E4 + tiberon['x'] + 64 * tiberon['y']])
                e.uc.mem_write(0xFFB0E4 + x + 64 * y, bytes([tile]))
                e.uc.mem_write(0xFFB0E4 + x + 1 + 64 * y, bytes([tile]))
                e.setw(0xFFF028, x)
                e.setw(0xFFF02A, y)
                e.setw(0xFFF120, 0xFFFF)
                e.call(0x19D62, regs={UC_M68K_REG_A1: 0x7C00,
                                      UC_M68K_REG_D1: x, UC_M68K_REG_D2: y})
                path = struct.unpack('>32H', e.rd(0x7C00, 64))
                end = path.index(0xFFFF)
                self.assertEqual(path[end + 1:end + 3] == (x + 2, y), expected)
                if hp == 5:
                    self.assertEqual(e.w(0xFFF120), 0xE)

    def test_stronger_ground_is_kept_only_when_target_is_reachable(self):
        ram = self.h.ram()
        sabra = next(u for u in self.h.units() if u['char'] == 4)
        x, y = sabra['x'], sabra['y']
        for home_def, target_x, group, expected in (
            (40, x, 10, (x, y)),
            (0, x, 10, (x + 1, y + 1)),
            (40, x + 2, 10, (x + 1, y + 1)),
            (40, x, 0, (x + 1, y + 1)),
        ):
            with self.subTest(home_def=home_def, target_x=target_x, group=group):
                e = Emu(self.h.r._rom.raw)
                e.uc.mem_write(0xFF0000, ram)
                e.uc.mem_write(0xFF317C, b'\xff' * 8192)
                for occupant, px, py in ((sabra['g'], x, y), (group, target_x, y + 1)):
                    ptr = self.h.group_ptr(occupant, ram) & 0xFFFF
                    e.uc.mem_write(0xFF0000 + ptr + 11, bytes([px, py]))
                    e.uc.mem_write(0xFF317C + 2 * (px + 64 * py), bytes([occupant, 0]))
                e.setw(0xFFF028, x)
                e.setw(0xFFF02A, y)
                e.uc.mem_write(0xFF7C00, struct.pack('>3H', x + 1, y + 1, 0xFFFF))
                destination_def = 40 - home_def
                patches = (
                    (0x1A300, 'jsr $1af7c.l\nrts'),
                    (0x8ED8, f'cmpi.w #{x},d1\nbne.w LOW\nmoveq #{home_def},d0\nrts\n'
                             f'LOW: moveq #{destination_def},d0\nrts'),
                    (0x900A, 'rts'),
                    (0x1AC9A, 'moveq #0,d0\nrts'),
                )
                for address, source in patches:
                    code, _ = assemble(source, address)
                    e.uc.mem_write(address, bytes(code))
                selected = []

                def stop_at_attack_selection(uc, address, size, data):
                    if address == 0x1AF84:
                        selected.append((uc.reg_read(UC_M68K_REG_D1), uc.reg_read(UC_M68K_REG_D2)))
                        uc.emu_stop()

                hook = e.uc.hook_add(UC_HOOK_CODE, stop_at_attack_selection)
                regs = {UC_M68K_REG_D1: x + 1, UC_M68K_REG_D2: y + 1,
                        UC_M68K_REG_D3: target_x, UC_M68K_REG_D4: y + 1,
                        UC_M68K_REG_A1: 0xFF7C06, UC_M68K_REG_A2: 0xFF7C02}
                e.call(0x1A300, regs=regs)
                self.assertEqual(selected, [expected])
                if expected == (x, y):
                    self.assertEqual(e.w(0xFF7C00), 0xFFFF)
                    e.uc.hook_del(hook)
                    e.uc.mem_write(0xFF7C00, struct.pack('>3H', x + 1, y + 1, 0xFFFF))
                    e.uc.mem_write(0x1B258, bytes.fromhex('72014e75'))
                    e.call(0x1A300, regs=regs)
                    self.assertEqual(e.rd(0xFF7C00, 6), struct.pack('>3H', 0xFFFF, x, y + 1))

    def test_only_garett_can_reach_escape(self):
        self.assertTrue(self.h.move_char(1, 19, 30))
        self.advance_events()
        self.assertEqual(self.h.scenario(), 0)
        self.assertEqual(self.h.w(0xAEC8), 0)
        self.assertTrue(self.h.move_char(0, 20, 30))
        self.advance_events()
        self.assertEqual(self.h.scenario(), 1)

    def test_soldierless_hold_commander_does_not_chase(self):
        rom = self.h.r._rom.raw
        ram = self.h.ram()
        calais = next(u for u in self.h.units() if u['char'] == 2)
        commander = self.h.group_ptr(calais['g'], ram) & 0xFFFF
        for char, expected in ((2, 0x1A116), (3, 0x1A012)):
            with self.subTest(char=char):
                e = Emu(rom)
                e.uc.mem_write(0xFF0000, ram)
                e.uc.mem_write(0xFF0000 + commander + 1, bytes([char]))
                for slot in range(1, 16):
                    ptr = self.h.l(0xFF517C + calais['g'] * 64 + slot * 4, ram) & 0xFFFF
                    if ptr:
                        e.uc.mem_write(0xFF0000 + ptr + 2, bytes([ram[ptr + 2] | 2, 0]))
                e.setw(0xFFF028, calais['x'])
                e.setw(0xFFF02A, calais['y'])
                e.uc.mem_write(0x1B6D6, bytes.fromhex('70004e75'))
                reached = []

                def stop_at_route(uc, address, size, data):
                    if address in (0x1A012, 0x1A116):
                        reached.append(address)
                        uc.emu_stop()

                e.uc.hook_add(UC_HOOK_CODE, stop_at_route)
                retq = struct.unpack_from('>I', rom, 0x1A002)[0]
                e.call(retq, regs={UC_M68K_REG_D3: calais['g'], UC_M68K_REG_D4: 0})
                self.assertEqual(reached, [expected])


class OtherGarettObjectives(unittest.TestCase):
    def test_only_garett_completes_named_goals(self):
        rom_path = os.environ.get(
            'WARSONG_TEST_ROM',
            os.path.join(os.path.dirname(__file__), '..', 'out', 'Warsong Saga.gen'),
        )
        with open(rom_path, 'rb') as f:
            rom = f.read()
        long_at = lambda addr: struct.unpack_from('>I', rom, addr)[0]
        events_table = long_at(0x33156)
        for scenario in (9, 11, 29):
            with self.subTest(scenario=scenario):
                entry = long_at(events_table + 4 * (scenario - 1))
                while long_at(entry) != 0xFFFFFFFF:
                    condition = long_at(entry)
                    descriptor = long_at(condition + 2)
                    kind, _, char, x0, y0, x1, y1 = struct.unpack_from('>7H', rom, descriptor)
                    if kind == 5 and char == 0:
                        break
                    entry += 8
                else:
                    self.fail(f'scenario {scenario} has no Garett objective')

                e = Emu(rom)
                for group in range(16):
                    e.setw(0xFF30DA + 4 * group, 0xFFFF)
                for group, char in ((0, 0), (1, 1)):
                    ptr = 0xFF7000 + 0x10 * group
                    e.setw(0xFF30DA + 4 * group, char)
                    e.setl(0xFF517C + 64 * group, ptr)
                    e.uc.mem_write(ptr, bytes([1, char, 0, 10] + [0] * 7 + [x0, y0, 0, 0, 0]))
                e.uc.mem_write(0xFF700B, bytes([x1 + 1, y0]))
                self.assertEqual(e.call(condition)['d0'], 0)
                e.uc.mem_write(0xFF700B, bytes([x0, y0]))
                self.assertEqual(e.call(condition)['d0'], 1)


if __name__ == '__main__':
    unittest.main()
