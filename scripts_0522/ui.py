# ui1.py
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import os
import sys

def resource_path(relative_path):
    """
    获取资源文件的路径，兼容 PyInstaller 打包后读取。
    :param relative_path: 相对于项目根目录的资源路径字符串
    """
    if hasattr(sys, '_MEIPASS'):
        base_path = sys._MEIPASS  # 打包后的临时目录
    else:
        base_path = os.path.abspath(".")  # 开发时当前目录

    return os.path.join(base_path, relative_path)


class ModernUI:
    def __init__(self, root):
        self.root = root
        self.app = None
        self.bg_color = "#000000"
        self.text_color = "#f8f8f2"
        self.accent_color = "#6272a4"
        self.error_color = "#ff5555"
        self.progress_color = "#44475a"

        bg_path = resource_path(r"web/IMG_20230218_200706.jpg")
        self.bg_image_path = bg_path

        try:
            self.root.title("跌倒检测系统")
            self.root.geometry("1200x800")
            self.root.configure(bg=self.bg_color)
            self.root.resizable(True, True)
            self.root.wm_attributes('-alpha', 0.94)  # 设置整体窗口半透明

            # 背景图层（置于最底部）
            self.bg_canvas = tk.Canvas(self.root, width=1200, height=800, highlightthickness=0)
            self.bg_canvas.place(x=0, y=0, relwidth=1, relheight=1)
            self.set_background_image()

            # 创建主框架
            self.main_frame = tk.Frame(self.root, bg=self.bg_color)
            self.main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

            # 创建左侧控制面板
            self.control_frame = tk.Frame(self.main_frame, bg=self.bg_color, width=300)
            self.control_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 20))

            # 标题
            self.title_label = tk.Label(
                self.control_frame,
                text="跌倒检测系统",
                font=("KaiTi", 20, "bold"),
                fg=self.text_color,
                bg=self.bg_color
            )
            self.title_label.pack(pady=(20, 30))

            # 上传图片按钮
            self.upload_image_btn = tk.Button(
                self.control_frame,
                text="📤 上传图片",
                font=("KaiTi", 12),
                fg=self.text_color,
                bg=self.accent_color,
                activebackground=self.accent_color,
                activeforeground=self.text_color,
                padx=15,
                pady=10,
                command=self.upload_image_wrapper
            )
            self.upload_image_btn.pack(fill=tk.X, pady=(0, 15))

            # 上传视频按钮
            self.upload_video_btn = tk.Button(
                self.control_frame,
                text="📤 上传视频",
                font=("KaiTi", 12),
                fg=self.text_color,
                bg=self.accent_color,
                activebackground=self.accent_color,
                activeforeground=self.text_color,
                padx=15,
                pady=10,
                command=self.upload_video_wrapper
            )
            self.upload_video_btn.pack(fill=tk.X, pady=(0, 15))

            # 开始/停止按钮
            self.detect_btn = tk.Button(
                self.control_frame,
                text="▶️ 开始分析",
                font=("KaiTi", 12, "bold"),
                fg="white",
                bg="#27ae60",
                activebackground="#2ecc71",
                activeforeground="white",
                padx=15,
                pady=10,
                command=self.toggle_detection_wrapper
            )
            self.detect_btn.pack(fill=tk.X, pady=(0, 15))

            # 暂停按钮（视频分析时显示）
            self.pause_btn = tk.Button(
                self.control_frame,
                text="⏸️ 暂停分析",
                font=("KaiTi", 12, "bold"),
                fg="white",
                bg="#e74c3c",
                activebackground="#c0392b",
                activeforeground="white",
                padx=15,
                pady=10,
                command=self.pause_video_analysis_wrapper
            )
            self.pause_btn.pack(fill=tk.X, pady=(0, 15))
            self.pause_btn.pack_forget()

            # 文件路径显示
            self.file_label = tk.Label(
                self.control_frame,
                text="未选择文件",
                font=("KaiTi", 12),
                fg="#50fa7b",
                bg=self.bg_color,
                anchor="w",
                wraplength=280
            )
            self.file_label.pack(fill=tk.X, pady=10)

            # 实时监控选项
            self.realtime_var = tk.BooleanVar(value=False)
            self.realtime_check = tk.Checkbutton(
                self.control_frame,
                text="实时监控模式",
                variable=self.realtime_var,
                bg=self.bg_color,
                fg=self.text_color,
                activebackground=self.bg_color,
                activeforeground=self.text_color,
                selectcolor=self.bg_color,
                font=("KaiTi", 10),
                command=self.toggle_realtime_wrapper
            )
            self.realtime_check.pack(pady=10)
            # 摄像头选择
            self.camera_label = tk.Label(
                self.control_frame,
                text="选择摄像头:",
                font=("KaiTi", 12),
                fg=self.text_color,
                bg=self.bg_color
            )
            self.camera_label.pack(pady=(10, 0))

            self.camera_var = tk.StringVar(value="默认摄像头 (0)")
            self.camera_menu = ttk.Combobox(
                self.control_frame,
                textvariable=self.camera_var,
                state="readonly",
                font=("KaiTi", 10),
                width=20
            )
            self.camera_menu.pack(pady=(0, 10))

            # 状态栏
            self.status_label = tk.Label(
                self.control_frame,
                text="就绪",
                font=("KaiTi", 12),
                fg="#bd93f9",
                bg=self.bg_color
            )
            self.status_label.pack(fill=tk.X, pady=(20, 10))

            # FPS显示
            self.fps_label = tk.Label(
                self.control_frame,
                text="FPS: --",
                font=("KaiTi", 12),
                fg="#ff79c6",
                bg=self.bg_color
            )
            self.fps_label.pack(fill=tk.X, pady=(0, 10))

            # 目标数量显示
            self.target_count_label = tk.Label(
                self.control_frame,
                text="目标数量: 0",
                font=("KaiTi", 12),
                fg="#ff79c6",
                bg=self.bg_color
            )
            self.target_count_label.pack(fill=tk.X, pady=(0, 10))

            # 分隔线
            self.separator = ttk.Separator(self.control_frame, orient='horizontal')
            self.separator.pack(fill=tk.X, pady=20)

            # 画布显示区域
            self.canvas = tk.Canvas(
                self.main_frame,
                bg="#373844",
                bd=0,
                highlightthickness=0
            )
            self.canvas.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

            # 预览区域提示文字
            self.preview_label = tk.Label(
                self.canvas,
                text="请选择文件查看预览",
                font=("KaiTi", 12),
                fg="#6272a4",
                bg="#373844"
            )
            self.preview_label.place(relx=0.05, rely=0.05, anchor=tk.W)

            self.video_preview_label = tk.Label(
                self.canvas,
                text="视频预览",
                font=("KaiTi", 12),
                fg="#6272a4",
                bg="#373844"
            )

            # 进度条
            self.progress_var = tk.DoubleVar()
            self.progress_bar = ttk.Progressbar(
                self.control_frame,
                orient=tk.HORIZONTAL,
                length=280,
                mode='determinate',
                variable=self.progress_var
            )
            self.progress_bar.pack(fill=tk.X, pady=(10, 20))

        except Exception as e:
            print(f"Error initializing UI: {e}")
            try:
                error_label = tk.Label(
                    self.root,
                    text=f"UI初始化错误: {e}",
                    font=("KaiTi", 12),
                    fg="red",
                    bg=self.bg_color
                )
                error_label.pack(pady=20)
            except:
                pass

    def set_background_image(self):
        try:
            image = Image.open(self.bg_image_path)
            image = image.resize((1200, 800), Image.LANCZOS)
            self.bg_image_tk = ImageTk.PhotoImage(image)
            self.bg_canvas.create_image(0, 0, anchor=tk.NW, image=self.bg_image_tk)
        except Exception as e:
            print(f"无法加载背景图: {e}")

    def upload_image_wrapper(self):
        try:
            if self.app and hasattr(self.app, 'upload_image'):
                self.app.upload_image()
        except Exception as e:
            print(f"Error uploading image: {e}")
            messagebox.showerror("错误", f"上传图片时出错: {e}")

    def upload_video_wrapper(self):
        try:
            if self.app and hasattr(self.app, 'upload_video'):
                self.app.upload_video()
        except Exception as e:
            print(f"Error uploading video: {e}")
            messagebox.showerror("错误", f"上传视频时出错: {e}")

    def toggle_detection_wrapper(self):
        try:
            if self.app and hasattr(self.app, 'toggle_detection'):
                self.app.toggle_detection()
        except Exception as e:
            print(f"Error toggling detection: {e}")
            messagebox.showerror("错误", f"切换检测状态时出错: {e}")

    def pause_video_analysis_wrapper(self):
        try:
            if self.app and hasattr(self.app, 'pause_video_analysis'):
                self.app.pause_video_analysis()
        except Exception as e:
            print(f"Error pausing video analysis: {e}")
            messagebox.showerror("错误", f"暂停视频分析时出错: {e}")

    def toggle_realtime(self):
        if self.realtime_var.get():
            if self.app and hasattr(self.app, 'start_realtime_monitor'):
                self.app.start_realtime_monitor()
            self.detect_btn.config(state=tk.DISABLED)
        else:
            if self.app and hasattr(self.app, 'stop_realtime_monitor'):
                self.app.stop_realtime_monitor()
            self.enable_detection()

    def toggle_realtime_wrapper(self):
        try:
            if self.app and hasattr(self.app, 'toggle_realtime'):
                self.app.toggle_realtime()
        except Exception as e:
            print(f"Error toggling realtime mode: {e}")
            messagebox.showerror("错误", f"切换实时监控模式时出错: {e}")

    def enable_detection(self):
        try:
            self.detect_btn.config(state=tk.NORMAL)
        except Exception as e:
            print(f"Error enabling detection: {e}")

    def disable_detection(self):
        try:
            self.detect_btn.config(state=tk.DISABLED)
        except Exception as e:
            print(f"Error disabling detection: {e}")

    def update_status(self, message):
        try:
            self.status_label.config(text=message)
        except Exception as e:
            print(f"Error updating status: {e}")

    def set_progress(self, value):
        try:
            self.progress_var.set(value)
        except Exception as e:
            print(f"Error setting progress: {e}")

    def show_preview(self, path, file_type):
        try:
            self.file_label.config(text=os.path.basename(path))

            if file_type == "image":
                try:
                    pil_img = Image.open(path)
                    self.resize_and_display_image(pil_img)
                except Exception as e:
                    self.preview_label.config(text=f"无法显示图片预览: {str(e)}")
                    self.preview_label.place(relx=0.05, rely=0.05, anchor=tk.W)
            elif file_type == "video":
                self.video_preview_label.place(relx=0.05, rely=0.05, anchor=tk.W)
        except Exception as e:
            print(f"Error showing preview: {e}")
            messagebox.showerror("错误", f"显示预览时出错: {e}")

    def resize_and_display_image(self, pil_img):
        try:
            canvas_width = self.canvas.winfo_width()
            canvas_height = self.canvas.winfo_height()
            if canvas_width <= 0 or canvas_height <= 0:
                canvas_width, canvas_height = 800, 600

            img_width, img_height = pil_img.size
            scale = min(canvas_width / img_width, canvas_height / img_height)
            new_width = int(img_width * scale)
            new_height = int(img_height * scale)
            pil_img = pil_img.resize((new_width, new_height), Image.LANCZOS)

            self.preview_tk = ImageTk.PhotoImage(pil_img)
            self.canvas.delete("all")
            self.canvas.create_image(canvas_width / 2, canvas_height / 2, image=self.preview_tk, anchor=tk.CENTER)

            self.preview_label.place_forget()
            self.video_preview_label.place_forget()
        except Exception as e:
            print(f"Error resizing and displaying image: {e}")
            messagebox.showerror("错误", f"调整图片大小并显示时出错: {e}")

    def display_result(self, pil_img):
        try:
            self.resize_and_display_image(pil_img)
        except Exception as e:
            print(f"Error displaying result: {e}")
            messagebox.showerror("错误", f"显示检测结果时出错: {e}")

    def update_fps(self, fps):
        try:
            self.fps_label.config(text=f"FPS: {fps:.2f}")
        except Exception as e:
            print(f"Error updating FPS: {e}")

    def update_target_count(self, count):
        try:
            self.target_count_label.config(text=f"目标数量: {count}")
        except Exception as e:
            print(f"Error updating target count: {e}")
