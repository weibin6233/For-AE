import pandas as pd
from datetime import datetime, timedelta
import re
import os

DESKTOP_PATH = os.path.join(os.path.expanduser("~"), "Desktop")
INPUT_FILE = os.path.join(DESKTOP_PATH, "reviewers.xlsx")
OUTPUT_FILE = os.path.join(DESKTOP_PATH, "filtered_reviewers.xlsx")

def extract_dates(text):
    if not isinstance(text, str):
        return []
    date_patterns = [r"\d{4}-\d{1,2}-\d{1,2}", r"\d{4}/\d{1,2}/\d{1,2}"]
    all_dates = []
    for pattern in date_patterns:
        matches = re.findall(pattern, text)
        for m in matches:
            try:
                all_dates.append(pd.to_datetime(m))
            except:
                pass
    return all_dates

def has_recent_review(dates, days=30):
    if not dates:
        return False
    cutoff = datetime.today() - timedelta(days=days)
    return any(d >= cutoff for d in dates)

def get_most_recent_date(dates):
    if not dates:
        return pd.NaT
    return max(dates)

def filter_recent_reviewers(file_path, output_path):
    if not os.path.exists(file_path):
        print(f"错误：找不到文件 {file_path}")
        return

    df = pd.read_excel(file_path)
    print(f"总共读取 {len(df)} 行数据")
    
    required_columns = ["Reviewer Email", "Keywords", "Review History"]
    for col in required_columns:
        if col not in df.columns:
            raise ValueError(f"缺少列: {col}")

    df["Extracted_Dates"] = df["Review History"].apply(extract_dates)
    print("前 10 行提取的日期预览：")
    print(df[["Reviewer Email", "Extracted_Dates"]].head(10))

    df_filtered = df[df["Extracted_Dates"].apply(has_recent_review)]
    print(f"最近一个月有审稿记录的人数: {len(df_filtered)}")

    df_filtered["Most_Recent_Review"] = df_filtered["Extracted_Dates"].apply(get_most_recent_date)
    df_filtered = df_filtered.sort_values(by="Most_Recent_Review", ascending=False)
    df_filtered = df_filtered[required_columns]

    df_filtered.to_excel(output_path, index=False)
    print(f"筛选结果已保存到：{output_path}")

if __name__ == "__main__":
    filter_recent_reviewers(INPUT_FILE, OUTPUT_FILE)
