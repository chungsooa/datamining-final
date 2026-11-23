from pypdf import PdfReader
import sys
sys.stdout.reconfigure(encoding='utf-8')
p = r'C:\Users\DS\data-mining\w8-1-learning-geo-with-coding-agents.pdf'
r = PdfReader(p)
print('pages', len(r.pages))
for i, page in enumerate(r.pages):
    print('\n--- PAGE', i + 1, '---')
    print(page.extract_text() or '')
