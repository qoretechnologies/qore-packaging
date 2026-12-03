#!/usr/bin/env python3
# Copyright (C) 2026 Qore Technologies, s.r.o.
# SPDX-License-Identifier: MIT
"""Qualify pinned OBS RPMs in a disposable native distribution container."""
import argparse
from contextlib import ExitStack
import json
import os
from pathlib import Path
import platform
import pwd
import re
import shutil
import subprocess
import tempfile

from packaging import fetch_source
import installed_jni
import installed_xml
import repository_fixture
import core_lifecycle

FIXTURES = {'rpm/tests-installed/' + name for name in ('runtime', 'development', 'tools', 'remote-debuggers')}
FIXTURES.add('modules/ml/test/data/test_linear.onnx')
MODULE_FIXTURES = {
    'pdf': {'debian/tests/compiler'} | {'test/' + name + '.qtest' for name in
        ('pdf', 'pdf-editor', 'pdf-encryption', 'pdf-forms', 'pdf-renderer', 'pdf-signatures',
         'PdfDataProvider')},
    'openldap': {'rpm/run-tests.py', 'rpm/test_fixture.py', 'test/openldap.qtest',
                 'test/fixtures/test-data.ldif', 'debian/tests/compiler'},
    'v8': {'debian/tests/compiler', 'debian/tests/cli', 'test/example.js', 'test/test.js',
           'test/google-discovery-fixture.q', 'test/PetStore.openapi3.yaml', 'test/PetStore.swagger.yaml'}
        | {'test/' + name + '.qtest' for name in
           ('hubspot-oauth', 'js-inprocess-pool', 'js-program-destroy-in-use', 'js-teardown',
            'ts-action-interface', 'ts-app-initialization', 'ts-proxy', 'ts-schema-cache',
            'ts-schema-request', 'typescript', 'v8-qore-import', 'v8-signal-handling',
            'v8-stdio-inheritance', 'v8')},
    'grpc': {'debian/tests/compiler', 'test/test.proto', 'test/async-stream.proto',
             'test/interop/interop_server.py', 'test/pyarrow_flight_client.py',
             'test/pyarrow_flight_server.py', 'test/certs/server.crt', 'test/certs/server.key'}
        | {'test/' + name + '.qtest' for name in
           ('ArrowFlightDataProvider', 'GrpcDataProvider', 'arrow-flight-interop',
            'arrow-flight', 'arrow-ipc', 'grpc-async-stream', 'grpc-interop',
            'grpc-limits', 'grpc-reflection', 'grpc-stream-errors', 'grpc-unary',
            'grpc', 'salesforce-pubsub')},
    'freetds': {'rpm/run-tests.py', 'test/freetds-offline.qtest', 'debian/tests/compiler'},
    'mysql': {'rpm/run-tests.py', 'debian/tests/compiler', 'test/mysql.qtest',
              'test/mysql-error-info.qtest', 'test/mysql-native-bulk-load.qtest'},
    'jni': installed_jni.FIXTURES,
    'python': {'rpm/run-tests.py', 'debian/tests/compiler', 'debian/tests/standalone.py',
               'test/python.qtest', 'test/fib.py', 'test/standalone-lifecycle.py'},
    'amqp': {'rpm/tests-installed-runtime', 'debian/tests/compiler'}
        | {'test/' + name + '.qtest' for name in
           ('amqp', 'amqp-integration', 'amqp-tls', 'AmqpUtil', 'AmqpDataProvider')},
    'ssh2': {'rpm/run-tests.py', 'debian/tests/compiler'}
        | {'test/' + name + '.qtest' for name in
           ('NegativeTests', 'SFTPClient', 'SftpClientDataProvider', 'SftpPollGetFile',
            'SftpPoller', 'SftpPollerMultiDirs', 'Ssh2Client', 'Ssh2Connections')},
    'proj': {'test/proj.qtest', 'test/projgeos.qtest', 'test/proj-python.qtest',
             'debian/tests/compiler'},
    'pgsql': {'rpm/tests-installed-runtime', 'rpm/run-suites', 'rpm/with-postgres.py', 'rpm/compiler.qr'}
        | {'test/' + name + '.qtest' for name in
           ('pgsql', 'pgsql-native-bulk-load', 'pgsql-cancel-callback', 'pgsql-mutation-observer')},
    'treesitter': {'test/treesitter.qtest', 'debian/tests/compiler'},
    'xmlsec': {'rpm/run-tests.py', 'debian/tests/compiler', 'test/xmlsec.qtest',
               'test/test-cert.pem', 'test/test-key.pem'},
    'zmq': {'rpm/tests-installed-runtime', 'rpm/features.qr', 'debian/tests/compiler',
            'test/run-sandbox-errors.py'}
        | {'test/' + name + '.qtest' for name in
           ('zmq', 'zmq-client-server', 'zmq-comprehensive', 'zmq-stress', 'zmq-sandbox-errors')},
    'ssh': {'rpm/run-tests.py', 'debian/tests/compiler', 'test/TestLoggerInterface.qm',
            'test/data/ssh_client_ed25519_key', 'test/data/ssh_client_ed25519_key.pub',
            'test/data/ssh_host_ed25519_key'}
        | {'test/' + name + '.qtest' for name in
           ('Sandbox', 'Scaffold', 'SftpServerDataProvider', 'SftpServerDataProviderDataProvider',
            'SftpSession', 'SshCommandSession', 'SshKey', 'SshServer', 'SshServerAuthProvider',
            'SshServerCommandProvider', 'SshServerConnections', 'SshServerHostKeyProvider',
            'SshSession', 'VirtualSftpInboundPolicyServer', 'VirtualSftpServer')}
        | {'examples/' + name for name in
           ('VirtualSftpExchangeRecordStore.qtest', 'VirtualSftpFilesystem.qtest',
            'VirtualSftpInboundPolicyServer.qr', 'VirtualSftpServer.qr',
            'VirtualSshCommandLiveServer.qr', 'VirtualSshCommandServer.qr')},
    'vss': {'rpm/tests-installed/runtime', 'debian/tests/compiler'}
        | {'test/' + name + '.qtest' for name in
           ('VssDataProvider', 'VssLoader', 'VssProcessors', 'VssReadDataProvider',
            'VssRecordIterators', 'VssUnitConverter', 'VssValidator')}
        | {'test/data/' + name for name in
           ('basic.vspec', 'custom_units.yaml', 'instances.vspec', 'overlay_base.vspec',
            'overlay_delete.vspec', 'overlay_extend.vspec', 'vss_telemetry.json',
            'vss_telemetry.yaml', 'vss_v6_subset.json', 'vss_v6_subset.yaml',
            'with_includes/Cabin/Cabin.vspec', 'with_includes/Powertrain/Powertrain.vspec',
            'with_includes/main.vspec')},
    'cairo': {'test/cairo.qtest', 'test/CairoDataProvider.qtest',
              'debian/tests/cli', 'debian/tests/compiler'},
    'geos': {'test/geos.qtest', 'test/GEOSDataProvider.qtest', 'debian/tests/compiler'},
    'git': {'debian/tests/compiler'} | {'test/' + name + '.qtest' for name in
        ('CornerCases', 'GitBlame', 'GitBranch', 'GitConfigManager', 'GitConnections',
         'GitDataProvider', 'GitDiff', 'GitForgeHelper', 'GitMerge', 'GitMisc',
         'GitRemote', 'GitSecurity', 'GitStash', 'GitVirtual', 'NegativeTests', 'git')},
    'imagemagick': {'test/imagemagick.qtest', 'test/ImageMagickDataProvider.qtest',
                    'debian/tests/cli', 'debian/tests/compiler'},
    'msgpack': {'test/msgpack.qtest', 'debian/tests/compiler'},
    'fsevent': {'debian/tests/compiler'} | {'test/' + name + '.qtest' for name in
        ('FsEventPoller-negative', 'FsEventPoller.qm', 'FsEventPollerUtil',
         'fsevent-corner-cases', 'fsevent-destroy-in-callback', 'fsevent-negative', 'fsevent')},
    'tar': {'test/TarDataProvider.qtest', 'test/qtar.qtest', 'test/tar.qtest',
            'debian/tests/compiler'},
    'zip': {'test/ZipDataProvider.qtest', 'test/zip.qtest', 'debian/tests/compiler',
            'debian/tests/features', 'debian/tests/cli'},
    'ncurses': {'rpm/tests-installed/runtime', 'test/TestHarness.qc', 'debian/tests/compiler'}
        | {'test/ncurses' + suffix + '.qtest' for suffix in
           ('', '-app', '-base', '-components', '-integration', '-layout', '-qrepl',
            '-scroll', '-terminal-text', '-widget', '-wrap')},
    'markdown': {'test/markdown.qtest', 'test/test.md', 'test/test.html', 'rpm/compiler.qr'},
    'sysconf': {'test/sysconf.qtest', 'debian/tests/compiler'},
    'magic': {'test/magic.qtest', 'test/qore.png', 'test/qore.jpg', 'test/qore.txt',
              'debian/tests/compiler'},
    'sqlite3': {'test/basic.qtest', 'test/blob.png', 'debian/tests/compiler'},
    'kalman': {'test/extended-filter.qtest', 'test/factories.qtest',
               'test/linear-filter.qtest', 'test/matrix.qtest', 'debian/tests/compiler'},
    'uuid': {'test/uuid-test.qtest', 'debian/tests/compiler'},
    'process': {'test/process.qtest', 'test/process-state.qtest',
                'test/process-state-fixture.c', 'test/run-process-state.py',
                'debian/tests/compiler'} | {
                    'test/test_' + name + '.q' for name in
                    ('cwd', 'env', 'false', 'io', 'output', 'signal', 'sleep',
                     'stdin_eof', 'true', 'utf8')},
    'odbc': {'rpm/tests-installed-runtime', 'rpm/test-postgres', 'rpm/run-suites',
             'rpm/with-postgres.py', 'test/array-binding.qtest', 'test/odbc.qtest',
             'test/native/run-bind-failure.py', 'test/native/bind-failure.cpp',
             'test/native/bind-failure.qtest', 'test/native/array-size.cpp',
             'src/ODBCArraySize.h'},
    'xml': set(),  # The complete fixture tree comes from the reviewed source archive.
}
MODULE_PRELOADS = {
    'pdf': ('/PdfDataProvider/PdfDataProvider.qmod',),
    'v8': ('/TypeScriptProxy/TypeScriptProxy.qmod',
           '/TypeScriptActionInterface/TypeScriptActionInterface.qmod'),
    'grpc': ('/GrpcUtil/GrpcUtil.qmod', '/GrpcDataProvider/GrpcDataProvider.qmod',
             '/ArrowFlightDataProvider/ArrowFlightDataProvider.qmod',
             '/SalesforcePubSubDataProvider/SalesforcePubSubDataProvider.qmod'),
    'proj': ('/ProjGeos/ProjGeos.qmod',),
    'cairo': ('/CairoDataProvider/CairoDataProvider.qmod',),
    'geos': ('/GEOSDataProvider/GEOSDataProvider.qmod',),
    'git': ('/GitDataProvider/GitDataProvider.qmod', '/GitConfigManager/GitConfigManager.qmod',
            '/GitForgeHelper/GitForgeHelper.qmod', '/GitConnections.qmod'),
    'imagemagick': ('/ImageMagickDataProvider/ImageMagickDataProvider.qmod',),
    'fsevent': ('/FsEventPollerUtil.qmod', '/FsEventPoller.qmod'),
    'tar': ('/TarDataProvider/TarDataProvider.qmod',),
    'zip': ('/ZipDataProvider/ZipDataProvider.qmod',),
}
SIMPLE_MODULES = ('markdown', 'sysconf', 'magic', 'sqlite3', 'kalman', 'msgpack',
                  'fsevent', 'tar', 'zip', 'cairo', 'geos', 'git', 'imagemagick', 'proj')
