import cv2
import os



def cut_img(img):
    h, w = img.shape[:2]
    side = min(h, w)
    start_x = (w - side) // 2
    cropped = img[:, start_x:start_x+side]
    return cropped

dtu_ori_root_path = "DTU/set_23_24_33"
dtu_freegs_path = "DTU/set_23_23_33_freegs"

for scan in os.listdir(dtu_ori_root_path):
    scan_path = os.path.join(dtu_ori_root_path, scan)
    scan_output_path = os.path.join(dtu_freegs_path, scan)
    for img_name in os.listdir(os.path.join(scan_path, "images")):
        if img_name.endswith(".png"):
            img_path = os.path.join(scan_path, "images", img_name)
            img_output_path = os.path.join(scan_output_path, "images", img_name)
            img = cv2.imread(img_path, cv2.IMREAD_UNCHANGED)
            cropped = cut_img(img)
            resized = cv2.resize(cropped, (512, 512), interpolation=cv2.INTER_LINEAR)
            cv2.imwrite(img_output_path, resized)
img = cv2.imread("DTU/set_23_24_33/scan24/images/0000.png",cv2.IMREAD_UNCHANGED)

cropped = cut_img(img)

cv2.imwrite("output.png", cropped)