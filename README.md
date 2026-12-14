# BGP Hijack + RPKI/ROV Lab

لاب عملی دانشگاهی برای شبیه‌سازی **BGP Subprefix Hijacking** و دفاع با **RPKI / ROA / ROV**.

مخزن: [github.com/alirewzaah/bgp-rpki-lab](https://github.com/alirewzaah/bgp-rpki-lab)

---

## این پروژه چه چیزی را نشان می‌دهد؟

1. **وضعیت عادی (Baseline)**  
   Origin با `AS65010` بازه `203.0.113.0/24` را اعلام می‌کند. کلاینت صفحه واقعی را می‌بیند.

2. **حمله (Hijack)**  
   مهاجم با `AS65020` بازه دقیق‌تر `203.0.113.0/25` را اعلام می‌کند. به‌خاطر Longest Prefix Match ترافیک به سایت جعلی می‌رود.

3. **دفاع (ROV)**  
   با مجوز ROA و فعال‌سازی ROV، مسیر Invalid رد می‌شود و ترافیک به Origin برمی‌گردد.

> نکته مهم: اینجا سرور هک نمی‌شود؛ فقط **مسیر رسیدن به همان IP** عوض می‌شود.

---

## پیش‌نیازها (ویندوز)

| مورد | توضیح |
|---|---|
| Windows 10/11 | با پشتیبانی WSL2 |
| WSL2 + Ubuntu | برای اجرای Docker |
| Docker Desktop | موتور کانتینر؛ WSL Integration روشن باشد |
| RAM پیشنهادی | حداقل ۸GB آزاد برای ایمیج‌ها و روترها |

### نصب سریع محیط

**۱) WSL2**

در PowerShell به‌صورت Administrator:

```powershell
wsl --install
```

سیستم را Restart کنید. بعد Ubuntu را باز کنید و کاربر بسازید.

```powershell
wsl -l -v
```

نسخه باید `2` باشد.

**۲) Docker Desktop**

1. از سایت رسمی Docker Desktop را نصب کنید.
2. Settings → General → **Use the WSL 2 based engine**
3. Settings → Resources → WSL Integration → Ubuntu را Enable کنید.
4. Docker را Restart کنید.

چک:

```bash
docker version
docker compose version
```

---

## روش پیشنهادی اجرا: Docker Compose

روی ویندوز + Docker Desktop، مسیر پایدار این پروژه **Docker Compose** است  
(ایده لاب مثل Containerlab است؛ orchestration با Compose انجام شده).

### ۱) کلون کردن

```bash
git clone https://github.com/alirewzaah/bgp-rpki-lab.git
cd bgp-rpki-lab
```

### ۲) بالا آوردن لاب

```bash
docker compose up -d
```

بار اول ایمیج‌ها دانلود می‌شوند و ممکن است چند دقیقه طول بکشد.

### ۳) وضعیت سرویس‌ها

```bash
docker compose ps
```

باید کانتینرهایی شبیه این‌ها Up باشند:

- `clab-bgp-rpki-origin`
- `clab-bgp-rpki-hijacker`
- `clab-bgp-rpki-transit`
- `clab-bgp-rpki-validator`
- `clab-bgp-rpki-routinator`
- `clab-bgp-rpki-origin-web`
- `clab-bgp-rpki-decoy-web`
- `clab-bgp-rpki-client`
- `clab-bgp-rpki-demo-ui`

### ۴) مشاهده داشبورد زنده

مرورگر:

**http://127.0.0.1:8088**

در این صفحه:

- اسلایدهای آموزشی
- نقشه توپولوژی
- کنسول زنده با ۴ دکمه کنترل آزمایش
- جدول BGP / RPKI و خروجی `vtysh`

### ۵) خاموش کردن

```bash
docker compose down
```

برای پاک کردن کامل‌تر:

```bash
docker compose down -v
```

---

## مشاهده ارائه بدون Docker

اگر فقط می‌خواهید اسلایدها را ببینید (بدون دکمه‌های زنده):

```text
Practical-Presentation.html
```

یا:

```text
demo-ui/index.html
```

> دکمه‌های Hijack/ROV فقط وقتی کار می‌کنند که `demo-ui` از طریق Compose روی پورت `8088` بالا باشد.

---

## سه مرحله دمو

### از داشبورد (ساده‌تر)

1. **Baseline · Hijack OFF**
2. **Announce /25 · Hijack ON**
3. **Enable ROV · Filter Invalid**

زیر هر دکمه، فرمان تقریبی `vtysh` نمایش داده می‌شود. بعد از اجرا، تب **vtysh Output** خروجی واقعی را نشان می‌دهد.

### از ترمینال

```bash
# وضعیت فعلی
docker exec clab-bgp-rpki-client curl -s http://203.0.113.10
docker exec clab-bgp-rpki-validator vtysh -c "show bgp ipv4 unicast"
```

اسکریپت‌های آماده:

```bash
bash scripts/hijack-off.sh
bash scripts/hijack-on.sh
bash scripts/rov-on.sh
bash scripts/rov-off.sh
bash scripts/status.sh
bash scripts/demo.sh
```

