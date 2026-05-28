import os
import shutil

# 自动获取桌面路径
desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")

# 源文件夹（桌面的 test_folder）
source_folder = os.path.join(desktop_path, "test_folder")

# 目标文件夹（桌面的 organized）
target_folder = os.path.join(desktop_path, "organized")

# 文件类型分类
file_types = {
    "图片": [".jpg", ".jpeg", ".png", ".gif"],
    "文档": [".pdf", ".docx", ".txt", ".xlsx"],
    "视频": [".mp4", ".avi", ".mkv"],
    "音频": [".mp3", ".wav"],
    "压缩包": [".zip", ".rar", ".7z"],
    "代码": [".py", ".java", ".cpp"]
}

# 显示当前路径
print("桌面路径：", desktop_path)
print("源文件夹：", source_folder)
print("目标文件夹：", target_folder)

# 判断 test_folder 是否存在
if not os.path.exists(source_folder):
    print("错误：桌面不存在 test_folder 文件夹！")
    exit()

# 创建 organized 文件夹
os.makedirs(target_folder, exist_ok=True)

# 统计数量
total_files = 0

# 遍历文件
for filename in os.listdir(source_folder):

    file_path = os.path.join(source_folder, filename)

    # 判断是否为文件
    if os.path.isfile(file_path):

        total_files += 1

        # 获取扩展名
        ext = os.path.splitext(filename)[1].lower()

        moved = False

        # 分类判断
        for folder_name, extensions in file_types.items():

            if ext in extensions:

                # 创建分类文件夹
                category_folder = os.path.join(target_folder, folder_name)
                os.makedirs(category_folder, exist_ok=True)

                # 移动文件
                shutil.move(
                    file_path,
                    os.path.join(category_folder, filename)
                )

                print(f"{filename} → 已移动到【{folder_name}】")

                moved = True
                break

        # 未知类型
        if not moved:

            other_folder = os.path.join(target_folder, "其他")
            os.makedirs(other_folder, exist_ok=True)

            shutil.move(
                file_path,
                os.path.join(other_folder, filename)
            )

            print(f"{filename} → 已移动到【其他】")

# 完成提示
print("\n文件整理完成！")
print(f"共整理 {total_files} 个文件")