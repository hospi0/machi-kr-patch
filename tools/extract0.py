import re
h2k=lambda s:''.join(chr(ord(c)+0x60) if 'ぁ'<=c<='ゖ' else c for c in s); k2h=lambda s:''.join(chr(ord(c)-0x60) if 'ァ'<=c<='ヶ' else c for c in s)
def fix(s):
    s=re.sub('[冖亠―−](?=[ァ-ヶぁ-ん！？。、…」])','ー',s)
    s=re.sub('(?<=[ァ-ヶ])[へべぺ](?=[ァ-ヶー])',lambda m:h2k(m[0]),s); s=re.sub('(?<=[ぁ-ん])[ヘベペ](?=[ぁ-ん])',lambda m:k2h(m[0]),s)
    return s