MODULE_REPOSITORIES = {'freetds': 'sybase'}
SDK_PACKAGES = {'qore-devel', 'qore-rpm-macros', 'qore-misc-tools', 'qore-debug-tools',
                'qore-jni-tools', 'qore-jni-kotlin', 'libpdfium-qore-devel'}


def validate_modules(manifest):
    names = set()
    fixtures = []
    packages = {entry['name']: entry for entry in manifest.get('packages', [])}
    for entry in manifest.get('modules', []):
        name = entry.get('name', '')
        if name not in MODULE_FIXTURES or name in names:
            raise ValueError('Unknown or duplicate installed module suite')
        names.add(name)
        commit = entry.get('commit', '')
        if not re.fullmatch('[0-9a-f]{40}', commit):
            raise ValueError('Module fixtures require an immutable source revision')
        files = entry.get('fixtures', [])
        if name == 'xml':
            fixtures.append(installed_xml.validate_entry(entry))
            for dependency in ('qore-process-module', 'qore-uuid-module', 'litmus'):
                if packages.get(dependency, {}).get('phase') != 'runtime':
                    raise ValueError('XML qualification requires a pinned runtime RPM: ' + dependency)
        if ({f.get('path') for f in files} != MODULE_FIXTURES[name]
                or len(files) != len(MODULE_FIXTURES[name])):
            raise ValueError('Expected complete module fixture inventory')
        repository = MODULE_REPOSITORIES.get(name, name)
        prefix = f'https://raw.githubusercontent.com/qoretechnologies/module-{repository}/{commit}/'
        if any(f.get('url') != prefix + f['path'] for f in files):
            raise ValueError('Module fixture URLs must match their pinned repository revision')
        if packages.get('qore-' + name + '-module', {}).get('phase') != 'runtime':
            raise ValueError('Missing module runtime RPM')
        if name == 'openldap' and manifest.get('family') == 'suse':
            if packages.get('cyrus-sasl-digestmd5', {}).get('phase') != 'runtime':
                raise ValueError('Leap LDAP qualification requires the pinned DIGEST-MD5 backport')
        if name == 'v8':
            for dependency in ('qore-process-module', 'qore-uuid-module'):
                if packages.get(dependency, {}).get('phase') != 'runtime':
                    raise ValueError('V8 qualification requires a pinned runtime RPM: ' + dependency)
        if name == 'pdf':
            for dependency, phase in (('libpdfium-qore148-0', 'runtime'), ('libpdfium-qore-devel', 'sdk')):
                if packages.get(dependency, {}).get('phase') != phase:
                    raise ValueError('PDF qualification requires a pinned ' + phase + ' RPM: ' + dependency)
        if name == 'grpc' and packages.get('qore-process-module', {}).get('phase') != 'runtime':
            raise ValueError('gRPC interoperability requires the process runtime RPM')
        if name == 'xmlsec' and packages.get('qore-xml-module', {}).get('phase') != 'runtime':
            raise ValueError('XML Security requires a pinned XML runtime RPM')
        if name == 'python' and packages.get('qore-xml-module', {}).get('phase') != 'runtime':
            raise ValueError('Python bridge qualification requires a pinned XML runtime RPM')
        if name == 'amqp' and packages.get('qore-xml-module', {}).get('phase') != 'runtime':
            raise ValueError('AMQP AOT helpers require a pinned XML runtime RPM')
        if name == 'proj' and packages.get('qore-geos-module', {}).get('phase') != 'runtime':
            raise ValueError('PROJ requires a pinned GEOS runtime RPM')
        if name == 'jni':
            for dependency in ('qore-xml-module', 'qore-python-module', 'qore-process-module'):
                if packages.get(dependency, {}).get('phase') != 'runtime':
                    raise ValueError('JNI qualification requires a pinned runtime RPM: ' + dependency)
            for dependency in ('qore-jni-tools', 'qore-jni-kotlin'):
                if packages.get(dependency, {}).get('phase') != 'sdk':
                    raise ValueError('JNI qualification requires a pinned SDK RPM: ' + dependency)
        fixtures.extend(files)
    return fixtures


