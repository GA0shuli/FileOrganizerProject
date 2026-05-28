import tkinter as tk
from tkinter import filedialog
import os
import shutil
import hashlib
from datetime import datetime

# =========================
# 主窗口
# =========================
window = tk.Tk()

window.title("智能文件整理工具")
window.geometry("900x650")
window.resizable(False, False)

# 背景颜色
window.config(bg="#F5F7FA")

# =========================
# 全局变量
# =========================
folder_path = ""

# 用于撤销操作
operation_log = []

# =========================
# 文件分类规则
# =========================
file_types = {
    "图片": [".jpg", ".jpeg", ".png", ".gif"],
    "文档": [".pdf", ".docx", ".txt", ".xlsx", ".pptx"],
    "视频": [".mp4", ".avi", ".mkv"],
    "音频": [".mp3", ".wav"],
    "压缩包": [".zip", ".rar", ".7z"],
    "代码": [".py", ".java", ".cpp", ".html", ".css", ".js"]
}

# =========================
# 计算文件MD5
# =========================
def get_file_md5(file_path):

    md5 = hashlib.md5()

    with open(file_path, "rb") as f:

        while chunk := f.read(4096):
            md5.update(chunk)

    return md5.hexdigest()

# =========================
# 选择文件夹
# =========================
def choose_folder():

    global folder_path

    folder_path = filedialog.askdirectory()

    if folder_path:

        path_label.config(
            text=f"当前文件夹：{folder_path}"
        )

        status_label.config(
            text="状态：已选择文件夹"
        )

# =========================
# 输出日志
# =========================
def write_log(message):

    result_text.insert(tk.END, message + "\n")

    result_text.see(tk.END)

# =========================
# 开始整理
# =========================
def organize_files():

    global operation_log

    operation_log.clear()

    if folder_path == "":

        write_log("请先选择文件夹！")
        return

    status_label.config(
        text="状态：正在整理文件..."
    )

    target_folder = os.path.join(
        folder_path,
        "organized"
    )

    os.makedirs(target_folder, exist_ok=True)

    total_files = 0
    duplicate_count = 0

    # 保存MD5
    md5_dict = {}

    for filename in os.listdir(folder_path):

        file_path = os.path.join(
            folder_path,
            filename
        )

        # 只处理文件
        if os.path.isfile(file_path):

            total_files += 1

            # =========================
            # 重复文件检测
            # =========================
            try:

                file_md5 = get_file_md5(file_path)

                if file_md5 in md5_dict:

                    duplicate_count += 1

                    write_log(
                        f"[重复文件] {filename}"
                    )

                    continue

                else:

                    md5_dict[file_md5] = filename

            except Exception:

                write_log(
                    f"[错误] 无法读取文件：{filename}"
                )

                continue

            # =========================
            # 获取扩展名
            # =========================
            ext = os.path.splitext(filename)[1].lower()

            moved = False

            # =========================
            # 分类
            # =========================
            for folder_name, extensions in file_types.items():

                if ext in extensions:

                    # 获取文件修改时间
                    modify_time = os.path.getmtime(
                        file_path
                    )

                    # 年月分类
                    date_folder = datetime.fromtimestamp(
                        modify_time
                    ).strftime("%Y-%m")

                    # 最终分类路径
                    category_folder = os.path.join(
                        target_folder,
                        folder_name,
                        date_folder
                    )

                    os.makedirs(
                        category_folder,
                        exist_ok=True
                    )

                    # 新路径
                    new_path = os.path.join(
                        category_folder,
                        filename
                    )

                    # 记录操作（用于撤销）
                    operation_log.append(
                        (new_path, file_path)
                    )

                    # 移动文件
                    shutil.move(
                        file_path,
                        new_path
                    )

                    write_log(
                        f"{filename} → 已移动到【{folder_name}/{date_folder}】"
                    )

                    moved = True
                    break

            # =========================
            # 其他类型
            # =========================
            if not moved:

                modify_time = os.path.getmtime(
                    file_path
                )

                date_folder = datetime.fromtimestamp(
                    modify_time
                ).strftime("%Y-%m")

                other_folder = os.path.join(
                    target_folder,
                    "其他",
                    date_folder
                )

                os.makedirs(
                    other_folder,
                    exist_ok=True
                )

                new_path = os.path.join(
                    other_folder,
                    filename
                )

                operation_log.append(
                    (new_path, file_path)
                )

                shutil.move(
                    file_path,
                    new_path
                )

                write_log(
                    f"{filename} → 已移动到【其他/{date_folder}】"
                )

    # =========================
    # 统计信息
    # =========================
    write_log("")
    write_log("文件整理完成！")
    write_log(f"共整理文件：{total_files}")
    write_log(f"重复文件数量：{duplicate_count}")
    write_log("")

    status_label.config(
        text="状态：整理完成"
    )

