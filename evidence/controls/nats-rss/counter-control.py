#!/usr/bin/env python3
# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
"""Compare Linux RSS interfaces after touching pages on each available CPU."""
import json
import mmap
import os
from pathlib import Path

def snapshot():
    stat = Path('/proc/self/stat').read_text().rsplit(')', 1)[1].split()
    status = dict(line.split(':', 1) for line in Path('/proc/self/status').read_text().splitlines())
    smaps = dict(line.split(':', 1) for line in Path('/proc/self/smaps_rollup').read_text().splitlines() if ':' in line)
    return {'stat_rss': int(stat[21]) * os.sysconf('SC_PAGE_SIZE'),
            'status_rss': int(status['VmRSS'].split()[0]) * 1024,
            'smaps_rss': int(smaps['Rss'].split()[0]) * 1024}

original = os.sched_getaffinity(0)
retained = []
result = {'kernel': os.uname().release, 'cpus': sorted(original), 'before': snapshot(), 'steps': []}
try:
    for pages in (16, 32, 64, 128):
        for cpu in sorted(original):
            os.sched_setaffinity(0, {cpu})
            region = mmap.mmap(-1, pages * os.sysconf('SC_PAGE_SIZE'))
            for offset in range(0, len(region), os.sysconf('SC_PAGE_SIZE')):
                region[offset] = 1
            retained.append(region)
        result['steps'].append({'pages_per_cpu': pages, 'measurements': snapshot()})
finally:
    os.sched_setaffinity(0, original)
print(json.dumps(result, indent=2))
for region in retained:
    region.close()