def validate(manifest):
    if manifest.get('schema') != 1 or manifest.get('family') not in ('fedora', 'suse', 'el'):
        raise ValueError('Unsupported qualification manifest')
    if manifest.get('arch') not in ('aarch64', 'x86_64'):
        raise ValueError('Unsupported native architecture')
    if not re.fullmatch('[0-9a-f]{40}', manifest.get('core_commit', '')):
        raise ValueError('Core fixtures must have an immutable source revision')
    fixtures = manifest.get('fixtures', [])
    if {entry.get('path') for entry in fixtures} != FIXTURES or len(fixtures) != len(FIXTURES):
        raise ValueError('Expected the complete installed fixture inventory')
    names = set()
    key = manifest.get('signing_key', {})
    if not isinstance(key, dict) or set(key) != {'url', 'sha256'}:
        raise ValueError('A pinned RPM signing key is required')
    for entry in fixtures + manifest.get('packages', []) + validate_modules(manifest) + [key]:
        if not re.fullmatch('[0-9a-f]{64}', entry.get('sha256', '')):
            raise ValueError('Every artifact needs a SHA-256 pin')
        if not entry.get('url', '').startswith('https://'):
            raise ValueError('Artifact URLs require HTTPS')
    for entry in manifest.get('packages', []):
        name = entry.get('name', '')
        filename = entry.get('filename', '')
        if not re.fullmatch('[A-Za-z0-9][A-Za-z0-9+._-]*', name) or name in names:
            raise ValueError('Package names must be unique and safe')
        if (Path(filename).name != filename or filename.startswith('.') or
                not filename.endswith(('.' + manifest['arch'] + '.rpm', '.noarch.rpm'))):
            raise ValueError('Expected a binary RPM for the native architecture')
        if entry.get('phase') not in ('runtime', 'sdk'):
            raise ValueError('Package phase must be runtime or sdk')
        names.add(name)
    if not {'qore', 'qore-stdlib', 'qore-devel', 'qore-rpm-macros', 'qore-misc-tools', 'qore-debug-tools'} <= names:
        raise ValueError('Missing core runtime or SDK packages')
    library = 'libqore20' if manifest['family'] == 'suse' else 'libqore'
    if library not in names:
        raise ValueError('Missing the distribution-specific Qore runtime library')
    for entry in manifest['packages']:
        expected = 'sdk' if entry['name'] in SDK_PACKAGES else 'runtime'
        if entry['phase'] != expected:
            raise ValueError('Runtime and SDK phases must remain separate')
    return manifest


