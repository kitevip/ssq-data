import requests
import json
import os

FILE_SSQ = "ssq.json"
FILE_PL5 = "pl5.json"

def fetch_ssq():
    # 双色球双备用接口，依次尝试
    urls = [
        "https://api.caijiyuan.top/ssq/latest",
        "https://www.caijiyuan.top/api/ssq/latest"
    ]
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}
    for url in urls:
        try:
            res = requests.get(url, headers=headers, timeout=15)
            res.raise_for_status()
            data = res.json()
            red = data["red"].split(",")
            blue = [data["blue"]]
            code = red + blue
            return {
                "issue": str(data["issue"]),
                "date": data["date"],
                "code": code
            }
        except Exception as e:
            print(f"双色球接口 {url} 失败：{str(e)}")
            continue
    print("所有双色球接口全部抓取失败")
    return None


def fetch_pl5():
    # 排列5 体彩官方接口
    url = "https://webapi.sporttery.cn/gateway/lottery/getHistoryPageListV1.qry?gameNo=350133&provinceId=0&pageSize=1&isVerify=1&pageNo=1"
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}
    try:
        res = requests.get(url, headers=headers, timeout=15)
        res.raise_for_status()
        data = res.json()
        if data.get("code") != 0 or not data.get("value", {}).get("list"):
            print("排列5接口返回数据异常")
            return None
        item = data["value"]["list"][0]
        code = item["lotteryDrawResult"].split(" ")
        return {
            "issue": str(item["lotteryDrawNum"]),
            "date": item["lotteryDrawTime"],
            "code": code
        }
    except Exception as e:
        print(f"排列5抓取异常: {e}")
        return None


def load_json(path):
    """读取json，文件损坏/空的时候返回空数组，防止直接崩溃"""
    if not os.path.exists(path):
        return []
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as e:
        print(f"读取 {path} 出错，重置为空列表：{e}")
        return []


def save_json(path, arr):
    """保存并按期号倒序排序"""
    # 按期号数字排序，新的在最上面
    arr = sorted(arr, key=lambda x: int(x["issue"]), reverse=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(arr, f, ensure_ascii=False, indent=2)


def run():
    # 更新双色球
    ssq_list = load_json(FILE_SSQ)
    new_ssq = fetch_ssq()
    if new_ssq:
        exist = any(row["issue"] == new_ssq["issue"] for row in ssq_list)
        if not exist:
            ssq_list.append(new_ssq)
            save_json(FILE_SSQ, ssq_list)
            print(f"✅ 双色球新增开奖：{new_ssq['issue']}")
        else:
            print(f"ℹ️ 双色球 {new_ssq['issue']} 已经存在，跳过")
    else:
        print("❌ 双色球本次抓取失败")

    # 更新排列5
    pl5_list = load_json(FILE_PL5)
    new_pl5 = fetch_pl5()
    if new_pl5:
        exist = any(row["issue"] == new_pl5["issue"] for row in pl5_list)
        if not exist:
            pl5_list.append(new_pl5)
            save_json(FILE_PL5, pl5_list)
            print(f"✅ 排列5新增开奖：{new_pl5['issue']}")
        else:
            print(f"ℹ️ 排列5 {new_pl5['issue']} 已经存在，跳过")
    else:
        print("❌ 排列5本次抓取失败")


if __name__ == "__main__":
    run()
