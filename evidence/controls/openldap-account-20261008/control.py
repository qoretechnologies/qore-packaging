# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import json, subprocess

root = Path.cwd()
out = root / 'results/openldap-bootstrap-20261008/control2'
out.mkdir()
program = r'''from pathlib import Path
import json,os,subprocess
out=Path('/results');rpm='/input/openldap2_6-2.6.13+157-160000.1.1.x86_64.rpm'
assert subprocess.run(['getent','passwd','ldap'],stdout=subprocess.DEVNULL).returncode==2
assert subprocess.run(['getent','group','ldap'],stdout=subprocess.DEVNULL).returncode==2
command=['rpm','-Uvh','--replacepkgs','--includedocs',rpm]
first=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
(out/'without-account.log').write_text(first.stdout);first.check_returncode()
warnings=[line for line in first.stdout.splitlines() if 'warning:' in line]
assert len(warnings)==8 and all(line[line.index('warning:'):].strip() in ('warning: group ldap does not exist - using root','warning: user ldap does not exist - using root') for line in warnings),warnings
assert subprocess.run(['getent','passwd','ldap'],stdout=subprocess.DEVNULL).returncode==2
subprocess.run(['groupadd','-r','ldap'],check=True)
subprocess.run(['useradd','-r','-g','ldap','-s','/bin/false','-c','User for OpenLDAP','-d','/var/lib/ldap','ldap'],check=True)
second=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
(out/'with-account.log').write_text(second.stdout);second.check_returncode()
assert 'warning:' not in second.stdout.lower(),second.stdout
uid=int(subprocess.check_output(['id','-u','ldap'],text=True));gid=int(subprocess.check_output(['id','-g','ldap'],text=True))
names=['/etc/openldap/slapd.conf','/etc/openldap/slapd.conf.default','/etc/openldap/slapd.conf.example','/etc/openldap/slapd.conf.olctemplate','/etc/openldap/slapd.d','/var/lib/ldap'];ownership={}
for name in names:
 value=Path(name).stat();assert value.st_gid==gid,(name,value.st_gid,gid)
 assert value.st_uid==(uid if name in ('/etc/openldap/slapd.d','/var/lib/ldap') else 0),(name,value.st_uid)
 ownership[name]={'uid':value.st_uid,'gid':value.st_gid}
(out/'ownership-control.json').write_text(json.dumps({'without_account':{'exit_code':first.returncode,'warnings':warnings},'with_account':{'exit_code':second.returncode,'warnings':[],'ownership':ownership},'scope':'Disposable container only. No production or OBS package changed.'},indent=2)+'\n')
print('Reproduced eight missing-account warnings; pre-created account removes all eight and restores every affected owner.')
'''
command = ['docker', 'run', '--rm', '--init', '--network', 'none',
           '-v', str(out.parent) + ':/input:ro', '-v', str(out) + ':/results',
           'sha256:c618b2cdaa70cbdd5fda983c32a3dd1ec8cf285d3291c8ca143f7a0864259da0',
           'python3', '-B', '-W', 'error', '-c', program]
with (out / 'control-driver.log').open('x') as log:
    result = subprocess.run(command, stdout=log, stderr=subprocess.STDOUT)
(out / 'control-status.json').write_text(json.dumps({'command': command, 'exit_code': result.returncode}, indent=2)+'\n')
result.check_returncode()
print((out / 'control-driver.log').read_text())
