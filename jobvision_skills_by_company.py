# -*- coding: utf-8 -*-
"""
دریافت مهارت‌های لازم آگهی‌های «علوم داده» جاب‌ویژن و گروه‌بندی بر اساس شرکت

ساختار صفحه (طبق HTML ارسالی):
  - لیست آگهی‌ها سمت راست: عنوان در   .job-card-title   و نام شرکت لینک /companies/...
  - با کلیک روی عنوان، جزئیات آگهی در پنل سمت چپ می‌آید (بدون عوض شدن صفحه)
  - مهارت‌ها در پنل جزئیات به شکل چیپ «Python - پیشرفته»

نصب:   pip install selenium pandas openpyxl
اجرا:  python jobvision_skills_by_company.py

خروجی: jobvision_skills.xlsx
    آگهی‌ها | مهارت-شرکت | تقاضای مهارت | شرکت×مهارت | مهارت‌های هر شرکت
"""

import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By

# ----------------------------- CONFIG -----------------------------
CATEGORY_URL = "https://jobvision.ir/jobs/category/data-science-in-tehran"
MAX_PAGES = 10          # حداکثر تعداد صفحه‌ی لیست
MAX_JOBS = 300          # سقف تعداد آگهی (برای تست اول عدد کوچک مثل 5 بگذار)
DELAY = 0.8             # مکث بین کلیک‌ها (ثانیه)
PANEL_TIMEOUT = 3.0     # حداکثر انتظار برای عوض شدن پنل جزئیات
OUTPUT_FILE = "jobvision_skills.xlsx"

TITLE_CSS = ".job-card-title"
COMPANY_REL_XPATH = ("./ancestor::*[.//a[starts-with(@href,'/companies/')]][1]"
                     "//a[starts-with(@href,'/companies/')]")
# چیپ مهارت: <span class="jvt-inline-block ... jvt-border-black jvt-rounded ..."> Python - پیشرفته</span>
CHIP_XPATH = ("//span[contains(@class,'jvt-inline-block') and contains(@class,'jvt-border-black')"
              " and contains(@class,'jvt-rounded') and contains(.,' - ')]")
# ------------------------------------------------------------------


def make_driver():
    opts = webdriver.ChromeOptions()
    opts.add_argument("--start-maximized")  # پنجره‌ی بزرگ لازمه تا پنل جزئیات کنار لیست باز شود
    opts.add_argument("--lang=fa")
    return webdriver.Chrome(options=opts)  # Selenium Manager درایور را خودش می‌گیرد


def text_of(el):
    return (el.get_attribute("textContent") or "").strip()


def parse_chip(text):
    """«LLM & Foundation Model Platforms - پیشرفته» → (مهارت, سطح). از آخرین « - » جدا می‌کنیم."""
    if " - " not in text:
        return text.strip(), ""
    skill, level = text.rsplit(" - ", 1)
    return skill.strip(), level.strip()


def read_chips(driver):
    return [text_of(c) for c in driver.find_elements(By.XPATH, CHIP_XPATH)]


def load_all_cards(driver):
    """اسکرول تا همه‌ی کارت‌های لیست لود شوند (هم برای اسکرول صفحه، هم اسکرول داخلی لیست)."""
    last = -1
    for _ in range(40):
        cards = driver.find_elements(By.CSS_SELECTOR, TITLE_CSS)
        if len(cards) == last:
            break
        last = len(cards)
        if cards:
            driver.execute_script("arguments[0].scrollIntoView({block:'end'});", cards[-1])
        time.sleep(1.2)
    return driver.find_elements(By.CSS_SELECTOR, TITLE_CSS)


def click_and_read(driver, card):
    """روی عنوان آگهی کلیک می‌کند و صبر می‌کند پنل جزئیات عوض شود، سپس مهارت‌ها را برمی‌گرداند."""
    prev = read_chips(driver)
    driver.execute_script("arguments[0].scrollIntoView({block:'center'});", card)
    driver.execute_script("arguments[0].click();", card)
    t0 = time.time()
    while time.time() - t0 < PANEL_TIMEOUT:
        time.sleep(0.3)
        cur = read_chips(driver)
        if cur != prev:
            break
    time.sleep(0.3)
    return read_chips(driver)