def module_dependencies(name, phase, family):
    """Distribution packages needed by reviewed fixtures, separate from RPM requirements."""
    if name not in MODULE_FIXTURES or phase not in ('runtime', 'sdk'):
        raise ValueError('Unknown module suite or phase')
    if family not in ('fedora', 'suse', 'el'):
        raise ValueError('Unsupported fixture distribution')
    if name == 'pdf':
        if phase == 'sdk':
            return ['valgrind']
        return ['qpdf', 'openssl', 'ImageMagick',
                'dejavu-fonts' if family == 'suse' else 'dejavu-sans-fonts']
    if name == 'openldap':
        if phase == 'sdk':
            return []
        packages = ['openssl', 'cyrus-sasl-plain']
        return packages + (['openldap2', 'openldap2-client', 'cyrus-sasl-crammd5']
                           if family == 'suse' else
                           ['openldap-servers', 'openldap-clients', 'cyrus-sasl-md5'])
    if name == 'v8':
        return ['openssl', 'which'] if phase == 'runtime' else ['valgrind']
    if name == 'grpc' and phase == 'runtime':
        return ['python3-grpcio', 'python3-grpcio-tools', 'python3-pyarrow']
    if name == 'ssh' and phase == 'runtime':
        return ['openssh-clients']
    if name == 'ssh2' and phase == 'runtime':
        return ['openssh-server', 'openssh-clients', 'nss_wrapper']
    if name == 'process':
        return ['procps' if family == 'suse' else 'procps-ng']
    if name == 'odbc':
        return (['postgresql-server', 'psqlODBC' if family == 'suse' else 'postgresql-odbc']
                if phase == 'runtime' else ['unixODBC-devel'])
    if name == 'pgsql' and phase == 'runtime':
        return ['postgresql-server'] + (['pgvector'] if family == 'fedora' else [])
    if name == 'mysql' and phase == 'runtime':
        return ['mariadb', 'mariadb-client'] if family == 'suse' else ['mariadb-server', 'mariadb']
    if name == 'zip' and phase == 'runtime':
        return ['unzip', 'diffutils']
    if name in ('cairo', 'imagemagick') and phase == 'runtime':
        return ['dejavu-fonts' if family == 'suse' else 'dejavu-sans-fonts', 'diffutils']
    return []


def installed_module_file(name, files, suffix):
    """Resolve a unique absolute file from an installed RPM inventory."""
    candidates = [Path(path) for path in files.splitlines() if path.endswith(suffix)]
    if len(candidates) != 1 or not candidates[0].is_absolute() or '..' in candidates[0].parts:
        raise ValueError('Expected one installed ' + name + ' file')
    return candidates[0]


