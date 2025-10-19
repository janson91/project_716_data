import sys
import os
import pandas as pd
import matplotlib.pyplot as plt
from collections import defaultdict
from itertools import cycle
import random
import numpy as np
import math
from geographiclib.geodesic import Geodesic
import os
from tqdm import tqdm
from scipy.stats import linregress
from joblib import Parallel, delayed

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

# 每一段都可以拆出来至少两个关联航迹，两个中断航迹。
# 两个中断航迹时间没有重叠但是首尾间隔不超过100s，每段航迹大于2min（代表多少个点？）
#DONE：统计点的大概范围:100-300比较多，也有700的， 时间的大概范围3000s是中位数，单独的7000s的也比较多，因为原始7000s的占一半
# 两个关联航迹时间大部分都是重叠（重叠时间大于2min）
# 先用一套差值参数（点的个数），加上是否平移生成几段航迹，然后这几段用拆分的方式拆成中断，同时各自是关联。
# 时间前后随机剪裁
# 整体平移路径（一般一个不平移，一个平移）最准的没有平移的点最多，平移越多点越少
# 每个点加噪（加噪边界范围？
#DONE: 统计点的加噪边界，距离自己随便定一个。目前是0.02的便宜和0.003/2的最大误差
# 计算速度和航向
# 增加高度差变化, 所以输入的raw_track是一个二维数组，每个元素是一个四元组，分别是时间，经度，纬度，高度
# 检测时间差范围，看尽量1s~5s内的时间差
def gen_one(raw_track, max_source=3, offset_base=0.01, offset_max=0.03, sigma_base=0.001, sigma_max=0.002, multiple_max=10):
    point_range = [20, 700]
    dur_range = [120, 7000]
    if len(raw_track) < 20:
        return [], [], []
    ts, te = raw_track[0][0], raw_track[-1][0]
    if te - ts < dur_range[0]:
        return [], [], []
    try:
        k, intercept, r_value, p_value, std_err = linregress(list(zip(*raw_track))[1], list(zip(*raw_track))[2])
        # print('k', k)
        dx = k / (k ** 2 + 1) ** 0.5
        dy = -1 / (k ** 2 + 1) ** 0.5
    except:
        dx = 1
        dy = 0
    tracks = []
    # 倍数积累系数
    for i in range(max_source):
        _offset = min(i * offset_base, offset_max) + 0.001
        offset = random.uniform(max(0, _offset - offset_base), min(_offset, offset_max))
        offset = offset * (int(random.random() > 0.5) - 0.5) * 2
        # print(offset, dx, dy)
        _sigma = (sigma_max - sigma_base) / max_source
        sigma = sigma_base + random.uniform(max(0, i * _sigma), min((i + 1) * _sigma, sigma_max)) - _sigma / 2
        # print(sigma)
        _multiple = max(1.5, multiple_max / (2 ** i))
        count = int(random.uniform(max(1.5, _multiple / 2), _multiple) * len(raw_track))
        # 如果时间差太大或者太小，就按倍数来变化
        _multiple_base = 1 if (te - ts) / count > 10 else -1 if (te - ts) / count < 0.3 else 0
        while (te - ts) / count > 10:
            print('!!!!! 时间差太大', (te - ts) / count)
            count *= 2
        while (te - ts) / count < 0.3:
            print('!!!!! 时间差太小', (te - ts) / count)
            count = int(count / 2)
        count *= 2 ** (_multiple_base * i)
        count = int(count)
        print('count', count)
        # print(offset, dx, dy, sigma, count, _multiple, len(raw_track))

        one_track = []
        # ts, te = max(0, ts + random.uniform(-20, 0)), te + random.uniform(0, 20)
        times = np.linspace(ts, te, count)
        j, k = 0, 0
        while j <  len(times) and k + 1 < len(raw_track):
            if times[j] > raw_track[k][0] and k + 1 < len(raw_track):
                k += 1
                continue
            t = times[j] + random.random() * min(1, (te - ts) / count / 4)
            t1, x1, y1, h1 = raw_track[max(k - 1, 0)]
            t2, x2, y2, h2 = raw_track[k]
            # _dis = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5
            if t2 - t1 > 1:
                x = x1 + (t - t1) / (t2 - t1) * (x2 - x1)
                y = y1 + (t - t1) / (t2 - t1) * (y2 - y1)
                h = h1 + (t - t1) / (t2 - t1) * (h2 - h1)
            else:
                x, y, h = x1, y1, h1
            # x = x + offset * min(1, max(-1, (y2 - y1) / _dis))
            # y = y - offset * min(1, max(-1, (x2 - x1) / _dis))
            x = x + offset * dx
            y = y + offset * dy
            x = random.gauss(x, sigma)
            y = random.gauss(y, sigma)
            h = random.gauss(h, sigma)
            one_track.append([t, x, y, h])
            j += 1
        tracks.append(one_track)
    # random.shuffle(tracks)
    # 找到可分割点的范围，在其中截取作为zd的数据，剩下的片段判断gl关系（重叠时间大于2min）
    split_tracks =[]
    se_time = []
    zd, gl = [], []
    for track in tracks:
        # 有一定概率不分割
        print('track meta', len(track), track[0][0], track[-1][0])
        if random.random() < 0.1 or track[-1][0] - track[0][0] <= 360:
            split_tracks.append(track)
            se_time.append([track[0][0], track[-1][0]])
            zd.append([len(split_tracks) - 1])
            continue
        ts, te = track[0][0], track[-1][0]
        ts, te = ts + 120, te - 240
        i = 0
        while i < len(track) and track[i][0] < ts:
            i += 1
        j = i
        while j < len(track) and track[j][0] < te:
            j += 1
        j -= 1
        if i < j:
            id_s = random.randint(i, j)
            id_e = id_s
            while id_e < len(track) - 20 and track[id_e][0] - track[id_s][0] <= 1200: # 中断不大于1000
                id_e += 1
            if id_s + 5 < id_e - 1:
                id_e = random.randint(id_s + 5, id_e - 1)
            zdid0, zdid1 = -1, -1
            if random.random() < 1.95:
                split_tracks.append(track[:id_s])
                se_time.append([track[0][0], track[id_s-1][0]])
                zdid0 = len(split_tracks) - 1
            if random.random() < 1.95:
                split_tracks.append(track[id_e:])
                se_time.append([track[id_e][0], track[-1][0]])
                zdid1 = len(split_tracks) - 1
            # print(len(track), id_e, id_s, track[id_e], track[id_s], zdid0, zdid1)
            if zdid0 > -1 and zdid1 > -1:
                zd.append([zdid0, zdid1])
    for i in range(len(se_time)):
        for j in range(i + 1, len(se_time)):
            ts1, te1 = se_time[i]
            ts2, te2 = se_time[j]
            if (ts1 <= ts2 and te1 - ts2 >= 120) or (ts2 < ts1 and te2 - ts1 >= 120):
                gl.append([i, j])
    print('zd', zd, 'gl', gl)
    return zd, gl, split_tracks


