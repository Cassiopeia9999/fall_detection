import torch
from ultralytics import YOLO
import cv2
from pathlib import Path
from PIL import Image
import numpy as np

# 设置模型路径和设备
model_path = Path("E:/14shijue/exercise/runs/train/yolo_train/weights/best.pt")  # 模型路径，可能是 best.pt 或 last.pt
device = 'cuda' if torch.cuda.is_available() else 'cpu'

# 加载 YOLO 模型
model = YOLO(str(model_path))


def test_image(image_path):
    # 加载图像
    img = cv2.imread(image_path)

    # OpenCV 默认读取为 BGR 格式，需要转换为 RGB 格式用于推理
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    # 推理
    results = model(img_rgb)  # 使用 YOLO 模型进行推理

    # 如果有检测结果，绘制
    if results:  # 如果检测结果非空
        result_img = results[0].plot()  # 绘制框和标签
    else:
        result_img = img_rgb  # 如果没有检测到对象，则显示原图

    # 将图像从 RGB 转回 BGR 以便 OpenCV 显示
    result_img_bgr = cv2.cvtColor(result_img, cv2.COLOR_RGB2BGR)

    # 将图像转换为 PIL 格式以便 Tkinter 显示
    pil_img = Image.fromarray(result_img_bgr)
    pil_img = pil_img.resize((640, 480))  # 可根据需要调整大小

    # 返回处理后的 PIL 图像
    return pil_img