def module_commands(name, phase, directory, binary=None, driver=None, installed_files='', family=None):
    """Fixed commands only; manifests select reviewed suites, never shell text."""
    if name not in MODULE_FIXTURES or phase not in ('runtime', 'sdk'):
        raise ValueError('Unknown module suite or phase')
    if name == 'jni':
        return installed_jni.commands(phase, directory, binary)
    if name == 'xml':
        commands = [('tests', ['python3', '-B', '-W', 'error',
                              str(directory / 'rpm/run-tests.py'), '--installed'])]
        if phase == 'sdk':
            commands.append(('compiler', [str(directory / 'debian/tests/compiler')]))
        return commands
    if name == 'pdf':
        if (binary is None or not binary.is_absolute() or binary.suffix != '.qmod'
                or not binary.name.startswith('pdf-api-') or '..' in binary.parts):
            raise ValueError('PDF checks require the installed native module path')
        provider = installed_module_file(name, installed_files, MODULE_PRELOADS[name][0])
        if provider.parent.parent != binary.parent:
            raise ValueError('PDF native and AOT modules must share their installed module directory')
        environment = ['env', '-u', 'PDF_FONT_MODE', 'QORE_PDF_REQUIRE_PDFIUM=1']
        preloads = ['-l', str(binary), '-l', str(provider)]
        commands = [(Path(path).stem, environment + ['timeout', '300', 'qore', '-b', '--enable-debug',
                    *preloads, str(directory / path), '-v'])
                    for path in sorted(MODULE_FIXTURES[name]) if path.endswith('.qtest')]
        if phase == 'sdk':
            api = directory / 'pdfium-api'
            commands.extend([
                ('compiler', environment + [str(directory / 'debian/tests/compiler')]),
                ('pdfium-api-build', ['python3', '-B', '-W', 'error',
                    str(Path(__file__).with_name('installed_pdf.py')), str(api)]),
                ('pdfium-api', [str(api)]),
                ('pdfium-api-valgrind', ['valgrind', '--error-exitcode=99', '--leak-check=full',
                    '--show-leak-kinds=definite,indirect,possible',
                    '--errors-for-leak-kinds=definite,indirect,possible', str(api)]),
            ])
        return commands

    if name == 'openldap':
        command = ['python3', '-B', '-W', 'error', str(directory / 'rpm/run-tests.py'), '--installed']
        if phase == 'sdk':
            command.append('--compiler')
        return [('fixture-unit', ['python3', '-B', '-W', 'error',
                                 str(directory / 'rpm/test_fixture.py'), '-v']),
                ('directory', command)]
    if name == 'v8':
        if (binary is None or not binary.is_absolute() or binary.suffix != '.qmod'
                or not binary.name.startswith('v8-api-') or '..' in binary.parts):
            raise ValueError('V8 checks require the installed native module path')
        preloads = ['-l', str(binary)]
        for suffix in MODULE_PRELOADS[name]:
            path = installed_module_file(name, installed_files, suffix)
            if path.parent.parent != binary.parent:
                raise ValueError('V8 native and AOT modules must share their installed module directory')
            preloads.extend(['-l', str(path)])
        environment = ['env']
        for variable in ('NODE_OPTIONS', 'NODE_PATH', 'NODE_INCLUDE_DIR', 'NODE_LIB_DIR',
                         'V8_CPPGC_INCLUDE_DIR', 'QORE_TYPESCRIPT_MASTER_ACTION_SCRIPT',
                         'QORE_TYPESCRIPT_ACTION_SCRIPTS', 'QORE_TYPESCRIPT_ACTION_TEST_SCRIPTS',
                         'QORE_DATA_PROVIDERS', 'QORE_CONNECTION_PROVIDERS',
                         'QORE_DATASOURCE_PROVIDERS', 'QORE_PROVIDER_INDEX_DIR'):
            environment.extend(['-u', variable])
        environment.extend(['QORE_V8_TEST_MODULE_DIR=' + str(binary.parent),
                            'QORE_V8_TEST_QMOD_DIR=' + str(binary.parent)])
        commands = [('cli', environment + ['sh', str(directory / 'debian/tests/cli')])]
        for path in sorted(MODULE_FIXTURES[name]):
            if path.endswith('.qtest'):
                commands.append((Path(path).stem, environment + ['timeout', '600', 'qore',
                    '-b', '--enable-debug', *preloads, str(directory / path), '-v']))
        if phase == 'sdk':
            commands.append(('compiler', environment + [str(directory / 'debian/tests/compiler')]))
            control = directory / 'reference-control'
            commands.extend([
                ('reference-build', ['c++', '-std=c++17', '-O2', '-flto', '-g', '-Wall',
                    str(Path(__file__).with_name('v8-reference-control.cpp').resolve()),
                    '-lqore', '-o', str(control)]),
                ('reference-lifetime', [str(control)]),
                ('reference-valgrind', ['valgrind', '--error-exitcode=99', '--leak-check=full',
                    '--show-leak-kinds=all', '--errors-for-leak-kinds=definite,indirect,possible', str(control)]),
            ])
        return commands
    if name == 'grpc':
        if (binary is None or not binary.is_absolute() or binary.suffix != '.qmod'
                or not binary.name.startswith('grpc-api-') or '..' in binary.parts):
            raise ValueError('gRPC checks require the installed native module path')
        preloads = ['-l', str(binary)]
        for suffix in MODULE_PRELOADS[name]:
            path = installed_module_file(name, installed_files, suffix)
            if path.parent.parent != binary.parent:
                raise ValueError('gRPC native and AOT modules must share their installed module directory')
            preloads.extend(['-l', str(path)])
        test = directory / 'test'
        interop = test / 'interop'
        environment = ['env', 'QORE_GRPC_TEST_MODULE_DIR=' + str(binary.parent),
                       'QORE_GRPC_TEST_QMOD_DIR=' + str(binary.parent)]
        commands = [
            ('python-fixtures', ['python3', '-c', 'import grpc, grpc_tools.protoc, pyarrow.flight']),
            ('process-fixture', ['qore', '-b', '--enable-debug', '-l', 'process', '-e', 'exit(0);']),
            ('protobuf-fixtures', ['python3', '-m', 'grpc_tools.protoc', '-I' + str(test),
                                  '--python_out=' + str(interop), '--grpc_python_out=' + str(interop),
                                  str(test / 'test.proto')]),
            ('python-stubs', ['env', 'PYTHONPATH=' + str(interop), 'python3', '-c',
                              'import test_pb2, test_pb2_grpc']),
        ]
        for path in sorted(MODULE_FIXTURES[name]):
            if path.endswith('.qtest'):
                commands.append((Path(path).stem, environment + ['timeout', '600', 'qore',
                    '-b', '--enable-debug', *preloads, str(directory / path), '-v']))
        if phase == 'sdk':
            commands.append(('compiler', [str(directory / 'debian/tests/compiler')]))
        return commands
    if name == 'amqp':
        commands = [('tests', ['env', 'QORE_RPM_TEST_TMP=' + str(directory / 'runtime-fixture'),
                              str(directory / 'rpm/tests-installed-runtime')])]
        if phase == 'sdk':
            commands.append(('compiler', [str(directory / 'debian/tests/compiler')]))
        return commands
    if name == 'ssh2':
        commands = [('tests', ['python3', '-B', '-W', 'error',
                              str(directory / 'rpm/run-tests.py'), '--installed'])]
        if phase == 'sdk':
            commands.append(('compiler', [str(directory / 'debian/tests/compiler')]))
        return commands
    if name == 'pgsql':
        if family not in ('fedora', 'suse', 'el'):
            raise ValueError('PostgreSQL checks require a supported distribution')
        environment = ['env', 'QORE_TEST_REQUIRE_PGVECTOR=' + ('1' if family == 'fedora' else '0')]
        commands = [('tests', environment + ['QORE_RPM_TEST_TMP=' + str(directory / 'runtime-fixture'),
                                             str(directory / 'rpm/tests-installed-runtime')])]
        if phase == 'sdk':
            compiled = directory / 'pgsql-compiled'
            commands.extend([
                ('compiler', ['qcc', '-o', str(compiled), str(directory / 'rpm/compiler.qr')]),
                ('compiled-tests', environment + ['python3', '-B', '-W', 'error',
                    str(directory / 'rpm/with-postgres.py'), '--', str(compiled), '-v']),
            ])
        return commands
    if name == 'treesitter':
        commands = [('tests', ['env', '-u', 'QORE_TREESITTER_QUERY_DIR',
                              'qore', '-b', '--enable-debug',
                              str(directory / 'test/treesitter.qtest'), '-v'])]
        if phase == 'sdk':
            commands.append(('compiler', [str(directory / 'debian/tests/compiler')]))
        return commands
    if name == 'zmq':
        if binary is None or not binary.is_absolute() or binary.suffix != '.qmod':
            raise ValueError('ZeroMQ checks require the installed module path')
        commands = [
            ('tests', ['env', 'QORE_RPM_TEST_TMP=' + str(directory / 'runtime-fixture'),
                       str(directory / 'rpm/tests-installed-runtime')]),
            ('sandbox-errors', ['python3', '-B', '-W', 'error',
                                str(directory / 'test/run-sandbox-errors.py'), '--module', str(binary),
                                '--allow-qunit-xml-fallback']),
        ]
        if phase == 'sdk':
            commands.append(('compiler', [str(directory / 'debian/tests/compiler')]))
        return commands
    if name in ('ssh', 'xmlsec', 'python', 'mysql', 'freetds'):
        command = ['python3', '-B', '-W', 'error', str(directory / 'rpm/run-tests.py'), '--installed']
        if phase == 'sdk':
            command.append('--compiler')
        return [('tests', command)]
    if name == 'vss':
        commands = [('tests', [str(directory / 'rpm/tests-installed/runtime')])]
        if phase == 'sdk':
            commands.append(('compiler', [str(directory / 'debian/tests/compiler')]))
        return commands
    if name == 'ncurses':
        commands = [('tests', ['env', 'QORE_RPM_TEST_TMP=' + str(directory / 'runtime-fixture'),
                               str(directory / 'rpm/tests-installed/runtime')])]
        if phase == 'sdk':
            commands.append(('compiler', [str(directory / 'debian/tests/compiler')]))
        return commands
    if name in SIMPLE_MODULES:
        commands = []
        preloads = []
        for suffix in MODULE_PRELOADS.get(name, ()):
            preloads.extend(['-l', str(installed_module_file(name, installed_files, suffix))])
        for path in sorted(MODULE_FIXTURES[name]):
            if not path.endswith('.qtest'):
                continue
            command = ['qore', '-b', '--enable-debug', *preloads, str(directory / path), '-v']
            if name == 'sqlite3':
                command.extend(['--db', str(directory / 'qualification.sqlite')])
            if name == 'tar' and path == 'test/qtar.qtest':
                command = ['env', 'QORE_QTAR_BINARY=/usr/bin/qtar', 'QORE_MODULE_DIR=', *command]
            commands.append((Path(path).stem, command))
        if name == 'zip':
            commands.extend([
                ('features', ['qore', '-b', '--enable-debug',
                              str(directory / 'debian/tests/features'), '-v']),
                ('cli', ['/bin/sh', str(directory / 'debian/tests/cli'), '/usr/bin/qzip']),
            ])
        if name in ('cairo', 'imagemagick'):
            variable, binary = ('QORE_QSVG_BINARY', '/usr/bin/qsvg') if name == 'cairo' else (
                'QORE_QIMAGE_BINARY', '/usr/bin/qimage')
            commands.append(('cli', ['env', variable + '=' + binary,
                                     '/bin/sh', str(directory / 'debian/tests/cli')]))
        if phase == 'sdk':
            if name == 'markdown':
                compiled = directory / 'markdown-compiled'
                commands.extend([
                    ('compiler', ['qcc', '-o', str(compiled), str(directory / 'rpm/compiler.qr')]),
                    ('compiled-tests', [str(compiled)]),
                ])
            else:
                commands.append(('compiler', [str(directory / 'debian/tests/compiler')]))
        return commands
    if name == 'odbc':
        commands = [('tests', ['env', 'QORE_RPM_TEST_TMP=' + str(directory / 'runtime-fixture'),
                               str(directory / 'rpm/tests-installed-runtime')])]
        if phase == 'sdk':
            if binary is None or not binary.is_absolute() or binary.suffix != '.qmod':
                raise ValueError('ODBC SDK checks require the installed module path')
            if driver is None or not driver.is_absolute() or driver.name != 'psqlodbcw.so':
                raise ValueError('ODBC SDK checks require the installed PostgreSQL driver')
            compiled = directory / 'array-binding-compiled'
            commands.extend([
                ('native', ['env', 'QORE_ODBC_BINARY_MODULE=' + str(binary),
                            str(directory / 'rpm/test-postgres'), str(directory / 'test'), '--native']),
                ('compiler', ['qcc', '-o', str(compiled), str(directory / 'test/array-binding.qtest')]),
                ('compiled-tests', ['python3', '-B', str(directory / 'rpm/with-postgres.py'),
                                    '--driver', str(driver), '--', str(compiled), '-v']),
            ])
        return commands
    test_name = 'uuid-test.qtest' if name == 'uuid' else 'process.qtest'
    commands = [('tests', ['qore', '-b', '--enable-debug',
                           str(directory / 'test' / test_name), '-v'])]
    if phase == 'sdk':
        commands.append(('compiler', [str(directory / 'debian/tests/compiler')]))
        if name == 'process':
            if binary is None or not binary.is_absolute() or binary.suffix != '.qmod':
                raise ValueError('Process SDK checks require the installed module path')
            commands.append(('state', ['python3', '-B', '-W', 'error',
                str(directory / 'test/run-process-state.py'), '--module', str(binary)]))
    return commands


