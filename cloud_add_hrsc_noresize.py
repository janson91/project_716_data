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
import random
import pandas as pd

def aug_one_img(input_path, output_cloud_path, output_label_path, output_mark_path, sparsity=1.2):
    # sparsity范围 1.5~2.5随机
    _sparsity = iap.Uniform(1.2, 2.5)
    image = cv2.imread(input_path)
    cv2.imwrite(output_label_path, image)

    # aug = iaa.CloudLayer(intensity_mean=240, intensity_freq_exponent=-2.5, intensity_coarse_scale=8, alpha_min=0, alpha_multiplier=0.4,
    #                   alpha_size_px_max=200, alpha_freq_exponent=-3.0, sparsity=_sparsity, density_multiplier=1.0, seed=None, name=None,
    #                   random_state="deprecated", deterministic="deprecated")
    aug = iaa.CloudLayer(intensity_mean=255, intensity_freq_exponent=-2.5, intensity_coarse_scale=8, alpha_min=0.05, alpha_multiplier=0.6,
                      alpha_size_px_max=500, alpha_freq_exponent=-3.0, sparsity=_sparsity, density_multiplier=1.0, seed=None, name=None,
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
    # input_dir = '../HRSC2016/FullDataSet/AllImages'
    # output_cloud_dir = 'hrsc_cloud_noresize/data/cloud'
    # output_label_dir = 'hrsc_cloud_noresize/data/label'
    # output_mark_dir = 'hrsc_cloud_noresize/data/mask'
    input_dir = '../all_release_data/image_data/image'
    output_cloud_dir = '../all_release_data/image_data/cloud'
    output_label_dir = '../all_release_data/image_data/label'
    output_mark_dir = '../all_release_data/image_data/mask'
    os.makedirs(output_cloud_dir, exist_ok=True)
    os.makedirs(output_label_dir, exist_ok=True)
    os.makedirs(output_mark_dir, exist_ok=True)
    # for img_name in tqdm(os.listdir(input_dir)):
    #     # print(img_name)
    #     input_path = os.path.join(input_dir, img_name)
    #     output_cloud_path = os.path.join(output_cloud_dir, img_name)
    #     output_label_path = os.path.join(output_label_dir, img_name)
    #     output_mark_path = os.path.join(output_mark_dir, img_name)
    #     
    #     aug_one_img(input_path, output_cloud_path, output_label_path, output_mark_path)
    
    # 生成全量的文件名list
    all_img_names = os.listdir(input_dir)
    with open('../all_release_data/image_data/all.txt', 'w') as f:
        for img_name in all_img_names:
            f.write(f'cloud/{img_name} label/{img_name}\n')
    train_img_names = random.sample(all_img_names, int(len(all_img_names) * 0.8))
    with open('../all_release_data/image_data/train.txt', 'w') as f:
        for img_name in train_img_names:
            f.write(f'cloud/{img_name} label/{img_name}\n')    
    # 生成val
    # val_img_names = os.listdir('data_image_dir/image')
    # with open('hrsc_cloud/val.txt', 'w') as f:
    #     for img_name in val_img_names:
    #         f.write(f'data/cloud/{img_name} data/label/{img_name}\n')    
    val_img_names = list(set(all_img_names) - set(train_img_names))
    with open('../all_release_data/image_data/test.txt', 'w') as f:
        for img_name in val_img_names:
            f.write(f'cloud/{img_name} label/{img_name}\n')    
    
    # 生成csv格式的文件索引
    columns = 'id relative_path label'.split()
    all_relative_paths = []
    for img_name in all_img_names:
        all_relative_paths.extend([f'cloud/{img_name}', f'label/{img_name}'])
    ids = list(range(len(all_relative_paths)))
    label = [0 if i % 2 == 0 else 1 for i in ids]
    df = pd.DataFrame(zip(ids, all_relative_paths, label), columns=columns)
    df.to_csv('../all_release_data/image_data/all.csv', index=False)

    #生成train和test
    train_relative_paths = []
    for img_name in train_img_names:
        train_relative_paths.extend([f'cloud/{img_name}', f'label/{img_name}'])
    train_ids = list(range(len(train_relative_paths)))
    train_label = [0 if i % 2 == 0 else 1 for i in train_ids]
    train_df = pd.DataFrame(zip(train_ids, train_relative_paths, train_label), columns=columns)
    train_df.to_csv('../all_release_data/image_data/train.csv', index=False)

    #生成test
    test_relative_paths = []
    for img_name in val_img_names:
        test_relative_paths.extend([f'cloud/{img_name}', f'label/{img_name}'])
    test_ids = list(range(len(test_relative_paths)))
    test_label = [0 if i % 2 == 0 else 1 for i in test_ids]
    test_df = pd.DataFrame(zip(test_ids, test_relative_paths, test_label), columns=columns)
    test_df.to_csv('../all_release_data/image_data/test.csv', index=False)
    
