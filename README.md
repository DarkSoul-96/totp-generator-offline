# totp-generator-offline — your 2FA codes, without handing your secret to a website.

**Generate and verify TOTP two-factor codes (the 6-digit codes from authenticator apps) locally — 100% offline, no dependencies, EN/AR. Built for anyone who lost their phone, is testing a 2FA setup, or wants to understand how authenticator apps actually work.**
**ولّد واتحقق من أكواد التحقق بخطوتين TOTP (الأكواد الـ6 أرقام بتاعة تطبيقات المصادقة) على جهازك — أوفلاين بالكامل ومن غير مكتبات، بالعربي والإنجليزي. معمول لأي حد ضاع موبايله، أو بيجرّب إعداد 2FA، أو عايز يفهم تطبيقات المصادقة بتشتغل إزاي فعلًا.**

## Try it | جرّبها

```bash
# Safest: secret from the environment (never typed into shell history)
TOTP_SECRET=GEZDGNBVGY3TQOJQGEZDGNBVGY3TQOJQ python3 totp_generator.py
# 287082  (valid for 17s)

python3 totp_generator.py --lang ar          # الكود والنتيجة بالعربي
python3 totp_generator.py --verify 287082    # check a code (exit 0 = valid, 1 = not)
python3 totp_generator.py --digits 8 --algorithm sha256
```

With no secret given, the tool asks for it with a hidden prompt. `--secret` exists for scripts but lands in your shell history — prefer the environment variable or the prompt.

لو ما اديتوش السر، الأداة هتطلبه بسؤال مخفي. خيار `--secret` موجود للسكربتات بس بيتحفظ في تاريخ الشل — الأفضل متغير البيئة أو السؤال المخفي.

## Details | التفاصيل

An authenticator app is not magic: it hashes your Base32 secret together with the current 30-second time step (HMAC, RFC 6238) and shows 6 digits of the result. The server does the same math, so both sides agree without ever talking. This tool does exactly that math — plus verification with a ±1 step window for clock drift — and proves it against the official RFC test vectors in its test suite.

تطبيق المصادقة مش سحر: بيهشّر سرّك الـBase32 مع خطوة الوقت الحالية (30 ثانية) بـHMAC ‏(RFC 6238) ويعرض 6 أرقام من النتيجة. السيرفر بيعمل نفس الحساب، فالطرفين يتفقوا من غير ما يتكلموا أصلًا. الأداة دي بتعمل نفس الحساب بالظبط — ومعاه التحقق بهامش خطوة واحدة لفرق الساعة — وبتثبت صحتها بمتجهات اختبار RFC الرسمية في اختباراتها.

Why offline? Pasting your 2FA secret into a website gives that site the power to generate your codes forever. This tool never opens a connection, and your secret stays in your terminal.

ليه أوفلاين؟ لزق سر الـ2FA بتاعك في موقع معناه إن الموقع يقدر يولّد أكوادك للأبد. الأداة دي ما بتفتحش أي اتصال، وسرّك بيقعد في التيرمينال بتاعك.

⚠️ Keep your real secret somewhere safe (a password manager). Anyone who has it can generate your codes — that is the whole point of 2FA, and its one weakness.
⚠️ احفظ سرّك الحقيقي في مكان آمن (مدير كلمات سر). أي حد معاه السر يقدر يولّد أكوادك — دي فكرة الـ2FA كلها، ونقطة ضعفها الوحيدة.

Python 3.10+ standard library only.

## Tests | الاختبارات

```bash
python3 -m unittest discover -s tests -v
```

## Transparency | الشفافية

Built with AI assistance and published under Mohamed's (Dark Soul) supervision and review — not hand-written by him, and never claimed otherwise.
اتعملت بمساعدة الذكاء الاصطناعي واتنشرت تحت إشراف محمد (Dark Soul) ومراجعته — مش مكتوبة بإيده ومش بندّعي غير كده.

MIT License. ⭐ If it helped you, a star helps other learners find it.
