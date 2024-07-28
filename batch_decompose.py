import os
from glob import glob
from tqdm import tqdm
import trimesh
import xml.etree.ElementTree as ET
import argparse
import multiprocessing as mp
from time import time


parser = argparse.ArgumentParser()
parser.add_argument('--thresh', type=float, default=0.08)
args = parser.parse_args()

EXE_FILE = './build/main'
# OBJ_FILE = 'PM_obj_ids_v2.txt'
OBJ_FILE = None
INPUT_ROOT = '/home/hezhu/datasets/dataset'
OUTPUT_ROOT = '/mnt/kostas-graid/datasets/hezhu/partnet_m_cvx'
THRESH = args.thresh
OUTPUT_ROOT = os.path.join(OUTPUT_ROOT, f'th={THRESH}')


if not os.path.exists(OUTPUT_ROOT):
    os.makedirs(OUTPUT_ROOT)

if not OBJ_FILE is None:    
    with open(OBJ_FILE, 'r') as f:
        obj_ids = [int(l.strip()) for l in f.readlines()]
else:
    obj_ids = os.listdir(INPUT_ROOT)


def parse_part(urdf_file):
    root = ET.parse(urdf_file).getroot()
    links = root.findall('link')
    part_dict = dict()
    for link in links:
        if 'base' in link.attrib['name']: continue
        link_id: str = link.attrib['name'].split('_')[-1]
        if not link_id.isdecimal(): continue
        mesh_files = [v[1][0].attrib['filename'] for v in link.findall('visual')]
        part_dict[link_id] = mesh_files
    return part_dict


# for obj_id in tqdm(obj_ids):
def decompose_one_obj(obj_id):
    input_mesh_dir = os.path.join(INPUT_ROOT, str(obj_id))
    urdf_file = os.path.join(INPUT_ROOT, str(obj_id), 'mobility.urdf')
    part_dict: dict = parse_part(urdf_file)

    for part_id, part_meshes in part_dict.items():
        ## fuse part segments
        part_meshes = [os.path.join(input_mesh_dir, mf) for mf in part_meshes]
        fused_mesh_dir = os.path.join(INPUT_ROOT, str(obj_id), 'fused_objs')
        if not os.path.exists(fused_mesh_dir):
            os.makedirs(fused_mesh_dir)
        fused_mesh = []
        for mesh_file in part_meshes:
            mesh_seg = trimesh.load(mesh_file)
            if isinstance(mesh_seg, trimesh.Scene):
                mesh_seg = trimesh.util.concatenate([m for m in mesh_seg.geometry.values()])
            mesh_seg = trimesh.Trimesh(vertices=mesh_seg.vertices, faces=mesh_seg.faces)
            fused_mesh.append(mesh_seg)
        fused_mesh: trimesh.Trimesh = trimesh.util.concatenate(fused_mesh)
        fused_mesh_file = os.path.join(fused_mesh_dir, f'part_{part_id}.obj')
        fused_mesh.export(fused_mesh_file, file_type='obj')

        ## cvx decompose
        output_file = os.path.join(OUTPUT_ROOT, f'{obj_id}_{part_id}.obj')
        os.system(f'{EXE_FILE} --multi-obj-files -i {fused_mesh_file} -o {output_file} -t {THRESH}')


if __name__ == '__main__':
    # s = time()
    n_cpu = mp.cpu_count()
    pool = mp.Pool(n_cpu)
    pool.map(decompose_one_obj, obj_ids)
    # e = time()
    # print(e - s)
