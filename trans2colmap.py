import os
import torch
import numpy as np
from scipy.spatial.transform import Rotation as R
import cv2


def write_cameratxt(focals,scan_path):
    # 固定内容
    lines = [
        "# Camera list with one line of data per camera:\n",
        "#   CAMERA_ID, MODEL, WIDTH, HEIGHT, PARAMS[]\n",
        "# Number of cameras: 3\n",
        "1 PINHOLE 512 512 600 600 256 256\n",
        "2 PINHOLE 512 512 600 600 256 256\n",
        "3 PINHOLE 512 512 600 600 256 256\n"
    ]

    # 你要手动指定的参数
    custom_params = [
        (focals[0].item(), focals[0].item()),
        (focals[1].item(), focals[1].item()),
        (focals[2].item(), focals[2].item())
    ]
    # custom_params = [
    #     (2892.33, 2892.33),
    #     (2892.33, 2892.33),
    #     (2892.33, 2892.33)
    # ]

    for i in range(3):
        parts = lines[i+3].split()
        parts[4] = f"{custom_params[i][0]:.7f}"
        parts[5] = f"{custom_params[i][1]:.7f}"
        lines[i+3] = " ".join(parts) + "\n"

    with open(os.path.join(scan_path,"cameras.txt"), "w") as f:
        f.writelines(lines)

def write_images_txt(arr, scan_path):
    header = [
        "# Image list with two lines of data per image:\n",
        "#   IMAGE_ID, QW, QX, QY, QZ, TX, TY, TZ, CAMERA_ID, NAME\n",
        "#   POINTS2D[] as (X, Y, POINT3D_ID)\n",
        "# Number of images: 3, mean observations per image: 6488\n"
    ]

    lines = []
    data_idx = 0
    for i in range(6):  
        if i in [1, 3,5]:
            lines.append("\n")
        else:
            if data_idx < arr.shape[0]:
                qw, qx, qy, qz, tx, ty, tz = arr[data_idx]
                # image_id = i
                # camera_id = 1
                name = f"{(data_idx):04d}.png"
                line = f"{data_idx + 1} {qw:.8f} {qx:.8f} {qy:.8f} {qz:.8f} {tx:.8f} {ty:.8f} {tz:.8f} {data_idx + 1} {name}\n"
                lines.append(line)
                data_idx += 1
            else:
                lines.append("\n")

    with open(os.path.join(scan_path,"images.txt"), "w") as f:
        f.writelines(header)
        f.writelines(lines)


# root_path = "outputs_replica"

import argparse

parser = argparse.ArgumentParser()
parser.add_argument('--scan', type=str, required=True, help='Input scan directory')
parser.add_argument('--root_path', type=str, required=True, help='Input scan directory')
args = parser.parse_args()

scan = args.scan
root_path = args.root_path

scan_path = os.path.join(root_path, f"{scan}")

data_path = os.path.join(scan_path, "data.pth")

data = torch.load(data_path)

c2ws = data['c2ws']
w2cs = torch.inverse(c2ws)
# w2cs = c2ws

R_torch = w2cs[:, :3, :3]
T_torch = w2cs[:, :3, 3]

cv2.imwrite(os.path.join(scan_path, "0000.png"),cv2.cvtColor(np.array(data['images'])[:,:512],cv2.COLOR_RGB2BGR))
cv2.imwrite(os.path.join(scan_path, "0001.png"),cv2.cvtColor(np.array(data['images'])[:,512:1024],cv2.COLOR_RGB2BGR))
cv2.imwrite(os.path.join(scan_path, "0002.png"),cv2.cvtColor(np.array(data['images'])[:,1024:1536],cv2.COLOR_RGB2BGR))



focals = data['focals']
write_cameratxt(focals,scan_path)

R_np = R_torch.cpu().numpy()
T_np = T_torch.cpu().numpy()
q_xyzw = R.from_matrix(R_np).as_quat()
q_wxyz = np.concatenate([q_xyzw[:, 3:4], q_xyzw[:, :3]], axis=1)

qt = np.concatenate([q_wxyz, T_np], axis=1)

write_images_txt(qt, scan_path)

open(os.path.join(scan_path, "points3D.txt"), "w").close()

