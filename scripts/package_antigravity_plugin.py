#!/usr/bin/env python3
"""Build a standalone Antigravity plugin bundle from .antigravity-plugin/ and canonical skills.

dist/biocartoon-antigravity-VERSION.zip promotes .antigravity-plugin/plugin.json and
.antigravity-plugin/README.md to the plugin root alongside assets/logo.svg, mcp_config.json,
and skills/. Nothing is uploaded.
"""
import argparse
import json
from pathlib import Path, PurePosixPath
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def skill_files(skills):
    return {
        p.relative_to(skills).as_posix(): p.read_bytes()
        for p in sorted(skills.rglob('*'))
        if p.is_file() and not p.is_symlink() and not any(part.startswith('.') for part in p.relative_to(skills).parts)
    }


def package(destination=None):
    manifest = json.loads((ROOT / '.antigravity-plugin/plugin.json').read_text())
    assert manifest['$schema'] == 'https://antigravity.google/schemas/v1/plugin.json'
    mcp = json.loads((ROOT / 'mcp_config.json').read_text())
    assert mcp['mcpServers']['biocartoon']['url'] == 'https://mcp.biocartoon.com/mcp'

    skills_dir = ROOT / manifest['skills']
    files = {f'skills/{p}': body for p, body in skill_files(skills_dir).items()}
    names = sorted({PurePosixPath(p).parts[1] for p in files if p.endswith('/SKILL.md')})
    assert {'biocartoon-find-icons', 'biocartoon-create-icon', 'biocartoon-make-figure', 'biocartoon-upload'} <= set(names)

    logo_src = ROOT / manifest['logo']
    logo_ext = logo_src.suffix.lower()
    assert logo_ext in {'.svg', '.png', '.jpg', '.jpeg', '.webp'}
    packaged_logo = f'assets/logo{logo_ext}'

    packaged_manifest = {k: v for k, v in manifest.items() if k != 'skills'}
    packaged_manifest['logo'] = packaged_logo

    files['plugin.json'] = (json.dumps(packaged_manifest, indent=2) + '\n').encode()
    files['README.md'] = (ROOT / '.antigravity-plugin/README.md').read_bytes()
    files['mcp_config.json'] = (json.dumps(mcp, indent=2) + '\n').encode()
    files[packaged_logo] = logo_src.read_bytes()

    destination = Path(destination) if destination else ROOT / 'dist' / f"biocartoon-antigravity-{manifest['version']}.zip"
    destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destination, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        for name, body in sorted(files.items()):
            archive.writestr(f'biocartoon/{name}', body)
    with zipfile.ZipFile(destination) as archive:
        assert archive.testzip() is None
        for member in archive.namelist():
            p = PurePosixPath(member)
            assert not p.is_absolute() and '..' not in p.parts
            assert not any(part.startswith('.') for part in p.parts)
    return destination


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='Optional destination ZIP')
    args = parser.parse_args()
    print(package(args.output))
