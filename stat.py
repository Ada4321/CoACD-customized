import os
from glob import glob


ROOT = '/mnt/essd/hezhu/data/partnet_m_cvx'
THRESH = 0.08

all_parts = glob(os.path.join(ROOT, f'th={THRESH}/*'))
all_parts = [p for p in all_parts if 'log' not in p]
all_parts.sort()

num_cvx_lst = []
for part in all_parts:
    print(part)
    num_cvx_lst.append(len(os.listdir(part)))

print(num_cvx_lst)