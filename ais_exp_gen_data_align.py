# 将文件夹中的文件制作train.csv 和 test.csv
import os
import random
import pandas as pd

source_root_dir = 'AIS_data_align/data'
train_output_path = 'AIS_data_align/train.csv'
test_output_path = 'AIS_data_align/test.csv'

# 读取source_root_dir下的所有文件，按类别（文件名的第5位和第6位）划分后，切分训练集和测试集，最后保存到train.csv和test.csv
# 表头为id,relative_path,label
all_file_list = os.listdir(source_root_dir)
class_dict = {}
for file_name in all_file_list:
    class_id = file_name[4:6]
    if class_id not in class_dict.keys():
        class_dict[class_id] = []
    class_dict[class_id].append(file_name)
# 每一个类别8:2分类并分别存入train，test两个DataFrame
train_df = pd.DataFrame(columns=['id', 'relative_path', 'label'])
test_df = pd.DataFrame(columns=['id', 'relative_path', 'label'])
for class_id in class_dict.keys():
    random.shuffle(class_dict[class_id])
    train_num = int(len(class_dict[class_id]) * 0.8)
    train_list = class_dict[class_id][:train_num]
    test_list = class_dict[class_id][train_num:]
    for file_name in train_list:
        train_df = train_df.append({'id': file_name.split('.')[0], 'relative_path': os.path.join('data', file_name), 'label': class_id}, ignore_index=True)
    for file_name in test_list:
        test_df = test_df.append({'id': file_name.split('.')[0], 'relative_path': os.path.join('data', file_name), 'label': class_id}, ignore_index=True)
# 保存到csv
train_df.to_csv(train_output_path, index=False)
test_df.to_csv(test_output_path, index=False)
