#!/usr/bin/env python3
"""Synthetic public-pack integration checks; no game data or graphics generation."""
import contextlib
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import dualpass as d
import re2_hdpack as hd
from test_re2_models import Models, FirstWeapon


class PublicPack(unittest.TestCase):
    def test_disc2_never_requests_a_model(self):
        disc = type('Disc', (), dict(f=io.BytesIO(), files=lambda self: [('PL1/RDT/ROOM1000.RDT', 0, 0, '')]))()
        with patch.object(hd, 'Disc', return_value=disc), patch.object(hd.re2_model_hdpack, 'read') as read:
            self.assertIsNone(hd.default_models('disc2', lambda *_: None))
        read.assert_not_called()
        self.assertTrue(disc.f.closed)

    def test_disc1_requests_only_the_proven_pair_and_fails_closed(self):
        for missing in (False, True):
            disc = type('Disc', (), dict(f=io.BytesIO(), files=lambda self: [('PL0/RDT/ROOM1000.RDT', 0, 0, '')]))()
            with patch.object(hd, 'Disc', return_value=disc), patch.object(hd.re2_model_hdpack, 'read', side_effect=ValueError('pair missing') if missing else None, return_value='pair') as read:
                if missing:
                    with self.assertRaises(ValueError): hd.default_models('disc1', print)
                else:
                    self.assertEqual(hd.default_models('disc1', print), 'pair')
                read.assert_called_once_with('disc1', 'PL0/PLD/PL00.PLD+PL0/PLD/PL00W02.PLW', print)
            self.assertTrue(disc.f.closed)

    def install(self, out, models):
        seen = []
        def build(tool, a, say, tmp, pool):
            arts, sheets = tool.read(a.source, a.only, say)
            seen.extend(arts)
            new = Path(tmp) / 'new'; new.mkdir()
            name = '11111111-00000000.png' if arts == ['rooms'] else '22222222-8d62c16e.png'
            (new / name).write_bytes(b'synthetic')
            return 1, None, False
        tool = d.Tool('Resident Evil 2', 're2_hdpack.py', hd.VERSION, 're2-texture-replacements', None)
        with patch.object(hd, 'read', return_value=({1: None}, {}, {})), patch.object(hd, 'made', return_value=(['rooms'], {})), patch.object(hd, 'default_models', return_value=models), patch.object(d, 'build', hd.in_parts(build)), patch.object(d.multiprocessing, 'Pool'), patch.object(sys, 'argv', ['re2_hdpack.py', 'synthetic', '--out', str(out), '--jobs', '1']), contextlib.redirect_stdout(io.StringIO()):
            d.main(tool)
            hd.at_once()
        return seen, tool

    def test_fresh_disc1_and_room_only_disc2_install(self):
        for models, expected in (((['models'], {}), ['rooms', 'models']), (None, ['rooms'])):
            with tempfile.TemporaryDirectory() as folder:
                out = Path(folder)
                seen, tool = self.install(out, models)
                self.assertEqual(seen, expected)
                self.assertEqual(d.info(tool, folder), (hd.VERSION, 1))
                self.assertIn('decode = at once', (out / 'Hashes.ini').read_text())
                self.assertEqual(len(list((out / tool.images).iterdir())), len(expected))

    def test_version4_pack_is_replaced_and_player_files_kept(self):
        for modified in (False, True):
            with tempfile.TemporaryDirectory() as folder:
                out = Path(folder); images = out / 're2-texture-replacements'; images.mkdir()
                (images / 'aaaaaaaa-00000000.png').write_bytes(b'old')
                if modified: (images / 'custom.txt').write_text('player file')
                (out / 'Hashes.ini').write_text('; made by re2_hdpack.py\n; version=4 passes=2 gpu=auto\n')
                seen, tool = self.install(out, (['models'], {}))
                self.assertEqual(seen, ['rooms', 'models'])
                self.assertEqual(d.info(tool, folder), (5, 1))
                self.assertFalse((images / 'aaaaaaaa-00000000.png').exists())
                saved = list(out.glob('your-pictures-*'))
                self.assertEqual(len(saved), int(modified))
                if modified: self.assertEqual((saved[0] / 'custom.txt').read_text(), 'player file')

    def test_launcher_and_generator_version_agree(self):
        plugin = Path(__file__).resolve().parents[2] / 'mods/plugins/re2_hd_textures.cpp'
        self.assertIn('kToolVersion = %d;' % hd.VERSION, plugin.read_text())


if __name__ == '__main__':
    unittest.main()
