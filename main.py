#!/usr/bin/env python
# -*- coding: utf-8 -*-
# @Time    : 2025/09/14
# @Author  : ysy
# @Email   : xxx@qq.com 
# @Detail  : RAR压缩解压工具
# @Software: PyCharm

import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import subprocess
import platform
import threading

class RarTool:
    def __init__(self, root):
        self.root = root
        self.root.title("HIPP-RAR工具")
        self.root.geometry("600x400")
        self.root.resizable(True, True)
        
        # 设置中文字体支持
        self.set_fonts()
        
        # 找到适合当前系统的RAR和UNRAR可执行文件
        self.rar_path, self.unrar_path = self.find_rar_executables()
        
        # 创建界面
        self.create_widgets()
        
        # 显示RAR版本信息
        self.show_rar_version()
    
    def set_fonts(self):
        # 为确保中文显示正常
        if platform.system() == 'Windows':
            self.default_font = ('SimHei', 10)
        else:
            self.default_font = ('Arial Unicode MS', 10)
    
    def find_rar_executables(self):
        # 获取当前系统信息
        system = platform.system()
        machine = platform.machine()
        
        # 确定RAR可执行文件路径
        # 处理PyInstaller打包后的路径问题
        try:
            # 尝试获取PyInstaller打包环境的临时目录
            # 这里使用getattr来避免静态分析错误
            base_dir = getattr(sys, '_MEIPASS', None)
            if base_dir is not None:
                # 运行在打包后的环境中
                bin_dir = os.path.join(base_dir, "bin")
                
                # 如果在_meipass中找不到bin目录，尝试在应用程序资源目录中查找
                if not os.path.exists(bin_dir):
                    # 在macOS应用程序包中，Resources目录通常位于Contents/Resources
                    if system == 'Darwin':  # macOS
                        app_path = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                        resources_dir = os.path.join(app_path, "Resources")
                        if os.path.exists(resources_dir):
                            bin_dir = os.path.join(resources_dir, "bin")
            else:
                # 运行在普通Python环境中
                base_dir = os.path.dirname(os.path.abspath(__file__))
                bin_dir = os.path.join(base_dir, "bin")
        except Exception:
            # 如果出现任何异常，回退到普通Python环境路径
            base_dir = os.path.dirname(os.path.abspath(__file__))
            bin_dir = os.path.join(base_dir, "bin")
        
        # 根据系统选择合适的RAR版本
        if system == 'Darwin':  # macOS
            if 'arm' in machine.lower() or 'aarch64' in machine.lower():
                rar_dir = os.path.join(bin_dir, "rar-macos-arm-712")
            else:
                rar_dir = os.path.join(bin_dir, "rar-macos-x64-712")
        elif system == 'Linux':
            rar_dir = os.path.join(bin_dir, "rarlinux-x64-712")
        elif system == 'FreeBSD' or system == 'NetBSD' or system == 'OpenBSD':
            rar_dir = os.path.join(bin_dir, "rar-bsd")
        else:
            # 默认使用BSD版本
            rar_dir = os.path.join(bin_dir, "rar-bsd")
        
        # 确保路径存在
        if not os.path.exists(rar_dir):
            # 如果指定的目录不存在，尝试使用bin目录下的其他可用版本
            for item in os.listdir(bin_dir):
                item_path = os.path.join(bin_dir, item)
                if os.path.isdir(item_path) and ('rar' in item.lower()):
                    rar_dir = item_path
                    break
        
        # 设置RAR和UNRAR可执行文件的完整路径
        rar_path = os.path.join(rar_dir, "rar")
        unrar_path = os.path.join(rar_dir, "unrar")
        
        # 确保可执行文件有执行权限
        if os.path.exists(rar_path):
            os.chmod(rar_path, 0o755)
        if os.path.exists(unrar_path):
            os.chmod(unrar_path, 0o755)
        
        return rar_path, unrar_path
    
    def create_widgets(self):
        # 创建标签页
        tab_control = ttk.Notebook(self.root)
        
        # 解压标签页
        self.unrar_tab = ttk.Frame(tab_control)
        tab_control.add(self.unrar_tab, text="解压")
        
        # 压缩标签页
        self.rar_tab = ttk.Frame(tab_control)
        tab_control.add(self.rar_tab, text="压缩")
        
        # 版本信息标签页
        self.info_tab = ttk.Frame(tab_control)
        tab_control.add(self.info_tab, text="关于")
        
        tab_control.pack(expand=1, fill="both")
        
        # 创建解压界面
        self.create_unrar_tab()
        
        # 创建压缩界面
        self.create_rar_tab()
        
        # 创建关于界面
        self.create_info_tab()
    
    def create_unrar_tab(self):
        # 使用统一的框架和grid布局来优化整体对齐
        main_frame = ttk.Frame(self.unrar_tab, padding=(10, 10))
        main_frame.pack(fill="both", expand=True)
        
        # 选择文件行
        row = 0
        ttk.Label(main_frame, text="选择RAR文件:", font=self.default_font, width=12).grid(
            row=row, column=0, sticky="w", padx=5, pady=5)
        
        self.unrar_file_path = tk.StringVar()
        ttk.Entry(main_frame, textvariable=self.unrar_file_path).grid(
            row=row, column=1, sticky="ew", padx=5, pady=5)
        
        ttk.Button(main_frame, text="选择文件", command=self.select_unrar_file, width=10).grid(
            row=row, column=2, padx=5, pady=5)
        
        # 输出目录行
        row += 1
        ttk.Label(main_frame, text="输出目录:", font=self.default_font, width=12).grid(
            row=row, column=0, sticky="w", padx=5, pady=5)
        
        self.unrar_output_path = tk.StringVar()
        # 默认输出到桌面
        desktop_path = os.path.expanduser("~/Desktop")
        self.unrar_output_path.set(desktop_path)
        
        ttk.Entry(main_frame, textvariable=self.unrar_output_path).grid(
            row=row, column=1, sticky="ew", padx=5, pady=5)
        
        ttk.Button(main_frame, text="浏览", command=self.select_unrar_output, width=10).grid(
            row=row, column=2, padx=5, pady=5)
        
        # 密码行
        row += 1
        ttk.Label(main_frame, text="密码:", font=self.default_font, width=12).grid(
            row=row, column=0, sticky="w", padx=5, pady=5)
        
        self.unrar_password = tk.StringVar()
        ttk.Entry(main_frame, textvariable=self.unrar_password, show="*", width=20).grid(
            row=row, column=1, sticky="w", padx=5, pady=5)
        
        # 设置列权重，使输入框能够随窗口大小变化
        main_frame.columnconfigure(1, weight=1)
        
        # 解压按钮 - 居中显示
        row += 1
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=row, column=0, columnspan=3, pady=15)
        ttk.Button(button_frame, text="开始解压", command=self.start_unrar_thread, width=15).pack(
            padx=5, pady=5)
        
        # 进度条
        row += 1
        self.unrar_progress_var = tk.DoubleVar()
        self.unrar_progress = ttk.Progressbar(main_frame, variable=self.unrar_progress_var, maximum=100)
        self.unrar_progress.grid(
            row=row, column=0, columnspan=3, sticky="ew", padx=5, pady=5)
        
        # 状态文本
        row += 1
        self.unrar_status = tk.StringVar()
        ttk.Label(main_frame, textvariable=self.unrar_status, font=self.default_font).grid(
            row=row, column=0, columnspan=3, sticky="w", padx=5, pady=5)
    
    def create_rar_tab(self):
        # 创建主框架
        main_frame = ttk.Frame(self.rar_tab)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # 设置列权重，使输入框能够随窗口变化
        main_frame.columnconfigure(1, weight=1)
        
        # 选择文件/文件夹行
        ttk.Label(main_frame, text="选择文件/文件夹:", font=self.default_font, width=12, anchor="w").grid(row=0, column=0, padx=(0, 5), pady=5, sticky="w")
        
        self.rar_source_path = tk.StringVar()
        ttk.Entry(main_frame, textvariable=self.rar_source_path).grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        
        ttk.Button(main_frame, text="浏览", command=self.select_rar_source).grid(row=0, column=2, padx=(5, 0), pady=5)
        
        # 输出文件行
        ttk.Label(main_frame, text="保存路径:", font=self.default_font, width=12, anchor="w").grid(row=1, column=0, padx=(0, 5), pady=5, sticky="w")
        
        self.rar_output_path = tk.StringVar()
        # 默认输出到桌面
        desktop_path = os.path.expanduser("~/Desktop")
        self.rar_output_path.set(os.path.join(desktop_path, "archive.rar"))
        
        ttk.Entry(main_frame, textvariable=self.rar_output_path).grid(row=1, column=1, padx=5, pady=5, sticky="ew")
        
        ttk.Button(main_frame, text="浏览", command=self.select_rar_output).grid(row=1, column=2, padx=(5, 0), pady=5)
        
        # 压缩级别行
        ttk.Label(main_frame, text="压缩级别:", font=self.default_font, width=12, anchor="w").grid(row=2, column=0, padx=(0, 5), pady=5, sticky="w")
        
        self.rar_level = tk.StringVar(value="3")
        level_values = ["0", "1", "2", "3", "4", "5"]
        ttk.Combobox(main_frame, textvariable=self.rar_level, values=level_values, width=5).grid(row=2, column=1, padx=5, pady=5, sticky="w")
        
        # 密码行
        ttk.Label(main_frame, text="密码:", font=self.default_font, width=12, anchor="w").grid(row=3, column=0, padx=(0, 5), pady=5, sticky="w")
        
        self.rar_password = tk.StringVar()
        ttk.Entry(main_frame, textvariable=self.rar_password, show="*", width=30).grid(row=3, column=1, padx=5, pady=5, sticky="w")
        
        # 压缩按钮 - 居中显示
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=4, column=0, columnspan=3, pady=15)
        button_frame.columnconfigure(0, weight=1)
        button_frame.columnconfigure(2, weight=1)
        
        ttk.Button(button_frame, text="开始压缩", command=self.start_rar_thread, width=15).grid(row=0, column=1, pady=5)
        
        # 进度条
        self.rar_progress_var = tk.DoubleVar()
        self.rar_progress = ttk.Progressbar(main_frame, variable=self.rar_progress_var, maximum=100)
        self.rar_progress.grid(row=5, column=0, columnspan=3, padx=5, pady=5, sticky="ew")
        
        # 状态文本
        self.rar_status = tk.StringVar()
        ttk.Label(main_frame, textvariable=self.rar_status, font=self.default_font).grid(row=6, column=0, columnspan=3, padx=5, pady=5, sticky="w")
    
    def create_info_tab(self):
        # 创建文本框显示版本信息
        self.info_text = tk.Text(self.info_tab, wrap=tk.WORD, font=self.default_font)
        self.info_text.pack(fill="both", expand=True, padx=10, pady=10)
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(self.info_text, command=self.info_text.yview)
        scrollbar.pack(side="right", fill="y")
        self.info_text.config(yscrollcommand=scrollbar.set)
        
        # 初始信息
        self.info_text.insert(tk.END, "HIPP-RAR工具\n\n")
        self.info_text.insert(tk.END, "一个基于RAR命令行工具的图形界面程序，支持压缩和解压RAR文件。\n\n")
        self.info_text.insert(tk.END, "加载RAR版本信息中...\n")
        
        # 设置文本框为只读
        self.info_text.config(state=tk.DISABLED)
    
    def select_unrar_file(self):
        try:
            # 针对macOS的特殊处理，请求文件访问权限
            if platform.system() == 'Darwin':
                # 优化权限提示信息，使其更简洁明了
                messagebox.showinfo(
                    "权限提示", 
                    "请确保此应用程序已获得文件访问权限。\n\n"+
                    "macOS系统: 系统偏好设置 -> 安全性与隐私 -> 隐私 -> 文件和文件夹"
                )
            
            # 简化文件类型过滤器，避免可能的兼容性问题
            # 分步进行，先尝试简单的文件选择方式
            try:
                # 简化文件类型列表，可能某些特殊文件类型过滤会导致问题
                file_path = filedialog.askopenfilename(
                    title="选择RAR文件",
                    # filetypes=[
                    #     ("所有支持的文件", "*.rar *.part*.rar *.exe"),
                    #     ("所有文件", "*.*")
                    # ],
                    # # 不设置初始目录，使用系统默认目录可能更稳定
                    # parent=self.root
                )
            except Exception as e1:
                # 如果出错，尝试更简单的模式，只过滤RAR文件
                print(f"第一次尝试选择文件失败：{str(e1)}")
                try:
                    # 最简化的文件选择模式
                    file_path = filedialog.askopenfilename(
                        title="选择RAR文件",
                        # parent=self.root
                    )
                except Exception as e2:
                    # 如果仍然失败，使用绝对基础的方式，不指定任何参数
                    print(f"第二次尝试选择文件失败：{str(e2)}")
                    file_path = filedialog.askopenfilename()
            
            # 如果用户选择了文件，则更新输入框
            if file_path:
                try:
                    self.unrar_file_path.set(file_path)
                    # 自动设置输出目录为与RAR文件相同的目录
                    output_dir = os.path.dirname(file_path)
                    self.unrar_output_path.set(output_dir)
                except Exception as e:
                    print(f"设置文件路径时出错：{str(e)}")
                    # 即使设置路径失败也不要让整个功能崩溃
                    messagebox.showwarning("警告", "文件已选择，但无法自动设置输出目录。")
        except Exception as e:
            # 捕获任何可能的异常并显示更友好的错误信息
            error_msg = f"选择文件时发生错误：{str(e)}"
            print(error_msg)  # 在控制台输出详细错误信息，便于调试
            # 使用更友好的错误提示，避免程序崩溃
            messagebox.showerror("错误", "选择文件时出现问题。\n\n请确保应用程序已获得文件访问权限，或尝试重新启动应用程序后再试。")
    
    def select_unrar_output(self):
        try:
            # 针对macOS系统添加权限提示
            if platform.system() == 'Darwin':
                messagebox.showinfo(
                    "权限提示", 
                    "请确保此应用程序已获得文件访问权限，否则可能无法选择输出目录。\n\n"+
                    "macOS系统: 系统偏好设置 -> 安全性与隐私 -> 隐私 -> 文件和文件夹"
                )
            
            dir_path = filedialog.askdirectory(title="选择输出目录")
            if dir_path:
                self.unrar_output_path.set(dir_path)
        except Exception as e:
            # 捕获任何可能的异常并显示友好的错误信息
            error_msg = f"选择输出目录时发生错误：{str(e)}"
            print(error_msg)  # 在控制台输出详细错误信息，便于调试
            messagebox.showerror("错误", "选择输出目录时出现问题。\n\n请确保应用程序已获得文件访问权限，或尝试选择其他目录。")
    
    def select_rar_source(self):
        try:
            # 提供选择文件或文件夹的选项
            choice = messagebox.askyesnocancel("选择", "是否选择文件夹？\n\n[是]: 选择文件夹\n[否]: 选择文件\n[取消]: 取消操作")
            
            if choice is None:  # 取消
                return
            elif choice:  # 选择文件夹
                path = filedialog.askdirectory(title="选择文件夹")
            else:  # 选择文件
                # 针对macOS系统添加权限提示
                if platform.system() == 'Darwin':
                    # 为文件选择也添加权限提示
                    messagebox.showinfo(
                        "权限提示", 
                        "请确保此应用程序已获得文件访问权限，否则可能无法选择文件。\n\n"+
                        "macOS系统: 系统偏好设置 -> 安全性与隐私 -> 隐私 -> 文件和文件夹"
                    )
                
                try:
                    # 尝试使用更简洁的方式进行文件选择，避免创建额外窗口
                    # 在较旧的Tkinter版本中，askopenfilename可能不支持multiple参数
                    # 这里使用一个更兼容的方式
                    paths = []
                    while True:
                        file_path = filedialog.askopenfilename(
                            title="选择文件（选择完后按取消结束）",
                            filetypes=[("所有文件", "*.*")]
                        )
                        if not file_path:  # 用户取消
                            break
                        paths.append(file_path)
                    
                    # 如果选择了文件，用分号分隔
                    if paths:
                        path = ";".join(paths)
                    else:
                        path = ""
                except Exception as e:
                    # 如果出现任何错误，使用基本的文件选择对话框
                    error_msg = f"多选文件时发生错误：{str(e)}"
                    print(error_msg)  # 在控制台输出详细错误信息，便于调试
                    # 使用备用方法
                    path = filedialog.askopenfilename(
                        title="选择文件",
                        filetypes=[("所有文件", "*.*")]
                    )
            
            if path:
                self.rar_source_path.set(path)
        except Exception as e:
            # 捕获任何可能的异常并显示友好的错误信息
            error_msg = f"选择源文件/文件夹时发生错误：{str(e)}"
            print(error_msg)  # 在控制台输出详细错误信息，便于调试
            messagebox.showerror("错误", "选择文件/文件夹时出现问题。\n\n请确保应用程序已获得文件访问权限，或尝试选择其他文件/文件夹。")
    
    def select_rar_output(self):
        try:
            # 针对macOS系统添加权限提示
            if platform.system() == 'Darwin':
                messagebox.showinfo(
                    "权限提示", 
                    "请确保此应用程序已获得文件访问权限，否则可能无法选择输出文件。\n\n"+
                    "macOS系统: 系统偏好设置 -> 安全性与隐私 -> 隐私 -> 文件和文件夹"
                )
            
            file_path = filedialog.asksaveasfilename(
                title="保存RAR文件",
                defaultextension=".rar",
                filetypes=[("RAR文件", "*.rar"), ("所有文件", "*.*")]
            )
            if file_path:
                self.rar_output_path.set(file_path)
        except Exception as e:
            # 捕获任何可能的异常并显示友好的错误信息
            error_msg = f"选择输出文件时发生错误：{str(e)}"
            print(error_msg)  # 在控制台输出详细错误信息，便于调试
            messagebox.showerror("错误", "选择输出文件时出现问题。\n\n请确保应用程序已获得文件访问权限，或尝试选择其他位置。")

    
    def start_unrar_thread(self):
        # 检查文件和目录是否存在
        if not self.unrar_file_path.get():
            messagebox.showerror("错误", "请先选择要解压的RAR文件！")
            return
        
        if not os.path.exists(self.unrar_file_path.get()):
            messagebox.showerror("错误", "RAR文件不存在！")
            return
        
        # 针对macOS系统的权限提示（不进行严格的文件打开测试，与压缩操作保持一致）
        if platform.system() == 'Darwin':
            # 简单提示用户确保已授予文件访问权限，而不进行严格的检查
            pass
        
        if not os.path.exists(self.unrar_output_path.get()):
            try:
                os.makedirs(self.unrar_output_path.get())
            except Exception as e:
                messagebox.showerror("错误", f"创建输出目录失败：{str(e)}")
                return
        
        # 检查RAR可执行文件是否存在
        if not os.path.exists(self.unrar_path):
            messagebox.showerror("错误", "未找到UNRAR可执行文件！")
            return
        
        # 启动解压线程
        self.unrar_progress_var.set(0)
        self.unrar_status.set("准备解压...")
        
        thread = threading.Thread(target=self.unrar_file)
        thread.daemon = True
        thread.start()
    
    def unrar_file(self):
        try:
            # 构建命令行参数
            cmd = [self.unrar_path, "x", "-y"]
            
            # 添加密码参数
            password = self.unrar_password.get()
            if password:
                cmd.extend(["-p" + password])
            
            # 添加文件路径和输出目录
            cmd.extend([self.unrar_file_path.get(), self.unrar_output_path.get()])
            
            # 更新状态
            self.root.after(0, lambda: self.unrar_status.set("解压中..."))
            
            # 执行命令
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True
            )
            
            # 读取输出并更新进度（简单实现）
            output = ""
            if process.stdout:
                try:
                    for line in process.stdout:
                        if line:
                            output += line
                            # 简单的进度更新逻辑
                            if "Extracting" in line:
                                self.root.after(0, lambda: self.unrar_progress_var.set(
                                    min(self.unrar_progress_var.get() + 1, 95)
                                ))
                except Exception:
                    pass
            
            # 等待进程完成
            process.wait()
            
            # 检查返回码
            if process.returncode == 0:
                self.root.after(0, lambda: self.unrar_progress_var.set(100))
                self.root.after(0, lambda: self.unrar_status.set("解压完成！"))
                self.root.after(100, lambda: messagebox.showinfo("成功", "解压完成！"))
            else:
                error = "未知错误"
                if process.stderr:
                    try:
                        error_output = process.stderr.read()
                        if error_output:
                            error = error_output
                    except Exception:
                        pass
                
                # 检测是否需要密码（常见的密码相关错误信息）
                if ("password" in error.lower() or "密码" in error or 
                    "encrypted" in error.lower() or "加密" in error or
                    "enter password" in error.lower()):
                    # 需要在主线程中显示对话框
                    self.root.after(0, self.prompt_for_password)
                else:
                    self.root.after(0, lambda: self.unrar_status.set(f"解压失败：{error}"))
                    self.root.after(100, lambda: messagebox.showerror("错误", f"解压失败：{error}"))
                
        except Exception as e:
            self.root.after(0, lambda: self.unrar_status.set(f"解压失败：{str(e)}"))
            self.root.after(100, lambda: messagebox.showerror("错误", f"解压失败：{str(e)}"))
    
    def prompt_for_password(self):
        """提示用户输入密码并重试解压"""
        # 创建密码输入对话框
        password_dialog = tk.Toplevel(self.root)
        password_dialog.title("需要密码")
        password_dialog.geometry("300x150")
        password_dialog.resizable(False, False)
        password_dialog.wm_attributes("-topmost", 1)  # 对话框置顶
        
        # 确保对话框显示在主窗口中央
        password_dialog.update_idletasks()
        width = password_dialog.winfo_width()
        height = password_dialog.winfo_height()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (width // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (height // 2)
        password_dialog.geometry(f"{width}x{height}+{x}+{y}")
        
        # 添加标签
        ttk.Label(password_dialog, text="此RAR文件已加密，请输入密码：", 
                 font=self.default_font).pack(padx=10, pady=10)
        
        # 添加密码输入框
        password_var = tk.StringVar()
        password_entry = ttk.Entry(password_dialog, textvariable=password_var, show="*", width=25)
        password_entry.pack(padx=10, pady=5)
        password_entry.focus_set()  # 自动聚焦
        
        # 添加按钮框架
        button_frame = ttk.Frame(password_dialog)
        button_frame.pack(fill="x", padx=10, pady=10)
        
        def on_ok():
            """确认密码并重新解压"""
            new_password = password_var.get()
            if new_password:
                self.unrar_password.set(new_password)  # 更新密码
                password_dialog.destroy()
                # 重新开始解压线程
                self.unrar_progress_var.set(0)
                thread = threading.Thread(target=self.unrar_file)
                thread.daemon = True
                thread.start()
            else:
                messagebox.showwarning("警告", "密码不能为空！")
        
        def on_cancel():
            """取消解压"""
            password_dialog.destroy()
            self.unrar_status.set("解压已取消")
        
        # 添加按钮
        ttk.Button(button_frame, text="确定", command=on_ok).pack(side="left", padx=5, expand=True)
        ttk.Button(button_frame, text="取消", command=on_cancel).pack(side="left", padx=5, expand=True)
        
        # 绑定回车键触发确定按钮
        password_dialog.bind("<Return>", lambda event: on_ok())
        # 绑定ESC键触发取消按钮
        password_dialog.bind("<Escape>", lambda event: on_cancel())
        
        # 模态对话框
        password_dialog.transient(self.root)  # 设置为主窗口的子窗口
        password_dialog.grab_set()  # 阻止用户操作主窗口
        self.root.wait_window(password_dialog)  # 等待对话框关闭
    
    def start_rar_thread(self):
        # 检查源文件/文件夹是否存在
        source_path = self.rar_source_path.get()
        
        # 处理多个文件的情况
        if ";" in source_path:
            paths = [p.strip() for p in source_path.split(";")]
            all_exist = all(os.path.exists(path) for path in paths if path)
        else:
            all_exist = os.path.exists(source_path)
        
        if not all_exist:
            messagebox.showerror("错误", "源文件/文件夹不存在！")
            return
        
        # 确保输出目录存在
        output_dir = os.path.dirname(self.rar_output_path.get())
        if not os.path.exists(output_dir):
            try:
                os.makedirs(output_dir)
            except Exception as e:
                messagebox.showerror("错误", f"创建输出目录失败：{str(e)}")
                return
        
        # 检查RAR可执行文件是否存在
        if not os.path.exists(self.rar_path):
            messagebox.showerror("错误", "未找到RAR可执行文件！")
            return
        
        # 启动压缩线程
        self.rar_progress_var.set(0)
        self.rar_status.set("准备压缩...")
        
        thread = threading.Thread(target=self.rar_files)
        thread.daemon = True
        thread.start()
    
    def rar_files(self):
        try:
            # 获取源路径和输出路径
            source_path = self.rar_source_path.get()
            output_path = self.rar_output_path.get()
            
            # 构建命令行参数
            cmd = [self.rar_path, "a", "-m" + self.rar_level.get()]
            
            # 添加密码参数
            password = self.rar_password.get()
            if password:
                cmd.extend(["-p" + password])
            
            # 检查源路径是否存在并确定工作目录
            working_dir = None
            items_to_compress = []
            
            # 处理多个文件或单个文件/目录
            if ";" in source_path:
                # 处理多个文件
                paths = []
                for p in source_path.split(';'):
                    p_strip = p.strip()
                    if p_strip:
                        paths.append(p_strip)
                
                if not paths:
                    self.root.after(0, lambda: self.rar_status.set("错误：源文件列表为空"))
                    self.root.after(100, lambda: messagebox.showerror("错误", "源文件列表为空"))
                    return
                
                # 检查所有文件是否存在
                all_exist = True
                for path in paths:
                    if not os.path.exists(path):
                        all_exist = False
                        break
                
                if not all_exist:
                    self.root.after(0, lambda: self.rar_status.set("错误：部分源文件不存在"))
                    self.root.after(100, lambda: messagebox.showerror("错误", "部分源文件不存在"))
                    return
                
                # 使用第一个文件的目录作为工作目录
                working_dir = os.path.dirname(os.path.abspath(paths[0]))
                if not working_dir:
                    working_dir = '.'
                
                # 添加所有文件的相对路径
                for path in paths:
                    items_to_compress.append(os.path.relpath(path, working_dir))
            else:
                # 处理单个文件或目录
                if not os.path.exists(source_path):
                    self.root.after(0, lambda: self.rar_status.set("错误：源文件/目录不存在"))
                    self.root.after(100, lambda: messagebox.showerror("错误", "源文件/目录不存在"))
                    return
                
                abs_source = os.path.abspath(source_path)
                if os.path.isdir(abs_source):
                    # 如果是目录，进入该目录并压缩所有内容
                    working_dir = abs_source
                    items_to_compress = ['.']  # 压缩当前目录下的所有内容
                else:
                    # 如果是文件，使用其父目录作为工作目录
                    working_dir = os.path.dirname(abs_source)
                    if not working_dir:
                        working_dir = '.'
                    items_to_compress = [os.path.basename(abs_source)]
            
            # 添加输出文件路径（使用绝对路径避免工作目录影响）
            cmd.append(os.path.abspath(output_path))
            
            # 添加要压缩的项目
            cmd.extend(items_to_compress)
            
            # 更新状态
            self.root.after(0, lambda: self.rar_status.set("压缩中..."))
            
            # 执行命令，设置工作目录
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True,
                cwd=working_dir  # 设置工作目录
            )
            
            # 读取输出并更新进度（简单实现）
            output = ""
            if process.stdout:
                try:
                    for line in process.stdout:
                        if line:
                            output += line
                            # 简单的进度更新逻辑
                            if "Adding" in line or "Compressing" in line:
                                self.root.after(0, lambda: self.rar_progress_var.set(
                                    min(self.rar_progress_var.get() + 1, 95)
                                ))
                except Exception:
                    pass
            
            # 等待进程完成
            process.wait()
            
            # 检查返回码
            if process.returncode == 0:
                self.root.after(0, lambda: self.rar_progress_var.set(100))
                self.root.after(0, lambda: self.rar_status.set("压缩完成！"))
                self.root.after(100, lambda: messagebox.showinfo("成功", "压缩完成！"))
            else:
                error = "未知错误"
                if process.stderr:
                    try:
                        error_output = process.stderr.read()
                        if error_output:
                            error = error_output
                    except Exception:
                        pass
                self.root.after(0, lambda: self.rar_status.set(f"压缩失败：{error}"))
                self.root.after(100, lambda: messagebox.showerror("错误", f"压缩失败：{error}"))
                
        except Exception as e:
            self.root.after(0, lambda: self.rar_status.set(f"压缩失败：{str(e)}"))
            self.root.after(100, lambda: messagebox.showerror("错误", f"压缩失败：{str(e)}"))
    
    def show_rar_version(self):
        try:
            # 获取RAR版本信息
            if os.path.exists(self.rar_path):
                process = subprocess.Popen(
                    [self.rar_path],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                    universal_newlines=True
                )
                
                # 安全地读取输出
                stdout_output = ""
                stderr_output = ""
                
                if process.stdout:
                    try:
                        stdout_output = process.stdout.read()
                    except Exception:
                        pass
                
                if process.stderr:
                    try:
                        stderr_output = process.stderr.read()
                    except Exception:
                        pass
                
                output = stdout_output or stderr_output or "无法获取版本信息"
                
                # 更新信息标签页
                self.root.after(0, lambda: self.update_info_text(output))
                
        except Exception as e:
            self.root.after(0, lambda: self.update_info_text(f"无法获取RAR版本信息：{str(e)}"))
    
    def update_info_text(self, text):
        # 启用文本框
        self.info_text.config(state=tk.NORMAL)
        
        # 清空并添加新内容
        self.info_text.delete(1.0, tk.END)
        self.info_text.insert(tk.END, "HIPP-RAR工具\n\n")
        self.info_text.insert(tk.END, "一个基于RAR命令行工具的图形界面程序，支持压缩和解压RAR文件。\n"
        "仅用于研究学习，请在试用期内使用。\n"
        "作者：in\n"
        "邮箱：yinshunyao@qq.com\n"
        "微信：17302868369\n\n")
        self.info_text.insert(tk.END, "RAR版本信息：\n")
        self.info_text.insert(tk.END, text)
        
        # 再次设置为只读
        self.info_text.config(state=tk.DISABLED)

if __name__ == "__main__":
    # 确保中文显示正常
    root = tk.Tk()
    app = RarTool(root)
    root.mainloop()
