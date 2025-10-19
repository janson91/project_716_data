# 生成sample.csv，如下格式：
# id,relative_path,label
# id-0000-1,real/scene-3177.csv,真实航迹
# id-0000-2,measure/scene-3177.csv,量测航迹
# id-0000-3,corr/scene-3177.csv,关联表

import os

# root_dir = 'AIS_data_align'
# real_dir = '真实场景'
# measure_dir = '量测场景'
# corr_dir = '关联表'
# 
# all_data = []
# for filename in os.listdir(os.path.join(root_dir, real_dir)):
#     real_path = os.path.join(real_dir, filename)
#     measure_path = os.path.join(measure_dir, '场景-' + filename)
#     corr_path = os.path.join(corr_dir, '关联结果-' + filename)
#     all_data.append([f'id-0000-{i}', path, label] for i, (path, label) in 
#         enumerate([(real_path, '真实航迹'), (measure_path, '量测航迹'), (corr_path, '关联表')]))
# all_data = [item for sublist in all_data for item in sublist]
# with open(f'{root_dir}/sample.csv', 'w') as f:
#     f.write('id,relative_path,label\n')
#     for item in all_data:
#         f.write(','.join(item) + '\n')

root_dir = 'AIS_data_align_new'
real_dir = 'real'
measure_dir = 'measure'
corr_dir = 'corr'

all_data = []
for filename in os.listdir(os.path.join(root_dir, real_dir)):
    real_path = os.path.join(real_dir, filename)
    measure_path = os.path.join(measure_dir, filename)
    corr_path = os.path.join(corr_dir, filename)
    all_data.append([f'id-0000-{i}', path, label] for i, (path, label) in 
        enumerate([(real_path, '真实航迹'), (measure_path, '量测航迹'), (corr_path, '关联表')]))
all_data = [item for sublist in all_data for item in sublist]
with open(f'{root_dir}/sample.csv', 'w') as f:
    f.write('id,relative_path,label\n')
    for item in all_data:
        f.write(','.join(item) + '\n')
