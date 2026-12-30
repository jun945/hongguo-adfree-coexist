#!/usr/bin/env python3
"""Rename package to com.phoenix.read.adfree for coexistence with official app.

Only changes:
- AndroidManifest.xml package / android:authorities / custom permission names
- smali const-string package literals (exact match, never class descriptors)
Class names stay under com.phoenix.read.* so framework code keeps working.
"""
import os, re, sys

D = sys.argv[1] if len(sys.argv) > 1 else 'apktool_out'
OLD, NEW = 'com.phoenix.read', 'com.phoenix.read.adfree'

mp = os.path.join(D, 'AndroidManifest.xml')
s = open(mp, encoding='utf-8').read()
s = s.replace('package="com.phoenix.read"', f'package="{NEW}"')
s = s.replace(f'android:authorities="{OLD}.', f'android:authorities="{NEW}.')
s = s.replace(f'android:name="{OLD}.permission.', f'android:name="{NEW}.permission.')
s = s.replace(f'android:name="{OLD}.minigame.', f'android:name="{NEW}.minigame.')
s = s.replace(f'android:name="{OLD}.DYNAMIC_RECEIVER', f'android:name="{NEW}.DYNAMIC_RECEIVER')
s = s.replace(f'android:name="{OLD}.upc.permission', f'android:name="{NEW}.upc.permission')
open(mp, 'w', encoding='utf-8').write(s)

pat = re.compile(r'(const-string(?:/jumbo)?\s+[vp][0-9]+,\s*")' + re.escape(OLD) + r'(?=[".:])')
files = cnt = 0
for root, dirs, files_ in os.walk(D):
    for f in files_:
        if not f.endswith('.smali'):
            continue
        p = os.path.join(root, f)
        t = open(p, encoding='utf-8').read()
        if OLD not in t:
            continue
        t2, n = pat.subn(lambda m: m.group(1) + NEW, t)
        if n:
            open(p, 'w', encoding='utf-8').write(t2)
            files += 1
            cnt += n
print(f'Manifest rewritten; {files} smali files, {cnt} string literals updated')
