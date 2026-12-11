"""Validate the repository's Antigravity plugin configuration and standalone bundle."""
import json
from pathlib import Path, PurePosixPath
import re
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile

from package_antigravity_plugin import ROOT, package

ALLOWED_MANIFEST_KEYS = {
    '$schema', 'name', 'displayName', 'display_name', 'description', 'version',
    'disabled', 'logo', 'suggestedPrompts', 'suggested_prompts', 'skills',
    'author', 'homepage', 'repository', 'license', 'keywords', 'extensions',
}
ALLOWED_AUTHOR_KEYS = {'name', 'email', 'url'}
KEBAB_CASE = re.compile(r'^[a-z0-9]+(-[a-z0-9]+)*$')


def frontmatter_name(skill_md_text):
    lines = skill_md_text.splitlines()
    if not lines or lines[0] != '---':
        return None
    for line in lines[1:]:
        if line == '---':
            break
        if line.startswith('name: '):
            return line.removeprefix('name: ').strip()
    return None


class AntigravityPluginTests(unittest.TestCase):
    def test_repo_manifest_matches_antigravity_schema_and_versions(self):
        manifest = json.loads((ROOT / '.antigravity-plugin/plugin.json').read_text())
        self.assertEqual(manifest['$schema'], 'https://antigravity.google/schemas/v1/plugin.json')
        self.assertTrue(set(manifest).issubset(ALLOWED_MANIFEST_KEYS))
        self.assertRegex(manifest['name'], KEBAB_CASE)
        self.assertEqual(manifest['displayName'], 'BioCartoon')

        claude = json.loads((ROOT / '.claude-plugin/plugin.json').read_text())
        codex = json.loads((ROOT / '.codex-plugin/plugin.json').read_text())
        cargo_toml = (ROOT / 'catalog/Cargo.toml').read_text()
        self.assertEqual(manifest['version'], claude['version'])
        self.assertEqual(manifest['version'], codex['version'])
        self.assertIn(f'version = "{manifest["version"]}"', cargo_toml)

        self.assertIsInstance(manifest['author'], dict)
        self.assertTrue(set(manifest['author']).issubset(ALLOWED_AUTHOR_KEYS))
        self.assertTrue(manifest['author']['url'].startswith('https://'))

        prompts = manifest['suggestedPrompts']
        self.assertTrue(1 <= len(prompts) <= 3)
        self.assertEqual(len(prompts), len(set(prompts)))
        self.assertTrue(all(isinstance(p, str) and p.strip() for p in prompts))

        logo_path = ROOT / manifest['logo']
        self.assertTrue(logo_path.is_file())
        svg_root = ET.fromstring(logo_path.read_text())
        width = int(svg_root.attrib['width'])
        height = int(svg_root.attrib['height'])
        self.assertEqual(width, height)
        self.assertGreaterEqual(width, 128)

        skills_dir = ROOT / manifest['skills']
        skill_mds = sorted(skills_dir.glob('*/SKILL.md'))
        expected = {'biocartoon-find-icons', 'biocartoon-create-icon', 'biocartoon-make-figure', 'biocartoon-upload'}
        self.assertEqual({p.parent.name for p in skill_mds}, expected)
        for p in skill_mds:
            self.assertEqual(frontmatter_name(p.read_text()), p.parent.name)

    def test_mcp_config_and_contributor_skills_discovery(self):
        mcp = json.loads((ROOT / 'mcp_config.json').read_text())
        self.assertEqual(set(mcp), {'mcpServers'})
        self.assertEqual(set(mcp['mcpServers']), {'biocartoon'})
        self.assertEqual(mcp['mcpServers']['biocartoon'], {'url': 'https://mcp.biocartoon.com/mcp'})

        skills_manifest = json.loads((ROOT / '.agents/skills.json').read_text())
        entries = skills_manifest['entries']
        self.assertEqual(entries, [{'path': '.claude/skills'}])
        contributor_skills = {p.parent.name for p in (ROOT / entries[0]['path']).glob('*/SKILL.md')}
        self.assertTrue({'add-icon-library', 'icon-metadata'}.issubset(contributor_skills))

    def test_standalone_package_promotes_manifest_and_excludes_contributor_skills(self):
        with tempfile.TemporaryDirectory() as directory:
            archive_path = package(Path(directory) / 'antigravity.zip')
            with zipfile.ZipFile(archive_path) as archive:
                names = set(archive.namelist())
                self.assertIn('biocartoon/plugin.json', names)
                self.assertIn('biocartoon/README.md', names)
                self.assertIn('biocartoon/mcp_config.json', names)
                self.assertIn('biocartoon/assets/logo.svg', names)

                packaged = json.loads(archive.read('biocartoon/plugin.json'))
                self.assertNotIn('skills', packaged)
                self.assertEqual(packaged['logo'], 'assets/logo.svg')
                self.assertEqual(archive.read('biocartoon/assets/logo.svg'), (ROOT / 'brand/logo.svg').read_bytes())

                packaged_skills = {PurePosixPath(n).parts[2] for n in names if n.endswith('/SKILL.md')}
                self.assertEqual(
                    packaged_skills,
                    {'biocartoon-find-icons', 'biocartoon-create-icon', 'biocartoon-make-figure', 'biocartoon-upload'},
                )
                self.assertFalse(any('add-icon-library' in n or 'icon-metadata' in n for n in names))


if __name__ == '__main__':
    unittest.main()
