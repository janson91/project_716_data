# 分析一下AIS_train文件夹下每个类别文件夹下，每个文件的经纬度范围
# 需要先读每个文件的lon，lat列，然后计算最大经度和最小经度，最大纬度和最小纬度
# 然后计算每个文件的经纬度范围，就是最大经度和最小经度的差值，最大纬度和最小纬度的差值
# 每个文件得到一个经纬度范围，然后计算所有文件的经纬度范围的平均值和最大值
import os
import pandas as pd

# 定义文件夹路径
folder_path = 'AIS_train'

# 定义一个空的DataFrame来存储结果
result_df = pd.DataFrame(columns=['类别', '最大经度差(公里)', '平均经度差(公里)', '最大纬度差(公里)', '平均纬度差(公里)'])

# 遍历文件夹下的所有子文件夹
for subfolder in os.listdir(folder_path):
    # 构建子文件夹的路径
    subfolder_path = os.path.join(folder_path, subfolder)
    # 检查是否是文件夹
    if os.path.isdir(subfolder_path):
        # 遍历子文件夹下的所有文件
        # 定义一个空的列表来存储每个文件的经纬度范围
        lon_range_list = []
        lat_range_list = []
        for file_name in os.listdir(subfolder_path):
            # 构建文件的路径
            file_path = os.path.join(subfolder_path, file_name)
            # 检查是否是文件
            if os.path.isfile(file_path):
                # 读取文件
                df = pd.read_csv(file_path)
                # 如果有速度为0的情况，就不统计当前文件
                if 0 in df['sog'].values:
                    continue
                # 提取经纬度
                lon = df['lon']
                lat = df['lat']
                # 计算最大经度和最小经度
                max_lon = lon.max()
                min_lon = lon.min()
                # 计算最大纬度和最小纬度
                max_lat = lat.max()
                min_lat = lat.min()
                # 计算经纬度范围
                lon_range = max_lon - min_lon
                lat_range = max_lat - min_lat
                # 把每个文件的经纬度范围添加到列表中
                lon_range_list.append(lon_range)
                lat_range_list.append(lat_range)
        # 计算所有文件的经纬度范围的平均值和最大值
        lon_range_avg = sum(lon_range_list) / len(lon_range_list)
        lon_range_max = max(lon_range_list)
        lat_range_avg = sum(lat_range_list) / len(lat_range_list)
        lat_range_max = max(lat_range_list)
        # 把经纬度差转化成公里
        lon_range_max = lon_range_max * 111
        lat_range_max = lat_range_max * 111
        lon_range_avg = lon_range_avg * 111
        lat_range_avg = lat_range_avg * 111
        # 把结果添加到DataFrame中
        result_df = result_df.append({'类别': subfolder, '最大经度差(公里)': lon_range_max, '平均经度差(公里)': lon_range_avg, '最大纬度差(公里)': lat_range_max, '平均纬度差(公里)': lat_range_avg}, ignore_index=True)
# df 结果按照类别做个排序，类别从字符串转成数字后排序
result_df = result_df.sort_values(by=['类别'], key=lambda x: x.astype(int))

"""
类别   最大经度差(公里)   平均经度差(公里)   最大纬度差(公里)   平均纬度差(公里)
7    1  603.221508   29.777020  207.090147   16.419903
14   2  556.827615   53.144436  355.634898   23.028425
12   3  508.162551   67.226384  493.948557   39.765502
10   4  749.675241   70.593365  618.478347   56.330599
16   5  370.251822   31.748240  299.945199   31.324522
5    6  508.162551   75.074255  548.712960   45.329510
3    7  533.606193   74.899875  478.897068   59.444679
9    8   65.769276   22.423744   27.406233   13.919377
1    9  106.542240   43.148907  113.371626   36.585267
8   10  243.344301   51.968473  512.050437   79.025860
2   11  451.706175  116.104902  608.991954  138.497524
13  12  251.621571   15.211407   98.861817    8.368961
15  13  466.366500   69.640574  416.140887   45.072258
17  14  233.768109   72.571102  211.441347   66.592173
11  15   73.488993   36.880184   47.423862   23.995617
4   16  407.192844   88.972305  280.039347   48.942100
6   17  186.757500   53.478167  138.417222   33.168996
0   18   70.943763   53.761435    9.366291    5.790121
"""

# 打印结果
print(result_df)
# 把结果保存到csv文件中
result_df.to_csv('AIS_train_经纬度范围.csv', index=False)


# 下面是打算统计一下另一个路径下的所有文件的一个经纬度的平均、最大、最小的范围
# 定义文件夹路径
folder_path = '/Users/4paradigm/Desktop/2022年工作/语音/金海豚/训练集/航迹信息表'
# 定义一个空的DataFrame来存储结果，对于文件夹下的每个文件，记录精度差、纬度差，最后再对所有的文件的精度差、纬度差做一个统计分布的分析
result_df = pd.DataFrame(columns=['类别', '精度差(公里)', '纬度差(公里)'])
# 遍历文件夹下的所有文件
for file_name in os.listdir(folder_path):
    # 构建文件的路径
    file_path = os.path.join(folder_path, file_name)
    # 检查是否是文件
    if os.path.isfile(file_path):
        # 读取文件
        df = pd.read_csv(file_path)
        # 提取经纬度
        lon = df['lon']
        lat = df['lat']
        # 计算最大经度和最小经度
        max_lon = lon.max()
        min_lon = lon.min()
        # 计算最大纬度和最小纬度
        max_lat = lat.max()
        min_lat = lat.min()
        # 计算经纬度范围
        lon_range = max_lon - min_lon
        lat_range = max_lat - min_lat
        # 把经纬度差转化成公里
        lon_range = lon_range * 111
        lat_range = lat_range * 111 
        # 把每个文件的经纬度范围添加到DataFrame中
        result_df = result_df.append({'类别': file_name, '精度差(公里)': lon_range, '纬度差(公里)': lat_range}, ignore_index=True)
# 打印结果
print(result_df)
# 把结果保存到csv文件中
result_df.to_csv('AIS_train_经纬度范围_2024场景.csv', index=False)
# 统计一下精度差、纬度差的分布
print(result_df.describe())

"""
        精度差(公里)      纬度差(公里)
count  5000.000000  5000.000000
mean    134.799488    97.895398
std     156.022687   122.175593
min       2.925738     2.231211
25%      39.179809    29.428320
50%      77.599379    59.246472
75%     171.456372   115.753769
max    2109.717171  1780.638579
"""