def gen_one_data(raw_data_path, real_data_path, relav_data_path, output_data_path):
    raw_data = pd.read_csv(raw_data_path, dtype={'MMSI': np.str_})
    # 把raw_data_path中的MMSI列改到第一列, 且加上'-0'，保存到文件real_data_path
    real_data = raw_data[['MMSI', 'time', 'lat', 'lon', 'altitude']]
    real_data['MMSI'] = real_data['MMSI'] + '-0'
    real_data.to_csv(real_data_path, index=False)

    raw_data_dict = defaultdict(list)
    for index, row in raw_data.iterrows():
        mmsi, time, lat, lon, altitude = row['MMSI'], round(row['time'],1), row['lat'], row['lon'], row['altitude']
        raw_data_dict[mmsi].append((time, lat, lon, altitude))
    # print(len(raw_data_dict))
    mmsis, zds, all_res_tracks = [], [], []
    for i, k in enumerate(raw_data_dict):
        # if i != 7 and i != 6: continue
        tone = raw_data_dict[k]
        zd, gl, res_tracks = gen_one(tone)
        all_res_tracks.append(res_tracks)
        zds.append(zd)
        mmsis.append(k)
        # print('res', zd, gl, len(res_tracks))
    # 关联表, 中断的source一样，每个source在所有的track上，batch自增，mmsi最后一位在单个track里自增
    #t_s,t_e,mmsi,source,batch
    output_tracks_meta = []
    output_tracks_dict = {}
    source_batch_dict = {}
    for mmsiid, zd in enumerate(zds):
        source = 9001
        for _zd in zd:
            for i, zdid in enumerate(_zd):
                batch = source_batch_dict.get(source, 0)
                ts, te = all_res_tracks[mmsiid][zdid][0][0], all_res_tracks[mmsiid][zdid][-1][0],  
                print('track meta', zdid, ts, te, mmsis[mmsiid] + f'-{mmsis[mmsiid][4:6]}{i}', source, batch)
                output_tracks_meta.append([zdid, ts, te, mmsis[mmsiid] + f'-{mmsis[mmsiid][4:6]}{i}', source, batch])
                output_tracks_dict[f'{source}-{batch}'] = all_res_tracks[mmsiid][zdid]
                source_batch_dict[source] = batch + 1
            source += 1
    print(mmsis, output_tracks_meta)
    output_tracks_meta = sorted(output_tracks_meta, key=lambda x:x[1])
    relav_columns = 't_s,t_e,mmsi,source,batch'.split(',')
    relav_data = pd.DataFrame([_[1:] for _ in output_tracks_meta], columns=relav_columns)
    relav_data.to_csv(relav_data_path, index=False)

    measure_columns = 'batch,source,time,lon,lat,alt,vel,cou'.split(',')
    output_tracks = []
    for sb in output_tracks_dict:
        source, batch = sb.split('-')
        track = output_tracks_dict[sb]
        for i in range(len(track) - 1):
            t, x, y, h = track[i]
            t1, x1, y1, h1 = track[i+1]
            vel, cou = cal_vel_cou(t, t1, x, x1, y, y1)
            output_tracks.append([int(batch), int(source), t, x, y, h, vel, cou])
    output_tracks = sorted(output_tracks, key=lambda x:x[2])[::5]
    tracks_data = pd.DataFrame(output_tracks, columns=measure_columns)
    tracks_data.to_csv(output_data_path, index=False)
    print(f'{output_data_path} done')


