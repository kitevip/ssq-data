import requests
import json
import time
import os

MY_ID = os.getenv("APIHZ_ID")
MY_KEY = os.getenv("APIHZ_KEY")

if not MY_ID or not MY_KEY:
    raise Exception("缺少环境变量：APIHZ_ID / APIHZ_KEY，请检查仓库Secrets配置")

URL_SSQ = f"https://cn.apihz.cn/api/caipiao/shuangseqiu.php?id={MY_ID}&key={MY_KEY}"
URL_PL5 = f"https://cn.apihz.cn/api/caipiao/pailie5.php?id={MY_ID}&key={MY_KEY}"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "zh-CN,zh;q=0.9"
}
TIMEOUT = 15

def fetch_url(url):
    r = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
    r.raise_for_status()
    return r.json()

def parse_ssq(raw):
    num_str = raw["number"]
    parts = list(map(int, num_str.split("|")))
    red = parts[:6]
    blue = parts[6]
    return {
        "period": raw["qihao"],
        "date": raw["time"],
        "code": red + [blue]
    }

def parse_pl5(raw):
    num_str = raw["number"]
    nums = list(map(int, num_str.split("|")))
    return {
        "period": raw["qihao"],
        "date": raw["time"],
        "code": nums
    }

def get_ssq():
    print("【双色球】请求接口盒子...")
    d = fetch_url(URL_SSQ)
    if d.get("code") != 200:
        raise Exception(f"接口盒子返回异常：{d}")
    item = parse_ssq(d)
    return [item]

def get_pl5():
    print("【排列5】请求接口盒子...")
    d = fetch_url(URL_PL5)
    if d.get("code") != 200:
        raise Exception(f"接口盒子返回异常：{d}")
    item = parse_pl5(d)
    return [item]

def migrate_and_merge(name, new_data):
    fname = f"{name}.json"
    try:
        with open(fname, "r", encoding="utf-8") as f:
            old = json.load(f)
    except Exception:
        old = []

    valid_old = []
    for row in old:
        if not isinstance(row, dict):
            continue
        # 迁移：有qihao、没有period就补上period
        if "qihao" in row and "period" not in row:
            row["period"] = row["qihao"]
        if "period" in row:
            valid_old.append(row)
        else:
            print(f"跳过异常行，无期号字段：{row}")

    exists = set(i["period"] for i in valid_old)
    add_list = [x for x in new_data if x["period"] not in exists]
    all_data = valid_old + add_list

    # sort加兜底
    def sort_key(x):
        p = x.get("period", "0")
        try:
            return int(p)
        except:
            return 0
    all_data.sort(key=sort_key)

    with open(fname, "w", encoding="utf-8") as f:
        json.dump(all_data, f, ensure_ascii=False, indent=2)
    print(f"{fname} 迁移+保存完成，新增 {len(add_list)} 期，合计 {len(all_data)} 期")

if __name__ == "__main__":
    migrate_and_merge("ssq", get_ssq())
    migrate_and_merge("pl5", get_pl5())
