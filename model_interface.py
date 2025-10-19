#调用模型接口示意，计划先整体包成一个
def post_model_prediction(post_url, data):
    # data format
    # data_chunk = {
    #     "timestamp": "0",                     # 从任务开始的时候从0开始发送给模型。呈现在前端的时候加上当前时间，以当前时间戳开始
    #     "sar_image": "base64编码的sar图像",     # 可以为空，一整个任务可能就传输一次，也可能一次都不传输
    #     "sar_meta": {                         # sar meta和sar image是绑定关系
    #         "sar_center_lon": 1024,           # sar图像中心的经纬度
    #         "sar_center_lat": 1024,
    #         "object_location_map": {          # 会有多个kv，用来对应航迹和图像目标的位置
    #             "source-batch-1": {           # 航迹的传感器编号和批号
    #                 "lon": 1024,              # 物体中心的经纬度
    #                 "lat": 1024,
    #             },
    #          },
    #     },
    #     "track_data_1": [["timestamp", "source_id", "batch_id", "lon", "lat", "sog", "cog", "alt"], ...], # 这块去年是怎么发的，可以参考去年，每个时间点发送多个航迹的多个点
    #     "track_data_2": [["timestamp", "source_id", "batch_id", "lon", "lat", "sog", "cog", "alt"], ...],
    #     "esm_meta":[["射频类型","射频参数","重复间隔类型","重复间隔参数","脉宽类型","脉冲参数","扫描类型","扫描周期","source_id","batch_id","class_id"], ...],
    # }

    # res = { # 模型返回的结构，每次调用都返回，可能是空
    #     "image_aug": "base64编码的sar图像",      # 图像增强的结果，异步返回，所以可能需要加上图像id？
    #     "image_detection": [["obj_1", "left", "top", "right", "bottom"], ...], # 图像目标检测的结果，跟随image_aug同步返回
    #     "image_recognition": [["obj_1", "class_id"], ...], # 图像目标识别的结果，跟随image_aug同步返回
    #     "track_res" # 按照去年的来
    #     "esm_res": [["source_id", "batch_id", "class_id"], ...], # esm给信息的时候回返回
    #     "final_res": [["source_id", "batch_id", "class_id"], ...], # 最终的结果，根据esm和track_data_1 track_data_2 等信息综合判断
    # }
    pass
def process_model_res(res):
    final_res = res.get("final_res", [])
    for item in final_res:
        source_id, batch_id, class_id = item
        print("source_id: {}, batch_id: {}, class_id: {}".format(source_id, batch_id, class_id))
        action1,action2 = [12,3,1]
        api_toutu(source_id, batch_id, class_id)
        api_xuanze

