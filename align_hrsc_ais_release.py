# 制作一个sense：
# 1 从ais中划定初始点范围，初始点作为图片中心位置的经纬度（从移动航行的航迹里面）
# 2 定义图片的缩放系数，先假定* 10（因为图片中的船都是静止的，所以相距可能很近假设船长300m，动起来的船需要有一定安全距离，如果距离是3km左右，那需要扩大10倍）
# 3 定义一个海域范围，所有的目标都要在中心点的大概多少的范围内活动，根据统计分析，这个数儿定为*3，相当于是在每个ais的横竖3倍大小的场景下做数据
# 4 做一个目标的速度表，以及对应的ais的raw data，根据ais的rawdata，以及对应的速度统计值，做相对应的映射
# 3 对于每一张图片：
#   3.1 分配一个中心位置坐标(先读图，找到其中类别最多的类，随机挑选一个航迹的初始点作为图片中心点，按照类别去各个航迹数据有放回抽取航迹。)
#   3.2 根据缩放系数，和标注，计算每个目标的中心点位置
#   3.3 匹配一些额外的目标（空、其他的海目标），这些的初始目标在中心点*1以内的范围（这个范围选取所有目标原始数据的最大范围）开始，这样有可能走到外面去，最大范围不超过*3的范围
#   3.4 通过目标来对应航迹，生成对应的航迹文件

# 生成的是一个meta，描述了图片id，图片中心点对应的经纬度、每个目标相对图片中心点的坐标，每个目标经纬度、对应的目标类别、对应目标的航迹数据
# 额外的空目标数据（每个图随机配0~3个，控制比例，一半是0个）391个包含2个目标以上的，704个包含1个目标以上的，所以决定1个目标的加2~4个空目标来做
# 得到meta之后，可以对于每个航迹进行航迹处理流程，生成对应的观测航迹，mmsi号得重建

# 得到的对应表格
# 航迹类别号,目标类型,图像标签
# 1,伯克级驱逐舰,100000007
# 2,尼米兹航母,100000005
# 3,佩里级护卫舰,100000009 
# 4,塔拉瓦两栖攻击舰,100000016
# 5,提康德罗加级巡洋舰,100000011
# 6,货船,100000018,100000020,100000025
# 7,气垫船,100000022
# 8,大黄蜂战斗机
# 9,“鹰眼”2000预警机
# 10,海鹰”反潜直升机
# 删除 11,其他船 所有其他 # 100000008，其他的暂时不加进来
# 11,其他船 100000001
img_label_ais_align = {
'100000007': '1',
'100000005': '2',
'100000009': '3',
'100000016': '4',
'100000011': '5',
'100000018': '6',
'100000020': '6',
'100000025': '6',
'100000022': '7',
'100000001': '11',
}

import os
import xmltodict
import random
random.seed(19)
import pandas as pd
import json
from convert_one_ais import convert_ais_file
from ais_time_analysis import cal_dur

ais_source_dir = '../all_release_data/ais_data_raw/data' # 这个数据集合是已经通过分析，给出的类别匹配结果
ais_target_dir = '../all_release_data/ais_data_align/data'
os.makedirs(ais_target_dir, exist_ok=True)
# 对于ais数据，8,9,10类别选取6min以上的数据，其他类别选取60min以上的数据
select_ais_file = [[] for _ in range(11)]
for i in range(11):
    if i in [7, 8, 9]:
        print(i)
        select_ais_file[i] = [f for f in os.listdir(f'{ais_source_dir}/{i+1}') if cal_dur(f'{ais_source_dir}/{i+1}/{f}') > 6 * 60]
    else:
        select_ais_file[i] = [f for f in os.listdir(f'{ais_source_dir}/{i+1}') if cal_dur(f'{ais_source_dir}/{i+1}/{f}') > 60 * 60]
print('len of selece ais', [len(select_ais_file[i]) for i in range(11)])

img_source_dir = '../data_project/HRSC2016/FullDataSet'

img_annotations_dir = '../data_project/HRSC2016/FullDataSet/Annotations/'
raw_file_list = os.listdir(img_annotations_dir)
all_img_list = {}
for raw_file in raw_file_list:
    raw_file_path = os.path.join(img_annotations_dir, raw_file)
    one_list = []
    with open(raw_file_path, 'r') as f:
        lines = f.readlines()
        for line in lines:
            if line.strip().startswith('<Class_ID>'):
                class_id = line.split('<Class_ID>')[1].split('</Class_ID>')[0]
                one_list.append(class_id)
    flag = True
    for class_id in one_list:
        # if class_id not in ['100000001', '100000008', '100000005', '100000016', '100000007', '100000011', '100000009', '100000018', '100000020', '100000025', '100000022']:
        if class_id not in ['100000001', '100000005', '100000016', '100000007', '100000011', '100000009', '100000018', '100000020', '100000025', '100000022']:
            flag = False
            continue
    if len(one_list) > 0 and flag:
        all_img_list[raw_file.split('.')[0]] = one_list
