# 读取esm_meta.csv文件，行数对应类别
import pandas as pd
import random
import os
from tqdm import tqdm
df = pd.read_csv('esm_meta.csv')
# 根绝这几个字段来进行生成：射频类型	射频参数（MHz）	重复间隔类型	重复间隔参数（µs）	脉宽类型	脉冲参数（µs）	扫描类型	扫描周期（s）
# 规则：分号划分之间是并列关系，/划分的也是并列关系，-划分的是范围
# 先将csv按规则转为列表
esm_meta = [] 
for i in range(len(df)):
    row = df.iloc[i]
    # 遍历每一列
    row_meta = []
    for j in range(len(row)):
        col_meta = []
        col = row[j]
        # 分号划分之间是并列关系
        if pd.isna(col):
            row_meta.append([])
            continue
        for _c in col.split(';'):
            if '/' in _c:
                col_meta.extend(_c.strip().split('/'))
            elif '-' in _c:
                col_meta.append(_c.strip().split('-'))
            else:
                col_meta.append(_c.strip())
        row_meta.append(col_meta)
    esm_meta.append(row_meta)
print(esm_meta)
# 每一个是一个类别，每个类别的每一个列随机选择多个，如果选择到范围，则在范围中随机选择一个，最后得到的值用逗号隔开
def select_one_class(class_id):
    class_meta = esm_meta[class_id]
    random_res = []
    for i, col_meta in enumerate(class_meta):
        random_one = []
        if i < 1 or i > 8:
            continue
        # 随机选择列表中的多项
        random_num = random.randint(1, len(col_meta))
        random_col = random.sample(col_meta, random_num)
        for _col in random_col:
            if isinstance(_col, list):
                # 从范围内选一个
                random_one.append(str(random.uniform(float(_col[0]), float(_col[1]))))
            else:
                random_one.append(str(_col))
        random_res.append(','.join(random_one))
    return random_res

def gen_release_esm(ais_guanlian_dir, output_dir='data_esm_dir'):
    # 读取ais的关联表，取出一个场景内的所有source==9001的行，每一个按照class_id sample 5次。
    # class_id是 mmsi号 - 后面的前两位
    # 对于每一个文件，单独生成一个新的文件，文件名是原文件名_esm.csv
    os.makedirs(output_dir, exist_ok=True)
    for filename in os.listdir(ais_guanlian_dir):
        sence_id = filename.split('-')[1]
        df = pd.read_csv(os.path.join(ais_guanlian_dir, filename))
        sence_meta = []
        meta_columns = '射频类型,射频参数,重复间隔类型,重复间隔参数,脉宽类型,脉冲参数,扫描类型,扫描周期'.split(',') + ['source_id', 'batch_id', 'class_id']
        for _id, row in df.iterrows():
            if row['source'] != 9001:
                continue
            batch_id, class_id = row['mmsi'].split('-')[1][-1:], row['mmsi'].split('-')[1][:2]
            class_id = int(class_id) - 1
            class_id = 10 if class_id >10 else class_id
            sample_one = select_one_class(class_id)
            one_meta = sample_one + ['9001', batch_id, class_id]
            sence_meta.append(one_meta)
        sence_meta_df = pd.DataFrame(sence_meta, columns=meta_columns)
        sence_meta_df.to_csv(os.path.join(output_dir, 'esm-' + sence_id), index=False)

def gen_release_esm2(ais_guanlian_dir, ais_measure_dir, output_dir='data_esm_dir_2'):
    # 先从关联表读取到类别，保存名字、source_batch,class_id
    # 读取ais的关联表，取出一个场景内的所有source==9001的行，每一个按照class_id
    # class_id是 mmsi号 - 后面的前两位
    # 再去找对应的measuredir的文件
    # 然后给measuredir的文件找到9001的source，对于每一行，根据batch和class_id sample一行，拼到一起
    # 对于每一个文件，单独生成一个新的文件，文件名是原文件名_esm.csv
    os.makedirs(output_dir, exist_ok=True)
    for filename in tqdm(os.listdir(ais_guanlian_dir)):
        # if '100000008' not in filename:
        #     continue
        relav_dict = {}
        sence_id = filename.split('-')[1]
        relav_df = pd.read_csv(os.path.join(ais_guanlian_dir, filename))
        sence_meta = []
        meta_columns = '射频类型,射频参数,重复间隔类型,重复间隔参数,脉宽类型,脉冲参数,扫描类型,扫描周期'.split(',')
        for _id, row in relav_df.iterrows():
            if row['source'] != 9001:
                continue
            batch_id, class_id = row['mmsi'].split('-')[1][-1:], row['mmsi'].split('-')[1][:2]
            batch_id = row['batch']
            class_id = int(class_id) - 1
            class_id = 10 if class_id >10 else class_id
            relav_dict[int(batch_id)] = class_id
        # print(relav_dict)
        measure_data = pd.read_csv(os.path.join(ais_measure_dir, '场景-' + sence_id))
        # 把筛选每一个source_id==9001，batch的行，然后将时间降采样到10~20s内
        all_esm = []
        for batch in relav_dict.keys():
            batch_data = measure_data[(measure_data['batch'] == batch) & (measure_data['source'] == 9001)]
            # print(batch_data)
            # 对batch_data的time列做一个升序排序
            batch_data = batch_data.sort_values(by=['time'])
            # 对time列做一个降采样，取0, 15, 30....的前后5s内的随机1个点
            interval = random.randint(10, 20)
            time_before = -10
            for _id, row in batch_data.iterrows():
                time = row['time']
                if time < time_before + interval:
                    continue
                interval = random.randint(10, 20)
                time_before = time
                class_id = relav_dict[batch]
                sample_one = select_one_class(class_id)
                one_esm = [time, '9001', batch, row['lat'], row['lon']] + sample_one + [class_id]
                all_esm.append(one_esm)
        all_esm_df = pd.DataFrame(all_esm, columns=['time', 'source_id', 'batch_id', 'lat', 'lon'] + meta_columns + ['class_id'])
        all_esm_df = all_esm_df.sort_values(by=['time'])
        all_esm_df.to_csv(os.path.join(output_dir, 'esm-' + sence_id), index=False)

if __name__ == '__main__':
    # for i in range(11):
    #     print(select_one_class(i))
    # exit()
    # 第一次esm数据
    ais_guanlian_dir = 'AIS_data_align/关联表'
    ais_measure_dir = 'AIS_data_align/量测场景'
    # gen_release_esm(ais_guanlian_dir)

    # 第二次esm数据，要做这样几件事儿
    # 读取一个场景数据，把其中的9001的拿出来，然后把时间做一个降采样，按10s~20s取一个点，然后把这一行匹配上一个esm的数据
    # 匹配上的esm数据，要和这一行的其他字段合并起来，生成一个新的行
    # 最后生成一个新的文件，文件名是原文件名_esm.csv
    gen_release_esm2(ais_guanlian_dir, ais_measure_dir)

