import os
import pandas as pd
import pickle
import random
from geographiclib.geodesic import Geodesic
import math
from tqdm import tqdm


def cal_vel_cou(t0, t1, x0, x1, y0, y1):
    res = Geodesic.WGS84.Inverse(x0, y0, x1, y1)
    # print(res)
    bearing = res['azi1']
    if math.isnan(bearing):
        bearing = -1
    vol = -1
    if t1 - t0 > 0.0001 and not math.isnan(res['s12']):
        vol = res['s12'] / (t1 - t0) / 0.5144444
    return vol, bearing

# 读所有真实航迹，制作mmsi对应类别的字典
mmsi_root_dir = 'AIS_data_align_new/corr'
mmsi_class_dict = {}
for filename in os.listdir(mmsi_root_dir):
    file_path = os.path.join(mmsi_root_dir, filename)
    df = pd.read_csv(file_path)
    for mmsi in df['mmsi'].unique():
        mmsi, c = mmsi.split('-')
        mmsi_class_dict[mmsi] = c[:-1]
# 读取所初始航迹
all_tracks = []
all_ys = []
all_durs = []
track_root_dir = 'merge_result_3090/merge_result'
for filename in os.listdir(track_root_dir):
    file_path = os.path.join(track_root_dir, filename)
    with open(file_path, 'rb') as f:
        output_y, output_pred, mmsis, durs = pickle.load(f)
        all_tracks.extend(output_pred)
        ys = [(mmsi_class_dict[_], durs[i]) for i, _ in enumerate(mmsis)]
        all_ys.extend(ys)

#划分数据集，并制作数据集
from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(all_tracks, all_ys, test_size=0.2, random_state=42)
print(f'train size: {len(X_train)}, test size: {len(X_test)}')

def aug_data(X, Y, segment_len = 101):
    data_x, data_y = [], []
    for track, yd in tqdm(zip(X, Y)):
        y, dur = yd
        segments = []
        sample_num = min(5, len(track)//segment_len)
        if sample_num == 0:
            segments.append(track)
        else:
            for i in range(sample_num):
                start_id = random.randint(0, len(track)-segment_len)
                segment = track[start_id:start_id+segment_len]
                segments.append(segment)
        # 补全时间、sog、cog
        xs = []
        for segment in segments:
            times = [_ * dur / (len(segment) - 1) for _ in range(len(segment))]
            one_x = []
            for i in range(1, len(segment)):
                _sog, _cog = cal_vel_cou(times[i-1], times[i], segment[i-1][0], segment[i][0], segment[i-1][1], segment[i][1])
                one_x.append([times[i], segment[i][0], segment[i][1], _sog, _cog])
            xs.append(one_x)

        data_x.extend(xs)
        data_y.extend([y]*len(xs))
    return data_x, data_y

# 把数据保存到文件夹
segment_len = 101
data_dir = f'merge_result_ais_train_seg{segment_len}'
os.makedirs(os.path.join(data_dir, 'data'), exist_ok=True)
# 对于每一条航迹，保存成一个csv，存到data文件夹中, 表头为 time,lon,lat,sog,cog
train_paths = []
data_x, train_y = aug_data(X_train, y_train, segment_len=segment_len)
print(f'after aug, train size: {len(data_x)}, {len(train_y)}')

for i, x in enumerate(data_x):
    file_path = os.path.join('data', f'{train_y[i]}_{str(i).zfill(5)}.csv')
    train_paths.append(file_path)
    df = pd.DataFrame(x, columns=['time', 'lon', 'lat', 'sog', 'cog'])
    df.to_csv(os.path.join(data_dir, file_path), index=False)
# 保存标签信息，分为train和test两个文件夹，表头为 id,relative_path,label
ids = [f'id_{str(i).zfill(5)}' for i in range(len(data_x))]
train_df = pd.DataFrame({'id': ids, 'relative_path': train_paths, 'label': train_y})
train_df.to_csv(os.path.join(data_dir, 'train.csv'), index=False)

test_paths = []
data_x, test_y = aug_data(X_test, y_test, segment_len)
for i, x in enumerate(data_x):
    file_path = os.path.join('data', f'{test_y[i]}_{str(i).zfill(5)}.csv')
    test_paths.append(file_path)
    df = pd.DataFrame(x, columns=['time', 'lon', 'lat', 'sog', 'cog'])
    df.to_csv(os.path.join(data_dir, file_path), index=False)
# 保存标签信息，分为train和test两个文件夹，表头为 id,relative_path,label
ids = [f'id_{str(i).zfill(5)}' for i in range(len(data_x))]
test_df = pd.DataFrame({'id': ids, 'relative_path': test_paths, 'label': test_y})
test_df.to_csv(os.path.join(data_dir, 'test.csv'), index=False)


