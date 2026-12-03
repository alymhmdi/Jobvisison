# Jobvisison
Taking data from Job Vision and organizing it

"""
دریافت مهارت‌های لازم آگهی‌های «علوم داده» جاب‌ویژن و گروه‌بندی بر اساس شرکت
شما میتونید بر اساس رشته ای مه نیاز دارید در بخش CONFIG مقدار CATEGORY_URL وبسایت دلخواه قرار بدید 
ساختار صفحه :
  - لیست آگهی‌ها سمت راست: عنوان در   .job-card-title   و نام شرکت لینک /companies/...
  - با کلیک روی عنوان، جزئیات آگهی در پنل سمت چپ می‌آید (بدون عوض شدن صفحه)
  - مهارت‌ها در پنل جزئیات به شکل چیپ «Python - پیشرفته»

نصب:   pip install selenium pandas openpyxl
اجرا:  python jobvision_skills_by_company.py

خروجی: jobvision_skills.xlsx
    آگهی‌ها | مهارت-شرکت | تقاضای مهارت | شرکت×مهارت | مهارت‌های هر شرکت
"""
