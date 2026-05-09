import os
# os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'
if 'OMP_NUM_THREADS' not in os.environ:
    os.environ['OMP_NUM_THREADS'] = '16'
import torch
import gradio as gr
from functools import partial
from huggingface_hub import snapshot_download
import os.path as osp
from scipy.spatial.transform import Rotation

from freesplatter.webui.runner import FreeSplatterRunner
from freesplatter.webui.tab_img_to_3d import create_interface_img_to_3d
from freesplatter.webui.tab_views_to_3d import create_interface_views_to_3d
from freesplatter.webui.tab_views_to_scene import create_interface_views_to_scene

from freesplatter.utils.camera_util import *
from freesplatter.utils.recon_util import *
from freesplatter.utils.infer_util import *
def inv_sigmoid(x: torch.Tensor) -> torch.Tensor:
    return torch.log(x / (1.0 - x))

def save_gaussian(latent, gs_vis_path, model, opacity_threshold=None, pad_2dgs_scale=True):
    if latent.ndim == 3:
        latent = latent[0]

    sh_dim = model.sh_dim
    scale_dim = 2 if model.use_2dgs else 3
    xyz, features, opacity, scaling, rotation = latent.split([3, sh_dim, 1, scale_dim, 4], dim=-1)
    features = features.reshape(features.shape[0], sh_dim//3, 3)

    if opacity_threshold is not None:
        index = torch.nonzero(opacity.sigmoid() > opacity_threshold)[:, 0]
        xyz = xyz[index]
        features = features[index]
        opacity = opacity[index]
        scaling = scaling[index]
        rotation = rotation[index]
    
    # transform gaussians from reference view to world view
    # cam2world = create_camera_to_world(torch.tensor([0, -2, 0]), camera_system='opencv').to(latent)
    # R, T = cam2world[:3, :3], cam2world[:3, 3].reshape(1, 3)
    # xyz = xyz @ R.T + T
    # rotation = rotation.detach().cpu().numpy()
    # rotation = Rotation.from_quat(rotation[:, [1, 2, 3, 0]]).as_matrix()
    # rotation = R.detach().cpu().numpy() @ rotation
    # rotation = Rotation.from_matrix(rotation).as_quat()[:, [3, 0, 1, 2]]
    # rotation = torch.from_numpy(rotation).to(latent)
    
    # # pad 2DGS with an additional z-scale for visualization
    # if scaling.shape[-1] == 2 and pad_2dgs_scale:
    #     z_scaling = inv_sigmoid(torch.ones_like(scaling[:, :1]) * 0.001)
    #     scaling = torch.cat([scaling, z_scaling], dim=-1)


    pc_vis = model.gs_renderer.gaussian_model.set_data(
        xyz.float(), features.float(), scaling.float(), rotation.float(), opacity.float())
    pc_vis.save_ply_vis(gs_vis_path)


import argparse
parser = argparse.ArgumentParser(description="你的程序说明")
parser.add_argument('--scan', type=str, help='扫描编号')
parser.add_argument('--output_dir', type=str, default='./outputs_replica', help='输出目录')
parser.add_argument('--data_root_dir', type=str, help='输出目录')
args = parser.parse_args()


# output_dir = "./outputs"
device = torch.device('cuda')
runner = FreeSplatterRunner(device)

for scan in ["office0","office1","office2","office3","office4","room0","room1","room2"]:
# for scan in ["5a48d4b2c7dab83a7d7b9851","5a69c47d0d5d0a7f3b2e9752", "5a618c72784780334bc1972d", "5b908d3dc6ab78485f3d24a9", "59338e76772c3e6384afbb15"]:
# scan = args.scan
    output_dir = args.output_dir
    scan_output_dir = osp.join(output_dir, f"{scan}")
    os.makedirs(scan_output_dir, exist_ok=True)
    # img_path_root = f"DTU/set_23_24_33/scan{scan}/images"
    img_path_root = f"{args.data_root_dir}/{scan}/images"
    img_path_list = [osp.join(img_path_root, f) for f in sorted(os.listdir(img_path_root))]
    images_vis, gaussians, c2ws_pred, focals_pred = runner.run_views_to_3d(img_path_list,cache_dir="",save_path=scan_output_dir)
    # images_vis, gs_vis_path, video_path, mesh_fine_path, fig = runner.run_views_to_3d(img_path_list,cache_dir="")

    save_gaussian(gaussians, os.path.join(scan_output_dir,"GS.ply"), runner.freesplatter_2dgs, opacity_threshold=5e-3, pad_2dgs_scale=True)
    torch.save({
        "images": images_vis,
        "c2ws": c2ws_pred,
        "focals": focals_pred
    }, os.path.join(scan_output_dir, "data.pth"))

