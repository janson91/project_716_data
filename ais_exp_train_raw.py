import os
import sys
from data.operator_ais_train.app import feature_sample_num
import pandas as pd
import numpy as np
from datetime import datetime
from ais_train import AISTrainer
from ais_feature import AISFeatureGenerator
# 使用AIS_data_split 和 AIS_data 训练模型
# 导入自定义模块
def create_workdir():
    # 创建工作目录
    current_time = datetime.now().strftime('%Y%m%d_%H%M%S')
    workdir = f'workdir_{current_time}'
    os.makedirs(workdir, exist_ok=True)
    
    # 创建子目录
    model_dir = os.path.join(workdir, 'model')
    feature_dir = os.path.join(workdir, 'feature')
    result_dir = os.path.join(workdir, 'result')
    
    for dir_path in [model_dir, feature_dir, result_dir]:
        os.makedirs(dir_path, exist_ok=True)
        
    return workdir, model_dir, feature_dir, result_dir

def main():
    # 创建工作目录
    workdir, model_dir, feature_dir, result_dir = create_workdir()
    
    # 读取训练数据
    train_ais_data = pd.read_csv('AIS_data_split/train.csv')

    params={}
    feature_sample_num = 10
    cls_to_label_mapper = {}
    label_to_cls_mapper = {}
    for i, y in enumerate(12):
        cls_to_label_mapper[i] = y
        label_to_cls_mapper[y] = i
    print(cls_to_label_mapper, label_to_cls_mapper)
    params['cls_to_label_mapper'] = cls_to_label_mapper
    params['label_to_cls_mapper'] = label_to_cls_mapper
    data_y = [label_to_cls_mapper[y] for y in data_y]
    paths = [os.path.join(dataset_root_dir, p) for p in paths]

    feature_name = 'ais_fea.csv'
    feature_save_path = os.path.join(model_save_dir, feature_name)
    model_save_path = os.path.join(model_save_dir, MODEL_DIR)
    os.makedirs(model_save_path, exist_ok=True)
    model_info_name = f'{MODEL_DIR}_info.pkl'
    model_info_save_path = os.path.join(model_save_dir, model_info_name)

    print(params)
    logging.info(f'start gen feature')
    gen_feature(paths, data_y, feature_save_path, feature_sample_num)

    logging.info(f'gen feature sucessfully, and start to train model')
    ais_train(feature_save_path, model_save_path, auto_param=auto_param, k_fold=k_fold, boost_round=boost_round)

    model = {
        "feature": feature_name,
        "model": MODEL_DIR,
        "params": params
    }

    with open(model_info_save_path, 'wb') as outfile:
        pickle.dump(model,outfile)

    logging.info(f'save model info to {model_info_save_path}, and save {k_fold} model to {model_save_path}')
    gen_feature(paths, data_y, feature_save_path, feature_sample_num)

    logging.info(f'gen feature sucessfully, and start to train model')
    ais_train(feature_save_path, model_save_path, auto_param=auto_param, k_fold=k_fold, boost_round=boost_round)
    
    # 特征工程
    feature_generator = AISFeatureGenerator()
    feature_data = feature_generator.process(
        train_ais_data,
        save_path=os.path.join(feature_dir, 'train_features.csv')
    )
    
    # 初始化训练器
    trainer = AISTrainer(
        model_save_dir=model_dir,
        feature_save_dir=feature_dir
    )
    
    # 训练模型
    model = trainer.train(
        feature_data,
        model_name='ais_model',
        save_model=True
    )
    
    # 测试模型
    test_results = trainer.predict(
        model,
        feature_data,  # 这里使用同样的数据作为测试，实际应该使用测试集
        save_path=os.path.join(result_dir, 'predictions.csv')
    )
    
    # 评估模型
    metrics = trainer.evaluate(
        test_results,
        save_path=os.path.join(result_dir, 'metrics.json')
    )
    
    print(f'训练和评估完成，所有结果保存在: {workdir}')
    print('评估指标:', metrics)

if __name__ == '__main__':
    main()
