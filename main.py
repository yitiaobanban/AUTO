import os
import re
import requests
import pandas as pd

# ================= 配置 =================
OUTPUT_CSV = "software.csv"

API_URL = "https://www.mac78.com/wp-admin/admin-ajax.php"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/146.0.0.0 Safari/537.36 Edg/146.0.0.0"
}

# ================= 请求参数 =================
def get_post_data(page):
    return {
        "action": "wb_lazy_load",
        "do": "floor_posts",
        "cnf": page
    }

# ================= 抓取 =================
def fetch_page(page):
    try:
        response = requests.post(API_URL, headers=HEADERS, data=get_post_data(page), timeout=10)
        if response.status_code == 200:
            return response.text
    except Exception as e:
        print("[ERROR]", e)
    return ""

# ================= 解析 =================
def parse_html(html):
    results = []

    items = re.findall(
        r'<a[^>]+href="(https://www\.mac78\.com/[^"]+\.html)"[^>]*>(.*?)</a>',
        html,
        re.S
    )

    for url, name in items:
        name = re.sub('<.*?>', '', name).strip()

        # 过滤无效数据
        if not name or len(name) < 2:
            continue

        results.append({
            "软件名称": name,
            "详情页": url
        })

    return results

# ================= 主流程 =================
def main():
    all_data = []

    print("[INFO] 开始抓取...")

    for page in range(1, 6):
        print(f"[INFO] 第 {page} 页")

        html = fetch_page(page)
        items = parse_html(html)

        print(f"[INFO] 本页 {len(items)} 条")

        all_data.extend(items)

    df = pd.DataFrame(all_data).drop_duplicates()

    os.makedirs("output", exist_ok=True)
    df.to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")

    print(f"[DONE] 完成，共 {len(df)} 条数据 → {OUTPUT_CSV}")


if __name__ == "__main__":
    main()
