import re,sys,subprocess
s=open(sys.argv[1],encoding='utf-8').read(); n=0; bad=0
for m in re.finditer(r'<script(?![^>]*\bsrc=)([^>]*)>(.*?)</script>',s,flags=re.S):
    if 'json' in m.group(1) or 'importmap' in m.group(1) or 'x-shader' in m.group(1): continue
    n+=1; open('/tmp/claude-0/hw/chk1.js','w').write(m.group(2))
    r=subprocess.run(['node','--check','/tmp/claude-0/hw/chk1.js'],capture_output=True,text=True)
    if r.returncode: bad+=1; print('script',n,'at',m.start(),'type',m.group(1)[:40], r.stderr[:300])
print('scripts',n,'bad',bad)
