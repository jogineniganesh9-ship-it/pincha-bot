# pincha_final.py - FINAL V3 - Telegram + App Live - Date OR Time edi marina Message
import os
import time
import re
import json
import requests
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.keys import Keys

TOKEN = os.environ.get("TELEGRAM_TOKEN")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")
CHAT_ID_2 = os.environ.get("TELEGRAM_CHAT_ID_2")
ALL_CHAT_IDS = [CHAT_ID, CHAT_ID_2]

URL = "https://apwrims.ap.gov.in/gis/apsw?mainGeoportal__location=Andhra%20Pradesh&mainGeoportal__hierarchyId=RESERVOIR_GIS_ADMIN&mainGeoportal__hierarchyType=admin&mainGeoportal__applicationName=apsw&mainGeoportal__viewType=apsw&mainGeoportal__uuid=all&mainGeoportal__sourceType=AWLR&mainGeoportal__sourceName=&mainGeoportal__locationLevel=State&mainGeoportal__sensorDetailView=No"

LAST_FILE = "last_sent.txt"

def send(msg):
    for cid in ALL_CHAT_IDS:
        if not cid: continue
        try:
            r = requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage",
                data={"chat_id": cid, "text": msg, "parse_mode": "HTML"})
            print(f"Telegram to {cid}: {r.status_code}")
        except Exception as e:
            print(f"Failed {cid}: {e}")

def get_last():
    try:
        if os.path.exists(LAST_FILE):
            with open(LAST_FILE, "r", encoding="utf-8") as f:
                return f.read().strip()
        return ""
    except:
        return ""

def save_last(dt_str):
    with open(LAST_FILE, "w", encoding="utf-8") as f:
        f.write(dt_str)
    print(f"Saved: {dt_str}")

def get_level():
    opt = Options()
    opt.add_argument("--headless=new")
    opt.add_argument("--no-sandbox")
    opt.add_argument("--disable-dev-shm-usage")
    opt.add_argument("--window-size=1920,1080")
    opt.add_argument("--disable-gpu")
    opt.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
    driver = webdriver.Chrome(options=opt)
    try:
        print("1. Site open...")
        driver.get(URL)
        time.sleep(20)
        try:
            driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
            time.sleep(2)
        except: pass

        print("2. DATA click...")
        for _ in range(3):
            try:
                btns = driver.find_elements(By.XPATH, "//*[contains(text(),'DATA')]")
                for b in btns:
                    if b.is_displayed():
                        driver.execute_script("arguments[0].click();", b)
                        break
                break
            except: pass
            time.sleep(3)
        time.sleep(8)

        print("3. Search Pincha...")
        inputs = driver.find_elements(By.XPATH, "//input")
        search_box = None
        for inp in inputs:
            try:
                if inp.is_displayed():
                    ph = inp.get_attribute('placeholder') or ""
                    if "Search" in ph:
                        search_box = inp
            except: pass
        if not search_box:
            for inp in reversed(inputs):
                if inp.is_displayed():
                    search_box = inp
                    break
        if not search_box:
            driver.quit()
            return None, None, None, None, None
        search_box.click()
        search_box.clear()
        search_box.send_keys("Pincha")
        time.sleep(8)

        print("4. Pincha Row...")
        row = driver.find_element(By.XPATH, "//*[contains(text(),'Pincha Project-sw')]")
        tr = row.find_element(By.XPATH, "./ancestor::tr[1]")
        cols = tr.find_elements(By.TAG_NAME, "td")
        station = cols[1].text
        level = cols[2].text
        full_dt = cols[3].text.strip()  # Ex: "03/12/2026 18:00:00"
        print(f"Current: {station} | {level} | {full_dt}")
        driver.quit()
        return station, level, full_dt, None, None
    except Exception as e:
        print(f"ERROR: {e}")
        try: driver.quit()
        except: pass
        return None, None, None, None, None

if __name__ == "__main__":
    station, level, full_dt, _, _ = get_level()
    if not level:
        print("FAILED")
        exit(0)

    # ===== DATE NI VERU, TIME NI VERU VIDAGOTTADAM =====
    # full_dt = "03/12/2026 18:00:00"
    parts = full_dt.split()
    curr_date = parts[0] if len(parts) >= 1 else full_dt  # 03/12/2026
    curr_time = parts[1] if len(parts) >= 2 else ""       # 18:00:00

    last_full = get_last()  # Ex: "03/12/2026 17:00:00"
    last_parts = last_full.split()
    last_date = last_parts[0] if len(last_parts) >= 1 else ""
    last_time = last_parts[1] if len(last_parts) >= 2 else ""

    print(f"Last -> Date: {last_date} | Time: {last_time}")
    print(f"Curr -> Date: {curr_date} | Time: {curr_time}")

    # ===== APP KOSAM - APWRIMS M -> FT CONVERT - EPPUDU SAVE AVUTHUNDHI =====
    # APWRIMS lo level = "299.62" / "299.62 m" - edhi vachina number matrame teesukuntam
    try:
        clean_level = re.sub(r'[^0-9.]', '', str(level))
        level_m = float(clean_level)
        level_ft = round(level_m * 3.28084, 3)
        # App lo chupinchadaniki - 03-12-2026 06:00 PM laga marcham
        try:
            dt_obj = datetime.strptime(full_dt, "%d/%m/%Y %H:%M:%S")
            app_datetime = dt_obj.strftime("%d-%m-%Y %I:%M %p")
        except:
            app_datetime = f"{curr_date} {curr_time}"
        live_data = {
            "level_m": f"{level_m:.3f}",
            "level_ft": f"{level_ft:.3f}",
            "datetime": app_datetime
        }
        with open('apwrims_live.json', 'w', encoding='utf-8') as f:
            json.dump(live_data, f, indent=2)
        print(f"App Live Updated: {live_data}")
    except Exception as e:
        print(f"App Live Save Failed: {e}")

    # ===== DATE OR TIME - EDI MARINA MESSAGE =====
    date_changed = (curr_date != last_date)
    time_changed = (curr_time != last_time)

    print(f"Date marindha? {date_changed}")
    print(f"Time marindha? {time_changed}")

    if date_changed or time_changed:
        if date_changed and time_changed:
            reason = "📅 Date + 🕒 Time rendu marayi"
        elif date_changed:
            reason = "📅 Date marindhi"
        else:
            reason = "🕒 Time marindhi - Kottha Reading vachindhi"

        print(f"🆕 {reason} - Message pampisthunna...")
        msg = f"📍 <b>PINCHA PROJECT - NEW UPDATE</b>\n\n{reason}\n\n🏔️ Station: {station}\n💧 Water Level: <b>{level}</b>\n📅 Date: {curr_date}\n🕒 Time: {curr_time}\n\n✅ Kottha reading vachindhi"
        send(msg)
        save_last(full_dt)
        print("✅ Sent + Saved")
    else:
        print("⏭️ Date kuda maraledu, Time kuda maraledu - Message PAMPATLEDHU - Kani App Live matram update ayindhi")