---

## توپولوژی آزمایش

```text
Origin-web (203.0.113.10)          Decoy-web (همان IP جعلی)
        |                                   |
Origin AS65010  ----  Transit AS65000  ----  Hijacker AS65020
   اعلان /24 مجاز            |               اعلان /25 جعلی
                             |
                      Validator AS65001 ---- Routinator (ROA)
                             |
                           Client
```

| نقش | ASN / سرویس | کار |
|---|---|---|
| Origin | AS65010 · FRR | اعلام مجاز `203.0.113.0/24` |
| Origin-web | nginx | سایت واقعی |
| Hijacker | AS65020 · FRR | اعلام غیرمجاز `203.0.113.0/25` |
| Decoy-web | nginx | سایت جعلی با همان IP مقصد |
| Transit | AS65000 · FRR | پخش مسیر BGP |
| Validator | AS65001 · FRR | مشاهده مسیر + اعمال ROV |
| Routinator | RPKI | نگه داشتن ROA و ارائه از RTR |
| Client | Alpine + curl | درخواست به `203.0.113.10` |
| demo-ui | Python dashboard | ارائه + کنترل زنده |

### مجوز ROA در لاب

- ASN مجاز: `65010`
- Prefix: `203.0.113.0/24`
- maxLength: `24`

بنابراین اعلام `/25` از `AS65020` می‌شود **Invalid**.

---

## ساختار پوشه‌ها

```text
bgp-rpki-lab/
├── docker-compose.yml          # اجرای پایدار روی Docker Desktop
├── topology.clab.yml           # نسخه Containerlab (ایده اولیه)
├── Practical-Presentation.html # ارائه کامل
├── demo-ui/                    # داشبورد زنده (پورت 8088)
│   ├── app.py
│   ├── index.html
│   └── Dockerfile
├── configs/                    # تنظیمات FRR / Routinator / وب
├── scripts/                    # اسکریپت‌های دمو و کنترل
├── ARAEH-AMALI.md              # متن حرف زدن سر کلاس
├── GOZARESH-KAR.md             # گزارش کار
├── INSTALL-FA.md               # نصب محیط (مسیر Containerlab)
└── README-FA.md                # خلاصه فارسی قدیمی‌تر
```

---

## مسیر جایگزین: Containerlab

اگر روی لینوکس بومی لینک‌های Containerlab پایدار کار می‌کند:

```bash
bash -c "$(curl -sL https://get.containerlab.dev)"
containerlab version

chmod +x scripts/*.sh
sudo containerlab deploy -t topology.clab.yml
bash scripts/demo.sh

sudo containerlab destroy -t topology.clab.yml
```

روی بعضی نصب‌های Windows/Docker Desktop، ساخت لینک بین کانتینرها در Containerlab مشکل دارد؛ به همین دلیل نسخه Compose این مخزن مسیر اصلی اجراست. روح آزمایش (چند AS با FRR + Routinator) یکی است.

فایل `topology.clab.yml` شامل:

- `name` — نام لاب
- `nodes` — روترها و سرویس‌ها (ایمیج، binds، exec)
- `links` — اتصال بین دستگاه‌ها

---

## عیب‌یابی سریع

| مشکل | کار پیشنهادی |
|---|---|
| `docker version` کار نمی‌کند | Docker Desktop را باز کنید؛ WSL Integration را چک کنید |
| پورت 8088 باز نیست | `docker compose up -d --build demo-ui` |
| دکمه‌های UI خطا می‌دهند | بقیه کانتینرها را با `docker compose ps` چک کنید |
| curl جواب نمی‌دهد | چند ثانیه صبر کنید تا BGP همگرا شود؛ بعد `scripts/status.sh` |
| ایمیج‌ها دانلود نمی‌شوند | اینترنت/DNS و پروکسی را بررسی کنید |
| مسیر فارسی در WSL اذیت می‌کند | پروژه را در یک پوشه با مسیر انگلیسی کلون کنید |

---

## مفاهیم کوتاه

- **AS** — شبکه مستقل با شماره مخصوص
- **BGP** — پروتکل اعلام مسیر بین ASها
- **RPKI** — سامانه مجوز مسیر
- **ROA** — خودِ مجوز (چه AS، چه Prefix، تا چه maxLength)
- **ROV** — بررسی آن مجوز روی روتر و رد مسیر Invalid

---

## اسناد کمکی برای ارائه

- `ARAEH-AMALI.md` — سناریوی حرف زدن ۸–۱۲ دقیقه‌ای
- `GOZARESH-KAR.md` — گزارش کار و تصمیم‌های فنی
- `Practical-Presentation.html` / `http://127.0.0.1:8088` — اسلاید + دمو زنده

---

## مجوز استفاده

برای ارائه و آموزش دانشگاهی آماده شده است. بازه‌های آدرس (`203.0.113.0/24`, `192.0.2.0/24`, ASNهای خصوصی) از فضاهای مستندسازی/خصوصی هستند و برای اینترنت واقعی نیستند.