def install_command(family, paths):
    if family == 'suse':
        return ['zypper', '--non-interactive', 'install', '--no-recommends', *map(str, paths)]
    return ['dnf', '-y', '--setopt=gpgcheck=True', '--setopt=localpkg_gpgcheck=True',
            '--setopt=install_weak_deps=False', 'install', *map(str, paths)]


def installation_environment(family, directory, config=Path('/etc/zypp/zypp.conf')):
    """Install complete package payloads in Leap's otherwise doc-stripped image."""
    environment = os.environ.copy()
    if family == 'suse':
        text = config.read_text()
        setting = r'(?m)^\s*rpm\.install\.excludedocs\s*=.*$'
        text = re.sub(setting, 'rpm.install.excludedocs = no', text)
        if not re.search(setting, text):
            text += '\nrpm.install.excludedocs = no\n'
        target = directory / 'zypp.conf'
        target.write_text(text)
        environment['ZYPP_CONF'] = str(target)
    return environment


def require_rpm_signature(output):
    # rpmkeys also succeeds on unsigned RPMs whose digests are intact.
    if not re.search(r'(?m)^\s*(?:Header |Legacy )?(?:OpenPGP )?V\d+ [A-Za-z0-9/-]+ '
                     r'[Ss]ignature, key (?:ID [0-9a-f]{8,16}|fingerprint: [0-9a-f]{40,64}): OK$', output):
        raise ValueError('RPM has no verified signature')


def check_prerequisites(family):
    commands = ['rpm', 'rpmkeys', 'useradd', 'runuser', 'chown', 'zypper' if family == 'suse' else 'dnf']
    missing = [name for name in commands if shutil.which(name) is None]
    if missing:
        raise ValueError('Missing qualification fixture commands: ' + ', '.join(missing))


