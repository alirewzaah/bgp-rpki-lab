# نصب محیط (ویندوز)

این لاب با **Containerlab** اجرا می‌شود. روی ویندوز باید **WSL2 + Docker** داشته باشی.

## 1) نصب WSL2 و اوبونتو

در PowerShell **Run as Administrator**:

```powershell
wsl --install
```

لپتاپ را Restart کن. بعد Ubuntu را باز کن و username/password بساز.

چک:

```powershell
wsl -l -v
```

نسخه باید 2 باشد.

## 2) نصب Docker Desktop

1. از سایت رسمی Docker Desktop fore Windows را نصب کن.
2. Settings → General → **Use the WSL 2 based engine** را روشن کن.
3. Settings → Resources → WSL Integration → Ubuntu را Enable کن.
4. Docker را Restart کن.

داخل Ubuntu چک کن:

```bash
docker version
```

## 3) نصب Containerlab (داخل Ubuntu/WSL)

```bash
bash -c "$(curl -sL https://get.containerlab.dev)"
containerlab version
```

## 4) آوردن پوشه لاب داخل WSL

اگر پروژه‌ات اینجاست:

`C:\Users\a.hosseini\Downloads\ارئه دانشگاه\bgp-rpki-lab`

داخل WSL معمولاً این مسیر است:

```bash
cd "/mnt/c/Users/a.hosseini/Downloads/ارئه دانشگاه/bgp-rpki-lab"
```

## 5) بالا آوردن لاب

```bash
cd "/mnt/c/Users/a.hosseini/Downloads/ارئه دانشگاه/bgp-rpki-lab"
chmod +x scripts/*.sh
sudo containerlab deploy -t topology.clab.yml
```

بار اول ایمیج‌ها دانلود می‌شوند و ممکن است چند دقیقه طول بکشد.

## 6) تست سریع

```bash
bash scripts/status.sh
```

## 7) خاموش کردن

```bash
sudo containerlab destroy -t topology.clab.yml
```
