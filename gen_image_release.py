# 根据align_hrsc_ais，来制作图片相关的数据集
import os
import pandas as pd
import numpy as np
import json
import xmltodict
import shutil

# from align_hrsc_ais import img_label_ais_align # 这是image label到分类label的对应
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

json_file = '../all_release_data/align_hrsc_ais.jsonl'
# {"img_id": "100000977", "height_width": [972, 762], 
#   "objects": [{"class_id": "100000007", "center_x": 456.0, "center_y": 258.0, "mmsi": "097701000137", "target_lon": -117.97202738051215, "target_lat": 32.280970965956875}], 
#   "center_location": [-118.10679827000001, 32.690674470000005]}
hrsc_ais_json = []
with open(json_file) as f:
    for line in f:
        hrsc_ais_json.append(json.loads(line))

# meta里面少了一些东西，一个是class_id要和分类1-10对应，一个是目标的标记框的信息被扔了需要拿回来
# 最后新建数据文件夹把图像复制过去，然后另外建一个文件夹把同名的json保存
output_root_dir = '../all_release_data/image_data'
meta_dir = os.path.join(output_root_dir, 'meta')
image_dir = os.path.join(output_root_dir, 'image')
os.makedirs(meta_dir, exist_ok=True)
os.makedirs(image_dir, exist_ok=True)
input_image_dir = '../data_project/HRSC2016/FullDataSet/AllImages'
input_annotaton_dir = '../data_project/HRSC2016/FullDataSet/Annotations'
for oj in hrsc_ais_json:
    img_id = oj['img_id']
    input_image_path = os.path.join(input_image_dir, img_id + '.bmp')
    input_annotation_path = os.path.join(input_annotaton_dir, img_id + '.xml')
    with open(input_annotation_path, 'r') as f:
        xml_str = f.read()
        xml_dict = xmltodict.parse(xml_str)
        # print(xml_dict)
        # print(xml_dict['HRSC_Image']['Img_SizeWidth'], xml_dict['HRSC_Image']['Img_SizeHeight'])
        objs = xml_dict['HRSC_Image']['HRSC_Objects']['HRSC_Object']
        if not isinstance(objs, list):
            objs = [objs]
        for obj in objs:
            # if isinstance(obj, str):
            #     print(raw_file_path, obj, xml_dict['HRSC_Image']['HRSC_Objects']['HRSC_Object'])
            class_id = obj['Class_ID']
            box = [obj['box_xmin'], obj['box_xmax'], obj['box_ymin'], obj['box_ymax']]
            # center_x = (int(obj['box_xmin']) + int(obj['box_xmax'])) / 2
            # center_y = (int(obj['box_ymin']) + int(obj['box_ymax'])) / 2
            center_x = float(obj['mbox_cx'])
            center_y = float(obj['mbox_cy'])
            # print('obj', obj['Class_ID'], center_x, center_y)
            # 把信息补进去
            for new_obj in oj['objects']:
                if new_obj['class_id'] == class_id and new_obj['center_x'] == center_x and new_obj['center_y'] == center_y:
                    new_obj['box'] = box
                    new_obj['class_id'] = img_label_ais_align[class_id]
                    break
    # 在这把class_id == -1的删掉, 因为这些图里没有
    oj['objects'] = [new_obj for new_obj in oj['objects'] if new_obj['class_id'][0] == '1']
    print(oj)
    # 保存到meta
    meta_path = os.path.join(meta_dir, img_id + '.json')
    with open(meta_path, 'w') as f:
        json.dump(oj, f, indent=4)
    # 复制到image
    image_path = os.path.join(image_dir, img_id + '.bmp')
    shutil.copy(input_image_path, image_path)
