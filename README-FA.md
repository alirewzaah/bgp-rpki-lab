# لاب عملی BGP Hijacking + RPKI

ابزار انتخاب‌شده: **Containerlab** (پیشنهاد استاد: Containerlab یا GNS3)

## این لاب چه چیزی را نشان می‌دهد؟

1. بدون ROV: مهاجم با اعلان `/25` ترافیک را می‌دزدد.
2. با ROV: مسیر Invalid رد می‌شود و ترافیک به Origin برمی‌گردد.
3. محدودیت‌ها: ROV همه‌چیز را حل نمی‌کند.

## فایل‌های مهم

| فایل | کاربرد |
|---|---|
| `INSTALL-FA.md` | نصب WSL + Docker + Containerlab |
| `ARAEH-AMALI.md` | متن حرف زدن سر کلاس |
| `topology.clab.yml` | توپولوژی لاب |
| `scripts/demo.sh` | اجرای مرحله‌به‌مرحله دمو |
| `scripts/status.sh` | نمایش جدول BGP + نتیجه curl |

## اجرای سریع (بعد از نصب)

```bash
cd "/mnt/c/Users/a.hosseini/Downloads/ارئه دانشگاه/bgp-rpki-lab"
chmod +x scripts/*.sh
sudo containerlab deploy -t topology.clab.yml
bash scripts/demo.sh
```
