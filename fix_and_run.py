# Quick fix for the v3 script
import os

filepath = '/root/.openclaw/workspace/get_tre_2026_q1_v3.py'
with open(filepath, 'r') as f:
    content = f.read()

# Fix the f-string issue with ${keywordRowCount}
old = 'input.placeholder = `关键词 ${keywordRowCount}`;'
new = 'input.placeholder = `关键词 ${{keywordRowCount}}`;'
content = content.replace(old, new)

with open(filepath, 'w') as f:
    f.write(content)

print('Fixed!')

# Now run the v3 script
os.system('python3 /root/.openclaw/workspace/get_tre_2026_q1_v3.py')