# =========================
# 撤销整理
# =========================
def undo_organize():

    if not operation_log:

        write_log("没有可撤销的操作！")
        return

    status_label.config(
        text="状态：正在撤销..."
    )

    for new_path, old_path in reversed(operation_log):

        try:

            if os.path.exists(new_path):

                shutil.move(
                    new_path,
                    old_path
                )

                write_log(
                    f"已恢复：{os.path.basename(old_path)}"
                )

        except Exception:

            write_log(
                f"撤销失败：{os.path.basename(old_path)}"
            )

    operation_log.clear()

    write_log("")
    write_log("撤销完成！")
    write_log("")

    status_label.config(
        text="状态：撤销完成"
    )

# =========================
# 标题
# =========================
title_label = tk.Label(
    window,
    text="智能文件整理工具",
    font=("微软雅黑", 28, "bold"),
    bg="#F5F7FA",
    fg="#333333"
)

title_label.pack(pady=20)

# =========================
# 按钮区域
# =========================
button_frame = tk.Frame(
    window,
    bg="#F5F7FA"
)

button_frame.pack(pady=10)

# 选择文件夹按钮
choose_button = tk.Button(
    button_frame,
    text="选择文件夹",
    font=("微软雅黑", 12),
    width=15,
    bg="#4A90E2",
    fg="white",
    relief="flat",
    command=choose_folder
)

choose_button.grid(
    row=0,
    column=0,
    padx=10
)

# 开始整理按钮
start_button = tk.Button(
    button_frame,
    text="开始整理",
    font=("微软雅黑", 12),
    width=15,
    bg="#50C878",
    fg="white",
    relief="flat",
    command=organize_files
)

start_button.grid(
    row=0,
    column=1,
    padx=10
)

# 撤销按钮
undo_button = tk.Button(
    button_frame,
    text="撤销整理",
    font=("微软雅黑", 12),
    width=15,
    bg="#FF7F50",
    fg="white",
    relief="flat",
    command=undo_organize
)

undo_button.grid(
    row=0,
    column=2,
    padx=10
)

# =========================
# 路径显示
# =========================
path_label = tk.Label(
    window,
    text="当前未选择文件夹",
    font=("微软雅黑", 11),
    bg="#F5F7FA",
    fg="#555555",
    wraplength=800
)

path_label.pack(pady=15)

# =========================
# 日志区域
# =========================
log_frame = tk.Frame(window)

log_frame.pack(pady=10)

# 滚动条
scrollbar = tk.Scrollbar(log_frame)

scrollbar.pack(
    side=tk.RIGHT,
    fill=tk.Y
)

# 日志文本框
result_text = tk.Text(
    log_frame,
    width=100,
    height=22,
    font=("Consolas", 10),
    yscrollcommand=scrollbar.set,
    bd=2,
    relief="groove"
)

result_text.pack(side=tk.LEFT)

scrollbar.config(
    command=result_text.yview
)

# =========================
# 状态栏
# =========================
status_label = tk.Label(
    window,
    text="状态：等待操作",
    bd=1,
    relief=tk.SUNKEN,
    anchor=tk.W,
    bg="#EAEAEA"
)

status_label.pack(
    side=tk.BOTTOM,
    fill=tk.X
)

# =========================
# 启动程序
# =========================
window.mainloop()