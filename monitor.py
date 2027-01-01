#!/usr/bin/env python3
# DMIT LAX.AS3.Pro.TINY 库存监控（GitHub Actions 云端版）
# 状态保存在 state.json（提交回仓库），有货时发 Telegram + QQ 邮箱
import re, json, os, sys, urllib.request, urllib.parse
from datetime import datetime, timezone, timedelta

URL = "https://cuddy.beer/inventory/"
UA = "Mozilla/5.0 (Linux; Android 15) AppleWebKit/537.36 Chrome/120 Safari/537.36"
NAME = "MINI · Hong Kong · Premium · AN5"     # temp email+telegram test
STATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "state.json")
BJ = timezone(timedelta(hours=8))

def fetch():
    req = urllib.request.Request(URL, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=30) as r:
        html = r.read().decode("utf-8", "ignore")
    i = html.find('id="inv-dmit"')
    j = html.find("</details>", i) if i >= 0 else -1
    if i < 0 or j < 0:
        return None
    for row in html[i:j].split("<tr")[1:]:
        m = re.search(r'inv-name"><a[^>]*>([^<]+)</a>', row)
        if not m or m.group(1).strip() != NAME:
            continue
        st = re.search(r'data-stock="([^"]+)"', row)
        chk = re.search(r'inv-checked">([^<]+)<', row)
        pr = re.search(r'inv-price">([^<]+)<', row)
        return {"stock": st.group(1) if st else "?",
                "checked": chk.group(1) if chk else "",
                "price": pr.group(1) if pr else ""}
    return None

def send_telegram(text):
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "")
    chat = os.environ.get("TELEGRAM_CHAT_ID", "")
    if not token or not chat:
        print("[warn] 未配置 TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID，跳过推送")
        return
    data = urllib.parse.urlencode({"chat_id": chat, "text": text}).encode()
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{token}/sendMessage", data=data)
    with urllib.request.urlopen(req, timeout=30) as r:
        print("telegram:", r.status)

def send_email(text):
    auth = os.environ.get("QQ_SMTP_AUTH", "")
    to = os.environ.get("QQ_MAIL_TO", "")
    user = os.environ.get("QQ_SMTP_USER", to)
    if not auth or not to:
        print("[warn] 未配置 QQ_SMTP_AUTH / QQ_MAIL_TO，跳过邮件")
        return
    import smtplib
    from email.mime.text import MIMEText
    from email.header import Header
    msg = MIMEText(text, "plain", "utf-8")
    msg["Subject"] = Header("DMIT 库存提醒", "utf-8")
    msg["From"] = user
    msg["To"] = to
    with smtplib.SMTP_SSL("smtp.qq.com", 465, timeout=30) as s:
        s.login(user, auth)
        s.sendmail(user, [to], msg.as_string())
    print("email sent")

def notify(text):
    try:
        send_telegram(text)
    except Exception as e:
        print("[warn] telegram failed:", e)
    try:
        send_email(text)
    except Exception as e:
        print("[warn] email failed:", e)

def load():
    try:
        return json.load(open(STATE))
    except Exception:
        return {}

def save(s):
    json.dump(s, open(STATE, "w"), ensure_ascii=False, indent=1)

def main():
    now = datetime.now(BJ)
    cur = fetch()
    if cur is None:
        print("fetch failed / row missing")
        return
    st = load()
    prev = st.get("stock")
    in_stock = cur["stock"] == "有货"
    if in_stock and prev != "有货":
        notify(f"DMIT 补货！LAX.AS3.Pro.TINY 有货\n{cur['price']}（核验 {cur['checked']}）\nhttps://www.dmit.io/cart.php")
        print("IN STOCK -> notify")
    elif not in_stock and prev == "有货":
        print("sold out")
    # 每天 10:00 左右（5 分钟一次，肯定能撞上一次）发一次心跳
    today = now.strftime("%Y-%m-%d")
    if now.hour == 10 and st.get("heartbeat_day") != today and not in_stock:
        notify(f"DMIT 监控心跳：今天还没有补货（{now.strftime('%m-%d')}）\nLAX.AS3.Pro.TINY 仍是{cur['stock']}，核验 {cur['checked']}")
        print("heartbeat sent")
    st = {"stock": cur["stock"], "checked": cur["checked"], "price": cur["price"],
          "at": now.strftime("%Y-%m-%d %H:%M:%S"),
          "heartbeat_day": today if (now.hour == 10 and st.get("heartbeat_day") != today) else st.get("heartbeat_day", "")}
    save(st)

if __name__ == "__main__":
    main()
