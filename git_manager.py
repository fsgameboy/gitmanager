#!/usr/bin/env python3
# git_manager_gui.py
import tkinter as tk
from tkinter import messagebox, filedialog
import threading
import os
import sys

try:
    import ttkbootstrap as ttk
    from ttkbootstrap.constants import *
    from ttkbootstrap.scrolled import ScrolledText
except ImportError:
    print("请先安装: pip install ttkbootstrap")
    sys.exit(1)

try:
    import git
    from git import Repo
except ImportError:
    print("请先安装: pip install GitPython")
    sys.exit(1)

class GitGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Git 管理工具")
        self.repo = None
        
        # 配置窗口大小
        self.root.geometry("900x650")
        
        # 主容器
        main_frame = ttk.Frame(root, padding=15)
        main_frame.pack(fill=BOTH, expand=YES)
        
        # 标题
        title_label = ttk.Label(
            main_frame, 
            text="🚀 Git 管理工具", 
            font=("Arial", 18, "bold"),
            bootstyle="inverse-primary"
        )
        title_label.pack(pady=(0, 15))
        
        # 仓库路径选择区域
        path_frame = ttk.Labelframe(main_frame, text="� 仓库路径", padding=10, bootstyle="info")
        path_frame.pack(fill=X, pady=(0, 10))
        
        path_inner = ttk.Frame(path_frame)
        path_inner.pack(fill=X)
        
        self.path_var = tk.StringVar(value=os.getcwd())
        path_entry = ttk.Entry(path_inner, textvariable=self.path_var, font=("Arial", 10))
        path_entry.pack(side=LEFT, fill=X, expand=YES, padx=(0, 5))
        
        ttk.Button(
            path_inner, 
            text="浏览", 
            command=self.select_directory,
            bootstyle="secondary-outline",
            width=8
        ).pack(side=LEFT, padx=2)
        
        ttk.Button(
            path_inner, 
            text="加载", 
            command=self.load_repo,
            bootstyle="info",
            width=8
        ).pack(side=LEFT, padx=2)
        
        # 操作按钮区域
        btn_frame = ttk.Labelframe(main_frame, text="⚡ 操作", padding=10, bootstyle="primary")
        btn_frame.pack(fill=X, pady=(0, 10))
        
        btn_inner = ttk.Frame(btn_frame)
        btn_inner.pack()
        
        buttons = [
            ("🔄 状态", self.show_status, "info"),
            ("📝 提交", self.show_commit_dialog, "success"),
            ("📤 推送", self.push, "warning"),
            ("📥 拉取", self.pull, "primary"),
            ("📋 历史", self.show_log, "secondary"),
            ("🌐 远程", self.manage_remotes, "dark"),
            ("📦 克隆", self.clone_repo, "info"),
            ("⏮️ 回退", self.reset_commit, "danger")
        ]
        
        # 分两行显示按钮
        for i, (text, cmd, style) in enumerate(buttons):
            row = i // 4  # 每行4个按钮
            col = i % 4
            ttk.Button(
                btn_inner,
                text=text,
                command=cmd,
                bootstyle=style,
                width=12
            ).grid(row=row, column=col, padx=5, pady=5)
        
        # 输出区域
        output_frame = ttk.Labelframe(main_frame, text="📊 输出日志", padding=10, bootstyle="success")
        output_frame.pack(fill=BOTH, expand=YES)
        
        self.output = ScrolledText(
            output_frame,
            height=20,
            autohide=True,
            bootstyle="dark"
        )
        self.output.pack(fill=BOTH, expand=YES)
        # 设置文本框的字体
        self.output.text.configure(font=("Consolas", 10))
        
        # 初始加载
        self.load_repo()
    
    def select_directory(self):
        path = filedialog.askdirectory()
        if path:
            self.path_var.set(path)
    
    def load_repo(self):
        path = self.path_var.get()
        try:
            self.repo = Repo(path)
            if self.repo.bare:
                raise ValueError("裸仓库")
            
            # 检查是否有提交记录
            try:
                branch_name = self.repo.active_branch.name
                self.append_output(f"✓ 已加载仓库: {path}\n当前分支: {branch_name}\n")
            except (ValueError, TypeError):
                self.append_output(f"✓ 已加载仓库: {path}\n⚠ 空仓库（无提交记录）\n")
        except Exception as e:
            self.repo = None
            self.append_output(f"✗ 无法加载仓库: {e}\n")
            messagebox.showerror("错误", f"无效的Git仓库: {e}")
    
    def append_output(self, text):
        self.output.insert(tk.END, text)
        self.output.see(tk.END)
    
    def show_status(self):
        if not self.repo:
            messagebox.showwarning("警告", "请先加载有效仓库")
            return
        
        self.append_output("\n== 仓库状态 ==\n")
        
        try:
            branch_name = self.repo.active_branch.name
            self.append_output(f"分支: {branch_name}\n")
        except (ValueError, TypeError):
            self.append_output("分支: (空仓库)\n")
        
        if self.repo.untracked_files:
            self.append_output(f"未跟踪文件 ({len(self.repo.untracked_files)}):\n")
            for f in self.repo.untracked_files[:5]:
                self.append_output(f"  ? {f}\n")
        
        try:
            if self.repo.is_dirty():
                diff = self.repo.index.diff(None)
                try:
                    staged = self.repo.index.diff("HEAD")
                    if staged:
                        self.append_output(f"已暂存 ({len(staged)}):\n")
                        for d in staged:
                            self.append_output(f"  + {d.a_path}\n")
                except:
                    # 空仓库没有HEAD
                    pass
                if diff:
                    self.append_output(f"未暂存 ({len(diff)}):\n")
                    for d in diff:
                        self.append_output(f"  - {d.a_path}\n")
            else:
                self.append_output("✓ 工作区干净\n")
        except Exception as e:
            self.append_output(f"⚠ 无法检查状态: {e}\n")
    
    def show_commit_dialog(self):
        if not self.repo:
            messagebox.showwarning("警告", "请先加载有效仓库")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("提交更改")
        dialog.geometry("500x300")
        
        frame = ttk.Frame(dialog, padding=20)
        frame.pack(fill=BOTH, expand=YES)
        
        ttk.Label(frame, text="📝 提交信息", font=("Arial", 12, "bold")).pack(pady=(0, 10))
        
        message = tk.Text(frame, height=8, width=50, font=("Arial", 10))
        message.pack(padx=10, pady=5, fill=BOTH, expand=YES)
        
        var_add_all = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            frame, 
            text="添加所有更改 (git add -A)", 
            variable=var_add_all,
            bootstyle="success-round-toggle"
        ).pack(pady=10)
        
        def do_commit():
            msg = message.get("1.0", tk.END).strip()
            if not msg:
                messagebox.showwarning("警告", "提交信息不能为空")
                return
            
            try:
                if var_add_all.get():
                    self.repo.git.add(A=True)
                self.repo.index.commit(msg)
                self.append_output(f"✓ 提交成功: {msg}\n")
                dialog.destroy()
            except Exception as e:
                messagebox.showerror("错误", f"提交失败: {e}")
        
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(pady=10)
        
        ttk.Button(
            btn_frame, 
            text="✓ 提交", 
            command=do_commit,
            bootstyle="success",
            width=15
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            btn_frame, 
            text="✗ 取消", 
            command=dialog.destroy,
            bootstyle="secondary",
            width=15
        ).pack(side=LEFT, padx=5)
    
    def push(self):
        if not self.repo:
            messagebox.showwarning("警告", "请先加载有效仓库")
            return
        
        # 创建推送对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("推送设置")
        dialog.geometry("550x320")
        
        frame = ttk.Frame(dialog, padding=20)
        frame.pack(fill=BOTH, expand=YES)
        
        ttk.Label(frame, text="📤 推送配置", font=("Arial", 12, "bold")).pack(pady=(0, 15))
        
        # 获取所有远程仓库
        remotes = [r.name for r in self.repo.remotes]
        if not remotes:
            messagebox.showwarning("警告", "没有配置远程仓库，请先添加远程仓库")
            dialog.destroy()
            return
        
        ttk.Label(frame, text="选择远程仓库:", font=("Arial", 10)).pack(anchor=W, pady=(0, 5))
        remote_var = tk.StringVar(value=remotes[0] if remotes else "origin")
        remote_combo = ttk.Combobox(
            frame, 
            textvariable=remote_var, 
            values=remotes, 
            state="readonly",
            bootstyle="warning"
        )
        remote_combo.pack(fill=X, pady=(0, 15))
        
        # 分支选择
        ttk.Label(frame, text="推送到分支:", font=("Arial", 10)).pack(anchor=W, pady=(0, 5))
        try:
            current_branch = self.repo.active_branch.name
        except:
            current_branch = "main"
        
        branch_var = tk.StringVar(value=current_branch)
        ttk.Entry(frame, textvariable=branch_var, bootstyle="warning").pack(fill=X, pady=(0, 15))
        
        # 设置上游选项
        set_upstream_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            frame, 
            text="设置为上游分支 (--set-upstream)", 
            variable=set_upstream_var,
            bootstyle="warning-round-toggle"
        ).pack(pady=10)
        
        def do_push():
            remote_name = remote_var.get()
            branch = branch_var.get().strip()
            set_upstream = set_upstream_var.get()
            
            if not branch:
                messagebox.showwarning("警告", "分支名称不能为空")
                return
            
            def task():
                self.append_output("📤 推送中...\n")
                try:
                    if set_upstream:
                        # 设置上游并推送
                        self.append_output(f"推送到 {remote_name}/{branch} 并设置上游\n")
                        self.repo.git.push("--set-upstream", remote_name, branch)
                    else:
                        # 仅推送
                        self.append_output(f"推送到 {remote_name}/{branch}\n")
                        self.repo.git.push(remote_name, branch)
                    self.append_output("✓ 推送成功\n")
                except Exception as e:
                    self.append_output(f"✗ 推送失败: {e}\n")
                    messagebox.showerror("错误", f"推送失败: {e}")
            
            dialog.destroy()
            threading.Thread(target=task, daemon=True).start()
        
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(pady=10)
        
        ttk.Button(
            btn_frame, 
            text="📤 开始推送", 
            command=do_push,
            bootstyle="warning",
            width=15
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            btn_frame, 
            text="取消", 
            command=dialog.destroy,
            bootstyle="secondary",
            width=15
        ).pack(side=LEFT, padx=5)
    
    def pull(self):
        if not self.repo:
            messagebox.showwarning("警告", "请先加载有效仓库")
            return
        
        # 创建拉取对话框
        dialog = tk.Toplevel(self.root)
        dialog.title("拉取设置")
        dialog.geometry("550x350")
        
        frame = ttk.Frame(dialog, padding=20)
        frame.pack(fill=BOTH, expand=YES)
        
        ttk.Label(frame, text="📥 拉取配置", font=("Arial", 12, "bold")).pack(pady=(0, 15))
        
        # 获取所有远程仓库
        remotes = [r.name for r in self.repo.remotes]
        if not remotes:
            messagebox.showwarning("警告", "没有配置远程仓库，请先添加远程仓库")
            dialog.destroy()
            return
        
        ttk.Label(frame, text="选择远程仓库:", font=("Arial", 10)).pack(anchor=W, pady=(0, 5))
        remote_var = tk.StringVar(value=remotes[0] if remotes else "origin")
        remote_combo = ttk.Combobox(
            frame, 
            textvariable=remote_var, 
            values=remotes, 
            state="readonly",
            bootstyle="primary"
        )
        remote_combo.pack(fill=X, pady=(0, 15))
        
        ttk.Separator(frame, orient=HORIZONTAL).pack(fill=X, pady=10)
        
        ttk.Label(frame, text="或输入自定义 URL:", font=("Arial", 10)).pack(anchor=W, pady=(0, 5))
        custom_url = tk.StringVar()
        ttk.Entry(frame, textvariable=custom_url, bootstyle="info").pack(fill=X, pady=(0, 10))
        
        # 分支选择
        ttk.Label(frame, text="分支名称 (自定义URL时需要):", font=("Arial", 10)).pack(anchor=W, pady=(0, 5))
        try:
            current_branch = self.repo.active_branch.name
        except:
            current_branch = "main"
        
        branch_var = tk.StringVar(value=current_branch)
        ttk.Entry(frame, textvariable=branch_var, bootstyle="warning").pack(fill=X, pady=(0, 15))
        
        def do_pull():
            custom = custom_url.get().strip()
            remote_name = remote_var.get()
            branch = branch_var.get().strip()
            
            def task():
                self.append_output("📥 拉取中...\n")
                try:
                    if custom:
                        # 使用自定义URL
                        if not branch:
                            branch_to_use = "main"
                        else:
                            branch_to_use = branch
                        
                        self.append_output(f"从自定义地址拉取: {custom} (分支: {branch_to_use})\n")
                        self.repo.git.pull(custom, branch_to_use)
                    else:
                        # 使用选定的远程仓库
                        self.append_output(f"从 {remote_name} 拉取\n")
                        self.repo.remotes[remote_name].pull()
                    self.append_output("✓ 拉取成功\n")
                except Exception as e:
                    self.append_output(f"✗ 拉取失败: {e}\n")
                    messagebox.showerror("错误", f"拉取失败: {e}")
            
            dialog.destroy()
            threading.Thread(target=task, daemon=True).start()
        
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(pady=10)
        
        ttk.Button(
            btn_frame, 
            text="📥 开始拉取", 
            command=do_pull,
            bootstyle="primary",
            width=15
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            btn_frame, 
            text="取消", 
            command=dialog.destroy,
            bootstyle="secondary",
            width=15
        ).pack(side=LEFT, padx=5)
    
    def show_log(self):
        if not self.repo:
            messagebox.showwarning("警告", "请先加载有效仓库")
            return
        
        self.append_output("\n== 最近5次提交 ==\n")
        try:
            commits = list(self.repo.iter_commits(max_count=5))
            if not commits:
                self.append_output("⚠ 没有提交记录\n")
                return
            
            for commit in commits:
                self.append_output(f"{commit.hexsha[:7]} {commit.author.name}:\n")
                self.append_output(f"  {commit.message.split(chr(10))[0]}\n\n")
        except (ValueError, git.exc.GitCommandError) as e:
            self.append_output("⚠ 空仓库，没有提交记录\n")
    
    def manage_remotes(self):
        if not self.repo:
            messagebox.showwarning("警告", "请先加载有效仓库")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("远程仓库管理")
        dialog.geometry("700x500")
        
        main = ttk.Frame(dialog, padding=20)
        main.pack(fill=BOTH, expand=YES)
        
        ttk.Label(main, text="🌐 远程仓库管理", font=("Arial", 14, "bold")).pack(pady=(0, 15))
        
        # 当前远程仓库列表
        list_frame = ttk.Labelframe(main, text="📋 当前远程仓库", padding=15, bootstyle="info")
        list_frame.pack(fill=BOTH, expand=True, pady=(0, 15))
        
        # 创建列表框
        remote_list = tk.Listbox(
            list_frame, 
            height=8,
            font=("Consolas", 10),
            selectmode=tk.SINGLE
        )
        remote_list.pack(fill=BOTH, expand=True, pady=(0, 10))
        
        def refresh_list():
            remote_list.delete(0, tk.END)
            for remote in self.repo.remotes:
                urls = list(remote.urls)
                url = urls[0] if urls else "无URL"
                remote_list.insert(tk.END, f"{remote.name}: {url}")
        
        refresh_list()
        
        # 添加远程仓库
        add_frame = ttk.Labelframe(main, text="➕ 添加远程仓库", padding=15, bootstyle="success")
        add_frame.pack(fill=X, pady=(0, 10))
        
        input_frame = ttk.Frame(add_frame)
        input_frame.pack(fill=X)
        
        ttk.Label(input_frame, text="名称:", width=8).grid(row=0, column=0, sticky=W, pady=5)
        name_var = tk.StringVar(value="origin")
        ttk.Entry(input_frame, textvariable=name_var, width=15, bootstyle="success").grid(row=0, column=1, sticky=W, padx=5)
        
        ttk.Label(input_frame, text="URL:", width=8).grid(row=1, column=0, sticky=W, pady=5)
        url_var = tk.StringVar()
        ttk.Entry(input_frame, textvariable=url_var, bootstyle="success").grid(row=1, column=1, sticky=EW, padx=5)
        input_frame.columnconfigure(1, weight=1)
        
        def add_remote():
            name = name_var.get().strip()
            url = url_var.get().strip()
            
            if not name or not url:
                messagebox.showwarning("警告", "名称和URL不能为空")
                return
            
            try:
                self.repo.create_remote(name, url)
                self.append_output(f"✓ 已添加远程仓库: {name} -> {url}\n")
                refresh_list()
                name_var.set("")
                url_var.set("")
            except Exception as e:
                messagebox.showerror("错误", f"添加失败: {e}")
        
        def remove_remote():
            selection = remote_list.curselection()
            if not selection:
                messagebox.showwarning("警告", "请先选择要删除的远程仓库")
                return
            
            remote_info = remote_list.get(selection[0])
            remote_name = remote_info.split(":")[0]
            
            if messagebox.askyesno("确认", f"确定要删除远程仓库 '{remote_name}' 吗？"):
                try:
                    self.repo.delete_remote(remote_name)
                    self.append_output(f"✓ 已删除远程仓库: {remote_name}\n")
                    refresh_list()
                except Exception as e:
                    messagebox.showerror("错误", f"删除失败: {e}")
        
        btn_frame = ttk.Frame(add_frame)
        btn_frame.pack(pady=(10, 0))
        
        ttk.Button(
            btn_frame, 
            text="➕ 添加", 
            command=add_remote,
            bootstyle="success",
            width=12
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            btn_frame, 
            text="🗑️ 删除选中", 
            command=remove_remote,
            bootstyle="danger",
            width=12
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            btn_frame, 
            text="🔄 刷新", 
            command=refresh_list,
            bootstyle="info",
            width=12
        ).pack(side=LEFT, padx=5)
    
    def clone_repo(self):
        """克隆远程仓库"""
        dialog = tk.Toplevel(self.root)
        dialog.title("克隆仓库")
        dialog.geometry("600x350")
        
        frame = ttk.Frame(dialog, padding=20)
        frame.pack(fill=BOTH, expand=YES)
        
        ttk.Label(frame, text="📦 克隆远程仓库", font=("Arial", 12, "bold")).pack(pady=(0, 15))
        
        # 仓库 URL
        ttk.Label(frame, text="仓库 URL:", font=("Arial", 10)).pack(anchor=W, pady=(0, 5))
        url_var = tk.StringVar()
        ttk.Entry(frame, textvariable=url_var, bootstyle="primary").pack(fill=X, pady=(0, 15))
        
        # 目标路径
        ttk.Label(frame, text="克隆到目录:", font=("Arial", 10)).pack(anchor=W, pady=(0, 5))
        
        path_frame = ttk.Frame(frame)
        path_frame.pack(fill=X, pady=(0, 15))
        
        target_var = tk.StringVar(value=os.getcwd())
        ttk.Entry(path_frame, textvariable=target_var).pack(side=LEFT, fill=X, expand=YES, padx=(0, 5))
        
        def browse_target():
            path = filedialog.askdirectory()
            if path:
                target_var.set(path)
        
        ttk.Button(
            path_frame, 
            text="浏览", 
            command=browse_target,
            bootstyle="secondary-outline",
            width=8
        ).pack(side=LEFT)
        
        # 可选：自定义目录名
        ttk.Label(frame, text="目录名 (可选，留空则自动):", font=("Arial", 10)).pack(anchor=W, pady=(0, 5))
        dirname_var = tk.StringVar()
        ttk.Entry(frame, textvariable=dirname_var, bootstyle="info").pack(fill=X, pady=(0, 15))
        
        # 选项
        shallow_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            frame, 
            text="浅克隆 (--depth 1, 仅最新提交)", 
            variable=shallow_var,
            bootstyle="info-round-toggle"
        ).pack(pady=5)
        
        def do_clone():
            url = url_var.get().strip()
            target = target_var.get().strip()
            dirname = dirname_var.get().strip()
            shallow = shallow_var.get()
            
            if not url:
                messagebox.showwarning("警告", "仓库 URL 不能为空")
                return
            
            if not target:
                messagebox.showwarning("警告", "目标目录不能为空")
                return
            
            def task():
                self.append_output(f"📦 克隆仓库中...\n")
                self.append_output(f"URL: {url}\n")
                self.append_output(f"目标: {target}\n")
                
                try:
                    # 构建克隆路径
                    if dirname:
                        clone_path = os.path.join(target, dirname)
                    else:
                        clone_path = target
                    
                    # 克隆参数
                    kwargs = {}
                    if shallow:
                        kwargs['depth'] = 1
                        self.append_output("使用浅克隆模式\n")
                    
                    # 执行克隆
                    Repo.clone_from(url, clone_path, **kwargs)
                    
                    self.append_output(f"✓ 克隆成功！\n")
                    self.append_output(f"仓库位置: {clone_path}\n")
                    
                    # 询问是否加载新克隆的仓库
                    if messagebox.askyesno("成功", f"克隆成功！\n\n是否加载新克隆的仓库？\n{clone_path}"):
                        self.path_var.set(clone_path)
                        self.load_repo()
                    
                except Exception as e:
                    self.append_output(f"✗ 克隆失败: {e}\n")
                    messagebox.showerror("错误", f"克隆失败: {e}")
            
            dialog.destroy()
            threading.Thread(target=task, daemon=True).start()
        
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(pady=15)
        
        ttk.Button(
            btn_frame, 
            text="📦 开始克隆", 
            command=do_clone,
            bootstyle="primary",
            width=15
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            btn_frame, 
            text="取消", 
            command=dialog.destroy,
            bootstyle="secondary",
            width=15
        ).pack(side=LEFT, padx=5)
    
    def reset_commit(self):
        """回退提交"""
        if not self.repo:
            messagebox.showwarning("警告", "请先加载有效仓库")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("回退提交")
        dialog.geometry("700x500")
        
        frame = ttk.Frame(dialog, padding=20)
        frame.pack(fill=BOTH, expand=YES)
        
        ttk.Label(frame, text="⏮️ 回退提交", font=("Arial", 12, "bold")).pack(pady=(0, 15))
        
        # 提交历史列表
        list_frame = ttk.Labelframe(frame, text="📋 最近的提交", padding=15, bootstyle="warning")
        list_frame.pack(fill=BOTH, expand=True, pady=(0, 15))
        
        # 创建列表框
        commit_list = tk.Listbox(
            list_frame, 
            height=10,
            font=("Consolas", 9),
            selectmode=tk.SINGLE
        )
        commit_list.pack(fill=BOTH, expand=True, pady=(0, 10))
        
        # 加载提交历史
        commits_data = []
        try:
            for commit in self.repo.iter_commits(max_count=20):
                commits_data.append(commit)
                short_hash = commit.hexsha[:7]
                author = commit.author.name
                date = commit.committed_datetime.strftime("%Y-%m-%d %H:%M")
                message = commit.message.split('\n')[0][:50]
                commit_list.insert(tk.END, f"{short_hash} | {date} | {author} | {message}")
        except Exception as e:
            messagebox.showerror("错误", f"无法加载提交历史: {e}")
            dialog.destroy()
            return
        
        if not commits_data:
            messagebox.showwarning("警告", "没有提交记录")
            dialog.destroy()
            return
        
        # 回退模式选择
        mode_frame = ttk.Labelframe(frame, text="⚙️ 回退模式", padding=15, bootstyle="info")
        mode_frame.pack(fill=X, pady=(0, 15))
        
        mode_var = tk.StringVar(value="mixed")
        
        modes = [
            ("soft", "软回退 (--soft)", "仅移动 HEAD，保留暂存区和工作区的更改"),
            ("mixed", "混合回退 (--mixed)", "移动 HEAD 并重置暂存区，保留工作区的更改"),
            ("hard", "硬回退 (--hard)", "完全回退，丢弃所有更改 ⚠️")
        ]
        
        for value, text, desc in modes:
            rb = ttk.Radiobutton(
                mode_frame,
                text=text,
                value=value,
                variable=mode_var,
                bootstyle="warning"
            )
            rb.pack(anchor=W, pady=2)
            ttk.Label(mode_frame, text=f"  {desc}", font=("Arial", 8)).pack(anchor=W, padx=20)
        
        def do_reset():
            selection = commit_list.curselection()
            if not selection:
                messagebox.showwarning("警告", "请先选择要回退到的提交")
                return
            
            commit = commits_data[selection[0]]
            mode = mode_var.get()
            
            # 确认对话框
            mode_names = {"soft": "软回退", "mixed": "混合回退", "hard": "硬回退"}
            confirm_msg = f"确定要{mode_names[mode]}到以下提交吗？\n\n"
            confirm_msg += f"提交: {commit.hexsha[:7]}\n"
            confirm_msg += f"作者: {commit.author.name}\n"
            confirm_msg += f"日期: {commit.committed_datetime.strftime('%Y-%m-%d %H:%M:%S')}\n"
            confirm_msg += f"信息: {commit.message.split(chr(10))[0]}\n\n"
            
            if mode == "hard":
                confirm_msg += "⚠️ 警告：硬回退将丢失所有未提交的更改！"
            
            if not messagebox.askyesno("确认回退", confirm_msg):
                return
            
            try:
                if mode == "soft":
                    self.repo.git.reset("--soft", commit.hexsha)
                elif mode == "mixed":
                    self.repo.git.reset("--mixed", commit.hexsha)
                elif mode == "hard":
                    self.repo.git.reset("--hard", commit.hexsha)
                
                self.append_output(f"✓ 已回退到提交: {commit.hexsha[:7]}\n")
                self.append_output(f"  模式: {mode_names[mode]}\n")
                self.append_output(f"  信息: {commit.message.split(chr(10))[0]}\n")
                
                messagebox.showinfo("成功", f"已成功回退到提交 {commit.hexsha[:7]}")
                dialog.destroy()
                
            except Exception as e:
                self.append_output(f"✗ 回退失败: {e}\n")
                messagebox.showerror("错误", f"回退失败: {e}")
        
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(pady=10)
        
        ttk.Button(
            btn_frame, 
            text="⏮️ 执行回退", 
            command=do_reset,
            bootstyle="warning",
            width=15
        ).pack(side=LEFT, padx=5)
        
        ttk.Button(
            btn_frame, 
            text="取消", 
            command=dialog.destroy,
            bootstyle="secondary",
            width=15
        ).pack(side=LEFT, padx=5)

if __name__ == "__main__":
    root = ttk.Window(themename="darkly")  # 可选主题: cosmo, flatly, litera, minty, lumen, sandstone, yeti, pulse, united, morph, journal, darkly, superhero, solar, cyborg, vapor, simplex, cerculean
    app = GitGUI(root)
    root.mainloop()