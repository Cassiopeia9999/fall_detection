import torch
from ultralytics import YOLO
from pathlib import Path
import shutil
import re
import time

# 设置基本路径
base_dir = Path(__file__).resolve().parent.parent
data_yaml = str(base_dir / 'data' / 'data.yaml')
model_yaml = 'yolov8m.yaml'  # 可以替换为你自己的模型路径
output_dir = base_dir / 'runs' / 'train'

# 训练参数
epochs = 1000  # 训练总轮数
batch_size = 20  # 单次输入模型的样本量
img_size = 640  # 输入图像大小，建议使用640或1280
lr0 = 0.01  # 初始学习率
momentum = 0.937  # 动量
weight_decay = 0.0005  # 权重衰减
device = 'cuda'  # 强制使用GPU


# device = 'cuda' if torch.cuda.is_available() else 'cpu'


def get_next_version(save_dir: Path) -> int:
    """获取下一个版本号"""
    save_dir.mkdir(parents=True, exist_ok=True)

    # 匹配已有模型文件
    pattern = re.compile(r"modelV(\d+).pt$")
    versions = [0]

    for f in save_dir.glob("*.pt"):
        match = pattern.match(f.name)
        if match:
            versions.append(int(match.group(1)))

    return max(versions) + 1


def train_yolo():
    # 初始化YOLO模型（推荐加载预训练权重）
    model = YOLO(model_yaml)  # 或者 YOLO('yolov8s.pt')

    # 训练参数，可以在这里增加图像增强、参数调整等
    results = model.train(
        data=data_yaml,
        epochs=epochs,
        batch=batch_size,
        imgsz=img_size,
        lr0=lr0,
        momentum=momentum,
        weight_decay=weight_decay,
        device=device,
        project=output_dir,
        name='yolo_train',
        degrees=30,  # 旋转角度范围
        shear=15,  # 剪切角度范围
        flipud=0.5,  # 上下翻转概率
        fliplr=0.5,  # 左右翻转概率
        save=True,  # 保存模型
        patience=0,  # 禁用早停策略
        hsv_h=0.015, hsv_s=0.7, hsv_v=0.4, translate=0.1, scale=0.5  # 色调、饱和度、亮度变化范围
    )

    # 获取训练完成后的 box 级别平均指标
    mp, mr, map50, map5095 = results.box.mean_results()

    print("训练完成后的检测指标：")
    print(f"  Precision (P): {mp:.4f}")
    print(f"  Recall (R): {mr:.4f}")
    print(f"  mAP50: {map50:.4f}")
    print(f"  mAP50-95: {map5095:.4f}")

    # 创建版本保存目录
    version_save_dir = Path('D:/python/exercise/models')
    next_version = get_next_version(version_save_dir)

    best_model_path = output_dir / "yolo_train" / "weights" / "best.pt"
    new_model_path = version_save_dir / f"modelV{next_version}.pt"

    # 等待 best.pt 文件完整写入
    wait_time = 0
    max_wait = 10  # 最多等待10秒
    while not best_model_path.exists() and wait_time < max_wait:
        time.sleep(1)
        wait_time += 1

    # 再加一层保险，等文件大小稳定（即不再变化）
    def wait_for_file_stable(path, interval=1, checks=3):
        last_size = -1
        stable_count = 0
        while stable_count < checks:
            if path.exists():
                size = path.stat().st_size
                if size == last_size:
                    stable_count += 1
                else:
                    stable_count = 0
                    last_size = size
            time.sleep(interval)

    wait_for_file_stable(best_model_path)

    # 确保文件存在后再复制
    if best_model_path.exists():
        shutil.copy(best_model_path, new_model_path)
        print(f"模型已保存为：{new_model_path}")
    else:
        print("警告：未找到 best.pt，模型未保存！")


if __name__ == '__main__':
    train_yolo()