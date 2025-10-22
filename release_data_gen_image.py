# release数据，类别等参数从其他分析得到，主要为整理的release代码
# 直接生成出最后的release数据，然后后面如果有修改再补
# # ais_speed_analysis.py 这个不用运行，这个是下一个文件的统计参考
# 1, ais_exp_gen_data_release.py 先将金海豚航迹数据做个筛选，挑出来适合作为本次对齐数据的数据类别
# # align_hrsc_kg_analysis.py 是图像中各个类别数量的统计结果
# 2, 根据align_hrsc_ais_release.py，生成ais的真实数据，以及图像的原始数据
# 3, gen_image_release.py 生成image数据
# cloud_add_exp.py 进行加云实验
# 4, cloud_add_hrsc_noresize.py 生成加云数据
release_img_dir = '../all_release_data/release_img'
release_ais_dir = '../all_release_data/release_ais'
release_esm_meta = '../all_release_data/release_esm_meta.jsonl'

source_img_dir = ''
source_ais_dir = ''
source_esm_meta = ''