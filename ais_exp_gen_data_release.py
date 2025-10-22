# 根据label范围，把每个类别对应的文件夹做一个文件筛选，把速度为0的筛掉，形成训练集和测试集分别的文件路径名组成的txt
import os
import pandas as pd

# 原始文件夹路径
source_dir = '../data_project/data/AIS_train'
# 遍历所有类别，以及类别下的所有文件，筛选出其中速度sog列不包括0，也不包括1000以上的文件，并把文件名字存到类别对应的字典中
file_dict = {}
# 遍历文件夹下的所有子文件夹
for subfolder in os.listdir(source_dir):
    # 构建子文件夹的路径
    subfolder_path = os.path.join(source_dir, subfolder)
    # 检查是否是文件夹
    if os.path.isdir(subfolder_path):
        # 遍历子文件夹下的所有文件
        for file in os.listdir(subfolder_path):
            # 构建文件的路径
            file_path = os.path.join(subfolder_path, file)
            # 检查是否是文件
            if os.path.isfile(file_path):
                # 读取文件
                df = pd.read_csv(file_path, sep=',')
                # 筛选出速度sog列不包括0，也不包括1000以上的文件
                if (df['sog'].values > 0).all() and (df['sog'].values < 1000).all():
                    # 把文件名字存到类别对应的字典中
                    label = int(subfolder)
                    if label not in file_dict:
                        file_dict[label] = []
                    file_dict[label].append(file_path)
    

for key in range(1, 19):
    print(key, len(file_dict[key]))

# 新建一个文件夹作为新的数据存放地址
# 把晒出来的类别1/2/3/4/5/6/13的文件直接复制，
# 类别7,10,12,17的文件分别要做处理，就是里面的时间根据初始时间分别缩放一个系数，系数分别问27，16，8,4，
# 其他的文件当做最后一个类别放到一起
# 每个类别下的文件，都要随机分成训练集和测试集，比例为8:2
# 2/3/4/5/6/13/17/7/10/12/1分别对应类别1~11，其他的文件对应类别12，每个类别新建一个文件夹，文件夹名就是类别
# 2/3/4/5/6/13/17/7/10/12分别对应类别1~10，其他的文件对应类别11，每个类别新建一个文件夹，文件夹名就是类别
import shutil
output_root_dir = '../all_release_data/ais_data_raw'
output_data_dir = os.path.join(output_root_dir, 'data')
os.makedirs(output_data_dir, exist_ok=True)
new_dir_map  = {2:1, 3:2, 4:3, 5:4, 6:5, 13:6, 17:7, 7:8, 10:9, 12:10}

# 先定义一个函数，能做时间上的映射，输入一个csv，对time列处理后输出一个csv
def time_scale(csv_path, scale_factor, out_csv_path):
    df = pd.read_csv(csv_path, sep=',')
    # 基于初始时间，后面的每个时间相对初试时间的时间差要除以这个系数
    time_0 = df['time'].values[0]
    df['time'] = (df['time'].values - time_0) / scale_factor + time_0
    # 速度直接乘以系数
    df['sog'] = df['sog'].values * scale_factor
    df.to_csv(out_csv_path, index=False)

import random
for key in range(1, 19):
    if key in [2, 3, 4, 5, 6, 13]:
        # 直接复制
        for file_path in file_dict[key]:
            file_name = os.path.basename(file_path)
            os.makedirs(os.path.join(output_data_dir, str(new_dir_map[key])), exist_ok=True)
            out_file_path = os.path.join(output_data_dir, str(new_dir_map[key]), file_name)
            shutil.copyfile(file_path, out_file_path)
    elif key in [7, 10, 12, 17]:
        # 做时间映射
        for file_path in file_dict[key]:
            file_name = os.path.basename(file_path)
            os.makedirs(os.path.join(output_data_dir, str(new_dir_map[key])), exist_ok=True)
            out_file_path = os.path.join(output_data_dir, str(new_dir_map[key]), file_name)
            if key == 7:
                time_scale(file_path, 27, out_file_path)
            elif key == 10:
                time_scale(file_path, 16, out_file_path)
            elif key == 12:
                time_scale(file_path, 8, out_file_path)
            elif key == 17:
                time_scale(file_path, 4, out_file_path)
    else:
        # 其他的文件对应类别12
        for file_path in file_dict[key]:
            file_name = os.path.basename(file_path)
            os.makedirs(os.path.join(output_data_dir, str(11)), exist_ok=True)
            out_file_path = os.path.join(output_data_dir, str(11), f'{key}-{file_name}')
            shutil.copyfile(file_path, out_file_path) 

# 训练集和测试集的文件路径名组成的txt
train_txt = os.path.join(output_root_dir, 'train.csv')
test_txt = os.path.join(output_root_dir, 'test.csv')

# 制作train.txt 和 test.txt
all_data_path = {}
for key in range(1, 12):
    for file_name in os.listdir(os.path.join(output_data_dir, str(key))):
        if key not in all_data_path:
            all_data_path[key] = []
        all_data_path[key].append(os.path.join('data', str(key), file_name))

# 每个类别下的文件，都要随机分成训练集和测试集，比例为8:2
# 文件是csv，表头为 id,relative_path,label
train_list = []
test_list = []
for key in range(1, 12):
    random.shuffle(all_data_path[key])
    train_num = int(len(all_data_path[key]) * 0.8)
    train_list.extend([[path, key] for path in all_data_path[key][:train_num]])
    test_list.extend([[path, key] for path in all_data_path[key][train_num:]])
for i, t in enumerate(train_list):
    train_list[i] = [f'id_{str(i).zfill(5)}', t[0], t[1]]
for i, t in enumerate(test_list):
    test_list[i] = [f'id_{str(i).zfill(5)}', t[0], t[1]]
train_df = pd.DataFrame(train_list, columns=['id', 'relative_path', 'label'])
test_df = pd.DataFrame(test_list, columns=['id', 'relative_path', 'label'])
train_df.to_csv(train_txt, index=False)
test_df.to_csv(test_txt, index=False)
