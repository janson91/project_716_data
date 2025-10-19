# 输入一个图片的路径，读对应的标注，可视化标注
import os
import cv2
import xmltodict
import numpy as np
import matplotlib.pyplot as plt

input_image_path = '../HRSC2016/FullDataSet/AllImages/100001064.bmp'
input_annotations_path = '../HRSC2016/FullDataSet/Annotations/100001064.xml'

# 读图片
img = cv2.imread(input_image_path)
# 读标注
with open(input_annotations_path, 'r') as f:
    xml_str = f.read()
    xml_dict = xmltodict.parse(xml_str)
    one_list['height_width'] = [int(xml_dict['HRSC_Image']['Img_SizeWidth']), int(xml_dict['HRSC_Image']['Img_SizeHeight'])]
    one_list['objects'] = []
    for obj in xml_dict['HRSC_Image']['HRSC_Objects']['HRSC_Object']:
        print(obj)
        center_x = (int(obj['box_xmin']) + int(obj['box_xmax'])) / 2
        center_y = (int(obj['box_ymin']) + int(obj['box_ymax'])) / 2
        print('obj', obj['Class_ID'], center_x, center_y)
        # 根据box画框
        cv2.rectangle(img, (int(obj['box_xmin']), int(obj['box_ymin'])), (int(obj['box_xmax']), int(obj['box_ymax'])), (0, 255, 0), 2)
        # 画框上写类别
        cv2.putText(img, obj['Class_ID'], (int(obj['box_xmin']), int(obj['box_ymin'])), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
        # 画框上写坐标
        cv2.putText(img, str(center_x) + ',' + str(center_y), (int(obj['box_xmin']), int(obj['box_ymin'])), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
# 显示在屏幕上    
plt.imshow(img)
plt.show()
