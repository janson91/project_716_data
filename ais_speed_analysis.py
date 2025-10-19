# 分析一下AIS_train文件夹下每个类别文件夹下，去除0后的最大速度和平均速度
# 需要先读每个文件的sog列，然后去除0，再计算最大速度和平均速度
import os
import pandas as pd
import matplotlib.pyplot as plt

# 定义文件夹路径
folder_path = 'AIS_train'

def analysis_one_dir(folder_path):
    # 定义一个空的DataFrame来存储结果
    result_df = pd.DataFrame(columns=['类别', '最大速度', '平均速度'])

    # 遍历文件夹下的所有子文件夹
    for subfolder in os.listdir(folder_path):
        # 构建子文件夹的路径
        subfolder_path = os.path.join(folder_path, subfolder)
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
                    # 提取sog列
                    sog = df['sog']
                    # # 去除0
                    sog = sog[sog != 1023]
                    # 如果列中有0，就不统计当前文件
                    if 0 in sog.values:
                        continue
                    # 计算最大速度和平均速度
                    max_speed = sog.max()
                    avg_speed = sog.mean()
                    # 把结果添加到DataFrame中
                    result_df = result_df.append({'类别': subfolder, '最大速度': max_speed, '平均速度': avg_speed}, ignore_index=True)

    # 打印结果，结果写到文件
    print(result_df)
    result_df.to_csv('AIS_speed_analysis.csv', index=False)

    # 对结果进行分组统计，得到每个类别的最大速度、平均速度和这个类别的个数
    grouped_df = result_df.groupby('类别').agg({'最大速度': 'max', '平均速度': 'mean', '类别': 'count'})
    print(grouped_df)
# {2:1, 3:2, 4:3, 5:4, 6:5, 13:6, 17:7, 7:8, 10:9, 12:10, 1:11},其他是12
# 伯克级驱逐舰
# 尼米茨航母 
# 佩里级护卫舰
# 格拉瓦两栖攻击舰
# 替康海螺级巡洋舰
# 货船
# 气垫船
# 大黄蜂战斗机
# “鹰眼”2000预警机
# “海鹰”反潜直升机

# 类别  max   mean
# 1    326   86.580241  193 #   其他船
# 2    368  101.988697  364 #   伯克级驱逐舰 
# 3    329  157.198785  169 #   尼米茨航母 
# 4    329  107.534281  177 #  佩里级护卫舰 100000009
# 5    329  146.544243  111 #  格拉瓦两栖攻击舰 100000016
# 6    348  142.249341  208 #  替康海螺级巡洋舰 100000011
# 7    177   96.919964   48 #  * 27 大黄蜂战斗机
# 8    144   77.578063   24
# 9    230  118.478339   36
# 10   154  109.693579   91 #   * 16 “鹰眼”2000预警机
# 11   238   88.638060    9
# 12   152   60.128024  116 #   *8 “海鹰”反潜直升机
# 13   210  102.613891  142 #   货船
# 14   248  111.706312   31
# 15   125   85.150835   11
# 16   125   88.171725   17
# 17   154  111.096411   42 #  *4 气垫船
# 18   104   99.312500    4
# 需要的类别有：如果有两个速度，前面那个可能是最大航速
# 尼米茨航母 30节 航程无限       
# 格拉瓦两栖攻击舰 24节/20节
# 伯克级驱逐舰 32节/20节
# 提康海逻辑巡洋舰 32.5/30/20
# 佩里级护卫舰 30/20
# 货船（集装箱货船、运输汽车船、货船）20/15
# 气垫船 60/40
# 大黄蜂战斗机 624千米每小时", "最大航程" : "1030千米     337节  960km,480节
# “鹰眼”2000预警机 626千米每小时", "最大航程" : "2854千米"     338节 480km,240节
#  “海鹰”反潜直升机  "最大飞行速度" : "233千米每小时", "最大航程" : "272千米",  120节



# 1    326   86.580241
# 2    368  101.988697
# 3    329  157.198785
# 4   1023  108.011161 329  107.534281
# 5    329  146.544243
# 6    348  142.249341
# 7   1023   98.489875 177   96.919964
# 8    144   77.578063
# 9    230  118.478339
# 10   154  109.693579
# 11   238   88.638060
# 12   152   60.128024
# 13   210  102.613891
# 14   248  111.706312
# 15   125   85.150835
# 16   125   88.171725
# 17   154  111.096411
# 18   104   99.312500

# 按类别，分析最大速度和平均速度的分布
# 并且把所有类别的最大速度和平均速度的分布用不同的颜色表示，用一张图来表示，保存成结果
# 需要把类别编号画在图中，便于对应
# 图的尺寸要大一点
def draw_speed_distribution(grouped_df, result_df):
    plt.figure(figsize=(30, 18))
    # 解决中文乱码问题
    plt.rcParams['font.sans-serif'] = ['Arial Unicode MS']  # 中文字体设置为黑体
    # 解决负号显示问题
    plt.rcParams['axes.unicode_minus'] = False
    for category in grouped_df.index:
        print(f'类别: {category}')
        print(f'最大速度分布: {result_df[result_df["类别"] == category]["最大速度"].describe()}')
        print(f'平均速度分布: {result_df[result_df["类别"] == category]["平均速度"].describe()}')
        # 绘制最大速度和平均速度的直方图
        plt.hist(result_df[result_df["类别"] == category]["最大速度"], bins=20, alpha=0.5, label=f'最大速度_{category}')
        plt.hist(result_df[result_df["类别"] == category]["平均速度"], bins=20, alpha=0.5, label=f'平均速度_{category}')
    plt.legend()
    plt.title(f'所有类别最大速度和平均速度的分布')
    plt.savefig(f'所有类别最大速度和平均速度的分布.png')
    plt.close()

