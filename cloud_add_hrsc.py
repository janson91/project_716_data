import cv2
import imgaug.augmenters as iaa
from imgaug.parameters import StochasticParameter as sp
import matplotlib.pyplot as plt
import os
import numpy as np
import imgaug
import imgaug.parameters as iap
import numpy as np
from tqdm import tqdm

def aug_one_img(input_path, output_cloud_path, output_label_path, output_mark_path, output_resize_path, sparsity=1.2):
    # sparsity范围 1.5~2.5随机
    _sparsity = iap.Uniform(1.2, 2.5)
    image = cv2.imread(input_path)
    raw_shape = image.shape
    # 缩放为512
    image = cv2.resize(image, (512, 512))
    cv2.imwrite(output_label_path, image)

    re_image = cv2.resize(image, (raw_shape[1], raw_shape[0]))
    cv2.imwrite(output_resize_path, re_image)
    aug = iaa.CloudLayer(intensity_mean=240, intensity_freq_exponent=-2.5, intensity_coarse_scale=8, alpha_min=0, alpha_multiplier=0.4,
                      alpha_size_px_max=200, alpha_freq_exponent=-3.0, sparsity=_sparsity, density_multiplier=1.0, seed=None, name=None,
                      random_state="deprecated", deterministic="deprecated")
    Augmented_image = aug(image=image)
    cv2.imwrite(output_cloud_path, Augmented_image)
    # 用纯黑图像制作mask
    mask = np.zeros_like(image)
    Augmented_mask = aug(image=mask)
    # 让其大于零的部分完全为255
    Augmented_mask[Augmented_mask > 0] = 255
    cv2.imwrite(output_mark_path, Augmented_mask)

if __name__ == '__main__':
    input_dir = '../HRSC2016/FullDataSet/AllImages'
    output_cloud_dir = 'hrsc_cloud/data/cloud'
    output_label_dir = 'hrsc_cloud/data/label'
    output_mark_dir = 'hrsc_cloud/data/mask'
    output_resize_dir = 'hrsc_cloud/data/resize'
    os.makedirs(output_cloud_dir, exist_ok=True)
    os.makedirs(output_label_dir, exist_ok=True)
    os.makedirs(output_mark_dir, exist_ok=True)
    os.makedirs(output_resize_dir, exist_ok=True)
    for img_name in tqdm(os.listdir(input_dir)):
        # print(img_name)
        input_path = os.path.join(input_dir, img_name)
        output_cloud_path = os.path.join(output_cloud_dir, img_name)
        output_label_path = os.path.join(output_label_dir, img_name)
        output_mark_path = os.path.join(output_mark_dir, img_name)
        output_resize_path = os.path.join(output_resize_dir, img_name)
        
        aug_one_img(input_path, output_cloud_path, output_label_path, output_mark_path, output_resize_path)
    
    # 生成全量的文件名list
    all_img_names = os.listdir(input_dir)
    with open('hrsc_cloud/train.txt', 'w') as f:
        for img_name in all_img_names:
            f.write(f'data/cloud/{img_name} data/label/{img_name}\n')
    # 生成val
    val_img_names = os.listdir('data_image_dir/image')
    with open('hrsc_cloud/val.txt', 'w') as f:
        for img_name in val_img_names:
            f.write(f'data/cloud/{img_name} data/label/{img_name}\n')    
    