"""Every SVG diagram has a dark version that differs in colour only, and both can be read on their own background."""
from pathlib import Path
import re
import sys
import unittest

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from dark_diagrams import COLOUR, dark_version
import validate_map as legacy

MAP = ROOT / 'industry-map'


def luminance(colour):
    channels = [value / 255 for value in bytes.fromhex(colour[1:])]
    red, green, blue = [c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4 for c in channels]
    return .2126 * red + .7152 * green + .0722 * blue


def contrast(first, second):
    low, high = sorted((luminance(first), luminance(second)))
    return (high + .05) / (low + .05)


class DiagramTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        assets = yaml.safe_load((MAP / 'research-assets.yaml').read_text(encoding='utf-8'))['assets']
        cls.svgs = {item['id']: (MAP / item['path']).read_text(encoding='utf-8') for item in assets if item['path'].endswith('.svg')}

    def test_dark_version_differs_in_colour_only(self):
        for name, svg in self.svgs.items():
            if name.endswith('-dark'):
                self.assertIn(name.removesuffix('-dark'), self.svgs)
                continue
            with self.subTest(name):
                # A failure here means a diagram changed without running scripts/dark_diagrams.py.
                self.assertEqual(self.svgs.get(name + '-dark'), dark_version(svg))
                self.assertEqual(COLOUR.sub('', svg), COLOUR.sub('', self.svgs[name + '-dark']))

    def test_diagram_brings_its_own_background_and_readable_text(self):
        for name, svg in self.svgs.items():
            with self.subTest(name):
                width, height = re.search(r'viewBox="0 0 (\d+) (\d+)"', svg).groups()
                drawing = svg.split('</defs>')[-1]
                background = re.match(rf'\s*<rect width="{width}" height="{height}" rx="8" fill="(#\w+)"/>', drawing)
                self.assertTrue(background, 'the first shape must fill the whole drawing')
                inherited = re.search(r'<g [^>]*fill="(#\w+)"', drawing)[1]
                fills = {background[1], *re.findall(r'<rect [^>]*fill="(#\w+)"', drawing)}
                for attributes in re.findall(r'<text ([^>]*)>', drawing):
                    # Diagrams shrink with the page, down to 740 px wide and 328 px on a phone, and must stay at 13 px there.
                    shown = 328 / 360 if '-mobile' in name else 740 / 760
                    self.assertGreaterEqual(float(re.search(r'font-size="([\d.]+)"', attributes)[1]) * shown, 13)
                    own = re.search(r'fill="(#\w+)"', attributes)
                    # Notes sit on the background; every other label may sit on any box of the drawing.
                    for fill in ({background[1]} if own else fills):
                        self.assertGreaterEqual(contrast(own[1] if own else inherited, fill), 4.5)

    def test_concepts_list_both_versions(self):
        for path in sorted((MAP / 'concepts').glob('*.md')):
            listed = legacy.parse_doc(path, legacy.Errors())[0].get('diagram-assets') or []
            for name in listed:
                if name in self.svgs and not name.endswith('-dark'):
                    self.assertIn(name + '-dark', listed, path.name)


if __name__ == '__main__':
    unittest.main()