# 分析速度，不过是要靠lon，lat和time列来计算速度列，然后再分析
def analysis_speed(df):
    # 计算时间差
    df['时间差'] = df['time'] - df['time'].shift()
    # 计算距离差
    df['距离差'] = ((df['lon'] - df['lon'].shift())**2 + (df['lat'] - df['lat'].shift())**2)**0.5 * 111.3 # 估算
    # 计算速度
    df['速度'] = df['距离差'] / df['时间差'] * 3600 / 1.852 * 10
    return df

def analysis_one_dir_speed(folder_path):
    # 定义一个空的DataFrame来存储结果
    result_df = pd.DataFrame(columns=['类别', '最大速度', '平均速度', '核算最大速度', '核算平均速度'])

    # 遍历文件夹下的所有子文件夹
    for subfolder in os.listdir(folder_path):
        # 构建子文件夹的路径
        subfolder_path = os.path.join(folder_path, subfolder)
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
                    # 提取sog列
                    sog = df['sog']
                    # # 去除0
                    sog = sog[sog != 1023]
                    # 如果列中有0，就不统计当前文件
                    if 0 in sog.values:
                        continue
                    # 计算最大速度和平均速度
                    max_speed = sog.max()
                    avg_speed = sog.mean()
                    # 核算最大速度和平均速度
                    df = analysis_speed(df)
                    max_speed_cal = df['速度'].max()
                    avg_speed_cal = df['速度'].mean()
                    # 把结果添加到DataFrame中
                    result_df = result_df.append({'类别': int(subfolder), '最大速度': max_speed, '平均速度': avg_speed, '核算最大速度': max_speed_cal, '核算平均速度': avg_speed_cal}, ignore_index=True)

    # 打印结果，结果写到文件
    print(result_df)
    # result_df.to_csv('AIS_speed_analysis.csv', index=False)

    # 对结果进行分组统计，得到每个类别的最大速度、平均速度和这个类别的个数
    grouped_df = result_df.groupby('类别').agg({'最大速度': 'max', '平均速度': 'mean', '核算最大速度': 'max', '核算平均速度': 'mean', '类别': 'count'})
    # 重命名列
    grouped_df = grouped_df.rename(columns={'最大速度': '最大速度', '平均速度': '平均速度', '核算最大速度': '核算最大速度', '核算平均速度': '核算平均速度', '类别': '类别个数'})
    print(grouped_df)

# 分析经纬度，统计每个类别的lon最大差，lat的最大差
def analysis_lon_lat(df):
    # 计算lon最大差
    lon_max_diff = df['lon'].max() - df['lon'].min()
    # 计算lat最大差
    lat_max_diff = df['lat'].max() - df['lat'].min()
    return lon_max_diff, lat_max_diff  

def analysis_one_dir_lon_lat(folder_path):
    # 定义一个空的DataFrame来存储结果
    result_df = pd.DataFrame(columns=['类别', 'lon最大差', 'lat最大差'])
    # 遍历文件夹下的所有子文件夹
    for subfolder in os.listdir(folder_path):
        # 构建子文件夹的路径
        subfolder_path = os.path.join(folder_path, subfolder)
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
                    # 分析经纬度
                    lon_max_diff, lat_max_diff = analysis_lon_lat(df)
                    # 把结果添加到DataFrame中
                    result_df = result_df.append({'类别': int(subfolder), 'lon最大差': lon_max_diff, 'lat最大差': lat_max_diff}, ignore_index=True)
    # 统计每个类别差的最大值和均值
    # grouped_df = result_df.groupby('类别').agg({'lon最大差': 'max', 'lat最大差': 'max', 'lon最大差': 'mean', 'lat最大差': 'mean', '类别': 'count'})
    grouped_df = result_df.groupby('类别').agg({'lon最大差': 'max', 'lat最大差': 'max', '类别': 'count'})
    # 重命名列
    # grouped_df = grouped_df.rename(columns={'lon最大差': 'lon最大差', 'lat最大差': 'lat最大差', 'lon最大差': 'lon最大差均值', 'lat最大差': 'lat最大差均值'})
    print(grouped_df)
    # 计算每个类别lon小于1且lat小于1的个数
    grouped_df['lonlat小于1的个数'] = result_df[(result_df['lon最大差'] < 1) & (result_df['lat最大差'] < 1)].groupby('类别').size()
    #grouped_df['lat小于1的个数'] = result_df[result_df['lat最大差'] < 1].groupby('类别').size()
    print(grouped_df)
    # 计算每个类别lon小于1且lat小于1的占比


if __name__ == '__main__':
    folder_path = 'AIS_train'
    folder_path = 'AIS_data/data'
    # analysis_one_dir_speed(folder_path)
    # 重新计算一下速度，来做一下筛选
    # 筛选一下经纬度离谱的（一个意思
    analysis_one_dir_lon_lat(folder_path)