import json


SPLIT_FILE = '/home/hezhu/codes/NAP-internal/resource/partnet_m_split.json'
OUTPUT_FILE = 'PM_obj_ids_v2.txt'
OBJ_CATES = ['storagefurniture', ]

split_dict = json.load(open(SPLIT_FILE))
obj_ids = []

for obj_cat in OBJ_CATES:
    obj_dict = split_dict[obj_cat]
    all_objs = obj_dict['train'] + obj_dict['val'] + obj_dict['test']
    selected_objs = all_objs[::20]
    obj_ids += selected_objs

obj_ids_str = '\n'.join(obj_ids)

with open(OUTPUT_FILE, 'w') as f:
    f.write(obj_ids_str)
