import os
import shutil
import argparse
import cv2


def copy_depth_tiffs(src, dst):
    if not os.path.isdir(src):
        print(f"warning: skip missing directory {src}")
        return

    for filename in sorted(os.listdir(src)):
        if filename.lower().endswith(('.tif', '.tiff')):
            shutil.copy(os.path.join(src, filename), os.path.join(dst, filename))


def extract_video_frames(video_path, output_dir):
    if not os.path.isfile(video_path):
        print(f"warning: skip missing video {video_path}")
        return

    cap = cv2.VideoCapture(video_path)
    frame_idx = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        cv2.imwrite(os.path.join(output_dir, f'{frame_idx:04d}.png'), frame)
        frame_idx += 1
    cap.release()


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
os.makedirs(os.path.join(scan_root_path, 'rendered_image'))
os.makedirs(os.path.join(scan_root_path, 'rendered_depth'))
os.makedirs(os.path.join(scan_root_path, 'sparse'))
os.makedirs(os.path.join(scan_root_path, 'sparse','0'))

shutil.copy(os.path.join(scan_dtu_freeout_root_path, '0000.png'), os.path.join(scan_root_path, 'images','0000.png'))
shutil.copy(os.path.join(scan_dtu_freeout_root_path, '0001.png'), os.path.join(scan_root_path, 'images','0001.png'))
shutil.copy(os.path.join(scan_dtu_freeout_root_path, '0002.png'), os.path.join(scan_root_path, 'images','0002.png'))

shutil.copy(os.path.join(scan_dtu_freeout_root_path, 'cameras.txt'), os.path.join(scan_root_path, 'sparse','0','cameras.txt'))
shutil.copy(os.path.join(scan_dtu_freeout_root_path, 'images.txt'), os.path.join(scan_root_path, 'sparse','0','images.txt'))
shutil.copy(os.path.join(scan_dtu_freeout_root_path, 'points3D.txt'), os.path.join(scan_root_path, 'sparse','0','points3D.txt'))
shutil.copy(os.path.join(scan_dtu_freeout_root_path, 'GS.ply'), os.path.join(scan_root_path, 'sparse','0','GS_freegs.ply'))

extract_video_frames(os.path.join(scan_dtu_freeout_root_path, 'gs.mp4'), os.path.join(scan_root_path, 'rendered_image'))
copy_depth_tiffs(os.path.join(scan_dtu_freeout_root_path, 'gs_depths'), os.path.join(scan_root_path, 'rendered_depth'))


print("end")