if __name__ == '__main__':
    # start_id = sys.argv[1]
    # end_id = sys.argv[1]
    all_file = [_.split('.')[0] for _ in os.listdir('AIS_data_align/真实场景')]
    start_id, end_id = 0, len(all_file)
    new_relav_dir = f'AIS_data_align_new/corr/'
    new_measure_dir = f'AIS_data_align_new/measure/'   
    new_real_dir = f'AIS_data_align_new/real/'
    os.makedirs(new_relav_dir, exist_ok=True)
    os.makedirs(new_measure_dir, exist_ok=True)
    os.makedirs(new_real_dir, exist_ok=True)
    args_list = []
    for file_index in range(start_id, end_id):
        file_name = all_file[file_index]
        # file_name = '100000008'
        raw_data_path = f'AIS_data_align/真实场景/{file_name}.csv'
        new_real_path = os.path.join(new_real_dir, f'scene-{file_name}.csv')
        new_relav_path = os.path.join(new_relav_dir, f'scene-{file_name}.csv')
        new_measure_path = os.path.join(new_measure_dir, f'scene-{file_name}.csv')
        args_list.append([raw_data_path, new_real_path, new_relav_path, new_measure_path])
        # break
    Parallel(n_jobs=50)(delayed(gen_one_data)(rdp, nrealp, nrp, nmp) for rdp, nrealp, nrp, nmp in args_list)
