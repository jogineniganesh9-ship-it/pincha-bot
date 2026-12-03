# pincha_final.py - V2 - DEBUG tho
import os
import time
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options

TOKEN = os.environ.get("TELEGRAM_TOKEN")
CHAT_ID = os.environ.get("TELEGRAM_CHAT_ID")
CHAT_ID_2 = os.environ.get("TELEGRAM_CHAT_ID_2")
ALL_CHAT_IDS = [CHAT_ID, CHAT_ID_2]

URL = "https://apwrims.ap.gov.in/gis/apsw?mainGeoportal__location=Andhra%20Pradesh&mainGeoportal__hierarchyId=RESERVOIR_GIS_ADMIN&mainGeoportal__hierarchyType=admin&mainGeoportal__applicationName=apsw&mainGeoportal__viewType=apsw&mainGeoportal__uuid=all&mainGeoportal__sourceType=AWLR&mainGeoportal__sourceName=&mainGeoportal__locationLevel=State&mainGeoportal__sensorDetailView=No"

def send(msg):
    for cid in ALL_CHAT_IDS:
        if not cid: continue
        try:
            r = requests.post(f"https://api.telegram.org/bot{TOKEN}/sendMessage",
                data={"chat_id": cid, "text": msg, "parse_mode": "HTML"})
            print(f"Telegram to {cid}: {r.status_code}")
        except Exception as e:
            print(f"Failed {cid}: {e}")

def get_level():
    opt = Options()
    opt.add_argument("--headless=new")
    opt.add_argument("--no-sandbox")
    opt.add_argument("--disable-dev-shm-usage")
    opt.add_argument("--window-size=1920,1080")
    opt.add_argument("--disable-gpu")
    driver = webdriver.Chrome(options=opt)
    wait = WebDriverWait(driver, 60)
    try:
        print("1. Website open...")
        driver.get(URL)
        time.sleep(20)  # Mundhu 12 sec unde - ippudu 20 sec chesanu, Map slow
        print(f"Page Title: {driver.title}")
        print(f"Page URL: {driver.current_url}")

        # Screenshot - GitHub lo save avuthundhi, tarvatha chudochu
        driver.save_screenshot("debug1_home.png")
        print("Screenshot 1 teesanu")

        # ===== PAGE LO EM UNDHO CHUDU =====
        body_text = driver.find_element(By.TAG_NAME, "body").text
        print("=== PAGE TEXT FIRST 2000 chars ===")
        print(body_text[:2000])
        print("=== PAGE TEXT END ===")

        # Pincha page lo ne undha?
        if "Pincha" in body_text:
            print("✅ Pincha page lo ne undhi!")
        else:
            print("❌ Pincha page lo ledu - inka load avvaledu / vere page lo unnam")
            # Konchem inka wait cheyyi
            time.sleep(15)
            body_text = driver.find_element(By.TAG_NAME, "body").text
            print(body_text[:2000])

        # ===== SEARCH - Ikkade thappu jarigindhi =====
        # Mundhu manam anni inputs lo last dani teesukunnam - adi thappu ayyundochu
        # Ippudu - placeholder / type batti exact ga vetukutham
        print("2. Search box vetukuthunna...")
        search_box = None
        # Try 1: Placeholder Search unna box
        for xpath in [
            "//input[contains(@placeholder,'Search')]",
            "//input[contains(@placeholder,'search')]",
            "//input[@type='search']",
            "//input[contains(@class,'search')]",
        ]:
            try:
                els = driver.find_elements(By.XPATH, xpath)
                for e in els:
                    if e.is_displayed():
                        search_box = e
                        print(f"Search dorikindhi: {xpath}")
                        break
                if search_box: break
            except: pass

        if search_box:
            search_box.clear()
            search_box.send_keys("Pincha")
            print("Pincha type chesanu")
            time.sleep(8)
            driver.save_screenshot("debug2_search.png")
        else:
            print("❌ Search box dorakaledhu - Page lo unna anni inputs:")
            inputs = driver.find_elements(By.XPATH, "//input")
            for i, inp in enumerate(inputs):
                try:
                    print(f"Input {i}: placeholder={inp.get_attribute('placeholder')} type={inp.get_attribute('type')} displayed={inp.is_displayed()}")
                except: pass
            # Search lekapoina - Table lo ne Pincha undhi kabatti direct ga vetukutham

        # ===== TABLE ROW =====
        print("3. Pincha row vetukuthunna...")
        # Pincha ani unna anni elements
        pincha_els = driver.find_elements(By.XPATH, "//*[contains(text(),'Pincha')]")
        print(f"Pincha ane text unna elements: {len(pincha_els)}")
        for el in pincha_els[:5]:
            try: print(f" - {el.tag_name}: {el.text[:100]}")
            except: pass

        # Table lo row
        try:
            row = wait.until(EC.presence_of_element_located((By.XPATH, "//*[contains(text(),'Pincha Project-sw')]")))
            tr = row.find_element(By.XPATH, "./ancestor::tr[1]")
            cols = tr.find_elements(By.TAG_NAME, "td")
            print(f"Cols: {len(cols)}")
            for i, c in enumerate(cols):
                print(f"Col {i}: {c.text}")
            station = cols[1].text if len(cols) > 1 else "Pincha Project-sw"
            level = cols[2].text if len(cols) > 2 else ""
            dt = cols[3].text if len(cols) > 3 else ""
            # Level lekapothe - row motham text lo nunchi teeyyi
            if not level:
                level = tr.text
            driver.quit()
            return station, level, dt
        except Exception as e:
            print(f"Row dorakaledhu: {e}")
            # Last try - Page motham lo Pincha unna line
            if "Pincha" in body_text:
                for line in body_text.split("\n"):
                    if "Pincha" in line:
                        print(f"Pincha Line: {line}")
                        driver.quit()
                        return "Pincha Project-sw", line, ""
            driver.quit()
            return None, None, None

    except Exception as e:
        print(f"MAIN ERROR: {e}")
        try: driver.quit()
        except: pass
        return None, None, None

if __name__ == "__main__":
    station, level, dt = get_level()
    if level:
        msg = f"📍 <b>PINCHA PROJECT - AUTO UPDATE</b>\n\n🏔️ Station: {station}\n💧 Water Level: <b>{level}</b>\n🕒 Date & Time: {dt}"
        send(msg)
    else:
        send("❌ Pincha Level raaledhu bro - Logs chudu")
