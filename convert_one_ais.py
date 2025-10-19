# 把一个ais航迹迁移坐标，补齐海拔
import pandas as pd
import os
import random

def convert_ais_file(input_path, output_path, target_lat, target_lon, need_altitude=0):
    df = pd.read_csv(input_path)
    # 将时间从0开始
    df['time'] = df['time'] - df['time'].iloc[0]
    # 用第一个坐标和target_lat， target_lon的差做平移
    df['lat'] = df['lat'] - df['lat'].iloc[0] + target_lat
    df['lon'] = df['lon'] - df['lon'].iloc[0] + target_lon
    if need_altitude == 0:
        df['altitude'] = 0
    else:
        # 根据平均速度，补齐高度。
        # “大黄蜂”战斗机 最低几十米，最高15,000–16,000 米
        # “鹰眼”2000 预警机 通常巡航高度：7,000–9,000 米左右，实用升限在 9,000–10,600 米之间
        # “海鹰”反潜直升机 作战高度 几十米到几百米，大约 3,000–3,600 米（实用升限）
        alt_dict = {8: [1000, 16000], 9: [7000, 10000], 10:[100, 3000]} 
        # 15000,3000, 2000, 用则个差值除100做波动率的参考，每隔一个时间点随机进行一个变化，变化不超过边界
        alt_low, alt_high = alt_dict[need_altitude]
        alt_change = (alt_high - alt_low) / 100
        alt_start = random.randint(alt_low, alt_high)
        alt_list = [alt_start]
        for i in range(1, len(df)):
            tmp_change = [-1, 0, 1][random.randint(0, 2)] * alt_change
            alt_list.append(alt_list[-1] + tmp_change)
            if alt_list[-1] < alt_low:
                alt_list[-1] = alt_low
            if alt_list[-1] > alt_high:
                alt_list[-1] = alt_high
        df['altitude'] = alt_list
        
    df.to_csv(output_path, index=False)
 
if __name__ == '__main__':
    input_path = 'AIS_data/data/8/0.csv'
    output_path = 'conver_one_ais_test.csv'
    target_lat = 40.000000
    target_lon = 116.000000
    need_altitude = 8
    convert_ais_file(input_path, output_path, target_lat, target_lon, need_altitude)