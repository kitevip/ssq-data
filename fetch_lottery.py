import requests, json, os

# ========== 配置区 ==========
FILE_SSQ = "ssq.json"
FILE_PL5 = "pl5.json"

# 双色球接口（福彩）
def fetch_ssq():
    url = "https://www.cwl.gov.cn/cwl_admin/front/cwlkj/search/kjxx/findDrawNotice?name=ssq&issueCount=1"
    headers = {"User-Agent":"Mozilla/5.0"}
    res = requests.get(url, headers=headers, timeout=15)
    data = res.json()
    if not data.get("result"):
        return None
    item = data["result"][0]
    red = item["red"].split(",")
    blue = [item["blue"]]
    code = red + blue
    return {"issue":item["code"],"date":item["date"].split(" ")[0],"code":code}

# 排列5接口（体彩 gameNo=350133）
def fetch_pl5():
    url = "https://webapi.sporttery.cn/gateway/lottery/getHistoryPageListV1.qry?gameNo=350133&provinceId=0&pageSize=1&isVerify=1&pageNo=1"
    headers = {"User-Agent":"Mozilla/5.0"}
    res = requests.get(url, headers=headers, timeout=15)
    data = res.json()
    if data.get("code") != 0 or not data.get("value",{}).get("list"):
        return None
    item = data["value"]["list"][0]
    code = item["lotteryDrawResult"].split(" ")
    return {"issue":str(item["lotteryDrawNum"]),"date":item["lotteryDrawTime"],"code":code}

def load_json(path):
    if os.path.exists(path):
        with open(path,"r",encoding="utf-8") as f:
            return json.load(f)
    return []

def save_json(path, arr):
    # 按期号降序排序
    arr.sort(key=lambda x:int(x["issue"]), reverse=True)
    with open(path,"w",encoding="utf-8") as f:
        json.dump(arr, f, ensure_ascii=False, indent=2)

def run():
    # 双色球更新
    ssq_list = load_json(FILE_SSQ)
    new_ssq = fetch_ssq()
    if new_ssq and not any(x["issue"] == new_ssq["issue"] for x in ssq_list):
        ssq_list.append(new_ssq)
        save_json(FILE_SSQ, ssq_list)
        print(f"✅ 双色球新增: {new_ssq['issue']}")
    else:
        print("ℹ️ 双色球暂无新期")

    # 排列5更新
    pl5_list = load_json(FILE_PL5)
    new_pl5 = fetch_pl5()
    if new_pl5 and not any(x["issue"] == new_pl5["issue"] for x in pl5_list):
        pl5_list.append(new_pl5)
        save_json(FILE_PL5, pl5_list)
        print(f"✅ 排列5新增: {new_pl5['issue']}")
    else:
        print("ℹ️ 排列5暂无新期")

if __name__ == "__main__":
    run()
