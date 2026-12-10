# fetch_lottery.py
import requests
import json
import time
import os

# 从Github Actions环境变量读取密钥，代码内不写死
MY_ID = os.getenv("APIHZ_ID")
MY_KEY = os.getenv("APIHZ_KEY")

if not MY_ID or not MY_KEY:
    raise Exception("缺少环境变量：APIHZ_ID / APIHZ_KEY，请检查仓库Secrets配置")

# 主源：接口盒子（你的专属key）
URL_SSQ = f"https://cn.apihz.cn/api/caipiao/ssq.php?id={MY_ID}&key={MY_KEY}"
URL_PL5 = f"https://cn.apihz.cn/api/caipiao/pl5.php?id={MY_ID}&key={MY_KEY}"

# 备用数据源（稳定公开源，主源挂了自动切换）
BACKUP_SSQ = "https://www.cwl.gov.cn/cwl_admin/front/cwlkj/search/kjxx/findDrawNotice?name=ssq&issueCount=30"
BACKUP_PL5 = "https://www.sporttery.cn/union/api/lottery/draw/getDrawList?lotteryCode=22"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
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
            "period": item["period"],
            "date": item["date"],
            "code": red + [blue]
        })
    return out

def parse_apihz_pl5(raw):
    out = []
    for item in raw.get("data", []):
        num = list(map(int, item["number"].split(",")))
        out.append({
            "period": item["period"],
            "date": item["date"],
            "code": num
        })
    return out

# 官方备用源解析 - 双色球
def parse_backup_ssq(raw):
    out = []
    for item in raw.get("result", []):
        period = item["code"]
        date = item["date"]
        red_str = item["red"]
        blue_str = item["blue"]
        red = list(map(int, red_str.split(",")))
        blue = int(blue_str)
        out.append({
            "period": period,
            "date": date,
            "code": red + [blue]
        })
    return out

# 官方备用源解析 - 排列5
def parse_backup_pl5(raw):
    out = []
    for item in raw.get("data", {}).get("list", []):
        period = item["issueNo"]
        date = item["openDate"]
        num = list(map(int, item["openResult"].split(",")))
        out.append({
            "period": period,
            "date": date,
            "code": num
        })
    return out

def get_ssq():
    try:
        print("【双色球】主源 apihz 请求...")
        d = fetch_url(URL_SSQ)
        if d.get("code") != 200 or not d.get("data"):
            raise Exception("apihz 返回异常")
        return parse_apihz_ssq(d)
    except Exception as e:
        print(f"双色球主源失败: {e}，切换官方备用源")
        time.sleep(2)
        d2 = fetch_url(BACKUP_SSQ)
        return parse_backup_ssq(d2)

def get_pl5():
    try:
        print("【排列5】主源 apihz 请求...")
        d = fetch_url(URL_PL5)
        if d.get("code") != 200 or not d.get("data"):
            raise Exception("apihz 返回异常")
        return parse_apihz_pl5(d)
    except Exception as e:
        print(f"排列5主源失败: {e}，切换官方备用源")
        time.sleep(2)
        d2 = fetch_url(BACKUP_PL5)
        return parse_backup_pl5(d2)

def merge_save(name, new_data):
    fname = f"{name}.json"
    try:
        with open(fname, "r", encoding="utf-8") as f:
            old = json.load(f)
    except Exception:
        old = []
    exists = set(i["period"] for i in old)
    add_list = [i for i in new_data if i["period"] not in exists]
    all_data = old + add_list
    all_data.sort(key=lambda x: int(x["period"]))
    with open(fname, "w", encoding="utf-8") as f:
        json.dump(all_data, f, ensure_ascii=False, indent=2)
    print(f"{fname} 保存完成，新增 {len(add_list)} 期，合计 {len(all_data)} 期")

if __name__ == "__main__":
    merge_save("ssq", get_ssq())
    merge_save("pl5", get_pl5())
