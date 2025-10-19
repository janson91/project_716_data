# 将AIS_train中的每一个文件夹中的每一个csv文件，根据其中的经纬度画成二维图
# 并且保存在新的文件夹中
import os
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

# 经纬度是csv文件中的lon，lat两列
# 每个文件夹中的csv文件，都画成一个二维图，保存在新的文件夹中
# 新的文件夹的名字，就是原文件夹的名字
# 新的文件夹的路径，就是原文件夹的路径，但是在新的文件夹中
# 每个二维图的文件名，就是原csv文件的名字，但是后缀是png
# 每个二维图的大小，是1000*1000
# 每个二维图的标题，是原文件夹的名字
# 每个二维图的x轴，是经度
# 每个二维图的y轴，是纬度

# 转换单个文件
def convert_one(source_file_path, output_file_path):
    # 读取csv文件
    df = pd.read_csv(source_file_path)
    # 提取经纬度
    lon = df['lon']
    lat = df['lat']
    # 画二维图
    fig, ax = plt.subplots(figsize=(10, 10))
    ax.plot(lon, lat)
    # 设置标题
    ax.set_title(os.path.basename(os.path.dirname(source_file_path)))
    # 设置x轴和y轴的刻度格式
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x, pos: '{:.6f}'.format(x)))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda y, pos: '{:.6f}'.format(y)))
    # 保存二维图
    plt.savefig(output_file_path)
    # 关闭图
    plt.close(fig)

# 对每个文件进行转换
def convert_all(source_dir, output_dir):
    # 遍历源目录中的所有文件夹
    for folder_name in os.listdir(source_dir):
        print('folder name is: ', folder_name)
        if folder_name == '.DS_Store':
            continue
        # 构建源文件夹的路径
        source_folder_path = os.path.join(source_dir, folder_name)
        # 构建目标文件夹的路径
        output_folder_path = os.path.join(output_dir, folder_name)
        # 如果目标文件夹不存在，就创建它
        if not os.path.exists(output_folder_path):
            os.makedirs(output_folder_path)
        # 遍历源文件夹中的所有文件
        for file_name in os.listdir(source_folder_path):
            if folder_name == '.DS_Store':
                continue
            # 构建源文件的路径
            source_file_path = os.path.join(source_folder_path, file_name)
            # 构建目标文件的路径
            output_file_path = os.path.join(output_folder_path, file_name.replace('.csv', '.png'))
            # 调用转换函数
            convert_one(source_file_path, output_file_path)

if __name__ == '__main__':
    # 源目录
    source_dir = '/Users/4paradigm/Desktop/2025/bj/716/data_project/data/AIS_train'
    # 目标目录
    output_dir = '/Users/4paradigm/Desktop/2025/bj/716/data_project/data/AIS_train_png'
    # 调用转换函数
    convert_all(source_dir, output_dir)