# Copyright (C) 2026 Qore Technologies, s.r.o.
# SPDX-License-Identifier: MIT
"""Check the pinned private LDAP fixture and distribution-specific dependencies."""
import copy
from pathlib import Path
import unittest

import test_installed_qualification as fixtures

module = fixtures.module


class InstalledOpenLdapTest(unittest.TestCase):
    def setUp(self):
        fixture = fixtures.InstalledQualificationTest('test_valid_native_manifest')
        fixture.setUp()
        fixture.add_modules()
        self.manifest = fixture.manifest
        self.manifest['modules'] = [entry for entry in self.manifest['modules'] if entry['name'] == 'openldap']
        self.directory = Path('/tmp/LDAP fixtures ; data')

    def test_complete_pinned_fixture_inventory(self):
        self.assertEqual({'rpm/run-tests.py', 'rpm/test_fixture.py', 'test/openldap.qtest',
                          'test/fixtures/test-data.ldif', 'debian/tests/compiler'},
                         module.MODULE_FIXTURES['openldap'])
        self.assertIs(module.validate(self.manifest), self.manifest)
        for path in module.MODULE_FIXTURES['openldap']:
            changed = copy.deepcopy(self.manifest)
            changed['modules'][0]['fixtures'] = [entry for entry in changed['modules'][0]['fixtures']
                                                 if entry['path'] != path]
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, 'complete module fixture'):
                module.validate(changed)

    def test_runtime_invokes_installed_fixture_without_compiler(self):
        commands = dict(module.module_commands('openldap', 'runtime', self.directory))
        self.assertEqual({'fixture-unit', 'directory'}, set(commands))
        self.assertEqual(['python3', '-B', '-W', 'error', str(self.directory / 'rpm/test_fixture.py'), '-v'],
                         commands['fixture-unit'])
        self.assertEqual(['python3', '-B', '-W', 'error', str(self.directory / 'rpm/run-tests.py'), '--installed'],
                         commands['directory'])
        self.assertNotIn('--compiler', commands['directory'])
        self.assertNotIn('--build-dir', commands['directory'])

    def test_sdk_repeats_directory_tests_with_compiled_consumer(self):
        runtime = dict(module.module_commands('openldap', 'runtime', self.directory))
        sdk = dict(module.module_commands('openldap', 'sdk', self.directory))
        self.assertEqual(runtime['fixture-unit'], sdk['fixture-unit'])
        self.assertEqual(runtime['directory'] + ['--compiler'], sdk['directory'])

    def test_runtime_dependency_selection_keeps_compiler_out(self):
        self.assertEqual(['openssl', 'cyrus-sasl-plain', 'openldap2', 'openldap2-client', 'cyrus-sasl-crammd5'],
                         module.module_dependencies('openldap', 'runtime', 'suse'))
        for family in ('fedora', 'el'):
            self.assertEqual(['openssl', 'cyrus-sasl-plain', 'openldap-servers', 'openldap-clients', 'cyrus-sasl-md5'],
                             module.module_dependencies('openldap', 'runtime', family))
        for family in ('fedora', 'suse', 'el'):
            self.assertEqual([], module.module_dependencies('openldap', 'sdk', family))

    def test_leap_requires_backport_before_runtime_installation(self):
        manifest = copy.deepcopy(self.manifest)
        manifest['family'] = 'suse'
        library = next(entry for entry in manifest['packages'] if entry['name'] == 'libqore')
        library['name'] = 'libqore20'
        with self.assertRaisesRegex(ValueError, 'pinned DIGEST-MD5'):
            module.validate(manifest)
        entry = dict(library, name='cyrus-sasl-digestmd5',
                     filename='cyrus-sasl-digestmd5-2.1.28-1.aarch64.rpm', phase='sdk')
        manifest['packages'].append(entry)
        with self.assertRaisesRegex(ValueError, 'pinned DIGEST-MD5'):
            module.validate(manifest)
        entry['phase'] = 'runtime'
        self.assertIs(module.validate(manifest), manifest)


if __name__ == '__main__':
    unittest.main()