def run_logged(command, path, cwd=None, env=None, owner=None):
    """Stream fixture output through a pipe owned by its unprivileged writer.

    A fixture may save and restore stdout using /proc/self/fd. Giving it a
    root-owned regular log prevents reopening that descriptor; a writable
    regular file instead permits independent offsets to overwrite earlier
    output. An owned pipe supports descriptor reopening and preserves every
    byte in the parent-owned log without buffering the whole suite in memory.
    """
    with path.open('wb') as log:
        if owner is None:
            return subprocess.run(command, stdout=log, stderr=subprocess.STDOUT, cwd=cwd, env=env)
        read_fd, write_fd = os.pipe()
        try:
            os.fchown(write_fd, *owner)
            with os.fdopen(read_fd, 'rb') as reader:
                read_fd = None
                with os.fdopen(write_fd, 'wb') as writer:
                    write_fd = None
                    with subprocess.Popen(command, stdout=writer, stderr=subprocess.STDOUT,
                                          cwd=cwd, env=env) as process:
                        writer.close()
                        try:
                            shutil.copyfileobj(reader, log)
                        except BaseException:
                            process.kill()
                            raise
                        return subprocess.CompletedProcess(command, process.wait())
        finally:
            if read_fd is not None:
                os.close(read_fd)
            if write_fd is not None:
                os.close(write_fd)


