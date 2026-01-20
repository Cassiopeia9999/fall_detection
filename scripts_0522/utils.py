# utils.py
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import os
import cv2

class ModernUI:
    def __init__(self, root, user_role):
        self.root = root
        self.root.title("AI智能跌倒检测系统 v2.1")
        self.root.geometry("1280x720")
        self.root.minsize(1024, 600)

        # 颜色方案
        self.bg_color = "#2c3e50"
        self.accent_color = "#3498db"
        self.text_color = "#ecf0f1"

        # 配置样式
        self.style = ttk.Style()
        self.style.theme_use("clam")
        self.root.configure(bg=self.bg_color)

        # 用户角色
        self.user_role = user_role

        # 模拟用户数据库
        self.users = {
            "admin": {"password": "admin123", "role": "admin"},
        }

        self.create_widgets()

    def create_widgets(self):
        """创建现代风格的界面组件"""
        # 左侧控制面板
        self.control_frame = tk.Frame(self.root, bg=self.bg_color, width=300)
        self.control_frame.pack(side=tk.LEFT, fill=tk.Y, padx=10, pady=10)

        # 标题
        self.title_label = tk.Label(
            self.control_frame,
            text="AI智能跌倒检测系统",
            font=("Segoe UI", 18, "bold"),
            fg=self.text_color,
            bg=self.bg_color
        )
        self.title_label.pack(pady=(20, 10))

        # 上传按钮
        self.upload_btn = tk.Button(
            self.control_frame,
            text="📁 选择媒体文件",
            command=self.upload_file,
            bg=self.accent_color,
            fg="white",
            font=("Segoe UI", 10),
            relief=tk.FLAT,
            padx=20,
            pady=10,
            activebackground="#2980b9"
        )
        self.upload_btn.pack(fill=tk.X, padx=20, pady=10)

        # 上传信息
        self.file_info = tk.Label(
            self.control_frame,
            text="尚未选择文件",
            font=("Segoe UI", 10),
            fg="#bdc3c7",
            bg=self.bg_color,
            wraplength=250
        )
        self.file_info.pack(pady=5)

        # 检测按钮
        self.detect_btn = tk.Button(
            self.control_frame,
            text="▶️ 开始分析",
            command=self.toggle_detection,
            state=tk.DISABLED,
            bg="#27ae60",
            fg="white",
            font=("Segoe UI", 10),
            relief=tk.FLAT,
            padx=20,
            pady=10,
            activebackground="#2ecc71"
        )
        self.detect_btn.pack(fill=tk.X, padx=20, pady=10)

        # 检测进度条
        self.progress = ttk.Progressbar(self.control_frame, mode="determinate")
        self.progress.pack(fill=tk.X, padx=20, pady=10)

        # 检测状态
        self.status_label = tk.Label(
            self.control_frame,
            text="系统就绪",
            font=("Segoe UI", 10),
            fg="#95a5a6",
            bg=self.bg_color
        )
        self.status_label.pack(pady=5)

        # 右侧显示区域
        self.display_frame = tk.Frame(self.root, bg="#34495e")
        self.display_frame.pack(side=tk.RIGHT, expand=True, fill=tk.BOTH, padx=10, pady=10)

        # 显示画布
        self.canvas = tk.Canvas(
            self.display_frame,
            bg="#ffffff",
            highlightthickness=0
        )
        self.canvas.pack(expand=True, fill=tk.BOTH, padx=20, pady=20)

        # 底部信息栏
        self.info_frame = tk.Frame(self.display_frame, bg="#2c3e50")
        self.info_frame.pack(side=tk.BOTTOM, fill=tk.X, padx=10, pady=10)

        self.result_label = tk.Label(
            self.info_frame,
            text="检测结果将显示在这里",
            font=("Segoe UI", 12),
            fg=self.text_color,
            bg="#2c3e50",
            padx=15
        )
        self.result_label.pack(side=tk.LEFT)

        self.fps_label = tk.Label(
            self.info_frame,
            text="FPS: 0",
            font=("Segoe UI", 10),
            fg=self.text_color,
            bg="#2c3e50",
            padx=15
        )
        self.fps_label.pack(side=tk.RIGHT)

    def upload_file(self):
        """选择文件并显示预览"""
        if hasattr(self, 'app') and hasattr(self.app, 'upload_file'):
            self.app.upload_file()

    def toggle_detection(self):
        """切换检测状态"""
        if hasattr(self, 'app') and hasattr(self.app, 'toggle_detection'):
            self.app.toggle_detection()

    def show_preview(self, path, file_type):
        """显示文件预览"""
        try:
            if file_type == "image":
                img = Image.open(path)
                img.thumbnail((800, 600))
                self.preview_img = ImageTk.PhotoImage(img)
                self.canvas.create_image(400, 300, image=self.preview_img, anchor=tk.CENTER)
            else:
                cap = cv2.VideoCapture(path)
                ret, frame = cap.read()
                if ret:
                    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    img = Image.fromarray(frame)
                    img.thumbnail((800, 600))
                    self.preview_img = ImageTk.PhotoImage(img)
                    self.canvas.create_image(400, 300, image=self.preview_img, anchor=tk.CENTER)
                cap.release()

            self.file_info.config(text=f"已选择: {os.path.basename(path)}")
            self.update_status(f"已加载 {os.path.basename(path)}")
        except Exception as e:
            messagebox.showerror("错误", f"加载文件失败: {str(e)}")

    def display_result(self, pil_img, result_text=""):
        """显示检测结果"""
        pil_img.thumbnail((800, 600))
        self.result_tk = ImageTk.PhotoImage(pil_img)
        self.canvas.delete("all")
        self.canvas.create_image(400, 300, image=self.result_tk, anchor=tk.CENTER)

        if result_text:
            self.result_label.config(text=result_text)

    def update_status(self, message):
        """更新状态信息"""
        self.status_label.config(text=message)

    def enable_detection(self):
        """启用检测按钮"""
        self.detect_btn.config(state=tk.NORMAL)

    def disable_detection(self):
        """禁用检测按钮"""
        self.detect_btn.config(state=tk.DISABLED)

    def set_progress(self, value):
        """设置进度条值"""
        self.progress['value'] = value