import datetime
import time
import pytz
import requests
import schedule

import os

BOT_TOKEN = os.environ.get("BOT_TOKEN")
CHANNEL_ID = os.environ.get("CHANNEL_ID", "@Mazane_Khabaziangold")

# ساعت شروع (۱۰ صبح) و ساعت پایان (۸ شب)
START_HOUR = 10
END_HOUR = 20
TEHRAN_TZ = pytz.timezone("Asia/Tehran")


def to_toman(rial_str):
    """تبدیل ریال دریافتی به تومان با جداکننده سه رقمی"""
    if not rial_str or rial_str == "---":
        return "نامشخص"
    try:
        clean_num = int(str(rial_str).replace(",", "").strip())
        toman_val = clean_num // 10
        return f"{toman_val:,}"
    except Exception:
        return str(rial_str)


def format_ons(ons_str):
    """فرمت‌دهی قیمت دلاری اونس طلا"""
    if not ons_str or ons_str == "---":
        return "نامشخص"
    try:
        clean_num = float(str(ons_str).replace(",", "").strip())
        return f"{int(clean_num):,}"
    except Exception:
        return str(ons_str)


def get_gold_prices():
    """دریافت قیمت‌ها از API رایگان شبکه طلا و ارز"""
    url = "https://call1.tgju.org/ajax.json"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    try:
        res = requests.get(url, headers=headers, timeout=10)
        data = res.json().get("current", {})

        p_geram18 = to_toman(data.get("geram18", {}).get("p"))
        p_bahar = to_toman(data.get("sekee", {}).get("p"))
        p_emami = to_toman(data.get("sekeb", {}).get("p"))
        p_nim = to_toman(data.get("nim", {}).get("p"))
        p_rob = to_toman(data.get("rob", {}).get("p"))
        p_ons = format_ons(data.get("ons", {}).get("p"))

        return {
            "geram18": p_geram18,
            "bahar": p_bahar,
            "emami": p_emami,
            "nim": p_nim,
            "rob": p_rob,
            "ons": p_ons,
        }
    except Exception as e:
        print(f"خطا در ارتباط با وب‌سرویس قیمت: {e}")
        return None


def send_to_channel(text):
    """ارسال پست به کانال تلگرام"""
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    payload = {"chat_id": CHANNEL_ID, "text": text}
    try:
        res = requests.post(url, json=payload, timeout=10)
        if res.status_code == 200:
            print("پیام با موفقیت در کانال منتشر شد.")
        else:
            print(f"خطا در ارسال تلگرام: {res.text}")
    except Exception as e:
        print(f"خطای شبکه تلگرام: {e}")


def check_and_publish():
    """بررسی بازه زمانی و انتشار پیام"""
    now = datetime.datetime.now(TEHRAN_TZ)

    # بررسی اینکه آیا ساعت بین ۱۰ تا ۲۰ هست یا خیر
    if START_HOUR <= now.hour <= END_HOUR:
        prices = get_gold_prices()
        if not prices:
            print("قیمت‌ها دریافت نشد، مجدداً تلاش خواهد شد.")
            return

        # متن پیام دقیقاً با قالب شما
        message = (
            f"🔻طلای ۱۸ عیار: {prices['geram18']} تومان\n"
            f"🟡سکه بهار آزادی: {prices['bahar']} تومان\n"
            f"🟡سکه امامی: {prices['emami']} تومان\n"
            f"🟡نیم سکه: {prices['nim']} تومان\n"
            f"🟡ربع سکه: {prices['rob']} تومان\n"
            f"🔻اونس طلا: {prices['ons']}$"
        )

        send_to_channel(message)
    else:
        print(
            f"خارج از بازه زمانی کاری (ساعت فعلی سیستم: {now.strftime('%H:%M')})"
        )


# تنظیم زمان‌بندی: در دقیقه 00 هر ساعت اجرا شود (10:00، 11:00، ...)
schedule.every().hour.at(":00").do(check_and_publish)

print("ربات روشن شد و آماده زمان‌بندی است...")

# برای اینکه همین الان یک بار تستی بفرستد و مطمئن شوید کار می‌کند:
check_and_publish()

while True:
    schedule.run_pending()
    time.sleep(10)