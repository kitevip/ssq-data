import requests
import json
import time
import os

MY_ID = os.getenv("APIHZ_ID")
MY_KEY = os.getenv("APIHZ_KEY")

if not MY_ID or not MY_KEY:
    raise Exception("缺少环境变量：APIHZ_ID / APIHZ_KEY，请检查仓库Secrets配置")

# ✅ 修正后的接口盒子彩票地址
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

def parse_apihz_ssq(raw):
    out = []
    for item in raw.get("data", []):
        red = list(map(int, item["red"].split(",")))
        blue = int(item["blue"])
        out.append({
            "period": item["qihao"],
            "date": item["date"],
            "code": red + [blue]
        })
    return out

def parse_apihz_pl5(raw):
    out = []
    for item in raw.get("data", []):
        nums = list(map(int, item["number"].split(",")))
        out.append({
            "period": item["qihao"],
            "date": item["date"],
            "code": nums
        })
    return out

def get_ssq():
    print("【双色球】请求接口盒子...")
    d = fetch_url(URL_SSQ)
    if d.get("code") != 200 or not d.get("data"):
        raise Exception(f"接口盒子返回异常：{d}")
    return parse_apihz_ssq(d)

def get_pl5():
    print("【排列5】请求接口盒子...")
    d = fetch_url(URL_PL5)
    if d.get("code") != 200 or not d.get("data"):
        raise Exception(f"接口盒子返回异常：{d}")
    return parse_apihz_pl5(d)

def merge_save(name, new_data):
    fname = f"{name}.json"
    try:
        with open(fname, "r", encoding="utf-8") as f:
            old = json.load(f)
    except Exception:
        old = []
    exists = set(i["period"] for i in old)
    add_list = [x for x in new_data if x["period"] not in exists]
    all_data = old + add_list
    all_data.sort(key=lambda x: int(x["period"]))
    with open(fname, "w", encoding="utf-8") as f:
        json.dump(all_data, f, ensure_ascii=False, indent=2)
    print(f"{fname} 保存完成，新增 {len(add_list)} 期，合计 {len(all_data)} 期")

if __name__ == "__main__":
    merge_save("ssq", get_ssq())
    merge_save("pl5", get_pl5())
