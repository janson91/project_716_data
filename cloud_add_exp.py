# 两个列表，一个是所有图像数据的list，一个是用到的图像的list
# 先试试用所有的数据的list做训练，用到的图像的list做验证和测试
# 用随机选择一个rice2的图像作为模板，然后使用iaa往上叠加，制作和rice相似的数据集
import cv2
import imgaug.augmenters as iaa
from imgaug.parameters import StochasticParameter as sp
import matplotlib.pyplot as plt
import os
import numpy as np
from PIL import Image
import random

import imgaug
import imgaug.parameters as iap
from tqdm import tqdm


def fbm_noise(shape, octaves=5, persistence=0.5):
    """分形布朗噪声（Fractal Brownian Motion）"""
    h, w = shape
    noise = np.zeros((h, w), np.float32)
    freq = 1.0
    amp = 1.0
    max_val = 0.0
    for _ in range(octaves):
        n = cv2.resize(np.random.rand(int(h // freq), int(w // freq)).astype(np.float32),
                       (w, h), interpolation=cv2.INTER_CUBIC)
        noise += n * amp
        max_val += amp
        freq *= 2.0
        amp *= persistence
    return noise / max_val

def generate_cloud_layer(image=None, size=None,
                         density=0.5, opacity=0.6,
                         seed=None, return_composited=False):
    """
    生成自然云层（可单独输出或叠加到图片上）
    参数:
        image: np.ndarray 或 PIL.Image (H×W×3)
        size: (H, W)，若无 image 时必填
        density: 云密度 [0,1]
        opacity: 云的不透明度 [0,1]
        seed: 随机种子（可复现）
        return_composited: 若 True，则返回云层叠加后的图像，否则仅返回云层RGBA
    返回:
        PIL.Image 对象（RGBA 或 RGB）
    """
    if seed is not None:
        np.random.seed(seed)
        random.seed(seed)

    # 获取尺寸
    if image is not None:
        if isinstance(image, Image.Image):
            image = np.array(image)
        h, w = image.shape[:2]
    elif size is not None:
        h, w = size
        image = None
    else:
        raise ValueError("必须提供 image 或 size")

    # 多层噪声生成云结构
    base = fbm_noise((h, w), octaves=5)
    detail = fbm_noise((h, w), octaves=8, persistence=0.7)
    cloud = (base * 0.6 + detail * 0.4)
    cloud = cv2.GaussianBlur(cloud, (0, 0), 3)
    cloud = np.clip(cloud, 0, 1)

    # 控制密度
    threshold = np.percentile(cloud, (1 - density) * 100)
    mask = np.clip((cloud - threshold) / (1 - threshold + 1e-6), 0, 1)

    # 创建 RGBA 云层
    alpha = (mask * opacity * 255).astype(np.uint8)
    cloud_rgb = np.ones((h, w, 3), np.uint8) * 255
    cloud_rgba = np.dstack([cloud_rgb, alpha])
    cloud_img = Image.fromarray(cloud_rgba, mode='RGBA')

    if image is not None and return_composited:
        # 与原图融合
        img_pil = Image.fromarray(image).convert('RGBA')
        composited = Image.alpha_composite(img_pil, cloud_img)
        return composited.convert('RGB')
    else:
        return cloud_img

if __name__ == '__main__':
    dir_name = '../data_project/data/workdir_tmp/cloud_tmp'
    # 创造一个黑底空图像,类似于读取image = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    image = np.zeros((4000, 4000, 3), dtype=np.uint8)
    image[:] = (0, 0, 0)  # 黑色
    # 创建数据增强器
    # intensity_mean 平均颜色或亮度 [55, 255]
    # intensity_freq_exponent 控制云层的细节丰富度和纹理复杂度 [-2.5, -1.5]
    # intensity_coarse_scale 云层的亮度和标准差 (0, 10]
    # alpha_min 最小的透明度 0 是云，大于零代表有雾
    # alpha_multiplier 数值越高，云的密度越大，云越厚。 [0.3, 1]
    # alpha_size_px_max 较低的值将导致较粗的alpha遮罩和较大的云 (0, 200]
    # sparsity 1附近 云的稀疏度 [1, 2.5]
    # density_multiplier 云的密度 multiplier，1是正常，0.5是稀疏，1.5是密集 [0.5, 1.5]

    # # 对图像进行数据增强
    # Augmented_image1 = aug1(image=image)
    # Augmented_image2 = aug2(image=image)
    # Augmented_image3 = aug3(image=image)
    # 
    # # 保存图片
    # os.makedirs(dir_name, exist_ok=True)
    # cv2.imwrite(os.path.join(dir_name, 'Augmented_image1.png'), Augmented_image1)
    # cv2.imwrite(os.path.join(dir_name, 'Augmented_image2.png'), Augmented_image2)
    # cv2.imwrite(os.path.join(dir_name, 'Augmented_image3.png'), Augmented_image3)

    for i in tqdm(range(10)):
        s, e = 0.1, 0.9
        tl = np.arange(s, e, (e-s)/10)
        # 生成等差数列

        print(tl)
        aug = iaa.CloudLayer(intensity_mean=255, intensity_freq_exponent=-1.5, intensity_coarse_scale=2, alpha_min=0.05, alpha_multiplier=0.7,
                          alpha_size_px_max=500, alpha_freq_exponent=-3.0, sparsity=2, density_multiplier=1.0, seed=None, name=None,
                          random_state="deprecated", deterministic="deprecated")
        # aug = iaa.Clouds()
        Augmented_image = aug(image=image)
        cv2.imwrite(os.path.join(dir_name, f'Augmented_image{i}.png'), Augmented_image)

        # cloud = generate_cloud_layer(size=(512, 512), density=0.7, opacity=0.5)
        # cloud.save(f"cloud_layer_{i}.png")