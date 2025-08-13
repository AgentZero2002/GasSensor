import pandas as pd
import numpy as np


def extract_time_series_data(input_file, output_folder):
    # 读取整个 CSV 文件到 DataFrame
    data = pd.read_csv(input_file, header=None)

    # 初始化变量来记录每轮测试的起始行和结束行
    start_row = None
    test_round_data = {}

    # 遍历文件的每一行
    for index, row in data.iterrows():
        # 检查第 3 列是否有值（这里假设第3列有标签值时是新的测试轮次的开始）
        if not pd.isna(row[2]):
            start_row = index
            test_round = row[2]  # 假设标签在第3列
            test_round_data[test_round] = {'label': test_round, 'time_series': []}
        # 检查是否是时间序列数据部分（从第7列开始，第252行到第653行，相当于索引从251到652）
        # 注意：假设第252行是索引251（如果数据是从0开始索引的）
        # 这里需要根据实际数据调整，可能需要手动检查
        if start_row is not None:
            # 从第252行（索引251）到第653行（索引652）
            if index >= start_row + 251 and index <= start_row + 652:
                # 提取第7列（索引为6）的数据
                if not pd.isna(row[6]):
                    test_round_data[test_round]['time_series'].append(row[6])
            # 如果已经处理完一轮测试（到达第653行）
            if index == start_row + 652:
                start_row = None

    # 将每轮测试的数据保存为单独的 CSV 文件
    for test_round, data in test_round_data.items():
        # 将时间序列数据转换为 DataFrame
        time_series_df = pd.DataFrame(data['time_series'], columns=['time_series'])
        # 增加标签列
        time_series_df['label'] = data['label']
        # 保存为 CSV 文件
        output_file = f"{output_folder}/test_round_{test_round}.csv"
        time_series_df.to_csv(output_file, index=False)
        print(f"保存了测试轮次 {test_round} 的数据到 {output_file}")


# 调用函数
input_csv_file = 'data.csv'  # 替换为你的原始 CSV 文件路径
output_folder = 'extracted_data'  # 替换为你想保存提取数据的文件夹路径

extract_time_series_data(input_csv_file, output_folder)
