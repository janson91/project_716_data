# 和ais_speed_analysis一样，统计每个类别，每个文件的timel列最后一位减第一位的差值的最大值、平均值、最小值
import pandas as pd
import os
import numpy as np

# 输入一个文件，计算文件中的时间范围
def cal_dur(input_file):
    # 读取文件
    df = pd.read_csv(input_file)
    # 计算时间范围
    max_time = df['time'].max()
    min_time = df['time'].min()
    # 计算时间间隔
    dur = max_time - min_time
    return dur

if __name__ == '__main__':
    root_dir = 'AIS_data/data'

    # 定义一个空的DataFrame来存储结果
    result_df = pd.DataFrame(columns=['类别', '时间间隔'])
    
    # 遍历文件夹下的所有子文件夹
    for subfolder in os.listdir(root_dir):
        # 构建子文件夹的路径
        subfolder_path = os.path.join(root_dir, subfolder)
        # 检查是否是文件夹
        if os.path.isdir(subfolder_path):
            # 遍历子文件夹下的所有文件
            for file_name in os.listdir(subfolder_path):
                # 构建文件的路径
                file_path = os.path.join(subfolder_path, file_name)
                # 检查是否是文件
                if os.path.isfile(file_path):
                    # 读取文件
                    df = pd.read_csv(file_path)
                    # 提取time列
                    time = df['time']
                    # 计算最大时间间隔和最小时间间隔
                    max_time = time.max()
                    min_time = time.min()
                    # 把结果添加到DataFrame中
                    result_df = result_df.append({'类别': subfolder, '时间间隔': max_time - min_time}, ignore_index=True)
    
    # 统计结果
    result_df_group = result_df.groupby('类别').agg({'时间间隔': ['max', 'mean', 'min']})
    print(result_df_group)
    #  类别        max          mean          min
    # 1   85842.000000  10712.373626   255.000000
    # 10   9647.250000    926.698276    28.875000
    # 11  85804.000000  11215.658031  1660.000000
    # 12  86118.000000  15833.265152   640.000000
    # 2   85515.000000  16579.236686   270.000000
    # 3   85276.000000  19371.880000  1764.000000
    # 4   58426.000000   8104.936937  1146.000000
    # 5   86321.000000  20932.394231   252.000000
    # 6   83948.000000  15313.929577   500.000000
    # 7    6623.000000   2208.982143  1186.000000
    # 8    3103.259259    758.556344    37.444444
    # 9    5241.187500   1095.882555    53.250000
    
    # 对于每一个类别，按时间间隔的值来做分桶，最终每一个类别画一个图，建一个文件夹保存
    from matplotlib import pyplot as plt
    output_dir = 'AIS_data_time_analysis'
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    # 处理result_df
    for category in result_df_group.index:
        # 提取时间间隔列
        time_interval = result_df
        # 获取当前类别的时间间隔数据
        time_interval = result_df[result_df['类别'] == category]['时间间隔']
    
        print(category, len(time_interval))
        # 做分桶
        bins = pd.cut(time_interval, bins=10)
        # 统计每个分桶的数量
        bin_counts = bins.value_counts().sort_index()
        # 画直方图
        bin_counts.plot(kind='bar')
        # 保存图片
        # 调整横坐标标签的旋转角度，使其横向显示
        plt.xticks(rotation=45, ha='right')
        # 调整子图布局，确保所有元素都能显示
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, f'{category}.png'))
        # 关闭图片
        plt.close()
    
    # 统计一下每一类别，时间间隔大于1800,3600,7200的数据各有多少, 格式化打印
    print('类别 总数 10min, 0.5h, 1h, 2h')
    for category in result_df_group.index:
        # 获取当前类别的时间间隔数据
        time_interval = result_df[result_df['类别'] == category]['时间间隔']
        # 统计大于1800,3600,7200的数据各有多少
        count_600 = len(time_interval[time_interval > 600])
        count_1800 = len(time_interval[time_interval > 1800])
        count_3600 = len(time_interval[time_interval > 3600])
        count_7200 = len(time_interval[time_interval > 7200])
        print(category, len(time_interval), count_600, count_1800, count_3600, count_7200)
    
    # 类别 总数 10min, 0.5h, 1h, 2h
    # 1 364 360 326 240 101
    # 10 116 41 13 8 2
    # 11 193 193 192 171 59
    # 12 132 132 131 128 68
    # 2 169 164 154 140 66
    # 3 175 175 174 169 124
    # 4 111 111 105 86 24
    # 5 208 202 191 176 95
    # 6 142 141 140 122 90
    # 7 42 42 17 8 0
    # 8 47 18 6 0 0
    # 9 91 39 21 7 0
    