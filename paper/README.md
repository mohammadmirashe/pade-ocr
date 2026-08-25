# English Research Manuscript: Persian--English Document OCR

This directory contains an English-language research manuscript on adaptive text extraction from Persian--English industrial documents. It is not ready for direct submission: author metadata, human ground truth, and controlled experimental results must be completed first.

## فایل‌ها

- `article.tex`: complete English manuscript, proposed model, and experimental protocol
- `references.bib`: کتابنامه منابع اولیه و قابل‌ردیابی
- `analyze_outputs.py`: بازتولید آمار توصیفی خروجی‌های موجود
- `results.json`: نتیجه اجرای اسکریپت روی وضعیت فعلی پروژه

## بازتولید آمار مقدماتی

از ریشه پروژه اجرا کنید:

```powershell
python .\paper\analyze_outputs.py
```

دو فاصله گزارش‌شده در `results.json` فقط میزان اختلاف دو خروجی هستند. بدون رونویسی مرجع انسانی نباید آن‌ها را CER، WER یا دقت OCR تفسیر کرد.

## ساخت PDF مقاله

The manuscript uses standard pdfLaTeX packages and Biber:

```powershell
Set-Location .\paper
pdflatex article.tex
biber article
pdflatex article.tex
pdflatex article.tex
```

pdfLaTeX and Biber are not installed in the current environment, so a PDF has not been generated here.

## کارهای لازم پیش از ارسال دانشگاهی

1. کلید افشاشده سرویس ابری را باطل و کلید جدید را خارج از سورس نگهداری کنید.
2. مجوز استفاده پژوهشی و انتشار داده صنعتی را روشن کنید.
3. صفحات را به‌صورت طبقه‌بندی‌شده نمونه‌برداری و توسط حداقل دو ارزیاب رونویسی کنید.
4. خطوط مبنا، مطالعات حذف مؤلفه و آزمون‌های آماری تعریف‌شده در مقاله را اجرا کنید.
5. جدول نتایج مقدماتی را با نتایج دارای ground truth جایگزین یا به‌عنوان مطالعه اکتشافی حفظ کنید.
6. نام نویسندگان، نقش‌ها، تعارض منافع، حمایت مالی و بیانیه استفاده از ابزارها را مطابق سیاست نشریه مقصد تکمیل کنید.
7. قالب و محدودیت تعداد صفحات را با راهنمای نویسندگان نشریه یا کنفرانس مقصد تطبیق دهید.

## تمامیت علمی

ادعاهای تجربی مقاله باید از اجرای واقعی آزمایش‌ها حاصل شوند. متن، ارجاعات و داده‌ها پیش از ارسال باید توسط نویسندگان انسانی بررسی شوند و استفاده از ابزارهای زبانی نیز مطابق مقررات دانشگاه و ناشر افشا شود.
