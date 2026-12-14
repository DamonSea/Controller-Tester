# Build controller-tester-standalone.html: index.html with dualsense.glb built in, so it works when opened from your computer.
# Run from the repo root:  python3 tools/build_standalone.py
import base64
s=open('index.html').read()
b=base64.b64encode(open('dualsense.glb','rb').read()).decode()
tag='<script>window.DS5_GLB_URL="data:model/gltf-binary;base64,'+b+'";</script>\n'
i=s.rindex('<script>\n{')
open('controller-tester-standalone.html','w').write(s[:i]+tag+s[i:])
print('wrote controller-tester-standalone.html')
