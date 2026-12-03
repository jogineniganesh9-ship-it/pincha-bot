# pincha_final.py - GitHub Actions kosam
import os
import time
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options

# GitHub Secret nunchi teesukuntundhi - code lo Token undadhu
TOKEN = os.environ.get("TELEGRAM_TOKEN")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")

URL = "https://apwrims.ap.gov.in/gis/apsw?mainGeoportal__location=Andhra%20Pradesh&mainGeoportal__hierarchyId=RESERVOIR_GIS_ADMIN&mainGeoportal__hierarchyType=admin&mainGeoportal__applicationName=apsw&mainGeoportal__viewType=apsw&mainGeoportal__uuid=all&mainGeoportal__sourceType=AWLR&mainGeoportal__sourceName=&mainGeoportal__locationLevel=State&mainGeoportal__sensorDetailView=No"

def send(msg):
    r = requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage",
        data={"chat_id": CHAT_ID, "text": msg, "parse_mode": "HTML"})
    print("Telegram:", r.status_code)

def get_level():
    opt = Options()
    opt.add_argument("--headless=new")  # GitHub lo screen undadhu kabatti headless
    opt.add_argument("--no-sandbox")
    opt.add_argument("--disable-dev-shm-usage")
    opt.add_argument("--start-maximized")
    driver = webdriver.Chrome(options=opt)
    wait = WebDriverWait(driver, 60)
    try:
        print("Website open...")
        driver.get(URL)
        time.sleep(12)
        print("Search lo pin...")
        inputs = driver.find_elements(By.XPATH, "//input")
        search_box = None
        for inp in inputs:
            try:
                if inp.is_displayed():
                    search_box = inp
            except: pass
        if search_box:
            search_box.clear()
            search_box.send_keys("pin")
            time.sleep(5)

        print("Pincha row...")
        row = wait.until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(),'Pincha Project-sw')]")))
        tr = row.find_element(By.XPATH, "./ancestor::tr[1]")
        cols = tr.find_elements(By.TAG_NAME, "td")
        for i, c in enumerate(cols):
            print(f"Col {i}: {c.text}")

        station = cols[1].text if len(cols) > 1 else "Pincha Project-sw"
        level = cols[2].text if len(cols) > 2 else ""
        dt = cols[3].text if len(cols) > 3 else ""
        driver.quit()
        return station, level, dt
    except Exception as e:
        print("ERROR:", e)
        driver.quit()
        return None, None, None

if __name__ == "__main__":
    station, level, dt = get_level()
    if level:
        msg = f"📍 <b>PINCHA PROJECT - AUTO UPDATE</b>\n\n🏔️ Station: {station}\n💧 Water Level: <b>{level}</b>\n🕒 Date & Time: {dt}"
        send(msg)
    else:
        send("❌ Pincha Level raaledhu bro")
