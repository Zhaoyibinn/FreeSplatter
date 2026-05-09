import os
import shutil
import argparse

parser = argparse.ArgumentParser()
parser.add_argument('--scan', type=str, required=True, help='Input scan directory')
parser.add_argument('--root_path', type=str, required=True, help='Input scan directory')
parser.add_argument('--output_dir', type=str, required=True, help='Input scan directory')
args = parser.parse_args()

scan = args.scan
dtu_root_path = args.root_path
dtu_freeout_path = args.output_dir

# dtu_root_path = "/home/zhaoyibin/3DRE/3DGS/FatesGS/Replica/replica_freegs"
# dtu_freeout_path = "outputs_replica"

scan_dtu_freeout_root_path = os.path.join(dtu_freeout_path, f"{scan}")
scan_root_path = os.path.join(dtu_root_path, f"{scan}")
if os.path.exists(scan_root_path):
    shutil.rmtree(scan_root_path)
os.makedirs(scan_root_path)
os.makedirs(os.path.join(scan_root_path, 'images'))
os.makedirs(os.path.join(scan_root_path, 'sparse'))
os.makedirs(os.path.join(scan_root_path, 'sparse','0'))

shutil.copy(os.path.join(scan_dtu_freeout_root_path, '0000.png'), os.path.join(scan_root_path, 'images','0000.png'))
shutil.copy(os.path.join(scan_dtu_freeout_root_path, '0001.png'), os.path.join(scan_root_path, 'images','0001.png'))
shutil.copy(os.path.join(scan_dtu_freeout_root_path, '0002.png'), os.path.join(scan_root_path, 'images','0002.png'))

shutil.copy(os.path.join(scan_dtu_freeout_root_path, 'cameras.txt'), os.path.join(scan_root_path, 'sparse','0','cameras.txt'))
shutil.copy(os.path.join(scan_dtu_freeout_root_path, 'images.txt'), os.path.join(scan_root_path, 'sparse','0','images.txt'))
shutil.copy(os.path.join(scan_dtu_freeout_root_path, 'points3D.txt'), os.path.join(scan_root_path, 'sparse','0','points3D.txt'))
shutil.copy(os.path.join(scan_dtu_freeout_root_path, 'GS.ply'), os.path.join(scan_root_path, 'sparse','0','GS_freegs.ply'))


print("end")

