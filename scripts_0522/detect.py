# detect1.py
import cv2
import torch
from PIL import Image
import numpy as np
from ultralytics import YOLO

class Detector:
    def __init__(self, model_path):
        self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        self.model = YOLO(model_path)
        self.model.to(self.device)
        self.class_names = self.model.names
        self._init_model_config()
        print(f"Model loaded on {self.device.upper()}")

    def _init_model_config(self):
        """初始化模型推理配置"""
        self.args = {
            'conf': 0.5,
            'iou': 0.45,
            'imgsz': 640,
            'half': False,
            'device': self.device,
            'verbose': False,
            'stream': True
        }
        if self.device == 'cuda':
            self.args['half'] = True
            torch.backends.cudnn.benchmark = True

    def detect_image(self, image_path):
        """图片检测接口"""
        img = cv2.imread(image_path)
        return self._process_frame(img)

    def detect_frame(self, frame):
        """视频帧检测接口
        Args:
            frame (numpy.ndarray): RGB格式的输入帧
        Returns:
            (PIL.Image, list): 处理后的图像和检测数据
        """
        # 转换颜色空间 RGB -> BGR
        frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
        return self._process_frame(frame_bgr)

    def _process_frame(self, frame):
        """统一处理帧的核心方法"""
        results = self.model.predict(source=frame, **self.args)

        result_img = frame.copy()
        detection_data = []

        for result in results:
            if result.boxes is None:
                continue

            # 获取可视化结果
            plotted = result.plot()
            if plotted is not None:
                result_img = plotted

            # 提取结构化数据
            boxes = result.boxes.xyxy.cpu().numpy()
            confs = result.boxes.conf.cpu().numpy()
            cls_ids = result.boxes.cls.cpu().numpy().astype(int)

            for box, conf, cls_id in zip(boxes, confs, cls_ids):
                detection_data.append({
                    "class": self.class_names[cls_id],
                    "confidence": round(float(conf), 2),
                    "bbox": [int(x) for x in box]
                })

        # 转换颜色空间 BGR -> RGB 并转为PIL图像
        result_img = cv2.cvtColor(result_img, cv2.COLOR_BGR2RGB)
        return Image.fromarray(result_img), detection_data