print("一共有的有标记数量", len(all_img_list.keys()))


# 对于每一个场景，解析对应的xml文件
# 每个图片key为图片名字，存：图片尺寸，每个目标的中心点相对位置
img_annotation_list = []
for img_id in all_img_list.keys():
    raw_file_path = os.path.join(img_annotations_dir, img_id + '.xml')
    # raw_file_path = raw_file_path.replace('3', '4')
    # print(raw_file_path)
    one_list = {}
    one_list['img_id'] = img_id
    with open(raw_file_path, 'r') as f:
        xml_str = f.read()
        xml_dict = xmltodict.parse(xml_str)
        # print(xml_dict)
        # print(xml_dict['HRSC_Image']['Img_SizeWidth'], xml_dict['HRSC_Image']['Img_SizeHeight'])
        one_list['height_width'] = [int(xml_dict['HRSC_Image']['Img_SizeWidth']), int(xml_dict['HRSC_Image']['Img_SizeHeight'])]
        one_list['objects'] = []
        objs = xml_dict['HRSC_Image']['HRSC_Objects']['HRSC_Object']
        if not isinstance(objs, list):
            objs = [objs]
        for obj in objs:
            # print(obj)
            if isinstance(obj, str):
                print(raw_file_path, obj, xml_dict['HRSC_Image']['HRSC_Objects']['HRSC_Object'])
            # center_x = (int(obj['box_xmin']) + int(obj['box_xmax'])) / 2
            # center_y = (int(obj['box_ymin']) + int(obj['box_ymax'])) / 2
            center_x = float(obj['mbox_cx'])
            center_y = float(obj['mbox_cy'])
            mbox_w = float(obj['mbox_w'])
            mbox_h = float(obj['mbox_h'])
            mbox_ang = float(obj['mbox_ang'])

            # print('obj', obj['Class_ID'], center_x, center_y)
            one_list['objects'].append({
                'class_id': obj['Class_ID'],
                'center_x': center_x,
                'center_y': center_y,
                'mbox_w': mbox_w,
                'mbox_h': mbox_h,
                'mbox_ang': mbox_ang
            })
    img_annotation_list.append(one_list)
print('img_annotation_list len is ', len(img_annotation_list))

# 根据中心坐标，图片尺寸、目标中心位置，计算目标坐标（图片尺寸乘200倍）,估算了一下，1像素点大概0.5m
# 两个并排的船差不多20m（比较窄的船），图像上也就是10个像素点距离。所以如果想要让船间距至少4km，则要扩大200倍, 这次取100倍
def cal_target_location(center_lon, center_lat, img_width, img_height, target_x, target_y, scale_rate=100):
    center_x = img_width / 2
    center_y = img_height / 2
    target_lon = (target_x - center_x) * scale_rate / 1000 / 111.3 + center_lon
    target_lat = (target_y - center_y) * scale_rate / 1000 / 111.3 + center_lat
    return [target_lon, target_lat]

def analysis_lon_lat(file_name):
    df = pd.read_csv(file_name)
    # 计算lon最大差
    lon_max_diff = df['lon'].max() - df['lon'].min()
    # 计算lat最大差
    lat_max_diff = df['lat'].max() - df['lat'].min()
    if lat_max_diff > 1 or lon_max_diff > 1:
        return False
    return True

