# arfix

**Version:** `1.1.0`

**المسؤول عن المشروع:** MOHAMED SAYED AHMED
**بريد التواصل:** ghost.bmg2011@gmail.com


**بيصلح ظهور النص العربي المكسور في التيرمنال — مبني خصيصًا لـ Termux وأي توزيعة لينكس مبنية على Debian.**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.7%2B-blue.svg)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/platform-Termux%20%7C%20Debian--based%20Linux-lightgrey.svg)](#المنصات-المدعومة)

---

## المشكلة

Termux والكتير من بيئات التيرمنال البسيطة في لينكس مش بتنفّذ حاجتين ضروريتين عشان العربي (وأي لغة RTL تانية) تظهر صح:

1. **Contextual shaping (تشكيل الحروف حسب السياق)** — الحرف العربي بيغيّر شكله حسب مكانه في الكلمة (منفصل، أول الكلمة، وسط الكلمة، آخرها). التيرمنال اللي مش بيعمل shaping بيطبع كل حرف بشكله المنفصل، مقطوع عن جيرانه.
2. **Bidirectional (BiDi) reordering (ترتيب اتجاه الكتابة)** — العربي بيتقرا من اليمين للشمال، لكن النص نفسه متخزن في الذاكرة من الشمال لليمين (الترتيب المنطقي). التيرمنال اللي مش بيطبّق خوارزمية Unicode BiDi بيطبع الحروف بترتيب بصري غلط.

النتيجة: نص المفروض يتقرا ككلمة متصلة بيطلع حروف مقطوعة ومعكوسة — مش مفهوم وشكله مكسور بصريًا.

المشكلة دي مش في الخط، وتركيب خط "أحسن" مش هيحلها. التيرمنال نفسه محتاج دعم shaping/BiDi ومش موجود عنده أصلاً. Termux تحديدًا شغال على Bionic libc بتاعة أندرويد مش glibc، وناقصها بنية الـ locale ومسار الـ rendering اللي تيرمنالات لينكس العادية بتعتمد عليه في الموضوع ده.

## الحل

`arfix` بيعمل الـ shaping والـ BiDi reordering **في السوفتوير، قبل ما يطبع**، فالتيرمنال مش محتاج يعملهم خالص. لما النص يوصل للتيرمنال، يكون بالفعل بالشكل الصح، متصل، ومرتب بصريًا — والتيرمنال بس بيطبعه زي أي نص عادي.

ده بيشتغل مع **أي خط عادي** فيه رموز يونيكود عربي. مش محتاج خط خاص، ولا إعدادات locale في النظام، ولا تغيير الـ terminal emulator.

### الاعتماديات والتوافقية

تعتمد الأداة على اعتماديتي بايثون أساسيتين:
- `arabic-reshaper` لتشكيل الحروف العربية حسب السياق.
- `python-bidi==0.4.2` لمعالجة النصوص الثنائية الاتجاه (BiDi).

## المميزات

- **`arfix`** — يصلح النص العربي مباشرة، من argument، أو pipe، أو ملف
- **`smartcat`** — يشغّل أي أمر ويصلح الـ output بتاعه لحظيًا، سطر بسطر، أول ما يطلع
- **Optional shell helpers** — توفر دوال اختيارية (`arfix_cat`، `arfix_grep`، `arfix_head`، `arfix_tail`) يمكن تحميلها يدويًا عند الحاجة (عبر `source scripts/arfix-shell-hook.sh` من مجلد المشروع) دون أن تستبدل أوامر النظام تلقائيًا
- **النص غير العربي مش بيتلمس خالص** — السطور اللي مفيهاش حروف عربي بتعدي من غير أي تغيير، فمفيش حاجة تانية في شغلك هتتبوظ
- **من غير أي اعتماديات (dependencies) أصلية** — بايثون خالص، بيتركب فورًا على Termux وأي توزيعة مبنية على Debian
- **حزم `.deb` مخصصة** لـ Termux وأنظمة Debian-based، متبنية من نفس السورس
- **إزالة كاملة وأوتوماتيكية بالكامل** — أمر واحد بيمسح كل حاجة اتركبت

## المنصات المدعومة

`arfix` متبني ومتعبأ (packaged) خصيصًا لـ:

- **Termux** (أندرويد) — الهدف الأساسي اللي المشروع اتعمل عشانه
- **أي توزيعة لينكس مبنية على Debian** — Debian، Ubuntu، Linux Mint، Kali Linux، Pop!_OS، Raspberry Pi OS، MX Linux، elementary OS، Zorin OS، وأي توزيعة تانية مبنية على نظام حزم `dpkg`/`apt`

الاتنين بياخدوا حزم `.deb` مخصصة ومتكاملة (شوف [التثبيت](#التثبيت)). الأداة الأساسية مكتوبة ببايثون، وتعتمد على مكتبتين (`arabic-reshaper` و`python-bidi==0.4.2`)، وبتدعم Python 3.7+ — بما فيها التوزيعات اللي مش مبنية على Debian — رغم إن دي مش الهدف الأساسي للتعبئة (packaging).

## التثبيت

### الطريقة 1 — حزم .deb الجاهزة

تتوفر حزم جاهزة للتثبيت داخل مجلد `packages/`:

- [arfix-debian.deb](packages/arfix-debian.deb) — لأنظمة Debian والتوزيعات المبنية عليها.
- [arfix-termux.deb](packages/arfix-termux.deb) — تطبيق Termux على Android.

على Debian والتوزيعات المبنية عليه:

```bash
sudo apt install ./packages/arfix-debian.deb
```

على Termux:

```bash
dpkg -i ./packages/arfix-termux.deb
```

### الطريقة 2 — سكربت التركيب

يتطلب سكربت التركيب بيئة افتراضية بايثون مفعّلة:

```bash
git clone https://github.com/MRX7014/arfix.git
cd arfix
python -m venv .venv
source .venv/bin/activate
bash scripts/install.sh
```

### الطريقة 3 — التثبيت باستخدام pip داخل بيئة افتراضية

```bash
git clone https://github.com/MRX7014/arfix.git
cd arfix
python -m venv .venv
source .venv/bin/activate
pip install .
```

مفيدة لو انت على نظام مش مبني على Debian (زي Arch أو Fedora) وعايز بس أوامر `arfix`/`smartcat` من غير تعبئة `.deb`.

## الاستخدام

### سطر الأوامر

```bash
arfix "some arabic text here"          # يصلح ويطبع النص مباشرة
echo "some arabic text here" | arfix   # يصلح نص جاي من أمر تاني عن طريق pipe
cat notes.txt | arfix                  # يصلح نص جاي من ملف
arfix -f notes.txt                     # يصلح ويطبع محتوى ملف مباشرة
arfix -h                               # يعرض شرح كامل للاستخدام
arfix -u                               # يشيل arfix بالكامل وأوتوماتيكي
```

### `smartcat` — تشغيل تلقائي لأي أمر

بيشغل أمر ويصلح العربي في الـ output بتاعه لحظيًا، سطر بسطر أول ما يطلع:

```bash
smartcat cat notes.txt
smartcat ./my_script.sh
smartcat ping example.com
```

### دوال الشل الاختيارية (Shell Helpers)

توفر الأداة دوال شل اختيارية (`arfix_cat`، `arfix_grep`، `arfix_head`، `arfix_tail`) يمكن تحميلها يدويًا عند الحاجة (عبر تنفيذ `source scripts/arfix-shell-hook.sh` من مجلد المشروع) دون أن تستبدل أوامر النظام تلقائيًا.

### كمكتبة بايثون

```python
from arfix import fix

print(fix("some arabic text here"))
```

`fix()` بتعالج النص سطر بسطر، ففواصل الأسطر الموجودة بتتحفظ والسطور اللي مفيهاش عربي بترجع زي ما هي من غير تغيير.

## الإزالة (Uninstalling)

```bash
arfix -u
```

يعتمد سلوك الإزالة على طريقة التثبيت:

1. في حالة التثبيت المحلي أو داخل بيئة افتراضية (venv)، يتم إلغاء تثبيت حزمة البايثون وإزالة كتلة الـ legacy من `~/.bashrc` فقط عند وجود علامتي البداية والنهاية.
2. في حالة التثبيت عبر حزم Debian أو Termux (`.deb`), تتم الإزالة عبر مدير الحزم (`sudo dpkg -r arfix` أو `dpkg -r arfix`).

## هيكل المشروع

```
arfix/
├── arfix/
│   ├── __init__.py              # إعادة تصدير للـ public API (fix, main, إلخ)
│   ├── core.py                  # منطق اكتشاف العربي، الـ shaping، والـ BiDi
│   ├── cli.py                   # أوامر `arfix` / `smartcat` في سطر الأوامر
│   └── uninstall.py             # منطق الإزالة لـ `arfix -u` حسب نوع التثبيت
├── scripts/
│   ├── install.sh                # سكربت التركيب بأمر واحد
│   └── arfix-shell-hook.sh       # تعريفات دوال الشل الاختيارية
├── packaging/
│   ├── build-deb.sh             # بيبني نسختي الـ .deb من السورس
│   ├── deb-termux/DEBIAN/       # control / postinst / postrm لنسخة Termux
│   └── deb-debian/DEBIAN/       # control / postinst / postrm لنسخة Debian-based
├── pyproject.toml               # بيانات الحزمة ونقاط الدخول
├── LICENSE
└── README.md
```

### تنظيم الكود

حزمة `arfix` مقسّمة حسب المسؤولية بدل ما تكون كلها في ملف واحد:

- **`core.py`** مالوش أي علاقة بالـ CLI أو التركيب — ده الجزء القابل لإعادة الاستخدام كمكتبة (`fix`, `fix_line`, `has_arabic`)، آمن تعمله import لوحده.
- **`cli.py`** مسؤول عن الـ argument parsing وأوامر `arfix`/`smartcat`، وبياخد من `core.py`.
- **`uninstall.py`** مسؤول عن تنظيف `.bashrc`، وحذف حزمة pip، ومنطق حذف الـ `.deb` بتاع `arfix -u`، منفصل عن الـ argument parsing.
- **`__init__.py`** بس بيعيد تصدير الـ public API، فـ `from arfix import fix` ونقاط الدخول في `pyproject.toml` (`arfix:main`, `arfix:run_wrapped`) فاضلة شغالة زي ما هي.


```text
arfix/
├── arfix/                 # الحزمة الأساسية
│   ├── __init__.py        # الواجهة العامة للحزمة
│   ├── cli.py             # واجهة سطر الأوامر
│   ├── core.py            # المنطق الأساسي لإصلاح العربية
│   └── uninstall.py       # منطق إزالة الأداة
├── assets/
│   └── banner.jpg         # صورة المشروع
├── packaging/
│   └── build-deb.sh       # سكربت بناء حزم Debian
├── packages/
│   ├── arfix-debian.deb   # حزمة Debian
│   └── arfix-termux.deb   # حزمة Termux
├── scripts/
│   ├── arfix-shell-hook.sh
│   └── install.sh         # سكربت التثبيت
├── tests/
│   ├── test_cli.py
│   ├── test_core.py
│   └── test_uninstall.py
├── CHANGELOG.md           # سجل التغييرات
├── LICENSE                # الرخصة
├── README.md              # التوثيق الإنجليزي
├── README-AR.md           # التوثيق العربي
└── pyproject.toml         # إعدادات المشروع
```

## طريقة عمل الأداة

1. **الاكتشاف (Detection)** — كل سطر بيتفحص عشان يلاقي حروف من نطاقات يونيكود العربي (العربي، الملحق العربي، العربي الموسّع-A، أشكال العرض العربية). السطور اللي مفيهاش حروف عربي بترجع زي ما هي.
2. **الـ Shaping** — للسطور اللي فيها عربي، `arabic_reshaper.reshape()` بيحوّل كل حرف لشكله الصح حسب السياق (منفصل، أول الكلمة، وسطها، أو آخرها) ويوصلهم ببعض.
3. **ترتيب الـ BiDi** — السطر بعد الـ shaping بيتقسم لأجزاء (runs) من نص عربي-أو-محايد مقابل نص لاتيني/أرقام/رموز. ترتيب الأجزاء بيتعكس عشان العرض البصري من اليمين لليسار، وترتيب الحروف جوه كل جزء عربي بيتعكس هو كمان (لأن الحروف بعد الـ shaping لسه متخزنة بالترتيب المنطقي/ترتيب الكتابة). ده بيغطي حالة الاستخدام الشائعة في output التيرمنال من غير ما يطبّق خوارزمية Unicode Bidirectional الكاملة.

## القيود

- بيغطي النص اللي بيتطبع سطر بسطر (`cat`، `echo`، output السكربتات، إلخ). مش بيصلح — ومينفعش يصلح — البرامج التفاعلية اللي بترسم الشاشة بالكامل (`vim`، `nano`، `htop`) لأنها بترسم على الشاشة مباشرة مش بتطبع سطور.
- حزم `.deb` متبنية خصيصًا لـ Termux وأنظمة Debian-based (`dpkg`/`apt`). مش هتشتغل على Arch Linux (`pacman`)، أو Fedora/RHEL (`rpm`)، أو أي توزيعة تانية مش مبنية على Debian — استخدم طريقة `pip` بدل كده عليهم.
- تطبيق الـ BiDi بيغطي الحالة الشائعة (نص عربي، ممكن يكون فيه لاتيني أو أرقام مخلوطة معاه) مش خوارزمية Unicode Bidirectional الكاملة. ده بيغطي كل تقريبًا استخدامات التيرمنال الواقعية لكنه مش محرك BiDi عام لمستندات معقدة متعددة اللغات.

## الرخصة (License)

MIT — شوف [LICENSE](LICENSE).
