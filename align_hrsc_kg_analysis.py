# 主要是对齐要求的目标类型，以及对应的hrsc2016中的类型，和kg具体的对应类型
# 便于后续制作数据

# 要求的目标类型为：  
# 1. 海目标：从长光卫星数据整理，按标签
#   1.1 尼米兹航母 <Class_ID>100000005</Class_ID>  88=50+38
#   1.2 塔拉瓦两栖攻击舰 <Class_ID>100000016</Class_ID>  149=99+50
#   1.3 阿利伯克级驱逐舰 <Class_ID>100000007</Class_ID>  430=266+164
#   1.4 提康德罗加级巡洋舰 <Class_ID>100000011</Class_ID>  270=160+110
#   1.5 阿武隈护卫船 <Class_ID>100000014</Class_ID>  
#   1.5 佩里级护卫舰 <Class_ID>100000009</Class_ID>  
#   1.6 货船（集装箱货船、运输汽车船、货船） <Class_ID>100000018</Class_ID> 20 25
#   1.7 游艇 <Class_ID>100000011</Class_ID> 24
#   1.7 气垫船 <Class_ID>100000022</Class_ID> 105
# 2. 空目标：
#   2.1 “大黄蜂”战斗机
#   2.2 “鹰眼”2000预警机
#   2.3 “海鹰”反潜直升机
#   不需要图像

import os
raw_file_dir = '../HRSC2016/FullDataSet/Annotations/'
raw_file_list = os.listdir(raw_file_dir)
all_list = {}
for raw_file in raw_file_list:
    raw_file_path = os.path.join(raw_file_dir, raw_file)
    one_list = []
    with open(raw_file_path, 'r') as f:
        lines = f.readlines()
        for line in lines:
            if line.strip().startswith('<Class_ID>'):
                class_id = line.split('<Class_ID>')[1].split('</Class_ID>')[0]
                one_list.append(class_id)
    if len(one_list) > 0:
        all_list[raw_file.split('.')[0]] = one_list
        print(raw_file.split('.')[0], one_list)
print("一共有的有标记数量", len(all_list.keys()))

# 计算每个class有多少个并打印
class_count = {}
for key in all_list.keys():
    for class_id in all_list[key]:
        if class_id not in class_count.keys():
            class_count[class_id] = 0
        class_count[class_id] += 1
print("每个class的数量", class_count)
# 每个class的数量 {
#   '000001': 1, 
#   '100000001': 624, 
#   '100000002': 1, 
#   '100000003': 66, 
#   '100000004': 3, 
#   '100000005': 88,    # 尼米兹航母
#   '100000006': 33, 
#   '100000007': 430,  # 阿利伯克级驱逐舰
#   '100000008': 108, 
#   '100000009': 265,  # 佩里级护卫舰
#   '100000010': 52, 
#   '100000011': 270,  # 提康德罗加级巡洋舰
#   '100000012': 1, 
#   '100000013': 10, 
#   '100000015': 88, 
#   '100000016': 149,  # 塔拉瓦两栖攻击舰
#   '100000017': 1}
#   '100000018': 52, # 货船（集装箱货船、运输汽车船、货船）
#   '100000019': 89, 
#   '100000020': 31, # 运输汽车船
#   '100000022': 105, # 气垫船
#   '100000024': 9, # 游船 
#   '100000025': 289, # 货船
#   '100000026': 10, 
#   '100000027': 104, 
#   '100000028': 9, 
#   '100000029': 25, 
#   '100000030': 41, 
#   '100000032': 23, 

# 看一下上面的类别是否有同一张图片里面出现两次以上的
img_count = 0
for key in all_list.keys():
    tmp_count = 0
    for class_id in all_list[key]:
        if class_id in ['100000005', '100000016', '100000007', '100000011', '100000009', '100000018', '100000020', '100000025', '100000022']:
            tmp_count += 1
    if tmp_count > 0:
        print(key, tmp_count, all_list[key])
        img_count += 1
print("有重复的图片数量", img_count) 
# 391个包含2个目标以上的，704个包含1个目标以上的，所以场景就按照这704个来做？

# 统计一下，在这704个文件里面，每个类别的count排序
from collections import defaultdict
class_out_count = defaultdict(int)
class_in_count = defaultdict(int)
for key in all_list.keys():
    flag = False
    for class_id in all_list[key]:
        if class_id in ['100000005', '100000016', '100000007', '100000011', '100000009', '100000018', '100000020', '100000025', '100000022']:
            class_in_count[class_id] += 1
            flag = True
    if flag:
        for class_id in all_list[key]:
            class_out_count[class_id] += 1
print(sorted(class_in_count.items(), key=lambda x: x[1], reverse=True))
print(sorted(class_out_count.items(), key=lambda x: x[1], reverse=True))
# [('100000007', 430), ('100000025', 289), ('100000011', 270), ('100000009', 265), 
#   ('100000016', 149), ('100000022', 105), ('100000005', 88), ('100000018', 52), 
#   ('100000020', 31)]
# [('100000007', 430), **('100000001', 401)**, ('100000025', 289), ('100000011', 270), ('100000009', 265), 
#   ('100000016', 149), ('100000022', 105), ('100000005', 88), **('100000008', 75)**, ('100000015', 63), ('100000018', 52), 
#   ('100000019', 51), ('100000010', 43), ('100000003', 34), ('100000020', 31), ('100000027', 25), ('100000029', 23), 
#   ('100000024', 7), ('100000006', 6), ('100000030', 1), ('100000004', 1), ('100000028', 1), ('100000012', 1)]

# 再统计一下，只有这个范围内的有多少条，只有这个范围内加上100000001的有多少条
count_img = 0
count_img_100000001 = 0
tmp_list = []
from collections import Counter
for key in all_list.keys():
    flag1 = True
    for class_id in all_list[key]:
        if class_id not in ['100000005', '100000016', '100000007', '100000011', '100000009', '100000018', '100000020', '100000025', '100000022']:
            flag1 = False
    if flag1:
        count_img += 1
    flag2 = True
    for class_id in all_list[key]:
        if class_id not in ['100000001', '100000005', '100000016', '100000007', '100000011', '100000009', '100000018', '100000020', '100000025', '100000022']:
            flag2 = False
    if flag2:
        count_img_100000001 += 1
    if flag1 or flag2:
        tmp_list.append(len(all_list[key]))
print(count_img, count_img_100000001, Counter(tmp_list))
# 441 630 Counter({1: 259, 2: 135, 3: 103, 4: 57, 5: 43, 7: 15, 6: 13, 8: 4, 9: 1}) + '100000001'
# 441 672 Counter({1: 263, 2: 140, 3: 109, 4: 69, 5: 48, 7: 19, 6: 18, 8: 5, 9: 1}) + '100000001' + '100000008'