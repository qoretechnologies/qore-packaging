from pathlib import Path
import pwd
Path('/etc/hosts').write_text('127.0.0.1 obs-fixture\n'+Path('/fixtures/netcfg-hosts').read_text())
Path('/etc/nsswitch.conf').write_text('passwd: files\ngroup: files\nhosts: files dns\n')
for name in ['/etc/passwd','/etc/group']:
 p=Path(name);p.write_text(''.join(l for l in p.read_text().splitlines(True) if not l.startswith('nobody:')))
try:
 pwd.getpwnam('nobody')
except KeyError:
 pass
else:
 raise AssertionError('missing-user control still resolves nobody')
