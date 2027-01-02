"""Write the dark version of every SVG diagram and record both hashes. Run it after changing a light diagram.

Only colours differ between the two files, so edit the light one and never the -dark one. See industry-map/README.md.
"""
from hashlib import sha256
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / 'industry-map/research-assets.yaml'
# light: dark. The values are those of frontend/app/tokens.css and design decision 3 of redesign-reader-theme.
COLOURS = {
    '#eef2ff': '#131a31',  # background
    '#ffffff': '#0a0d18',  # box
    '#0b0d14': '#eef1fb',  # text
    '#525a70': '#a6aec8',  # note
    '#66708c': '#8d97b5',  # lines; structure and manufacturing
    '#1f4fe0': '#4f78f5',  # compute
    '#00a07e': '#19b596',  # memory
    '#e8720c': '#e8772a',  # interconnect
    '#c2257a': '#c43580',  # power
    '#1f9ad6': '#3aa3dc',  # cooling; cold supply
    '#c8371f': '#f0806a',  # heat, warm return
}
COLOUR = re.compile(r'(?<=")#[0-9a-fA-F]{3,8}(?=")')


def tint(line, box):
    """The fill of a highlighted box: 18 % of its line colour on the plain box colour."""
    pairs = zip(bytes.fromhex(line[1:]), bytes.fromhex(box[1:]))
    return '#' + bytes(round(.18 * a + .82 * b) for a, b in pairs).hex()


BOX = '#ffffff'
DARK = COLOURS | {tint(line, BOX): tint(dark, COLOURS[BOX]) for line, dark in list(COLOURS.items())[4:]}


def dark_version(svg):
    return COLOUR.sub(lambda match: DARK[match[0]], svg)


def main():
    manifest = MANIFEST.read_text(encoding='utf-8')
    for block in re.findall(r'^- id: .*\n(?:  .*\n)+', manifest, re.M):
        name = re.search(r'^- id: (\S+)', block)[1]
        path = re.search(r'^  path: (\S+)', block, re.M)[1]
        if name.endswith('-dark') or not path.endswith('.svg'):
            continue
        light = (MANIFEST.parent / path).read_bytes()
        dark_path = path.removesuffix('.svg') + '-dark.svg'
        dark = dark_version(light.decode('utf-8')).encode('utf-8')
        (MANIFEST.parent / dark_path).write_bytes(dark)
        entry = re.sub(r'(?m)^  sha256: .*', '  sha256: ' + sha256(light).hexdigest(), block)
        twin = re.sub(r'(?m)^  sha256: .*', '  sha256: ' + sha256(dark).hexdigest(), block)
        twin = twin.replace(f'- id: {name}\n', f'- id: {name}-dark\n').replace(f'  path: {path}\n', f'  path: {dark_path}\n')
        twin = re.sub(r'(?m)^  alt: (.*)$', r'  alt: \1（深色版）', twin)
        manifest = re.sub(rf'(?m)^- id: {re.escape(name)}-dark\n(?:  .*\n)+', '', manifest).replace(block, entry + twin)
    MANIFEST.write_bytes(manifest.encode('utf-8'))


if __name__ == '__main__':
    main()
