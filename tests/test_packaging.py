"""Packaging metadata, licence, launchers and documentation links stay consistent."""
import os
import re
import subprocess
import unittest
from pathlib import Path
from urllib.parse import unquote

try:import tomllib
except ImportError:tomllib=None  # Python 3.10: no TOML parser in the standard library

ROOT=Path(__file__).resolve().parents[1]
LINK=re.compile(r'(?<!\\)!?\[[^\]]*\]\(([^)\s]+)(?:\s+"[^"]*")?\)')


def project():
    with open(ROOT/'pyproject.toml','rb') as handle:return tomllib.load(handle)


def requirement_names(lines):
    names=set()
    for line in lines:
        line=line.split('#')[0].strip()
        if line and not line.startswith('-'):names.add(re.split(r'[<>=!~ \[]',line,maxsplit=1)[0].lower())
    return names


class PackagingTests(unittest.TestCase):
    def test_license_file_is_mit_for_franck_fornasari(self):
        text=(ROOT/'LICENSE').read_text(encoding='utf-8')
        self.assertTrue(text.startswith('MIT License'))
        self.assertIn('Copyright (c) 2026 Franck Fornasari',text)

    def test_readme_mentions_the_license(self):
        readme=(ROOT/'README.md').read_text(encoding='utf-8')
        self.assertIn('## Licence',readme)
        self.assertIn('[LICENSE](LICENSE)',readme)

    @unittest.skipIf(tomllib is None,'tomllib needs Python 3.11+')
    def test_pyproject_metadata(self):
        from jumpingjack.version import VERSION
        meta=project()['project']
        self.assertEqual(meta['version'],VERSION)
        self.assertEqual(meta['license'],'MIT')
        self.assertEqual(meta['requires-python'],'>=3.10')
        self.assertEqual(requirement_names(meta['dependencies']),requirement_names((ROOT/'requirements.txt').read_text(encoding='utf-8').splitlines()))

    @unittest.skipIf(tomllib is None,'tomllib needs Python 3.11+')
    def test_ruff_configuration_is_kept(self):
        self.assertIn('F',project()['tool']['ruff']['lint']['select'])

    def test_posix_launcher(self):
        script=ROOT/'lancer.sh'
        first=script.read_text(encoding='utf-8').splitlines()[0]
        self.assertEqual(first,'#!/usr/bin/env bash')
        self.assertIn('-m jumpingjack',script.read_text(encoding='utf-8'))
        self.assertIn('-m jumpingjack',(ROOT/'Lancer.bat').read_text(encoding='utf-8'))
        if os.name=='posix':self.assertTrue(os.access(script,os.X_OK))
        self.assertTrue((ROOT/'jumpingjack'/'__main__.py').is_file())

    def test_root_keeps_only_launchers_and_project_files(self):
        try:
            listed=subprocess.run(['git','ls-files'],cwd=ROOT,capture_output=True,text=True,check=True).stdout.split('\n')
        except (OSError,subprocess.CalledProcessError):
            self.skipTest('git file list unavailable')
        top={name.split('/',1)[0] for name in listed if name}
        allowed={'.gitattributes','.github','.gitignore','Compiler.bat','LICENSE','Lancer.bat','README.md','lancer.sh','pyproject.toml',
                 'requirements.txt','assets','docs','jumpingjack','tests','tools'}
        self.assertEqual(top-allowed,set())

    def test_markdown_relative_links_resolve(self):
        try:
            listed=subprocess.run(['git','ls-files','*.md'],cwd=ROOT,capture_output=True,text=True,check=True).stdout.split()
            tracked=subprocess.run(['git','ls-files','-z'],cwd=ROOT,capture_output=True,text=True,check=True).stdout.split('\0')
        except (OSError,subprocess.CalledProcessError):
            self.skipTest('git file list unavailable')
        published=set()
        for name in filter(None,tracked):
            path=(ROOT/name).resolve();published.add(path)
            published.update(parent for parent in path.parents if parent==ROOT or ROOT in parent.parents)
        broken=[]
        for name in listed:
            path=ROOT/name
            text=re.sub(r'```.*?```','',path.read_text(encoding='utf-8'),flags=re.S)
            for target in LINK.findall(text):
                if re.match(r'^[a-z][a-z0-9+.-]*:',target) or target.startswith('#'):continue
                local=unquote(target.split('#')[0])
                resolved=(path.parent/local).resolve()
                if local and (not resolved.exists() or resolved not in published):broken.append(f'{name} -> {target}')
        self.assertEqual(broken,[])


if __name__=='__main__':unittest.main()
