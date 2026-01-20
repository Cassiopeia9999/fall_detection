# login.py
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
import os

# 颜色常量
COLOR_BG = "#2c3e50"
COLOR_PRIMARY = "#3498db"
COLOR_SECONDARY = "#2980b9"
COLOR_SUCCESS = "#27ae60"
COLOR_DANGER = "#e74c3c"
COLOR_WARNING = "#f39c12"
COLOR_LIGHT = "#ecf0f1"
COLOR_DARK = "#2c3e50"


class ModernButton(tk.Button):
    """自定义现代风格按钮"""

    def __init__(self, master=None, **kwargs):
        super().__init__(master, **kwargs)
        self.default_bg = kwargs.get('bg', COLOR_PRIMARY)
        self.config(
            font=("Segoe UI", 10),
            fg=COLOR_LIGHT,
            bg=self.default_bg,
            relief=tk.FLAT,
            padx=15,
            pady=5,
            activebackground=self._lighter_color(self.default_bg),
            activeforeground=COLOR_LIGHT
        )
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)

    def _on_enter(self, event):
        self.config(bg=self._lighter_color(self.default_bg))

    def _on_leave(self, event):
        self.config(bg=self.default_bg)

    @staticmethod
    def _lighter_color(hex_color, factor=0.2):
        """生成更浅的颜色"""
        hex_color = hex_color.lstrip("#")
        rgb = tuple(int(hex_color[i:i + 2], 16) for i in (0, 2, 4))
        lighter = tuple(
            min(255, int(c + (255 - c) * factor))
            for c in rgb
        )
        return f"#{lighter[0]:02x}{lighter[1]:02x}{lighter[2]:02x}"


