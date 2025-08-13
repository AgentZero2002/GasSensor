# import csv
# import os
#
# # 配置参数
# INPUT_FILE = "data.csv"
# OUTPUT_DIR = "output"
# ROWS_PER_TEST = 653  # 每个测试的总行数
# DATA_START = 251  # 数据起始行（第252行，从0开始）
# DATA_END = 652  # 数据结束行（第653行）
# DATA_COL = 6  # 数据所在列（第7列）
#
#
# def process_streaming():
#     os.makedirs(OUTPUT_DIR, exist_ok=True)
#
#     current_test = -1  # 当前测试序号
#     data_buffer = []  # 临时数据存储
#     valid_test = False  # 标记当前测试是否有效
#
#     with open(INPUT_FILE, "r", newline="", encoding="utf-8") as f:
#         reader = csv.reader(f)
#
#         for line_num, row in enumerate(reader):
#             # 计算当前测试编号
#             test_num = line_num // ROWS_PER_TEST
#             line_in_test = line_num % ROWS_PER_TEST
#
#             # 检测新测试周期开始
#             if test_num != current_test:
#                 # 保存前一个测试的数据
#                 if current_test >= 0 and valid_test:
#                     save_filename = f"{current_test}.csv"
#                     save_path = os.path.join(OUTPUT_DIR, save_filename)
#                     with open(save_path, "w", newline="", encoding="utf-8") as out_f:
#                         writer = csv.writer(out_f)
#                         writer.writerow(["Value"])
#                         writer.writerows([[v] for v in data_buffer])
#                     print(f"已保存测试周期：{current_test}")
#
#                 # 初始化新测试周期
#                 current_test = test_num
#                 data_buffer = []
#                 valid_test = True
#                 print(f"开始处理测试周期：{current_test}")
#
#             # 捕获数据范围
#             if DATA_START <= line_in_test <= DATA_END:
#                 try:
#                     # 提取数据并验证
#                     value = float(row[DATA_COL])  # 尝试转换为数字
#                     data_buffer.append(value)
#                 except (IndexError, ValueError) as e:
#                     print(f"第{line_num}行数据异常：{str(e)}")
#                     valid_test = False  # 标记为无效测试
#
#             # 提前验证数据完整性
#             if line_in_test == DATA_END and len(data_buffer) != (DATA_END - DATA_START + 1):
#                 print(f"测试周期 {current_test} 数据不完整，已丢弃")
#                 valid_test = False
#
#         # 处理最后一个测试周期
#         if current_test >= 0 and valid_test:
#             save_filename = f"{current_test}.csv"
#             save_path = os.path.join(OUTPUT_DIR, save_filename)
#             with open(save_path, "w", newline="", encoding="utf-8") as out_f:
#                 writer = csv.writer(out_f)
#                 writer.writerow(["Value"])
#                 writer.writerows([[v] for v in data_buffer])
#             print(f"已保存测试周期：{current_test}")
#
#
# if __name__ == "__main__":
#     process_streaming()

import csv
import os

# 配置参数
INPUT_FILE = "data.csv"
OUTPUT_DIR = "output"
ROWS_PER_TEST = 653  # 每个测试的总行数
LABEL_ROW_IN_TEST = 110  # 标签在测试单元中的行号（第111行）
LABEL_COL = 2  # 标签所在列（第3列）
DATA_START = 251  # 数据起始行（第252行）
DATA_END = 652  # 数据结束行（第653行）
DATA_COL = 6  # 数据所在列（第7列）


def sanitize_filename(label):
    """生成安全文件名"""
    invalid_chars = '<>:"/\\|?*'
    return ''.join(c if c not in invalid_chars else '_' for c in label.strip())


def process_streaming():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    current_test = -1  # 当前测试序号
    data_buffer = []  # 临时数据存储
    current_label = None  # 当前测试标签
    valid_test = False  # 标记当前测试是否有效

    with open(INPUT_FILE, "r", newline="", encoding="utf-8") as f:
        reader = csv.reader(f)

        for line_num, row in enumerate(reader):
            test_num = line_num // ROWS_PER_TEST
            line_in_test = line_num % ROWS_PER_TEST

            # 检测新测试周期开始
            if test_num != current_test:
                # 保存前一个测试的数据
                if current_test >= 0 and valid_test and current_label:
                    save_filename = f"{sanitize_filename(current_label)}-{current_test}.csv"
                    save_path = os.path.join(OUTPUT_DIR, save_filename)
                    with open(save_path, "w", newline="", encoding="utf-8") as out_f:
                        writer = csv.writer(out_f)
                        writer.writerow(["Value"])
                        writer.writerows([[v] for v in data_buffer])
                    print(f"已保存：{save_filename}")

                # 初始化新测试周期
                current_test = test_num
                data_buffer = []
                current_label = None
                valid_test = True

            # 捕获标签行（每个测试单元的第111行）
            if line_in_test == LABEL_ROW_IN_TEST:
                try:
                    current_label = row[LABEL_COL]
                except IndexError:
                    print(f"测试 {test_num} 缺少标签，已跳过")
                    valid_test = False

            # 捕获数据范围
            if DATA_START <= line_in_test <= DATA_END:
                try:
                    value = float(row[DATA_COL])
                    data_buffer.append(value)
                except (IndexError, ValueError) as e:
                    print(f"测试 {test_num} 数据异常：{str(e)}")
                    valid_test = False

            # 数据完整性检查
            if line_in_test == DATA_END:
                expected_length = DATA_END - DATA_START + 1
                if len(data_buffer) != expected_length:
                    print(f"测试 {test_num} 数据不完整（{len(data_buffer)}/{expected_length}），已丢弃")
                    valid_test = False

        # 保存最后一个测试
        if current_test >= 0 and valid_test and current_label:
            save_filename = f"{sanitize_filename(current_label)}-{current_test}.csv"
            save_path = os.path.join(OUTPUT_DIR, save_filename)
            with open(save_path, "w", newline="", encoding="utf-8") as out_f:
                writer = csv.writer(out_f)
                writer.writerow(["Value"])
                writer.writerows([[v] for v in data_buffer])
            print(f"已保存：{save_filename}")


if __name__ == "__main__":
    process_streaming()
