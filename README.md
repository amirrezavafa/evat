# اسکریپت استخراج اطلاعات مالیاتی از سایت EVAT.ir

این یک اسکریپت پایتون خودکار است که از Selenium برای تعامل با وب‌سایت سازمان امور مالیاتی و از Gemini AI برای حل کپچا استفاده می‌کند. هدف اصلی این اسکریپت، استخراج اطلاعات مربوط به شناسه‌های ملی از یک فایل متنی و ذخیره آن‌ها در یک فایل JSON است.



## راه‌اندازی (Setup)

### 1. نصب پکیج‌های پایتون

تمام پکیج‌های مورد نیاز را با استفاده از دستور زیر نصب کنید:

```bash
pip install -r requirements.txt


 پیکربندی فایل config.json
این فایل شامل تمام تنظیمات اسکریپت است که به راحتی قابل ویرایش هستند.

JSON

{
    "GEMINI_API_KEY": "YOUR_GEMINI_API_KEY",
    "CHROME_DRIVER_PATH": "./chromedriver-mac-arm64/chromedriver",
    "SHENASE_FILE_PATH": "shenase.txt",
    "RESULTS_FILE_PATH": "results.json",
    "IS_HEADLESS": false,
    "TIMEOUTS": {
        "PAGE_LOAD": 10,
        "ELEMENT_WAIT": 10,
        "SLEEP_AFTER_ACTION": 2
    },
    "URL": "[https://www.evat.ir/frmNewvalidationofregistration.aspx](https://www.evat.ir/frmNewvalidationofregistration.aspx)",
    "ELEMENT_IDS": {
        "SHENASE_FIELD": "LegalNatIDNo",
        "CAPTCHA_IMAGE": "capimg2",
        "CAPTCHA_TEXT_FIELD": "CaptchaText",
        "SEARCH_BUTTON": "btnSearch2",
        "ERROR_MESSAGE": "lblInfo",
        "REFRESH_BUTTON": "RefreshImg",
        "RESULTS_TABLE": "grdManagerRegReport"
    }
}


آماده‌سازی فایل ورودی
یک فایل متنی به نام shenase.txt ایجاد کنید و هر شناسه ملی را در یک خط جدید وارد کنید.

1234567890
0987654321
...
نحوه اجرا (How to Run)
برای اجرای اسکریپت، دستور زیر را در ترمینال یا خط فرمان وارد کنید:

Bash

python main.py
اسکریپت به صورت خودکار مراحل زیر را انجام می‌دهد:

مرورگر کروم را باز می‌کند.

به صفحه مربوطه مراجعه می‌کند.

شناسه‌های موجود در shenase.txt را یکی پس از دیگری پردازش می‌کند.

برای هر شناسه، کپچا را با استفاده از Gemini AI حل می‌کند.

روی دکمه جستجو کلیک می‌کند.

اطلاعات جدول نتایج را استخراج کرده و در فایل results.json ذخیره می‌کند.

پس از پردازش هر شناسه، صفحه را رفرش کرده و به سراغ شناسه بعدی می‌رود.