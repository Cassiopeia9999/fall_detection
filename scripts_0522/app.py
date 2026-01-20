 # app1.py

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import cv2
import threading
import queue
import time
import os
import winsound
from detect import Detector
from ui import ModernUI
from login import LoginWindow  # 导入登录界面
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

class DetectionApp:
    def __init__(self, user_role):
        # 修改：在这里不显示登录界面，避免重复
        self.user_role = user_role
        #self.login_window = LoginWindow(self.start_app)
        #self.login_window.run()

        # 新增警报控制变量
        self.last_fall_time = 0  # 记录最后一次触发跌倒警报的时间
        self.alert_cooldown = 3  # 冷却时间（秒）

    def start_app(self):
        # 初始化主应用窗口
        self.root = tk.Tk()
        self.ui = ModernUI(self.root)
        self.ui.app = self

        # 初始化检测器
        model_path = resource_path(r"../models/S1000.pt")
        self.detector = Detector(model_path)

        # ++++ 新增警报控制变量 ++++
        self.last_fall_time = 0  # 记录最后一次触发跌倒警报的时间
        self.alert_cooldown = 5  # 冷却时间（秒）
        # ++++ 新增结束 ++++

        # 状态变量
        self.running = False
        self.paused = False
        self.file_type = None
        self.file_path = None
        self.detections = []
        self.frame_count = 0
        self.start_time = 0
        self.fps = 0
        self.target_count = 0  # 用于统计检测到的目标数量

        # 跌倒警报状态
        self.fall_alert = False
        self.alert_shown = False

        # 添加跌倒警报功能
        self.alert_label = tk.Label(
            self.root,
            text="",
            font=("Segoe UI", 14, "bold"),
            fg="white",
            bg="#e74c3c",
            padx=20,
            pady=10
        )
        self.alert_label.place(x=0, y=0, width=0, height=0)

        # 初始化摄像头
        self.camera = None
        self.camera_thread = None
        self.camera_running = False

        # 添加视频帧缓冲队列
        self.frame_buffer = queue.Queue(maxsize=5)

        # 添加摄像头切换功能
        self.ui.camera_menu.bind('<<ComboboxSelected>>', lambda e: self.switch_camera())

        # 这里调用一次更新摄像头列表，并尝试选择第一个可用摄像头
        self.update_camera_list()

        # 启动主循环
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.mainloop()

    def update_camera_list(self):
        # 获取可用摄像头列表
        camera_list = []
        for i in range(10):  # 尝试检查前10个摄像头索引
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                camera_list.append(f"摄像头 {i}")
                cap.release()
            else:
                break

        if not camera_list:
            camera_list = ["无可用摄像头"]

        self.ui.camera_menu['values'] = camera_list

        # 如果没有可用摄像头，则禁用实时监控选项
        if camera_list[0] == "无可用摄像头":
            self.ui.realtime_check.config(state=tk.DISABLED)
            self.ui.camera_menu.config(state=tk.DISABLED)
        else:
            # 默认选择第一个可用摄像头
            self.ui.camera_menu.current(0)

    def switch_camera(self):
        """切换摄像头"""
        if self.camera_running:
            # 如果实时监控正在进行，则先停止
            self.stop_realtime_monitor()

        # 从UI获取当前选择的摄像头索引
        selected_camera = self.ui.camera_var.get()
        if selected_camera != "无可用摄像头" and selected_camera.startswith("摄像头 "):
            try:
                camera_index = int(selected_camera.split(" ")[1])
                self.camera = cv2.VideoCapture(camera_index)

                if not self.camera.isOpened():
                    messagebox.showerror("错误", f"无法打开摄像头 {camera_index}")
                    return
            except Exception as e:
                messagebox.showerror("错误", f"切换摄像头时出错: {str(e)}")
                return

        # 如果之前配置了摄像头，并且用户切换了，重新启动实时监控
        if self.ui.realtime_var.get():
            self.start_realtime_monitor()

    def toggle_realtime(self):
        """切换实时监控模式"""
        if self.ui.realtime_var.get():
            self.start_realtime_monitor()
        else:
            self.stop_realtime_monitor()

    def start_realtime_monitor(self):
        """开始实时监控"""
        if self.camera is None or not self.camera.isOpened():
            camera_index = 0
            if self.ui.camera_var.get() != "无可用摄像头" and self.ui.camera_var.get().startswith("摄像头 "):
                camera_index = int(self.ui.camera_var.get().split(" ")[1])

            self.camera = cv2.VideoCapture(camera_index)
            if not self.camera.isOpened():
                messagebox.showerror("错误", "无法打开摄像头")
                self.ui.realtime_var.set(False)
                return

        self.camera_running = True
        # 启动处理线程和显示线程
        self.realtime_thread = threading.Thread(target=self.run_realtime_monitor, daemon=True)
        self.realtime_display_thread = threading.Thread(target=self.run_realtime_display, daemon=True)
        self.realtime_thread.start()
        self.realtime_display_thread.start()
        self.ui.realtime_check.config(text="实时监控模式: 开启")
        self.ui.disable_detection()  # 禁用开始分析按钮

    def run_realtime_display(self):
        """实时监控显示线程"""
        while self.camera_running:
            try:
                result_img = self.frame_buffer.get(timeout=0.1)
                self.ui.display_result(result_img)
            except queue.Empty:
                pass

    def run_realtime_monitor(self):
        """运行实时监控"""
        while self.camera_running and self.camera.isOpened():
            ret, frame = self.camera.read()
            if ret:
                # 转换颜色空间并检测
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                result_img, detections = self.detector.detect_frame(frame_rgb)

                # 将处理后的图片放入缓冲队列
                while True:
                    try:
                        self.frame_buffer.put_nowait(result_img)
                        break
                    except queue.Full:
                        # 如果队列已满，移除最早的一帧
                        self.frame_buffer.get()

                # 检查跌倒情况
                if any(d["class"] == "fall" for d in detections):
                    self.show_alert("警告: 发现跌倒!")

                # 更新目标数量显示
                self.target_count = len(detections)
                self.ui.update_target_count(self.target_count)

                # 控制帧率
                time.sleep(0.03)

    def stop_realtime_monitor(self):
        """停止实时监控"""
        self.camera_running = False
        # 清空帧缓冲
        while not self.frame_buffer.empty():
            self.frame_buffer.get()
        if self.camera is not None and self.camera.isOpened():
            self.camera.release()

        self.ui.realtime_var.set(False)
        self.ui.realtime_check.config(text="实时监控模式: 关闭")
        self.hide_alert()

    def upload_image(self):
        """选择图片文件"""
        path = filedialog.askopenfilename(
            filetypes=[("图像文件", "*.jpg *.jpeg *.png")]
        )
        if path:
            self.file_path = path
            self.file_type = "image"

            # 显示预览
            self.ui.show_preview(path, self.file_type)

            # 启用检测按钮
            self.ui.enable_detection()
            self.ui.update_status(f"已加载 {os.path.basename(path)}")

    def upload_video(self):
        """选择视频文件"""
        path = filedialog.askopenfilename(
            filetypes=[("视频文件", "*.mp4 *.avi *.mov")]
        )
        if path:
            self.file_path = path
            self.file_type = "video"

            # 显示预览
            self.ui.show_preview(path, self.file_type)

            # 启用检测按钮
            self.ui.enable_detection()
            self.ui.update_status(f"已加载 {os.path.basename(path)}")

    def toggle_detection(self):
        """切换检测状态"""
        if not self.running:
            self.start_detection()
        elif self.paused:
            # 如果是暂停状态，恢复分析
            self.paused = False
            self.ui.detect_btn.config(text="⏸️ 暂停分析", bg="#e74c3c")
            self.ui.pause_btn.pack(fill=tk.X, pady=(0, 15))
        else:
            self.stop_detection()

    def start_detection(self):
        """开始检测"""
        self.running = True
        self.paused = False
        self.start_time = time.time()
        self.frame_count = 0
        self.fall_alert = False
        self.alert_shown = False
        self.target_count = 0  # 重置目标数量

        # 更新界面
        self.ui.update_status("正在分析...")
        self.ui.set_progress(0)
        self.ui.detect_btn.config(text="⏹️ 停止分析")  # 更新按钮文字

        # 根据文件类型启动不同的检测线程
        if self.file_type == "image":
            threading.Thread(target=self.run_image_detection, daemon=True).start()
        else:
            # 启动视频处理线程和显示线程
            self.video_thread = threading.Thread(target=self.run_video_processing, daemon=True)
            self.display_thread = threading.Thread(target=self.run_video_display, daemon=True)
            self.video_thread.start()
            self.display_thread.start()
            self.update_progress()  # 启动进度条更新
            self.ui.pause_btn.config(text="⏸️ 暂停分析", bg="#e74c3c")
            self.ui.pause_btn.pack(fill=tk.X, pady=(0, 15))  # 强制显示按钮

    def run_image_detection(self):
        """运行图片检测"""
        try:
            # 确保文件路径存在
            if not self.file_path:
                self.ui.update_status("错误: 未选择文件")
                return

            # 使用检测器进行图片检测
            result_img, detections = self.detector.detect_image(self.file_path)

            # 显示检测结果
            self.ui.display_result(result_img)

            # 检查跌倒情况
            if any(d["class"] == "fall" for d in detections):
                self.show_alert("警告: 发现跌倒!")

            # 更新目标数量显示
            self.target_count = len(detections)
            self.ui.update_target_count(self.target_count)

            # 更新状态
            self.ui.update_status("分析完成")
        except Exception as e:
            self.ui.update_status(f"错误: {str(e)}")
        finally:
            self.stop_detection()

    def run_video_processing(self):
        """运行视频处理"""
        try:
            cap = cv2.VideoCapture(self.file_path)
            fps = cap.get(cv2.CAP_PROP_FPS)
            frame_interval = 1.0 / fps
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

            while self.running and cap.isOpened():
                if self.paused:  # 检查暂停状态
                    time.sleep(0.1)  # 避免占用CPU
                    continue

                start_time = time.time()
                ret, frame = cap.read()
                if not ret:
                    break

                # 转换颜色空间并检测
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                result_img, detections = self.detector.detect_frame(frame_rgb)

                # ++++ 新增以下部分：检查跌倒情况并更新UI ++++
                if any(d["class"] == "fall" for d in detections):
                    self.root.after(0, lambda: self.show_alert("警告: 发现跌倒!"))
                else:
                    self.root.after(0, self.hide_alert)

                # 更新目标数量显示
                self.root.after(0, lambda: self.ui.update_target_count(len(detections)))
                # ++++ 新增结束 ++++

                # 将处理后的图片放入缓冲队列
                while True:
                    try:
                        self.frame_buffer.put_nowait(result_img)
                        break
                    except queue.Full:
                        self.frame_buffer.get()

                # 更新FPS和进度
                self.frame_count += 1
                elapsed_time = time.time() - self.start_time
                if elapsed_time > 0:
                    self.fps = self.frame_count / elapsed_time
                    self.root.after(0, lambda: self.ui.update_fps(self.fps))

                # 控制帧率
                elapsed_time = time.time() - start_time
                time_to_wait = frame_interval - elapsed_time
                if time_to_wait > 0:
                    time.sleep(time_to_wait)

            cap.release()
        except Exception as e:
            self.ui.root.after(0, lambda: messagebox.showerror("错误", f"视频处理出错: {str(e)}"))
        finally:
            self.stop_detection()

    def run_video_display(self):
        """运行视频显示"""
        while self.running:
            try:
                # 从缓冲队列获取处理后的图片
                result_img = self.frame_buffer.get(timeout=0.1)

                # 显示结果
                self.ui.display_result(result_img)
            except queue.Empty:
                pass

    def show_alert(self, message):
        """显示警报（带冷却时间）"""
        current_time = time.time()

        # 检查是否在冷却期内
        if (current_time - self.last_fall_time) > self.alert_cooldown:
            self.last_fall_time = current_time  # 记录触发时间

            # 显示警报
            self.alert_label.config(text=message)
            self.alert_label.place(x=0, y=0, width=self.root.winfo_width(), height=40)

            # 播放一次声音（不重复）
            try:
                winsound.Beep(1000, 500)
            except:
                pass

    def hide_alert(self):
        """仅隐藏警报（不清除计时）"""
        self.alert_label.place(x=0, y=0, width=0, height=0)

    def stop_detection(self):
        """停止检测"""
        self.running = False

        # 更新界面
        self.ui.update_status("已停止分析")
        self.ui.set_progress(0)
        self.ui.detect_btn.config(text="▶️ 开始分析")
        self.ui.detect_btn.config(bg="#27ae60")
        # 不要隐藏暂停按钮
        self.hide_alert()

    def pause_video_analysis(self):
        """暂停/继续视频分析"""
        self.paused = not self.paused
        if self.paused:
            self.ui.pause_btn.config(text="▶️ 继续分析", bg="#27ae60")
            # 暂停时释放摄像头资源（如果是实时监控）
            if self.ui.realtime_var.get() and self.camera.isOpened():
                self.camera.release()
        else:
            self.ui.pause_btn.config(text="⏸️ 暂停分析", bg="#e74c3c")
            # 恢复时重新初始化摄像头或视频文件
            if self.ui.realtime_var.get():
                self.start_realtime_monitor()

    def update_progress(self):
        """更新进度条"""
        if self.running:
            cap = cv2.VideoCapture(self.file_path)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            cap.release()

            progress = (self.frame_count / total_frames) * 100
            self.ui.set_progress(progress)

            # 继续更新进度
            if self.running:
                self.root.after(1000, self.update_progress)

    def on_closing(self):
        """处理窗口关闭事件"""
        if messagebox.askokcancel("退出", "确定要退出应用吗?"):
            if self.camera is not None and self.camera.isOpened():
                self.camera.release()
            self.root.destroy()


if __name__ == "__main__":
    # 不直接实例化 DetectionApp，而是先运行登录窗口
    def on_login(role):
        # 在登录成功后实例化主应用，并传递用户角色
        app = DetectionApp(role)
        app.start_app()

    login_window = LoginWindow(on_login)
    login_window.run()