def qualify(manifest, output, jni_phase=None, jni_fixtures=None, repository_install=False, core_lifecycle_check=False):
    validate(manifest)
    if core_lifecycle_check:
        if not repository_install:
            raise ValueError('Core lifecycle requires signed repository installation')
        core_lifecycle.core_packages(manifest)
    has_jni = any(entry['name'] == 'jni' for entry in manifest.get('modules', []))
    if has_jni:
        if jni_phase not in ('runtime', 'sdk') or jni_fixtures is None:
            raise ValueError('JNI requires separate SDK/runtime jobs and a fixture bundle')
        if jni_phase == 'runtime':
            installed_jni.verify_bundle(jni_fixtures, manifest)
    elif jni_phase is not None or jni_fixtures is not None:
        raise ValueError('JNI fixture options require a JNI qualification manifest')
    if platform.machine() != manifest['arch']:
        raise ValueError('Qualification requires a matching native runner')
    if os.geteuid() != 0:
        raise ValueError('Use a disposable root container for package installation')
    check_prerequisites(manifest['family'])
    if repository_install:
        missing = [name for name in ('createrepo_c', 'gpg', 'gpgconf') if shutil.which(name) is None]
        if missing:
            raise ValueError('Missing repository fixture commands: ' + ', '.join(missing))
    output = Path(output).resolve()
    output.mkdir(parents=True, exist_ok=False)
    result = {'manifest': manifest, 'machine': platform.machine(),
              'runner_arch': os.environ.get('CI_RUNNER_EXECUTABLE_ARCH'), 'steps': []}
    if has_jni:
        result['jni_phase'] = jni_phase

    def run(name, command, cwd=None, env=None, fixture=False, reject_signature=False, reject_dependency=None):
        owner = pwd.getpwnam('qoretester') if fixture else None
        process = run_logged(command, output / (name + '.log'), cwd=cwd, env=env,
                             owner=(owner.pw_uid, owner.pw_gid) if owner else None)
        result['steps'].append({'name': name, 'command': command, 'exit_code': process.returncode})
        print(name, process.returncode, flush=True)
        if reject_signature:
            text = (output / (name + '.log')).read_text()
            repository_fixture.check_signature_rejection(process.returncode, text)
            result['steps'][-1]['expected_signature_rejection'] = True
            return text
        if reject_dependency:
            text = (output / (name + '.log')).read_text()
            core_lifecycle.check_dependency_rejection(process.returncode, text, reject_dependency)
            result['steps'][-1]['expected_dependency_rejection'] = True
            return text
        process.check_returncode()
        return (output / (name + '.log')).read_text()

    try:
        # Verify all downloads before changing the container's package set.
        with tempfile.TemporaryDirectory(prefix='qore-rpm-native-') as temporary, ExitStack() as contexts:
            root = Path(temporary)
            root.chmod(0o755)
            key = root / 'rpm-signing-key.asc'
            fetch_source(manifest['signing_key']['url'], manifest['signing_key']['sha256'], key)
            rpms = root / 'rpms'
            rpms.mkdir()
            source = root / 'source'
            for entry in manifest['packages']:
                fetch_source(entry['url'], entry['sha256'], rpms / entry['filename'])
            for entry in manifest['fixtures']:
                path = source / entry['path']
                fetch_source(entry['url'], entry['sha256'], path)
                path.chmod(0o755 if entry['path'].startswith('rpm/') else 0o644)
            for entry in manifest.get('modules', []):
                if entry['name'] == 'xml':
                    result['xml_fixture_archive'] = installed_xml.stage(source / 'module-xml')
                for fixture in entry['fixtures']:
                    path = source / ('module-' + entry['name']) / fixture['path']
                    fetch_source(fixture['url'], fixture['sha256'], path)
                    path.chmod(0o755 if path.suffix in ('.q', '.qtest', '.py')
                               or fixture['path'].startswith('rpm/')
                               or fixture['path'] == 'debian/tests/compiler' else 0o644)
            install_env = installation_environment(manifest['family'], root)
            run('import-signing-key', ['rpm', '--import', str(key)])
            for entry in manifest['packages']:
                signature = run('verify-signature-' + entry['name'],
                    ['rpmkeys', '--checksig', '--verbose', str(rpms / entry['filename'])],
                    env={**os.environ, 'LC_ALL': 'C'})
                require_rpm_signature(signature)
            run('create-user', ['useradd', '-M', '-U', 'qoretester'])
            for name in ('qore', 'qore-devel', 'gcc', 'gcc-c++'):
                probe = subprocess.run(['rpm', '-q', name], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                if probe.returncode != 1:
                    raise ValueError('Container is not a clean minimal runtime: ' + name)
            if repository_install:
                result['repository'] = contexts.enter_context(repository_fixture.signed_repository(
                    manifest, rpms, key, output, run, dict(install_env, LC_ALL='C')))
            for phase in ('runtime', 'sdk'):
                if jni_phase == 'runtime' and phase == 'sdk':
                    break
                entries = [entry for entry in manifest['packages'] if entry['phase'] == phase]
                paths = (repository_fixture.requested_packages(manifest, phase) if repository_install else
                         [rpms / entry['filename'] for entry in entries])
                if phase == 'sdk':
                    # cmake is a fixture tool, not a runtime requirement.
                    paths.append('cmake')
                for entry in manifest.get('modules', []):
                    paths.extend(module_dependencies(entry['name'], phase, manifest['family']))
                command = install_command(manifest['family'], paths)
                if repository_install and manifest['family'] == 'suse':
                    command.insert(command.index('install') + 1, '--allow-vendor-change')
                run(phase + '-install', command, env=install_env)
                if repository_install:
                    repository_fixture.verify_selected_versions(entries, rpms, run)
                names = [entry['name'] for entry in entries]
                run(phase + '-rpm-verify', ['rpm', '-V', *names])
                run(phase + '-inventory', ['rpm', '-qa', '--qf', '%{NAME} %{VERSION}-%{RELEASE}.%{ARCH}\n'])
                if phase == 'runtime':
                    for name in ('qore-devel', 'gcc', 'gcc-c++', 'unixODBC-devel',
                                 'qore-jni-tools', 'qore-jni-kotlin', 'java-21-openjdk-devel',
                                 'libpdfium-qore-devel'):
                        if subprocess.run(['rpm', '-q', name], stdout=subprocess.DEVNULL).returncode != 1:
                            raise ValueError('Runtime unexpectedly installed the compiler: ' + name)
                if jni_phase == 'sdk' and phase == 'runtime':
                    # The next CI job starts from a fresh runtime container and
                    # receives only reviewed artifacts produced by these SDK tests.
                    continue
                suites = ('runtime',) if phase == 'runtime' else ('runtime', 'development', 'tools', 'remote-debuggers')
                for suite in suites:
                    directory = root / (phase + '-' + suite)
                    directory.mkdir()
                    subprocess.run(['chown', 'qoretester:qoretester', str(directory)], check=True)
                    run(phase + '-' + suite, ['runuser', '-u', 'qoretester', '--', 'env',
                        'QORE_RPM_TEST_TMP=' + str(directory), str(source / 'rpm/tests-installed' / suite)],
                        fixture=True)
                for entry in manifest.get('modules', []):
                    name = entry['name']
                    directory = root / (phase + '-' + name)
                    shutil.copytree(source / ('module-' + name), directory)
                    if name == 'jni' and phase == 'runtime':
                        installed_jni.import_bundle(jni_fixtures, directory, manifest)
                        result['jni_fixture_bundle'] = installed_jni.verify_bundle(jni_fixtures, manifest)
                    subprocess.run(['chown', '-R', 'qoretester:qoretester', str(directory)], check=True)
                    binary = None
                    driver = None
                    files = ''
                    if name in MODULE_PRELOADS:
                        files = subprocess.check_output(['rpm', '-ql', 'qore-' + name + '-module'], text=True)
                    if name == 'zmq' or (phase == 'sdk' and name in ('process', 'odbc')):
                        files = subprocess.check_output(['rpm', '-ql', 'qore-' + name + '-module'], text=True)
                        binary = installed_module_file(name, files, '.qmod')
                    if phase == 'sdk' and name == 'odbc':
                        driver_package = 'psqlODBC' if manifest['family'] == 'suse' else 'postgresql-odbc'
                        files = subprocess.check_output(['rpm', '-ql', driver_package], text=True)
                        driver = installed_module_file('PostgreSQL ODBC driver', files, '/psqlodbcw.so')
                    if name in ('jni', 'grpc', 'v8', 'pdf'):
                        files = subprocess.check_output(['rpm', '-ql', 'qore-' + name + '-module'], text=True)
                        api = subprocess.check_output(['qore', '--latest-module-api'], text=True).strip()
                        binary = installed_module_file(name, files, '/' + name + '-api-' + api + '.qmod')
                    environment = ['runuser', '-u', 'qoretester', '--', 'env']
                    for variable in ('QORE_MODULE_DIR', 'QORE_MODULE_DIR_ONLY', 'QORE_INCLUDE_DIR',
                                     'LD_LIBRARY_PATH', 'LD_PRELOAD'):
                        environment.extend(['-u', variable])
                    environment.append('AUTOPKGTEST_TMP=' + str(directory))
                    for suite, command in module_commands(name, phase, directory, binary, driver, files,
                                                          family=manifest['family']):
                        run(phase + '-' + name + '-' + suite, environment + command,
                            cwd=directory, fixture=True)
                    if name == 'jni' and phase == 'sdk':
                        result['jni_fixture_bundle'] = installed_jni.export_bundle(directory, jni_fixtures, manifest)
            if core_lifecycle_check:
                result['core_lifecycle'] = core_lifecycle.qualify(manifest, rpms, run, install_env, install_command)
                for suite in ('runtime', 'development', 'tools', 'remote-debuggers'):
                    directory = root / ('reinstalled-' + suite)
                    directory.mkdir()
                    subprocess.run(['chown', 'qoretester:qoretester', str(directory)], check=True)
                    run('reinstalled-' + suite, ['runuser', '-u', 'qoretester', '--', 'env',
                        'QORE_RPM_TEST_TMP=' + str(directory), str(source / 'rpm/tests-installed' / suite)],
                        fixture=True)
        result['exit_code'] = 0
    except BaseException as error:
        result.update(exit_code=1, error=repr(error))
        raise
    finally:
        (output / 'qualification.json').write_text(json.dumps(result, indent=2) + '\n')
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manifest', type=Path)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--jni-phase', choices=('sdk', 'runtime'))
    parser.add_argument('--jni-fixtures', type=Path)
    parser.add_argument('--repository-install', action='store_true',
                        help='test signed local repository discovery and install packages by name')
    parser.add_argument('--core-lifecycle', action='store_true',
                        help='also verify core removal and signed reinstall in a core-only repository fixture')
    args = parser.parse_args()
    qualify(json.loads(args.manifest.read_text()), args.output, args.jni_phase, args.jni_fixtures,
            args.repository_install, args.core_lifecycle)


if __name__ == '__main__':
    main()