class LoginWindow:
    def __init__(self, on_login_callback):
        self.on_login_callback = on_login_callback
        self.root = tk.Tk()
        self.root.title("跌倒检测系统 - 登录")
        self.root.configure(bg=COLOR_BG)
        self._center_window(0.7, 0.6)

        # 用户数据文件
        self.user_data_file = "users.json"
        self.users = self._load_user_data()
        self.admin_password = self.users["admin"]["password"]

        # 加载图标
        self.user_icon = "👤用户名："
        self.pass_icon = "🔒密  码："

        # 初始化界面组件
        self.create_widgets()

        # 尝试加载记住的凭据
        self.load_remembered_credentials()

    def _center_window(self, width_ratio, height_ratio):
        """窗口居中"""
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        width = int(screen_width * 0.2)
        height = int(screen_height * 0.5)
        x = (screen_width - width) // 2
        y = (screen_height - height) // 3
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def _load_user_data(self):
        """从本地文件加载用户数据"""
        try:
            if os.path.exists(self.user_data_file):
                with open(self.user_data_file, 'r') as f:
                    return json.load(f)
            # 文件不存在时创建默认管理员
            default_data = {
                "admin": {"password": "admin123", "role": "admin"}
            }
            with open(self.user_data_file, 'w') as f:
                json.dump(default_data, f, indent=4)
            return default_data
        except Exception as e:
            messagebox.showerror("错误", f"加载用户数据失败: {str(e)}")
            return {"admin": {"password": "admin123", "role": "admin"}}

    def _save_user_data(self):
        """保存用户数据到本地文件"""
        try:
            with open(self.user_data_file, 'w') as f:
                json.dump(self.users, f, indent=4)
        except Exception as e:
            messagebox.showerror("错误", f"保存用户数据失败: {str(e)}")

    def create_widgets(self):
        """创建登录界面组件"""
        main_frame = tk.Frame(self.root, bg=COLOR_BG)
        main_frame.pack(expand=True, fill=tk.BOTH, padx=40, pady=40)

        # 标题
        title_label = tk.Label(
            main_frame,
            text="跌倒检测系统登录",
            font=("Segoe UI", 24, "bold"),
            fg=COLOR_LIGHT,
            bg=COLOR_BG
        )
        title_label.pack(pady=(0, 30))

        # 输入框容器
        form_frame = tk.Frame(main_frame, bg=COLOR_BG)
        form_frame.pack(fill=tk.X, pady=10)

        # 用户名输入
        self.username_var = tk.StringVar()
        self._create_input_field(
            form_frame,
            label=self.user_icon,
            variable=self.username_var,
            row=0
        )

        # 密码输入
        self.password_var = tk.StringVar()
        self._create_input_field(
            form_frame,
            label=self.pass_icon,
            variable=self.password_var,
            row=1,
            show="•"
        )

        # 功能按钮区域
        button_frame = tk.Frame(main_frame, bg=COLOR_BG)
        button_frame.pack(fill=tk.X, pady=15)

        # 记住密码复选框
        self.remember_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            button_frame,
            text="记住密码",
            variable=self.remember_var,
            style="Custom.TCheckbutton"
        ).pack(side=tk.LEFT)

        # 注册按钮
        ModernButton(
            button_frame,
            text="注册新用户",
            bg=COLOR_SECONDARY,
            command=self.register_new_user
        ).pack(side=tk.RIGHT)

        # 操作按钮容器
        action_frame = tk.Frame(main_frame, bg=COLOR_BG)
        action_frame.pack(fill=tk.X, pady=20)

        # 管理员登录按钮
        ModernButton(
            action_frame,
            text="管理员登录",
            bg=COLOR_WARNING,
            command=self.admin_login
        ).pack(side=tk.LEFT, padx=5)

        # 登录按钮
        ModernButton(
            action_frame,
            text="立即登录",
            bg=COLOR_SUCCESS,
            command=self.login
        ).pack(side=tk.RIGHT, padx=5)

        # 配置ttk样式
        self._configure_styles()

    def _create_input_field(self, parent, label, variable, row, show=None):
        """创建输入框组件"""
        frame = tk.Frame(parent, bg=COLOR_BG)
        frame.grid(row=row, column=0, sticky=tk.EW, pady=8)

        # 图标标签
        icon_label = tk.Label(
            frame,
            text=label,
            font=("Segoe UI", 14),
            fg=COLOR_PRIMARY,
            bg=COLOR_BG
        )
        icon_label.pack(side=tk.LEFT, padx=(0, 10))

        # 输入框
        entry = tk.Entry(
            frame,
            textvariable=variable,
            font=("Segoe UI", 12),
            bg="white",
            relief=tk.FLAT,
            insertbackground=COLOR_PRIMARY,
            highlightthickness=2,
            highlightbackground=COLOR_PRIMARY,
            highlightcolor=COLOR_PRIMARY,
            show=show
        )
        entry.pack(fill=tk.X, expand=True, ipady=3)
        return entry

    def _configure_styles(self):
        """配置ttk组件样式"""
        style = ttk.Style()
        style.configure("Custom.TCheckbutton",
                        background=COLOR_BG,
                        foreground=COLOR_LIGHT,
                        font=("Segoe UI", 10))
        style.map("Custom.TCheckbutton",
                  background=[('active', COLOR_BG)])

    def register_new_user(self):
        """注册新用户窗口"""
        register_window = tk.Toplevel(self.root)
        register_window.title("用户注册")
        register_window.configure(bg=COLOR_BG)
        self._center_child_window(register_window, 400, 300)

        # 注册表单
        form_frame = tk.Frame(register_window, bg=COLOR_BG)
        form_frame.pack(expand=True, fill=tk.BOTH, padx=20, pady=20)

        # 用户名
        tk.Label(
            form_frame,
            text="用户名:",
            font=("Segoe UI", 12),
            fg=COLOR_LIGHT,
            bg=COLOR_BG
        ).grid(row=0, column=0, sticky=tk.W, pady=10)

        self.new_username_var = tk.StringVar()
        tk.Entry(
            form_frame,
            textvariable=self.new_username_var,
            font=("Segoe UI", 12),
            bg=COLOR_LIGHT
        ).grid(row=0, column=1, sticky=tk.EW, pady=10)

        # 密码
        tk.Label(
            form_frame,
            text="密码:",
            font=("Segoe UI", 12),
            fg=COLOR_LIGHT,
            bg=COLOR_BG
        ).grid(row=1, column=0, sticky=tk.W, pady=10)

        self.new_password_var = tk.StringVar()
        tk.Entry(
            form_frame,
            textvariable=self.new_password_var,
            show="*",
            font=("Segoe UI", 12),
            bg=COLOR_LIGHT
        ).grid(row=1, column=1, sticky=tk.EW, pady=10)

        # 确认密码
        tk.Label(
            form_frame,
            text="确认密码:",
            font=("Segoe UI", 12),
            fg=COLOR_LIGHT,
            bg=COLOR_BG
        ).grid(row=2, column=0, sticky=tk.W, pady=10)

        self.confirm_password_var = tk.StringVar()
        tk.Entry(
            form_frame,
            textvariable=self.confirm_password_var,
            show="*",
            font=("Segoe UI", 12),
            bg=COLOR_LIGHT
        ).grid(row=2, column=1, sticky=tk.EW, pady=10)

        # 注册按钮
        ModernButton(
            form_frame,
            text="注 册",
            bg=COLOR_SUCCESS,
            command=self.register_user
        ).grid(row=3, column=0, columnspan=2, pady=20, sticky=tk.EW)

        register_window.transient(self.root)
        register_window.grab_set()

    def _center_child_window(self, window, width, height):
        """子窗口居中"""
        screen_width = window.winfo_screenwidth()
        screen_height = window.winfo_screenheight()
        x = (screen_width - width) // 2
        y = (screen_height - height) // 3
        window.geometry(f"{width}x{height}+{x}+{y}")

    def register_user(self):
        """处理用户注册"""
        username = self.new_username_var.get().strip()
        password = self.new_password_var.get()
        confirm_password = self.confirm_password_var.get()

        # 输入验证
        if not username:
            messagebox.showerror("错误", "用户名不能为空", parent=self.root)
            return

        if len(password) < 6:
            messagebox.showerror("错误", "密码长度不能少于6位", parent=self.root)
            return

        if password != confirm_password:
            messagebox.showerror("错误", "两次输入的密码不一致", parent=self.root)
            return

        if username in self.users:
            messagebox.showerror("错误", "用户名已存在", parent=self.root)
            return

        # 添加新用户
        self.users[username] = {
            "password": password,
            "role": "user"
        }
        self._save_user_data()
        messagebox.showinfo("成功", "用户注册成功", parent=self.root)
        self.new_username_var.set("")
        self.new_password_var.set("")
        self.confirm_password_var.set("")

    def admin_login(self):
        """管理员登录验证"""
        password = simpledialog.askstring(
            "管理员登录",
            "请输入管理员密码:",
            show="*",
            parent=self.root
        )
        if password == self.admin_password:
            AdminWindow(self.users, self).run()
        else:
            messagebox.showerror("错误", "密码错误", parent=self.root)

    def change_admin_password(self):
        """修改管理员密码"""
        current = simpledialog.askstring(
            "修改密码",
            "当前密码:",
            show="*",
            parent=self.root
        )
        if current != self.admin_password:
            messagebox.showerror("错误", "当前密码错误", parent=self.root)
            return

        new_pwd = simpledialog.askstring(
            "修改密码",
            "新密码(至少6位):",
            show="*",
            parent=self.root
        )
        if len(new_pwd) < 6:
            messagebox.showerror("错误", "密码长度不足", parent=self.root)
            return

        confirm_pwd = simpledialog.askstring(
            "修改密码",
            "确认新密码:",
            show="*",
            parent=self.root
        )
        if new_pwd != confirm_pwd:
            messagebox.showerror("错误", "密码不一致", parent=self.root)
            return

        self.admin_password = new_pwd
        self.users['admin']['password'] = new_pwd
        self._save_user_data()
        messagebox.showinfo("成功", "密码修改成功", parent=self.root)

    def login(self):
        """用户登录验证"""
        username = self.username_var.get().strip()
        password = self.password_var.get()

        if not username:
            messagebox.showerror("错误", "请输入用户名", parent=self.root)
            return

        if not password:
            messagebox.showerror("错误", "请输入密码", parent=self.root)
            return

        user = self.users.get(username)
        if user and user["password"] == password:
            # 保存记住的凭据（如果勾选了记住密码）
            self.save_remembered_credentials()
            self.root.destroy()
            self.on_login_callback(user["role"])
        else:
            messagebox.showerror("错误", "用户名或密码错误", parent=self.root)

    def save_remembered_credentials(self):
        """保存记住的用户名和密码"""
        if self.remember_var.get():
            try:
                with open("remembered_credentials.json", 'w') as f:
                    json.dump({
                        "username": self.username_var.get(),
                        "password": self.password_var.get(),
                        "remember": True
                    }, f)
            except Exception as e:
                messagebox.showerror("错误", f"保存记住的凭据失败: {str(e)}", parent=self.root)
        else:
            try:
                if os.path.exists("remembered_credentials.json"):
                    os.remove("remembered_credentials.json")
            except Exception as e:
                messagebox.showerror("错误", f"清除记住的凭据失败: {str(e)}", parent=self.root)

    def load_remembered_credentials(self):
        """加载记住的用户名和密码"""
        try:
            if os.path.exists("remembered_credentials.json"):
                with open("remembered_credentials.json", 'r') as f:
                    data = json.load(f)
                    if data.get("remember", False):
                        self.username_var.set(data.get("username", ""))
                        self.password_var.set(data.get("password", ""))
                        self.remember_var.set(True)
        except Exception as e:
            messagebox.showerror("错误", f"加载记住的凭据失败: {str(e)}", parent=self.root)

    def run(self):
        """运行主循环"""
        self.root.mainloop()


