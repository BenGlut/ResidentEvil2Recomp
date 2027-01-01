"""Synthetic format checks for the model-texture reader; contains no game data."""
import struct
import unittest
import re2_models as m


def tim():
    palette = struct.pack('<768H', *range(768))
    clut = struct.pack('<I4H', 12 + len(palette), 0, 480, 256, 3) + palette
    pixels = bytes(range(16))
    image = struct.pack('<I4H', 12 + len(pixels), 0, 0, 2, 4) + pixels
    return struct.pack('<II', 16, 9) + clut + image


def model():
    b = bytearray(140)
    struct.pack_into('<III', b, 0, 128, 0, 2)
    struct.pack_into('<7I', b, 12, 56, 3, 80, 3, 104, 1, 116)
    struct.pack_into('<6H', b, 116, 0, 0, 1, 1, 2, 2)
    struct.pack_into('<BBHBBHBBH', b, 128, 0, 0, 0x7800, 3, 0, 0x80, 0, 3, 0)
    return bytes(b)


class Models(unittest.TestCase):
    def test_tim_metadata(self):
        t = m.parse_tim(tim())
        self.assertEqual((t.width, t.height, t.mode), (4, 4, 1))
        self.assertEqual(t.palette_places(), [(0, 480), (0, 481), (0, 482)])
        self.assertEqual(len(t.palettes()), 3)
        self.assertEqual(t.indices(), bytes(range(16)))
        self.assertEqual(t.metadata()['palette_count'], 3)

    def test_truncated_and_false_headers(self):
        for b in (b'', tim()[:12], tim()[:-1], struct.pack('<II', 16, 0x109) + tim()[8:]):
            with self.assertRaises(ValueError):
                m.parse_tim(b)
        b = b'noise' + struct.pack('<II', 16, 0x109) + b'noise' + tim()
        found = m.scan_tims(b)
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0].end, len(b))

    def test_polygon_palette_and_uv(self):
        p = m.parse_md1(model())
        self.assertEqual(len(p), 1)
        self.assertEqual(p[0]['clut'], 0x7800)
        r = m.coverage(m.parse_tim(tim()), [dict(polygons=p)])
        self.assertEqual(r['palette_regions'], [dict(palette=0, polygons=1, bounds=[0, 0, 4, 4])])
        self.assertEqual(r['total_polygons'], 1)
        self.assertEqual(r['covered_polygons'], 1)
        self.assertEqual(r['skipped_depth_polygons'], 0)
        self.assertEqual(r['out_of_bounds_polygons'], 0)
        self.assertEqual(r['unmatched_clut_polygons'], 0)

    def test_invalid_geometry_and_uv_tables(self):
        b = bytearray(model())
        struct.pack_into('<H', b, 116, 3)
        with self.assertRaises(ValueError):
            m.parse_md1(b)
        b = bytearray(model())
        struct.pack_into('<I', b, 12 + 6 * 4, 1000)
        with self.assertRaises(ValueError):
            m.parse_md1(b)

    def test_uv_outside_atlas_is_reported(self):
        p = m.parse_md1(model())
        p[0]['uv'][0] = (5, 0)
        r = m.coverage(m.parse_tim(tim()), [dict(polygons=p)])
        self.assertEqual(r['out_of_bounds_polygons'], 1)
        self.assertEqual(r['palette_regions'], [])

    def test_model_art_uses_the_polygon_palette(self):
        import re2_model_hdpack as hd
        a, t = model(), tim()
        at = 8 + len(a) + len(t)
        data = struct.pack('<II', at, 2) + a + t + struct.pack('<II', 8, 8 + len(a))
        arts, sheets = hd.model_arts(data)
        self.assertEqual(len(arts), 1)
        self.assertEqual((arts[0].w, arts[0].h), (4, 4))
        self.assertEqual(arts[0].pal, tuple(range(256)))
        sheet = next(iter(sheets.values()))
        self.assertEqual(len(sheet['put']), 1)
        self.assertEqual(sheet['data'], bytes(range(16)))

    def test_other_texture_depth_is_counted_and_refused(self):
        import re2_model_hdpack as hd
        a = bytearray(model())
        struct.pack_into('<H', a, 134, 0)
        polys = m.parse_md1(a)
        use = m.coverage(m.parse_tim(tim()), [dict(polygons=polys)])
        self.assertEqual(use['total_polygons'], 1)
        self.assertEqual(use['skipped_depth_polygons'], 1)
        self.assertEqual(use['covered_polygons'], 0)
        t = tim()
        at = 8 + len(a) + len(t)
        data = struct.pack('<II', at, 2) + a + t + struct.pack('<II', 8, 8 + len(a))
        with self.assertRaises(ValueError):
            hd.model_arts(data)

    def test_section_directory(self):
        a, t = model(), tim()
        at = 8 + len(a) + len(t)
        b = struct.pack('<II', at, 2) + a + t + struct.pack('<II', 8, 8 + len(a))
        r = m.model_sections(b)
        self.assertEqual(len(r), 1)
        self.assertEqual(len(r[0]['polygons']), 1)
        self.assertEqual(len(m.scan_tims(b)), 1)


class FirstWeapon(unittest.TestCase):
    def test_composite_keeps_used_rgb_and_stp_words(self):
        from re2_model_hdpack import weapon_palette
        base = tuple(range(256))
        weapon = tuple([0x8001, 0x1234] + [0] * 238 + [0x8001, 0x1234] + [0] * 14)
        combined = weapon_palette(base, weapon, {0, 20, 239}, {240, 241})
        self.assertEqual(combined[:240], base[:240])
        self.assertEqual(combined[240:256], weapon[:16])
        with self.assertRaises(ValueError):
            weapon_palette(base, weapon, {240}, {240})
        bad = list(weapon); bad[240] ^= 0x8000
        with self.assertRaises(ValueError):
            weapon_palette(base, bad, {0}, {240})

    def test_regions_reject_a_crossing_polygon_or_wrong_page(self):
        from re2_model_hdpack import weapon_model_regions
        arm = dict(page=0x81, clut=481 << 6, uv=[(65, 110), (70, 111), (70, 120)])
        gun = dict(page=0x81, clut=481 << 6, uv=[(72, 224), (100, 224), (100, 250)])
        self.assertEqual(weapon_model_regions([arm, gun]), dict(arms=1, weapon=1))
        crossing = dict(gun, uv=[(70, 220), (100, 224), (100, 250)])
        for p in (crossing, dict(gun, page=0x80), dict(gun, clut=480 << 6)):
            with self.assertRaises(ValueError):
                weapon_model_regions([arm, p])


if __name__ == '__main__':
    unittest.main()
