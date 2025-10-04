import time
import json
import base64
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import google.generativeai as genai

def load_config():
    """خواندن فایل تنظیمات"""
    try:
        with open('config.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print("فایل config.json پیدا نشد! لطفاً آن را ایجاد کنید و اطلاعات را وارد نمایید.")
        exit()
    except json.JSONDecodeError:
        print("خطا در خواندن فایل config.json، فرمت آن صحیح نیست.")
        exit()

# خواندن تنظیمات در ابتدای اسکریپت
config = load_config()

# تنظیم API کلید Gemini
genai.configure(api_key=config['GEMINI_API_KEY'])

def setup_driver():
    """راه‌اندازی درایور کروم"""
    service = Service(config['CHROME_DRIVER_PATH'])
    
    # تنظیمات کروم
    options = webdriver.ChromeOptions()
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    if config['IS_HEADLESS']:
        options.add_argument('--headless')
    
    driver = webdriver.Chrome(service=service, options=options)
    return driver

def read_shenase_file():
    """خواندن فایل شناسه‌های ملی"""
    try:
        with open(config['SHENASE_FILE_PATH'], 'r', encoding='utf-8') as f:
            shenase_list = [line.strip() for line in f.readlines() if line.strip()]
        return shenase_list
    except FileNotFoundError:
        print(f"فایل {config['SHENASE_FILE_PATH']} پیدا نشد!")
        return []

def solve_captcha(driver):
    """حل کپچا با استفاده از Gemini AI"""
    try:
        # پیدا کردن تصویر کپچا
        captcha_img = driver.find_element(By.ID, config['ELEMENT_IDS']['CAPTCHA_IMAGE'])
        
        # گرفتن اسکرین‌شات از تصویر کپچا
        captcha_screenshot = captcha_img.screenshot_as_png
        
        # تبدیل به base64
        image_base64 = base64.b64encode(captcha_screenshot).decode()
        
        # ایجاد client برای Gemini
        model = genai.GenerativeModel('gemini-pro-vision')
        
        # ارسال تصویر به Gemini
        prompt = """Caption this image. 
You should give me the captcha in JSON format without any explanation: 
{"captcha": "VALUE"}"""
        
        response = model.generate_content([
            {
                'mime_type': 'image/png',
                'data': image_base64
            },
            prompt
        ])
        
        # پارس کردن پاسخ JSON
        try:
            result = json.loads(response.text)
            captcha_value = result.get("captcha", "UNK")
            return captcha_value
        except json.JSONDecodeError:
            print("خطا در پارس کردن پاسخ JSON")
            return None
            
    except Exception as e:
        print(f"خطا در حل کپچا: {e}")
        return None

def refresh_captcha(driver):
    """رفرش کردن کپچا"""
    try:
        refresh_btn = driver.find_element(By.ID, config['ELEMENT_IDS']['REFRESH_BUTTON'])
        refresh_btn.click()
        time.sleep(config['TIMEOUTS']['SLEEP_AFTER_ACTION'])
        return True
    except Exception as e:
        print(f"خطا در رفرش کپچا: {e}")
        return False

def extract_table_data(driver):
    """استخراج اطلاعات از جدول نتایج"""
    try:
        # 10 ثانیه منتظر بمان تا جدول نتایج ظاهر شود
        results_table = WebDriverWait(driver, config['TIMEOUTS']['ELEMENT_WAIT']).until(
            EC.presence_of_element_located((By.ID, config['ELEMENT_IDS']['RESULTS_TABLE']))
        )
        
        if "داده‌اي يافت نشد" in results_table.text:
            print("هیچ داده‌ای برای این شناسه یافت نشد.")
            return None

        headers = [
            "شناسه مؤدی", "شماره اقتصادی", "نام شرکت/فروشگاه/کارگاه",
            "تاریخ ثبت", "نام", "نام خانوادگی", "نشانی",
            "تاریخ مشمولیت", "وضعیت مؤدی", "شماره اقتصادی جدید"
        ]
        
        data_row = results_table.find_element(By.CSS_SELECTOR, "tr.grid1")
        cells = data_row.find_elements(By.TAG_NAME, "td")
        
        extracted_data = {}
        for i, header in enumerate(headers):
            if i < len(cells):
                extracted_data[header] = cells[i].text.strip()
            
        return extracted_data
        
    except TimeoutException:
        print("جدول نتایج در زمان مشخص شده ظاهر نشد.")
        return None
    except NoSuchElementException:
        print("جدول نتایج یافت نشد.")
        return None
    except Exception as e:
        print(f"خطا در استخراج اطلاعات جدول: {e}")
        return None

def save_results(data):
    """ذخیره نتایج در فایل JSON"""
    try:
        try:
            with open(config['RESULTS_FILE_PATH'], 'r', encoding='utf-8') as f:
                records = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            records = []
        
        records.append(data)
        
        with open(config['RESULTS_FILE_PATH'], 'w', encoding='utf-8') as f:
            json.dump(records, f, ensure_ascii=False, indent=4)
        print(f"اطلاعات با موفقیت در فایل {config['RESULTS_FILE_PATH']} ذخیره شد.")
            
    except Exception as e:
        print(f"خطا در ذخیره نتایج: {e}")

def process_shenase(driver, shenase):
    """پردازش یک شناسه ملی"""
    try:
        # وارد کردن شناسه ملی در فیلد مربوطه
        shenase_field = driver.find_element(By.ID, config['ELEMENT_IDS']['SHENASE_FIELD'])
        shenase_field.clear()
        shenase_field.send_keys(shenase)
        
        # تلاش برای حل کپچا (حداکثر 3 بار)
        for attempt in range(3):
            print(f"تلاش {attempt + 1} برای حل کپچا...")
            
            # حل کپچا
            captcha_value = solve_captcha(driver)
            
            if captcha_value and captcha_value != "UNK":
                # وارد کردن کپچا
                captcha_field = driver.find_element(By.ID, config['ELEMENT_IDS']['CAPTCHA_TEXT_FIELD'])
                captcha_field.clear()
                captcha_field.send_keys(captcha_value)
                
                # کلیک روی دکمه جستجو
                search_btn = driver.find_element(By.ID, config['ELEMENT_IDS']['SEARCH_BUTTON'])
                search_btn.click()
                
                # انتظار برای بارگذاری نتایج
                time.sleep(config['TIMEOUTS']['SLEEP_AFTER_ACTION'])
                
                # بررسی نتیجه
                try:
                    # پیدا کردن پیام خطا
                    error_msg = WebDriverWait(driver, 5).until(
                        EC.presence_of_element_located((By.ID, config['ELEMENT_IDS']['ERROR_MESSAGE']))
                    )
                    
                    if "کد امنیتی صحیح" in error_msg.text:
                        print("کپچا اشتباه است، تلاش مجدد...")
                        refresh_captcha(driver)
                        continue
                except TimeoutException:
                    # اگر پیام خطا در مدت 5 ثانیه ظاهر نشد، یعنی موفق بوده
                    print(f"پردازش شناسه {shenase} موفقیت‌آمیز بود")
                    
                    # استخراج و ذخیره نتایج
                    data = extract_table_data(driver)
                    if data:
                        data["شناسه جستجو شده"] = shenase
                        save_results(data)
                    return True
            else:
                print("نتوانستم کپچا را حل کنم، رفرش می‌کنم...")
                refresh_captcha(driver)
        
        print(f"نتوانستم شناسه {shenase} را بعد از 3 تلاش پردازش کنم. به شناسه بعدی می‌رویم.")
        return False
        
    except Exception as e:
        print(f"خطا در پردازش شناسه {shenase}: {e}")
        return False

def main():
    """تابع اصلی"""
    shenase_list = read_shenase_file()
    
    if not shenase_list:
        print("هیچ شناسه‌ای برای پردازش یافت نشد!")
        return