class AdminWindow:
    def __init__(self, users, login_window):
        self.users = users
        self.login_window = login_window
        self.root = tk.Toplevel()
        self.root.title("管理员控制台")
        self.root.configure(bg=COLOR_BG)
        self._center_window(0.7, 0.6)
        self.create_widgets()

    def _center_window(self, width_ratio, height_ratio):
        """窗口居中"""
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        width = int(screen_width * width_ratio)
        height = int(screen_height * height_ratio)
        x = (screen_width - width) // 2
        y = (screen_height - height) // 3
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def create_widgets(self):
        """创建管理员界面"""
        main_frame = tk.Frame(self.root, bg=COLOR_BG)
        main_frame.pack(expand=True, fill=tk.BOTH, padx=30, pady=30)

        # 标题
        tk.Label(
            main_frame,
            text="用户管理系统",
            font=("Segoe UI", 20, "bold"),
            fg=COLOR_LIGHT,
            bg=COLOR_BG
        ).pack(pady=(0, 20))

        # 用户列表
        list_frame = tk.Frame(main_frame, bg=COLOR_BG)
        list_frame.pack(fill=tk.BOTH, expand=True)

        self.user_listbox = tk.Listbox(
            list_frame,
            font=("Segoe UI", 12),
            bg="white",
            selectbackground=COLOR_PRIMARY,
            highlightthickness=0
        )
        scrollbar = ttk.Scrollbar(
            list_frame,
            command=self.user_listbox.yview
        )
        self.user_listbox.config(yscrollcommand=scrollbar.set)

        self.user_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.update_user_list()

        # 操作按钮
        button_frame = tk.Frame(main_frame, bg=COLOR_BG)
        button_frame.pack(fill=tk.X, pady=20)

        ModernButton(
            button_frame,
            text="删除用户",
            bg=COLOR_DANGER,
            command=self.delete_user
        ).pack(side=tk.LEFT, padx=5)

        ModernButton(
            button_frame,
            text="修改密码",
            bg=COLOR_WARNING,
            command=self.change_admin_password
        ).pack(side=tk.LEFT, padx=5)

        ModernButton(
            button_frame,
            text="返回登录",
            bg=COLOR_SECONDARY,
            command=self.back_to_login
        ).pack(side=tk.RIGHT, padx=5)

    def update_user_list(self):
        """刷新用户列表"""
        self.user_listbox.delete(0, tk.END)
        for user in self.users:
            if user != "admin":
                self.user_listbox.insert(tk.END, user)

    def delete_user(self):
        """删除用户"""
        selection = self.user_listbox.curselection()
        if not selection:
            messagebox.showinfo("提示", "请选择要删除的用户", parent=self.root)
            return

        username = self.user_listbox.get(selection)
        del self.login_window.users[username]
        self.login_window._save_user_data()
        self.update_user_list()
        messagebox.showinfo("成功", f"已删除用户: {username}", parent=self.root)

    def change_admin_password(self):
        """修改管理员密码"""
        self.login_window.change_admin_password()

    def back_to_login(self):
        """返回登录界面"""
        self.root.destroy()

    def run(self):
        """运行窗口"""
        self.root.transient(self.login_window.root)
        self.root.grab_set()
        self.root.wait_window()


if __name__ == "__main__":
    def on_login(role):
        print(f"登录成功，用户类型: {role}")


    login_app = LoginWindow(on_login)
    login_app.run()