# 对于每一个图片，找一个随机的坐标匹配进来,给这个目标分配mmsi号，规则是999xxyyyy,中间二位是目标类别，后面是原来的文件名补齐，如果有重复在第一个y加一
# 同时新建AIS文件夹，按类别给新数据，新的数据需要按照坐标平移
for img_annotation in img_annotation_list:
    img_id = img_annotation['img_id']
    img_height, img_width = img_annotation['height_width']
    img_objects = img_annotation['objects']
    # 通过第一个obj对应的类别，找到ais对应类别的文件，选取第一个坐标作为中心坐标
    tmp_class_id = ''
    for obj in img_objects:
        tmp_class_id = obj['class_id']
        if tmp_class_id in img_label_ais_align.keys():
            break
    assert tmp_class_id != '', f'ERROR: no class id in img_objects: {img_id}'
    # print(img_id, img_annotation)
    tmp_ais_class = img_label_ais_align[img_objects[0]['class_id']]
    tmp_id = random.randint(0, len(select_ais_file[int(tmp_ais_class) - 1]) - 1)
    tmp_ais_file = select_ais_file[int(tmp_ais_class) - 1][tmp_id]
    tmp_ais_file_path = os.path.join(ais_source_dir, tmp_ais_class, tmp_ais_file)
    print('use random file for center location:', tmp_ais_file_path)
    tmp_data = pd.read_csv(tmp_ais_file_path)
    center_lat = tmp_data['lat'].mean()
    center_lon = tmp_data['lon'].mean()
    img_annotation['center_location'] = [center_lon, center_lat] #这里是根据类别随机选择个位置作为场景的中心坐标

    # # cal_target_location(center_lon, center_lat, img_width, img_height, img_objects[0]['center_x'], img_objects[0]['center_y'])
    # tmp = cal_target_location(100, 100, 1200, 800, 291, 543)
    # print('tmp', tmp)

    for obj in img_objects:
        class_id = obj['class_id']
        center_x = obj['center_x']
        center_y = obj['center_y']
        # 计算目标坐标
        target_lon, target_lat = cal_target_location(center_lon, center_lat, img_width, img_height, center_x, center_y)
        # 根据类别找对应的ais的类别文件夹，然后随机挑选后平移到新的文件位置
        tmp_ais_class = img_label_ais_align[class_id]
        tmp_ais_source_file = random.choice(os.listdir(os.path.join(ais_source_dir, tmp_ais_class)))
        tmp_ais_source_file_path = os.path.join(ais_source_dir, tmp_ais_class, tmp_ais_source_file)
        # 检查文件跨度，如果文件跨度过大，就扔掉重新选
        while not analysis_lon_lat(tmp_ais_source_file_path):
            print('reselect file', tmp_ais_source_file_path)
            tmp_ais_source_file = random.choice(os.listdir(os.path.join(ais_source_dir, tmp_ais_class)))
            tmp_ais_source_file_path = os.path.join(ais_source_dir, tmp_ais_class, tmp_ais_source_file)

        # 编辑文件名 前四位从图片名字来，中间两位是ais类别，后四位是原来的文件名补齐
        tmp_mmsi = f'{img_id[-4:]}{tmp_ais_class.zfill(2)}{tmp_ais_source_file.split(".")[0].replace("-","").zfill(6)}'
        tmp_ais_target_file = f'{tmp_mmsi}.csv'
        tmp_ais_target_file_path = os.path.join(ais_target_dir, tmp_ais_target_file)
        convert_ais_file(tmp_ais_source_file_path, tmp_ais_target_file_path, target_lon, target_lat)
        obj['mmsi'] = tmp_mmsi
        obj['target_lon'] = target_lon
        obj['target_lat'] = target_lat  
    # 每个有0.2的概率补，总统计的话大概0.5的数据没补 
    # 如果场景中只有一个，那就补上的概率大一些
    threshold = 0.6 if len(img_objects) == 1 else 0.2
    for tmp_ais_class in ['8', '9', '10']:
        if random.random() < threshold:
            center_x = random.randint(int(img_width/4), int(img_width*3/4))
            center_y = random.randint(int(img_height/4), int(img_height*3/4))
            target_lon, target_lat = cal_target_location(center_lon, center_lat, img_width, img_height, center_x, center_y) 
            tmp_ais_source_file = random.choice(os.listdir(os.path.join(ais_source_dir, tmp_ais_class)))
            tmp_ais_source_file_path = os.path.join(ais_source_dir, tmp_ais_class, tmp_ais_source_file)
            tmp_mmsi = f'{img_id[-4:]}{tmp_ais_class.zfill(2)}{tmp_ais_source_file.split(".")[0].replace("-","").zfill(6)}'
            tmp_ais_target_file = f'{tmp_mmsi}.csv'
            tmp_ais_target_file_path = os.path.join(ais_target_dir, tmp_ais_target_file)
            convert_ais_file(tmp_ais_source_file_path, tmp_ais_target_file_path, target_lon, target_lat, int(tmp_ais_class))
            obj = {'class_id': f'2{str(tmp_ais_class).zfill(8)}', 'center_x': center_x, 'center_y': center_y, 
                    'mmsi': tmp_mmsi, 'target_lon': target_lon, 'target_lat': target_lat}
            img_objects.append(obj)

# 用img_id作为场景号，制作按场景的数据，把一个场景内的多个文件合并
scene_root_dir = '../all_release_data/ais_data_align/real'
os.makedirs(scene_root_dir, exist_ok=True)
for img_annotation in img_annotation_list:
    img_id = img_annotation['img_id']
    # 读取所有对应的文件，然后合并到一个dataframe，按时间排序
    df_list = []
    for obj in img_annotation['objects']:
        mmsi = obj['mmsi']
        ais_file_path = os.path.join(ais_target_dir, f'{mmsi}.csv')
        df = pd.read_csv(ais_file_path)
        df['MMSI'] = mmsi
        df_list.append(df)
    df = pd.concat(df_list)
    df.sort_values(by='time', inplace=True)
    df.to_csv(os.path.join(scene_root_dir, f'{img_id}.csv'), index=False)

    # print('img_annotation', img_annotation)
# 将img_annotataion 保存成jsonl文件
with open('../all_release_data/align_hrsc_ais.jsonl', 'w') as f:
    for item in img_annotation_list:
        f.write(json.dumps(item) + '\n')