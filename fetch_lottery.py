import requests
import json
import os

MY_ID = os.getenv("APIHZ_ID")
MY_KEY = os.getenv("APIHZ_KEY")

if not MY_ID or not MY_KEY:
    raise Exception("缺少环境变量 APIHZ_ID / APIHZ_KEY")

URL_SSQ = f"https://cn.apihz.cn/api/caipiao/shuangseqiu.php?id={MY_ID}&key={MY_KEY}"
URL_PL5 = f"https://cn.apihz.cn/api/caipiao/pailie5.php?id={MY_ID}&key={MY_KEY}"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}
TIMEOUT = 15

def fetch_url(url):
    r = requests.get(url, headers=HEADERS, timeout=TIMEOUT)
    r.raise_for_status()
    return r.json()

def parse_ssq(raw):
    # number 格式：红球1|红球2|红球3|红球4|红球5|红球6|蓝球
    num_list = raw["number"].split("|")
    reds_str = " ".join(num_list[:6])
    blue_str = num_list[6]
    return {
        "issue": raw["qihao"],
        "date": raw["time"],
        "reds": reds_str,
        "blue": blue_str
    }

def parse_pl5(raw):
    return {
        "issue": raw["qihao"],
        "date": raw["time"],
        "nums": raw["number"]
    }

def merge_safe(name, new_data):
    fname = f"{name}.json"
    old = []
    try:
        with open(fname, "r", encoding="utf-8") as f:
            old = json.load(f)
    except Exception:
        old = []

    exist_set = set()
    for r in old:
        if isinstance(r, dict) and "issue" in r:
            exist_set.add(r["issue"])

    add = [x for x in new_data if x["issue"] not in exist_set]
    all_data = old + add

    def sort_key(x):
        if not isinstance(x, dict) or "issue" not in x:
            return 0
        try:
            return int(x["issue"])
        except:
            return 0
    all_data.sort(key=sort_key)

    with open(fname, "w", encoding="utf-8") as f:
        json.dump(all_data, f, ensure_ascii=False, indent=2)
    print(f"{fname} 完成，新增:{len(add)}条，总数:{len(all_data)}")

def get_ssq():
    print("【双色球】请求接口盒子...")
    d = fetch_url(URL_SSQ)
    if d.get("code") != 200:
        raise Exception(f"接口返回异常：{d}")
    return [parse_ssq(d)]

def get_pl5():
    print("【排列5】请求接口盒子...")
    d = fetch_url(URL_PL5)
    if d.get("code") != 200:
        raise Exception(f"接口返回异常：{d}")
    return [parse_pl5(d)]

if __name__ == "__main__":
    merge_safe("ssq", get_ssq())
    merge_safe("pl5", get_pl5())