def main():
    driver = make_driver()
    ads, rows = [], []
    try:
        prev_first = None
        for page in range(1, MAX_PAGES + 1):
            url = CATEGORY_URL if page == 1 else f"{CATEGORY_URL}?page={page}"
            driver.get(url)
            time.sleep(4)
            cards = load_all_cards(driver)
            if not cards:
                print(f"صفحه {page}: آگهی‌ای پیدا نشد.")
                break
            first = text_of(cards[0])
            if first == prev_first:
                print("صفحه تکراری است؛ پایان صفحه‌بندی.")
                break
            prev_first = first
            print(f"\nصفحه {page}: {len(cards)} آگهی")

            for i in range(len(cards)):
                if len(ads) >= MAX_JOBS:
                    break
                # هر بار دوباره پیدا می‌کنیم تا خطای stale element نگیریم
                cards = driver.find_elements(By.CSS_SELECTOR, TITLE_CSS)
                if i >= len(cards):
                    break
                card = cards[i]
                title = text_of(card)
                try:
                    company = text_of(card.find_element(By.XPATH, COMPANY_REL_XPATH))
                except Exception:
                    company = "نامشخص"
                try:
                    chips = click_and_read(driver, card)
                except Exception as e:
                    print(f"  خطا در «{title}»: {e}")
                    continue

                skills = [parse_chip(c) for c in chips]
                print(f"  [{len(ads) + 1}] {company} | {title} | {len(skills)} مهارت")
                ads.append({"عنوان": title, "شرکت": company,
                            "مهارت‌ها": " ، ".join(f"{s} ({l})" if l else s for s, l in skills)})
                for s, l in skills:
                    rows.append({"شرکت": company, "عنوان": title, "مهارت": s, "سطح": l})
                time.sleep(DELAY)

            if len(ads) >= MAX_JOBS:
                break
    except KeyboardInterrupt:
        print("\nمتوقف شد؛ آنچه تا اینجا جمع شده ذخیره می‌شود...")
    finally:
        driver.quit()

    if not ads:
        print("هیچ آگهی‌ای جمع نشد.")
        return

    ads_df = pd.DataFrame(ads)
    long_df = pd.DataFrame(rows)

    with pd.ExcelWriter(OUTPUT_FILE, engine="openpyxl") as w:
        ads_df.to_excel(w, sheet_name="آگهی‌ها", index=False)
        if long_df.empty:
            print("هیچ مهارتی پیدا نشد؛ CHIP_XPATH را بررسی کن.")
            return
        long_df.to_excel(w, sheet_name="مهارت-شرکت", index=False)

        demand = (long_df.groupby("مهارت")
                  .agg(تعداد_آگهی=("عنوان", "size"), تعداد_شرکت=("شرکت", "nunique"))
                  .sort_values("تعداد_آگهی", ascending=False).reset_index())
        demand.to_excel(w, sheet_name="تقاضای مهارت", index=False)

        pd.crosstab(long_df["شرکت"], long_df["مهارت"]).to_excel(w, sheet_name="شرکت×مهارت")

        per_company = (long_df.groupby("شرکت")["مهارت"]
                       .agg(lambda s: " ، ".join(sorted(set(s))))
                       .reset_index())
        per_company.columns = ["شرکت", "مهارت‌ها"]
        per_company["تعداد آگهی"] = per_company["شرکت"].map(ads_df.groupby("شرکت").size())
        per_company.sort_values("تعداد آگهی", ascending=False).to_excel(
            w, sheet_name="مهارت‌های هر شرکت", index=False)

    print(f"\nذخیره شد: {OUTPUT_FILE}")
    print(demand.head(15).to_string(index=False))


if __name__ == "__main__":
    main()
