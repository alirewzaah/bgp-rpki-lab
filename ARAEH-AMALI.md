# متن ارائه‌ی عملی (حدود ۸–۱۲ دقیقه)

ابزار: **Containerlab + FRR + Routinator**  
موضوع: آیا RPKI می‌تواند جلوی BGP Hijacking را بگیرد؟

قبل از کلاس لاب را بالا بیاور و یک بار `bash scripts/demo.sh` را تمرین کن.

---

## روی تخته / اسلاید اول (۳۰ ثانیه)

این را بکش:

```
AS65010 Origin (/24 درست)
        \
         AS65000 Transit (بدون فیلتر)
        / \
AS65020 Hijacker (/25 جعلی)   AS65001 Validator + Client
                                   |
                              Routinator (ROA)
```

بگو:

> اینترنت با BGP مسیرها را بین ASها رد و بدل می‌کند. BGP در حالت پایه ثابت نمی‌کند صاحب Prefix کیست. ما یک حمله Subprefix Hijack را شبیه‌سازی می‌کنیم، بعد ROV را روشن می‌کنیم و می‌بینیم چه می‌شود.

---

## مرحله ۱ — وضعیت سالم (۲ دقیقه)

دستور:

```bash
bash scripts/hijack-off.sh
bash scripts/rov-off.sh
bash scripts/status.sh
```

یا دستی:

```bash
docker exec clab-bgp-rpki-client curl -s http://203.0.113.10
docker exec clab-bgp-rpki-validator vtysh -c "show bgp ipv4 unicast"
```

چی بگی:

> Origin با AS65010 بازه `203.0.113.0/24` را اعلان کرده. کلاینت درخواست HTTP می‌زند و صفحه‌ی **Welcome to Origin Server** را می‌بیند. یعنی مسیر درست است.

---

## مرحله ۲ — حمله بدون RPKI (۳ دقیقه)

دستور:

```bash
bash scripts/hijack-on.sh
sleep 3
bash scripts/status.sh
```

چی بگی:

> مهاجم همان IP را نمی‌دزدد با هک سرور؛ فقط یک Prefix دقیق‌تر اعلان می‌کند: `203.0.113.0/25`.  
> روترها Longest Prefix Match دارند؛ برای آدرس `203.0.113.10` مسیر `/25` برنده‌تر از `/24` است.  
> الان همان `curl` صفحه‌ی قرمز **You've been hijacked** را نشان می‌دهد.  
> این همان الگوی معروف Subprefix Hijack است؛ شبیه ایده‌ی رخداد YouTube ۲۰۰۸.

روی خروجی `show bgp` اشاره کن که هم `/24` و هم `/25` دیده می‌شود.

---

## مرحله ۳ — روشن کردن RPKI/ROV (۳ دقیقه)

دستور:

```bash
bash scripts/rov-on.sh
sleep 3
bash scripts/status.sh
```

اختیاری برای نشان دادن ROA:

```bash
docker exec clab-bgp-rpki-validator vtysh -c "show rpki prefix-table"
```

چی بگی:

> در RPKI، صاحب Prefix یک ROA امضا می‌کند: فقط AS65010 حق دارد `203.0.113.0/24` را اعلان کند و `maxLength=24` است.  
> پس اعلان `/25` از AS65020 می‌شود **Invalid**.  
> وقتی ROV را روی Validator و Transit روشن می‌کنیم، مسیر Invalid رد می‌شود.  
> دوباره `curl` می‌زنیم؛ ترافیک به Origin برمی‌گردد.

تأکید کن:

> خود ROA کافی نیست؛ باید شبکه‌های دریافت‌کننده ROV را اعمال کنند و Invalid را drop کنند.  
> اگر فقط کلاینت ROV داشته باشد ولی Transit نداشته باشد، ممکن است هنوز ترافیک در مسیر میانی منحرف شود.  
> RFC 6480 معماری RPKI است و RFC 6811 منطق اعتبارسنجی مبدأ را می‌گوید.

---

## مرحله ۴ — محدودیت‌ها (۲ دقیقه) — مهم برای نمره

حتماً بگو:

1. **ROV فقط Origin را چک می‌کند**؛ جعل کامل AS_PATH میانی را کامل پوشش نمی‌دهد (آن بحث BGPsec است).
2. اگر فقط ما ROV داشته باشیم ولی ترانزیت‌های دیگر نداشته باشند، ممکن است بخش دیگری از اینترنت هنوز آسیب ببیند.
3. **Route Leak** لزوماً با RPKI حل نمی‌شود؛ مبدأ می‌تواند درست باشد ولی سیاست انتشار اشتباه باشد.
4. اگر `maxLength` شل باشد، مهاجم می‌تواند subprefix به‌ظاهر Valid بسازد.

جمله‌ی جمع‌بندی:

> پس جواب کوتاه این است: RPKI/ROV می‌تواند جلوی بسیاری از Origin Hijack و Subprefix Hijackها را بگیرد، ولی درمان کامل همه‌ی حملات مسیریابی نیست و به استقرار واقعی شبکه‌ها وابسته است.

---

## اگر دمو زنده خراب شد (Backup)

از قبل ۳ اسکرین‌شات بگیر:

1. curl = Origin
2. بعد از حمله = Hijacked + جدول BGP با `/25`
3. بعد از ROV = برگشت به Origin + Invalid/حذف `/25`

همان‌ها را نشان بده و همان متن را بگو.

---

## دستورات مفید روز ارائه

```bash
# بالا آوردن
sudo containerlab deploy -t topology.clab.yml

# دمو تعاملی
bash scripts/demo.sh

# وضعیت
bash scripts/status.sh

# خاموش
sudo containerlab destroy -t topology.clab.yml
```
