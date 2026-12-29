#!/usr/bin/env python3
"""Builds the 4 topic hub (pillar) pages from tips.html's header/footer. Idempotent.
Run from the repo root:  python3 tools/build_topic_hubs.py

Each hub: an intro written for the topic, "start here" steps, grouped cards (guides, then short videos),
CollectionPage + ItemList + BreadcrumbList JSON-LD. Card titles/images come from the linked pages themselves,
so a hub never drifts from the page it points to.
Video pages that have a matching article are left out on purpose (the article embeds the same video).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from wf_lib import ORG, ORG_REF, WEBSITE_REF, inline_site_css
import html, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://wafferna.com"
UPDATED, UPDATED_AR = "2026-12-12", "12 ديسمبر 2026"
E = lambda s: html.escape(s, quote=True)
LF = chr(10)  # write LF line endings on Windows too (the repo is LF)

HUBS = [
  {
    "slug": "tools", "name": "أدوات التسوق الذكي", "side": "أدوات التسوق الذكي",
    "title": "حاسبات التسوق: الجمارك والضريبة والخصم | Wafferna",
    "h1": "أدوات التسوق الذكي: احسب قبل ما تدفع",
    "desc": "حاسبات مجانية تحسب لك قبل الشراء: الجمارك والضريبة على طلبك الخارجي، ضريبة 15%، الخصم الحقيقي، ومقارنة السعر النهائي بين أمازون وعلي إكسبرس.",
    "cover": "og-customs-calculator", "updated": ("2026-12-29", "29 ديسمبر 2026"),
    "lead": "السعر المكتوب على المنتج نادراً ما يكون اللي تدفعه فعلاً. الشحن وضريبة القيمة المضافة والجمارك ورسوم المعالجة تنضاف في آخر خطوة، والخصم المعلن قد يكون محسوباً من سعر مرفوع. هذي الأدوات تعطيك الرقم الحقيقي قبل ما تضغط «ادفع».",
    "steps": [
      "طلبك من متجر خارج السعودية؟ ابدأ بـ<a href=\"customs-calculator.html\">حاسبة الجمارك والضريبة</a> لتعرف الإجمالي بعد وصوله.",
      "تشوف سعراً بدون ضريبة أو تبي تعرف كم الضريبة داخل سعر شامل؟ استخدم <a href=\"vat-calculator.html\">حاسبة ضريبة 15%</a>.",
      "العرض يقول خصم كبير؟ أدخل السعرين في <a href=\"discount-calculator.html\">حاسبة الخصم الحقيقي</a> بعد إضافة الشحن.",
      "نفس المنتج في أكثر من متجر؟ قارن السعر النهائي في <a href=\"amazon-aliexpress-comparison.html\">مقارنة أمازون وعلي إكسبرس</a>.",
      "كم بتصير فاتورة الكهرباء من يناير 2027؟ اكتب استهلاكك وسعة القاطع في <a href=\"electricity-bill-2027-saudi.html\">حاسبة فاتورة الكهرباء 2027</a>.",
      "تبي تعرف كم تصير فاتورة المويّة من يناير 2027؟ احسبها بالشرائح الجديدة في <a href=\"water-bill-2027-saudi.html\">حاسبة فاتورة المياه 2027</a>.",
      "صارت لك مشكلة مع متجر أو شركة؟ اختر مشكلتك في أداة <a href=\"where-to-complain-saudi.html\">وين أشتكي؟</a> ويطلع لك رقم الجهة ووش تسوي قبل تتصل.",
      "تأخرت رحلتك، أو وقفت سيارتك في الوكالة، أو طفت عندك الكهرباء؟ احسب كم لك: <a href=\"video-flight-delay-compensation.html#calc\">تعويض الرحلة</a>، و<a href=\"replacement-car-agency-saudi.html\">تعويض السيارة</a>، و<a href=\"power-outage-compensation-saudi.html\">تعويض الكهرباء</a>.",
      "عندك متجر أو مدونة؟ <a href=\"vat-calculator-widget.html\">أضف حاسبة الضريبة 15% لموقعك</a> بنسخ سطرين ولصقهم، مجاناً.",
    ],
    "groups": [
      ("الحاسبات", ["customs-calculator", "vat-calculator", "discount-calculator", "amazon-aliexpress-comparison", "vat-calculator-widget"]),
      ("أدوات قبل الشراء وبعده", ["where-to-complain-saudi", "store-trust-check", "running-shoes-size-guide", "aliexpress-tracking-status"]),
      ("فواتير البيت", ["electricity-bill-2027-saudi", "water-bill-2027-saudi"]),
      ("حاسبات التعويض", ["replacement-car-agency-saudi", "video-flight-delay-compensation", "power-outage-compensation-saudi"]),
    ],
    "members": ["vat-calculator", "discount-calculator", "amazon-aliexpress-comparison", "running-shoes-size-guide", "customs-calculator", "vat-calculator-widget", "water-bill-2027-saudi", "electricity-bill-2027-saudi", "where-to-complain-saudi"],
    "faq": [
      ('هل أرقام الحاسبات دقيقة ونهائية؟', 'الحاسبات تعطي تقديراً مبنياً على القواعد المنشورة من هيئة الزكاة والضريبة والجمارك. الرقم الملزم هو ما يظهر في صفحة الدفع لدى المتجر أو في فاتورة شركة الشحن، فاستخدم التقدير للمقارنة قبل الشراء لا كإقرار جمركي.'),
      ('كم نسبة ضريبة القيمة المضافة في السعودية؟', '15% على قيمة الشحنة شاملة الشحن، ويُضاف إليها الرسم الجمركي إن وُجد ورسم المعالجة قبل حساب الضريبة.'),
      ('هل أدفع جمارك على كل طلب من الخارج؟', 'لا. تُعفى الشحنات الشخصية من الرسم الجمركي إذا كانت قيمتها شاملة الشحن أقل من 1000 ريال، لكن ضريبة القيمة المضافة 15% ورسم المعالجة يبقيان مستحقين حتى تحت هذا الحد.'),
      ('هل استخدام الأدوات مجاني؟', 'نعم، كل الحاسبات مجانية وتعمل داخل متصفحك بلا تسجيل، ولا نحفظ الأرقام التي تدخلها.'),
    ],
    "note": "الحاسبات تعطي تقديراً مبنياً على القواعد المنشورة، والرقم النهائي هو ما يظهر في صفحة الدفع أو في فاتورة شركة الشحن.",
  },
  {
    "slug": "customs-shipping", "name": "دليل الجمارك والشحن والاسترجاع", "side": "الجمارك والشحن والاسترجاع",
    "title": "دليل الجمارك والشحن والاسترجاع في السعودية | Wafferna",
    "h1": "دليل الجمارك والشحن والاسترجاع في السعودية",
    "desc": "كل ما يخص طلبك بعد الدفع: الحد المعفى من الجمارك، حساب رسوم الطلب الخارجي، تتبع الشحنة ومعنى حالاتها، وحقك في الإلغاء والاسترجاع عند التأخير أو التلف.",
    "cover": "og-customs-exemption-limit", "updated": ("2026-12-16", "16 ديسمبر 2026"),
    "lead": "بعد الدفع تبدأ مرحلة ثانية: الشحنة تمر بالجمارك، وتتنقل بين شركات الشحن، وقد تتأخر أو توصل تالفة. هذا الدليل يجمع لك ما تحتاجه في كل مرحلة، من حساب الرسوم قبل الطلب إلى حقك في الاسترجاع بعد الاستلام.",
    "steps": [
      "قبل الطلب: اعرف <a href=\"customs-exemption-limit.html\">الحد المعفى من الجمارك</a> (1000 ريال شاملة الشحن) وأن الضريبة تبقى مستحقة حتى تحته.",
      "احسب الإجمالي بـ<a href=\"customs-calculator.html\">حاسبة الجمارك</a> أو بالخطوات في <a href=\"aliexpress-customs-guide.html\">طريقة حساب الجمارك</a>.",
      "غيّرت رأيك بعد الدفع؟ <a href=\"aliexpress-cancel-order.html\">ألغِ الطلب قبل ما يشحنه البائع</a>، لأن الإلغاء ما يصير بعد الشحن.",
      "بعد الشحن: تابع طلبك بـ<a href=\"shipment-tracking.html\">دليل تتبع الشحنات</a>، وترجم أي رسالة غريبة في <a href=\"aliexpress-tracking-status.html\">قاموس حالات التتبع</a>.",
      "عند الاستلام: افتح الطرد قبل إعطاء رمز الاستلام، واعرف مدة الاسترجاع وحقك إذا تأخر الطلب. وإذا وصلك طلب علي إكسبرس تالفاً أو ما وصل، اتبع <a href=\"aliexpress-dispute-refund.html\">دليل فتح النزاع واسترجاع المبلغ</a>.",
      "طلبت من أمازون وما عجبك؟ أغلب المنتجات تنرجع خلال 15 يوماً من الاستلام، واعرف متى تنخصم رسوم الشحن ومتى يرجع مبلغك في <a href=\"amazon-return-policy-saudi.html\">دليل الاسترجاع في أمازون السعودية</a>.",
      "تبي تلغي طلب أمازون؟ الإلغاء مجاني قبل الشحن من صفحة طلباتك، وبعده عندك 3 طرق في <a href=\"amazon-cancel-order-saudi.html\">دليل إلغاء طلب أمازون السعودية</a>.",
      "طلبك من أمازون وتنتظره؟ اعرف <a href=\"amazon-delivery-time-saudi.html\">كم يوم يوصل حسب مدينتك</a> مع برايم وبدونه، ووش تسوي لو عدّى الموعد.",
      "طلبك من علي إكسبرس؟ المنتج اللي يُشحن من مستودع داخل السعودية يوصل خلال 3 أيام وبدون جمارك، ومنتجات Choice خلال 12 يوماً. التفاصيل وكيف تلقى المنتج المحلي في <a href=\"aliexpress-delivery-time-saudi.html\">كم يوم يوصل طلب علي إكسبرس</a>.",
    ],
    "groups": [
      ("الجمارك والرسوم", ["customs-exemption-limit", "aliexpress-customs-guide", "customs-calculator", "aliexpress-real-cost-report"]),
      ("تتبع الشحنة والإلغاء والاسترجاع", ["shipment-tracking", "aliexpress-tracking-status", "aliexpress-cancel-order", "aliexpress-delivery-time-saudi", "amazon-delivery-time-saudi", "amazon-cancel-order-saudi", "amazon-return-policy-saudi", "aliexpress-dispute-refund"]),
      ("فيديوهات: الاستلام والاسترجاع", ["video-1111-hidden-costs", "video-open-parcel-before-code", "video-damaged-product-return", "video-late-order-refund", "video-return-7-days", "video-no-return-sign", "video-price-dropped-after-purchase", "video-customs-1000-limit"]),
      ("فيديوهات: الضمان والاستدعاء في نظام حماية المستهلك", ["video-warranty-2-years", "video-extended-warranty", "video-product-recall"]),
    ],
    "members": ["customs-exemption-limit", "aliexpress-customs-guide", "aliexpress-real-cost-report", "shipment-tracking", "aliexpress-tracking-status", "aliexpress-cancel-order", "aliexpress-delivery-time-saudi", "amazon-delivery-time-saudi", "amazon-cancel-order-saudi", "amazon-return-policy-saudi", "aliexpress-dispute-refund"],
    "faq": [
      ('كم الحد المعفى من الرسوم الجمركية للشحنات الشخصية؟', '1000 ريال شاملة الشحن، حسب توضيح هيئة الزكاة والضريبة والجمارك. القيمة تُحسب مع الشحن لا على سعر المنتج وحده.'),
      ('هل تبقى الضريبة إذا كان طلبي أقل من الحد؟', 'نعم. الإعفاء يخص الرسم الجمركي فقط، وتبقى ضريبة القيمة المضافة 15% ورسم المعالجة البالغ 15 ريالاً على شحنات الأفراد من المتاجر الإلكترونية.'),
      ('كم مدة الاسترجاع بعد استلام الطلب؟', 'يعطيك نظام التجارة الإلكترونية (المادة 13) سبعة أيام من يوم الاستلام لإلغاء الشراء، بشرط ألا تكون استخدمت المنتج، مع استثناءات مثل المنتجات المصنوعة حسب الطلب. وأمازون السعودية تعطي مدة أطول: 15 يوماً لأغلب المنتجات.'),
      ('طلبي تأخر كثيراً، متى يحق لي الإلغاء واسترداد المبلغ؟', 'إذا تأخر الطلب أكثر من 15 يوماً من تاريخ الطلب دون أن تتفق مع المتجر على موعد آخر، يعطيك النظام (المادة 14) حق الإلغاء واسترداد المبلغ.'),
      ('شحنتي متوقفة عند الجمارك، ماذا أفعل؟', 'غالباً تكون بانتظار سداد الرسوم أو استكمال بيانات. ادفع من تطبيق شركة الشحن أو موقعها الرسمي فقط، ولا تدفع عبر رابط وصلك في رسالة نصية.'),
    ],
    "note": "الأنظمة والرسوم قد تتغير. نذكر المصدر الرسمي داخل كل دليل، وإن وجدت معلومة تغيّرت فراسلنا على info@wafferna.com.",
  },
  {
    "slug": "scam-protection", "name": "دليل الحماية من الاحتيال", "side": "الحماية من الاحتيال",
    "title": "الحماية من الاحتيال والخصم الوهمي أونلاين | Wafferna",
    "h1": "الحماية من الاحتيال والخصم الوهمي عند التسوق أونلاين",
    "desc": "اكشف المتجر الوهمي والرابط المزيف ورسائل الشحن الاحتيالية والتقييمات المدفوعة والخصم المضخّم قبل ما تدفع، بأدلة وفيديوهات قصيرة بخطوات عملية.",
    "cover": "fake-stores-cardboard", "updated": ("2026-12-26", "26 ديسمبر 2026"),
    "lead": "أغلب الخسائر في التسوق أونلاين ما تجي من منتج سيئ، بل من متجر غير حقيقي، أو رابط مزيف، أو خصم محسوب من سعر مرفوع. المحتال يعتمد على الاستعجال، فهذا الدليل يعطيك فحوصات قصيرة تسويها في دقائق قبل أي دفع.",
    "steps": [
      "متجر ما تعرفه؟ <a href=\"fake-stores.html\">تحقق منه</a> قبل الدفع، من بياناته الرسمية إلى طرق الدفع اللي يقبلها. أو جاوب على 12 سؤال في <a href=\"store-trust-check.html\">أداة فحص المتجر</a> وتطلع لك النتيجة فوراً.",
      "تطلب من علي إكسبرس أول مرة؟ اعرف مين تتعاقد معه، ووش تغطي حماية المشتري، وكيف تكشف الروابط اللي تقلّد الموقع من <a href=\"aliexpress-trusted-saudi.html\">دليل هل علي اكسبرس موثوق</a>.",
      "أول طلب من تيمو؟ اعرف مين تشتري منه، ومدة التوصيل، والدفع عند الاستلام، ووش ما يرجع لك في الإرجاع من <a href=\"temu-saudi.html\">دليل هل تيمو موثوق في السعودية</a>. ولو بتطلب من ترينديول، اعرف مين البائع ورسوم الدفع عند الاستلام من <a href=\"trendyol-saudi.html\">دليل هل ترينديول موثوق في السعودية</a>. وقبل ما تطلب من شي إن، فرّق موقعها الرسمي عن المقلّد، واعرف وين تكلّم خدمة العملاء بدل أرقام النت، من <a href=\"shein-saudi.html\">دليل هل شي إن موثوق في السعودية</a>.",
      "رسالة فيها رابط وعرض ينتهي اليوم أو رسوم شحن صغيرة؟ لا تضغطها قبل الفحوصات في الفيديوهات تحت.",
      "تقييمات ممتازة بشكل مبالغ فيه؟ اقرأها بالطريقة في <a href=\"fake-reviews.html\">كشف التقييمات المزيفة</a>.",
      "خصم كبير؟ تأكد أنه <a href=\"real-discount.html\">خصم حقيقي</a> بمقارنة السعر قبل العرض.",
    ],
    "groups": [
      ("الأدلة", ["fake-stores", "store-trust-check", "aliexpress-trusted-saudi", "temu-saudi", "trendyol-saudi", "shein-saudi", "fake-reviews", "real-discount"]),
      ("فيديوهات: متجر ورابط ورسالة", ["video-trusted-store", "video-new-store-5-checks", "video-fake-link-check", "video-fake-shipping-sms", "video-fake-complaint-site", "video-fake-cleaning-companies", "video-fake-reviews-amazon"]),
      ("فيديوهات: حيل الأسعار", ["video-free-delivery-apps", "video-price-history", "video-dark-patterns", "video-personalized-pricing", "video-store-tricks", "video-printer-ink-cost"]),
      ("فيديوهات: فخاخ العروض", ["video-buy-2-get-1-free", "video-ad-offer-not-available", "video-influencer-discount-code"]),
    ],
    "members": ["fake-stores", "store-trust-check", "aliexpress-trusted-saudi", "temu-saudi", "trendyol-saudi", "shein-saudi", "fake-reviews", "real-discount"],
    "faq": [
      ('كيف أتأكد أن المتجر الإلكتروني السعودي حقيقي؟', 'تحقق من تسجيله في منصة المركز السعودي للأعمال، وطابق اسمه وبياناته مع ما هو مكتوب في الموقع، وتأكد من وجود عنوان ووسيلة تواصل حقيقية وطريقة دفع موثوقة.'),
      ('وصلتني رسالة تطلب رسوم شحن بسيطة عبر رابط، هل هي احتيال؟', 'هذا من أشهر أساليب الاحتيال في مواسم العروض. لا تدفع من الرابط، وادخل على حساب شركة الشحن أو المتجر بنفسك للتحقق من وجود أي رسوم مستحقة فعلاً.'),
      ('أعطيت رمز التحقق OTP لشخص، ماذا أفعل الآن؟', 'اتصل ببنكك فوراً لإيقاف البطاقة والإبلاغ عن العملية. السرعة هنا هي الفارق، ولا تنتظر لترى إن كان سيُخصم مبلغ.'),
      ('كيف أعرف أن الخصم وهمي؟', 'تابع سعر المنتج قبل العرض بأسبوعين على الأقل وسجّله، ثم قارنه بسعر العرض. الخصم المحسوب من سعر مرفوع قبل الموسم هو أشهر صور الخصم الوهمي.'),
      ('أين أبلّغ عن متجر أو إعلان احتيالي؟', 'يمكنك الإبلاغ عبر تطبيق «بلاغ تجاري» أو الاتصال بـ«بيّنة» على 935. وإذا كان الأمر يخص بطاقتك البنكية فابدأ ببنكك أولاً.'),
    ],
    "note": "لو دفعت لمتجر أو رابط احتيالي: تواصل مع بنكك فوراً لإيقاف البطاقة، ثم بلّغ عن الحساب أو المتجر عبر القنوات الرسمية.",
  },
  {
    "slug": "payment-installments", "name": "دليل الدفع والتقسيط", "side": "الدفع والتقسيط",
    "title": "الدفع الآمن والتقسيط والاشتراكات أونلاين | Wafferna",
    "h1": "الدفع الآمن والتقسيط: قبل ما تضغط «ادفع»",
    "desc": "احمِ بطاقتك عند الشراء أونلاين، واحسب مجموع أقساط تابي وتمارا قبل ما تقسّط، وتجنّب الخصم التلقائي بعد التجربة المجانية، مع فحوصات سريعة قبل الدفع.",
    "cover": "safe-payment", "updated": ("2026-12-26", "26 ديسمبر 2026"),
    "lead": "لحظة الدفع هي آخر فرصة توقف فيها الخطأ: بطاقة تنحفظ في موقع غير آمن، أو قسط صغير ينضاف لأقساط ثانية، أو تجربة مجانية تتحول لاشتراك. هذا الدليل يجمع الفحوصات اللي تسويها في هذي اللحظة.",
    "steps": [
      "قبل إدخال البطاقة: راجع قواعد <a href=\"safe-payment.html\">الدفع الآمن</a>، ولا تعطِ رمز التحقق (OTP) لأي أحد.",
      "تطلب من متجر خارجي؟ قارن الدفع بالريال والدولار مع رسوم بطاقتك في <a href=\"aliexpress-order-payment-saudi.html\">طريقة الطلب من علي اكسبرس</a>.",
      "تفكر تقسّط؟ اجمع أقساطك الحالية والجديدة في <a href=\"tabby-tamara-installments.html\">حاسبة أقساط تابي وتمارا</a>.",
      "تسجّل في تجربة مجانية؟ اتبع خطوات <a href=\"free-trial-auto-charge.html\">تجنّب الخصم التلقائي</a> وسجّل موعد الإلغاء.",
      "قبل التأكيد: راجع <a href=\"shopping-mistakes.html\">أخطاء تخليك تدفع أكثر</a>.",
    ],
    "groups": [
      ("الأدلة", ["safe-payment", "aliexpress-order-payment-saudi", "tabby-tamara-installments", "free-trial-auto-charge", "shopping-mistakes"]),
      ("فيديوهات: قرار الشراء", ["video-big-size-unit-price", "video-oil-change-interval", "video-midyear-break-flights", "video-phone-storage", "video-before-you-pay", "video-24h-rule", "video-impulse-buying"]),
      ("فيديوهات: الراتب والميزانية", ["video-where-salary-went", "video-ramadan-budget"]),
      ("فيديوهات: الخصم من حسابك والاشتراكات", ["video-music-double-pay", "video-app-deleted-still-charging", "video-subscription-rotation", "video-gym-annual-vs-monthly", "video-charged-no-order", "video-amazon-prime-price", "video-bank-card-extra-discount"]),
      ("فيديوهات: رسوم البنك والدفع بالبطاقة", ["video-bank-app-abroad", "video-card-payment-fee", "video-bank-fees-free"]),
    ],
    "members": ["safe-payment", "aliexpress-order-payment-saudi", "tabby-tamara-installments", "free-trial-auto-charge", "shopping-mistakes"],
    "faq": [
      ('هل أحفظ بيانات بطاقتي في المتجر؟', 'تجنّبه قدر الإمكان، خصوصاً في متجر تتعامل معه لأول مرة. حفظ البطاقة يسهّل الشراء الاندفاعي ويزيد الضرر لو تعرّض المتجر لاختراق.'),
      ('القسط صغير، لماذا أحتاج أحسبه؟', 'لأن الأقساط تتجمع. قسط من 100 ريال وآخر من 150 وثالث من 100 تعني 350 ريالاً تُخصم كل شهر. احسب مجموع أقساطك الحالية قبل إضافة قسط جديد.'),
      ('انخصم من حسابي مبلغ لا أعرفه، ماذا أفعل؟', 'راجع كشف البطاقة وطابقه بفواتيرك، فقد يكون اشتراكاً تلقائياً أو تجربة مجانية انتهت. إذا لم تتعرّف على العملية فتواصل مع بنكك فوراً.'),
      ('هل تتحول التجربة المجانية إلى اشتراك مدفوع تلقائياً؟', 'نعم في كثير من الخدمات، إذا لم تُلغِ قبل انتهاء مدة التجربة. سجّل موعد الإلغاء في تقويمك يوم تسجيل البطاقة لا بعده.'),
    ],
    "note": "شروط التقسيط والرسوم المتأخرة تحددها كل شركة وتتغير. ارجع دائماً لشروط الشركة قبل الموافقة.",
  },
  {
    "slug": "aliexpress-saudi-guide", "name": "دليل علي إكسبرس في السعودية", "side": "دليل علي إكسبرس",
    "title": "علي اكسبرس في السعودية: الطلب والتتبع والجمارك | Wafferna",
    "h1": "علي إكسبرس في السعودية: من الطلب إلى الاستلام",
    "desc": "كل اللي تحتاجه للطلب من علي إكسبرس في السعودية: الدفع بالريال ولا الدولار، والجمارك وحد 1000 ريال، والتتبع ومعنى الحالات، والإلغاء، والنزاع لاسترجاع المبلغ.",
    "cover": "aliexpress-saudi-guide", "updated": ("2026-12-22", "22 ديسمبر 2026"),
    "lead": "الطلب من علي إكسبرس يمر بخمس محطات: الدفع، ثم الشحن والتتبع، ثم الجمارك لما توصل الشحنة المملكة، ثم الاستلام، وأحياناً نزاع إذا تأخر الطلب أو وصل غلط. هذا الدليل يرتب أدلة وفّرنا حسب المحطة، فتبدأ من المكان اللي أنت فيه.",
    "steps": [
      "قبل ما تطلب: قارن السعر النهائي في <a href=\"amazon-aliexpress-comparison.html\">مقارنة أمازون وعلي إكسبرس</a>، وإذا هذا أول طلب لك، امشِ مع <a href=\"aliexpress-order-payment-saudi.html\">طريقة الطلب من علي اكسبرس خطوة بخطوة</a>، وفيها تدفع بالريال ولا بالدولار.",
      "طلبك قريب من 1000 ريال أو فوقها؟ احسب الجمارك والضريبة في <a href=\"customs-calculator.html\">حاسبة الجمارك والضريبة</a> قبل الدفع، والتفاصيل في <a href=\"aliexpress-customs-guide.html\">دليل جمارك علي إكسبرس</a>.",
      "تبي الطلب يوصل أسرع؟ اختر منتجاً <a href=\"aliexpress-delivery-time-saudi.html\">يُشحن من مستودع داخل السعودية</a>: يوصل خلال 3 أيام وبدون جمارك.",
      "غيّرت رأيك؟ <a href=\"aliexpress-cancel-order.html\">ألغِ الطلب</a> قبل ما يشحنه البائع.",
      "انشحن الطلب؟ تابعه في <a href=\"shipment-tracking.html\">تتبع شحنة علي اكسبرس</a>، واعرف معنى أي حالة من <a href=\"aliexpress-tracking-status.html\">قاموس حالات التتبع</a>.",
      "تأخر الطلب أو وصل تالف أو ناقص؟ <a href=\"aliexpress-dispute-refund.html\">افتح نزاع</a> قبل ما تنتهي مدة حماية المشتري.",
      "وصلك رابط علي إكسبرس من إعلان أو رسالة؟ تأكد أنه يفتح موقع علي إكسبرس الرسمي أو تطبيقه (الطريقة في <a href=\"aliexpress-trusted-saudi.html\">هل علي اكسبرس موثوق؟</a>)، وافحص أي متجر ثاني في <a href=\"store-trust-check.html\">أداة فحص المتجر</a> قبل ما تدخل بيانات بطاقتك.",
      "تدور منتج معيّن؟ شوف <a href=\"/offers/aliexpress.html\">عروض علي إكسبرس اليوم</a>: كل عرض له صفحة بالسعر وقت النشر ورابط المنتج.",
    ],
    "groups": [
      ("قبل الطلب", ["aliexpress-order-payment-saudi", "amazon-aliexpress-comparison", "ramadan-offers-2027", "aliexpress-12-12"]),
      ("الجمارك", ["aliexpress-customs-guide", "customs-exemption-limit", "customs-calculator", "aliexpress-real-cost-report"]),
      ("بعد الطلب: مدة التوصيل والتتبع والإلغاء والنزاع", ["aliexpress-delivery-time-saudi", "shipment-tracking", "aliexpress-tracking-status", "aliexpress-cancel-order", "aliexpress-dispute-refund"]),
      ("الأمان قبل الدفع", ["aliexpress-trusted-saudi", "store-trust-check", "fake-stores", "safe-payment"]),
      ("فيديوهات: طلبك الخارجي", ["video-1111-hidden-costs", "video-open-parcel-before-code", "video-late-order-refund", "video-damaged-product-return"]),
    ],
    # the guides stay in their topic hubs (breadcrumb + "ضمن" in the byline); this store hub only adds a byline link
    "members": [],
    "store_members": ["aliexpress-order-payment-saudi", "aliexpress-customs-guide", "aliexpress-cancel-order", "aliexpress-dispute-refund", "aliexpress-delivery-time-saudi",
                      "aliexpress-tracking-status", "shipment-tracking", "aliexpress-12-12", "aliexpress-trusted-saudi"],
    "store_label": "كل أدلة علي إكسبرس",
    "faq": [
      ('هل علي إكسبرس يوصل للسعودية؟', 'نعم. طريقة الشحن ومدة التوصيل المتوقعة تظهر في صفحة المنتج قبل الدفع وتختلف حسب البائع، والمنتج اللي يُشحن من مستودع داخل السعودية تقول علي إكسبرس إنه يوصل خلال 3 أيام. وبعد الشحن تتابع الطلب برقم التتبع، ولما يوصل المملكة قد يظهر في موقع البريد السعودي سبل أو شركة التوصيل المحلية.'),
      ('أدفع بالريال ولا بالدولار في علي إكسبرس؟', 'يعتمد على بطاقتك. بعض البطاقات تاخذ رسم العمليات الدولية حتى لو دفعت بالريال، لأن المتجر خارج المملكة. قارن مجموع السلة بالريال مع مجموعها بالدولار مضروباً في 3.75 بعد رسوم بطاقتك، واختر الأقل.'),
      ('هل أدفع جمارك على طلب علي إكسبرس؟', 'الشحنة الشخصية اللي ما تتجاوز قيمتها 1000 ريال شاملة البضاعة والشحن والتأمين معفاة من الرسوم الجمركية حسب هيئة الزكاة والضريبة والجمارك، لكن ضريبة القيمة المضافة 15% ورسم المعالجة يبقون. وفوق 1000 ريال قد ينضاف رسم جمركي حسب نوع المنتج.'),
      ('أقدر ألغي طلب علي إكسبرس بعد الدفع؟', 'قبل الشحن نعم: ترسل طلب الإلغاء من صفحة الطلب، وإذا ما رد البائع خلال 48 ساعة ينقفل الطلب تلقائياً. بعد الشحن ما تقدر تلغي، فتستلم الطرد ثم تطلب الإرجاع والاسترداد.'),
      ('هل الشراء من علي إكسبرس آمن؟', 'الشراء من موقع علي إكسبرس الرسمي أو تطبيقه تحميه حماية المشتري: إذا ما وصل الطلب أو وصل مختلفاً تفتح نزاعاً وتسترجع مبلغك. الخطر يجي من صفحات تقلد علي إكسبرس في الإعلانات والرسائل، ومن بائع تقييمه ضعيف. اشترِ من داخل الموقع أو التطبيق فقط، وشوف تقييم البائع وعدد الطلبات قبل الدفع.'),
      ('الطلب ما وصل أو وصل تالف، كيف أسترجع فلوسي؟', 'إذا وصل تالفاً أو ناقصاً أو غير مطابق للوصف تطلب الاسترداد خلال 15 يوماً من استلامه، وإذا ما وصل أصلاً تفتح النزاع قبل انتهاء مدة حماية المشتري المكتوبة في صفحة الطلب. البائع عنده 48 ساعة يرد، وبعدها تتدخل علي إكسبرس.'),
    ],
    "note": "مدد الإلغاء وحماية المشتري وطرق الدفع تحددها علي إكسبرس وقد تتغير، والجمارك تحددها هيئة الزكاة والضريبة والجمارك. راجع المصدر الرسمي في كل دليل قبل القرار.",
  },
  {
    # store hub for Amazon (Dec 2026): the Amazon guides had 7-8 internal links each and no place in the side menu
    "slug": "amazon-saudi-guide", "name": "دليل أمازون السعودية", "side": "دليل أمازون",
    "title": "أمازون السعودية: التوصيل والاسترجاع وبرايم | Wafferna",
    "h1": "أمازون السعودية: من الطلب إلى الاسترجاع",
    "desc": "كل أدلة أمازون السعودية في مكان واحد: كم يوم يوصل طلبك ومتى يكون التوصيل مجانياً، وبرايم وأمازون ناو، والاسترجاع ومتى يرجع مبلغك، وأدلة شراء مختارة.",
    "cover": "amazon-saudi-guide", "updated": ("2026-12-22", "22 ديسمبر 2026"),
    "lead": "الطلب من أمازون السعودية يمر بأربع محطات: تقارن السعر وتتأكد من الخصم، ثم تختار التوصيل وهل تحتاج برايم، ثم تستلم الطلب، وأحياناً ترجّعه. هذا الدليل يرتب أدلة وفّرنا حسب المحطة، فتبدأ من المكان اللي أنت فيه.",
    "steps": [
      "قبل ما تشتري: قارن السعر النهائي في <a href=\"amazon-aliexpress-comparison.html\">مقارنة أمازون وعلي إكسبرس</a>، وتأكد أن الخصم حقيقي من <a href=\"real-discount.html\">دليل الخصم الحقيقي</a>.",
      "تنتظر التخفيضات؟ شوف <a href=\"ramadan-offers-2027.html\">متى تبدأ عروض رمضان 2027 في أمازون</a>، وجهّز قائمتك قبلها.",
      "تبي تعرف متى يوصل طلبك؟ شوف <a href=\"amazon-delivery-time-saudi.html\">كم يوم يوصل طلب أمازون السعودية</a> حسب مدينتك ونوع التوصيل، ومتى يكون التوصيل مجانياً.",
      "تفكر تشترك في برايم؟ اقرأ <a href=\"amazon-prime-saudi.html\">دليل اشتراك أمازون برايم</a>: السعر الشهري والسنوي، والمزايا، وطريقة الإلغاء، وهل يستاهل عشان <a href=\"amazon-now-saudi.html\">أمازون ناو</a>.",
      "غيّرت رأيك بعد الطلب؟ <a href=\"amazon-cancel-order-saudi.html\">ألغِ طلب أمازون قبل ما ينشحن</a> من صفحة طلباتك، واعرف وش تسوي إذا انشحن.",
      "المنتج ما ناسبك أو وصل تالف؟ اقرأ <a href=\"amazon-return-policy-saudi.html\">الاسترجاع في أمازون السعودية</a>: المدة، ومين يدفع الشحن، ومتى يرجع مبلغك.",
      "تدور منتج معيّن؟ ابدأ من أدلة الشراء تحت، أو من <a href=\"/offers/amazon.html\">عروض أمازون اليوم</a>.",
    ],
    "groups": [
      ("قبل الشراء", ["amazon-aliexpress-comparison", "ramadan-offers-2027", "amazon-prime-saudi", "video-amazon-prime-price", "amazon-now-saudi"]),
      ("التوصيل والإلغاء والاسترجاع", ["amazon-delivery-time-saudi", "amazon-cancel-order-saudi", "amazon-return-policy-saudi"]),
      ("أدلة شراء من أمازون السعودية", ["kashta-gear-amazon-saudi", "best-saudi-coffee-machine", "best-coffee-machine-saudi", "best-dash-cam-saudi", "best-air-fryer-saudi", "best-thermos-saudi", "best-food-processor-saudi", "best-heater-saudi"]),
    ],
    "members": [],
    "store_members": ["amazon-prime-saudi", "amazon-delivery-time-saudi", "amazon-cancel-order-saudi", "amazon-return-policy-saudi", "amazon-now-saudi",
                      "kashta-gear-amazon-saudi", "best-saudi-coffee-machine", "best-coffee-machine-saudi", "best-dash-cam-saudi", "best-heater-saudi"],
    "store_label": "كل أدلة أمازون",
    "faq": [
      ('كم يوم يوصل طلب أمازون السعودية؟', 'إذا أمازون هي اللي تشحن الطلب، يوصل في المدن الكبرى مثل الرياض وجدة خلال يوم إلى يومين عمل، وفي المناطق الأبعد يوصل لين 6 أيام. ومشترك برايم يقدر يستلم في اليوم التالي مجاناً في المدن الكبرى. والتاريخ المؤكد لعنوانك يظهر في صفحة الدفع قبل ما تأكد الطلب.'),
      ('متى يكون التوصيل مجانياً في أمازون السعودية؟', 'التوصيل مجاني إذا طلبك 100 ريال أو أكثر من منتجات تشحنها أمازون، وتحته يبدأ من 12 ريالاً. ومشترك برايم يستلم في اليوم التالي مجاناً في المدن الكبرى بدون حد أدنى.'),
      ('كم يوم الاسترجاع في أمازون السعودية؟', 'أغلب المنتجات اللي تشحنها أمازون السعودية تنرجع خلال 15 يوماً من يوم الاستلام، وبعض الفئات مدتها 30 يوماً. المدة الصحيحة لمنتجك تظهر في صفحته وفي خيارات الإرجاع داخل طلبك.'),
      ('متى يرجع المبلغ بعد الإرجاع في أمازون؟', 'بعد ما يستلم المندوب المنتج، تحتاج أمازون لين أسبوعين عشان يوصلها وتعالج الإرجاع. بعدها يظهر المبلغ في بطاقتك خلال 3 إلى 5 أيام عمل، أو في رصيد أمازون خلال نحو 4 ساعات.'),
      ('كم سعر اشتراك أمازون برايم في السعودية؟', '16 ريالاً بالشهر، أو 140 ريالاً بالسنة، والسنوي يوفر لك 52 ريالاً إذا كملت سنة. وتقدر تلغي في أي وقت من حسابك.'),
      ('كيف ألغي طلب أمازون السعودية؟', 'قبل ما ينشحن: افتح طلباتك واختر الطلب واضغط إلغاء المنتجات. وإذا انشحن، ارفض الطرد عند المندوب أو استلمه ورجّعه خلال مدة الإرجاع.'),
      ('هل أشترك في برايم عشان أمازون ناو بس؟', 'غالباً لا. برايم يوفر لك في أمازون ناو 6 ريالات فقط في الطلبات اللي بين 30 و40 ريالاً، فتحتاج عدة طلبات في الشهر بهذا المبلغ عشان يغطي الاشتراك نفسه. وإذا طلباتك عادة أكثر من 40 ريالاً، التوصيل مجاني لك بدون برايم.'),
    ],
    "note": "مدد التوصيل والاسترجاع ورسوم برايم وأمازون ناو تحددها أمازون السعودية وقد تتغير. راجع صفحات المساعدة الرسمية المذكورة في كل دليل قبل القرار.",
  },
  {
    "slug": "consumer-rights-saudi", "name": "دليل حقوق المستهلك", "side": "حقوق المستهلك",
    "title": "حقوق المستهلك في السعودية: دليل الرسوم والضمان | Wafferna",
    "h1": "دليل حقوق المستهلك في السعودية: اعرف حقك قبل ما تدفع وبعده",
    "desc": "رسوم ممنوعة مثل رسوم الخدمة في المطاعم وزيادة الدفع بالشبكة، وحقك في الضمان والاسترجاع والاستدعاء، وكيف تبلّغ على 1900. كل أدلة وفّرنا في صفحة وحدة.",
    "cover": "consumer-rights-saudi", "updated": ("2026-12-29", "29 ديسمبر 2026"),
    "lead": "كثير من المبالغ اللي تدفعها زيادة ما لها أساس: رسوم خدمة في فاتورة مطعم، أو سعر أغلى لأنك دفعت بالشبكة، أو لوحة تقول ما فيه استرجاع. هذا الدليل يجمع لك حقوقك اللي شرحناها في مقاطعنا وأدلتنا، بالمصدر الرسمي، عشان تعرف متى ترفض ومتى تبلّغ.",
    "steps": [
      "في المطعم أو المقهى: <a href=\"restaurant-service-fee-saudi.html\">رسوم الخدمة ممنوعة</a>، والمسموح حد أدنى للطلب معلن من البداية.",
      "عند الدفع: المحل اللي يرفع السعر إذا دفعت بالبطاقة يخالف، والتفاصيل في <a href=\"video-card-payment-fee.html\">رسوم الدفع بالشبكة</a>.",
      "بعد الشراء: لوحة «لا ترد ولا تستبدل» <a href=\"video-no-return-sign.html\">ممنوعة</a>، وللشراء أونلاين <a href=\"video-return-7-days.html\">7 أيام للإرجاع</a> من يوم الاستلام بشرط ما تستخدم المنتج.",
      "عندك جهاز؟ شيّك إذا موديله عليه <a href=\"video-product-recall.html\">استدعاء</a>، لأن الإصلاح فيه مجاني.",
      "قبل تجديد تأمين سيارتك: اعرف <a href=\"car-insurance-deductible-saudi.html\">مبلغ التحمل</a> ومتى ما تدفعه أبداً.",
      "وقفت سيارتك في الوكالة، أو تأخرت رحلتك، أو طفت الكهرباء؟ ممكن لك مبلغ: <a href=\"#comp\">احسب تعويضك</a>.",
      "صار عليك مخالفة من متجر أو محل؟ امش على <a href=\"commercial-complaint-saudi.html\">خطوات رفع بلاغ تجاري</a> وانسخ النص الجاهز. وباقي الجهات رقمها في أداة <a href=\"where-to-complain-saudi.html\">وين أشتكي؟</a>",
    ],
    "groups": [
      ("تعويضات لك وما تدري عنها", ["replacement-car-agency-saudi", "video-flight-delay-compensation", "power-outage-compensation-saudi"], "comp"),
      ("الرسوم الممنوعة والمخفية", ["restaurant-service-fee-saudi", "video-restaurant-service-fee", "video-card-payment-fee", "video-bank-fees-free"]),
      ("العيوب والضمان والاسترجاع", ["video-no-return-sign", "video-product-recall", "video-warranty-2-years", "video-extended-warranty", "video-return-7-days", "video-damaged-product-return"]),
      ("السفر والفواتير", ["video-hotel-tax-total-price", "video-mobile-bill-dispute"]),
      ("العروض والأسعار", ["video-shelf-price-vs-cashier", "video-price-dropped-after-purchase", "video-buy-2-get-1-free", "video-ad-offer-not-available", "video-influencer-discount-code"]),
      ("قبل ما تشتري أو تجدد", ["car-insurance-deductible-saudi", "video-car-insurance-deductible", "video-rent-deposit", "video-printer-ink-cost", "video-customs-1000-limit", "electricity-bill-2027-saudi", "video-electricity-bill-2027"]),
      ("وين تشتكي وكيف تبلّغ", ["commercial-complaint-saudi", "where-to-complain-saudi", "video-fake-complaint-site"]),
    ],
    "members": ["restaurant-service-fee-saudi", "car-insurance-deductible-saudi", "commercial-complaint-saudi", "replacement-car-agency-saudi", "power-outage-compensation-saudi"],
    "faq": [
      ('وين أبلّغ عن مخالفة لحقوق المستهلك في السعودية؟', 'المتاجر والمحلات بلاغها في تطبيق «بلاغ تجاري» من وزارة التجارة أو على الرقم 1900، وارفق الفاتورة والصور. وتطبيقات التوصيل وشركات الشحن عند هيئة النقل 19929. وباقي الجهات في أداة «وين أشتكي؟».'),
      ('متى يحق لي تعويض بالفلوس؟', 'ثلاث حالات تصير كثير: رحلة وصلت متأخرة 3 ساعات أو أكثر، وكهرباء طفت فجأة أكثر من 3 ساعات، وسيارة وقفت في الوكالة وما عطوك بديلة. لكل حالة حاسبة في هالصفحة تطلع لك المبلغ ومعه رسالة جاهزة.'),
      ('هل رسوم الخدمة في المطاعم مسموحة؟', 'لا. وزارة التجارة تمنع المطاعم والمقاهي من فرض أي رسوم على خدمة طلبات المشترين، والمسموح حد أدنى للطلب بشرط يكون معلناً.'),
      ('هل يحق للمحل يرفع السعر إذا دفعت بالبطاقة؟', 'لا. البنك المركزي يمنع الرسوم الزيادة على الدفع بالبطاقة الائتمانية، ونظام حماية المستهلك الجديد يمنعها على وسائل الدفع.'),
      ('كم مدة الإرجاع إذا اشتريت أونلاين؟', 'نظام التجارة الإلكترونية يعطيك 7 أيام من يوم الاستلام لإلغاء الشراء، بشرط ألا تكون استخدمت المنتج، مع استثناءات مثل المنتجات المصنوعة حسب الطلب.'),
    ],
    "note": "نلخّص الأنظمة والقرارات من مصادرها الرسمية المذكورة في كل صفحة، والمرجع النهائي الجهة الرسمية. الصفحة معلوماتية وليست استشارة نظامية.",
  },
]

def page_info(slug):
    s = (ROOT / f"{slug}.html").read_text("utf-8")
    g = lambda pat: (re.search(pat, s, re.S) or [None, ""])[1]
    h1 = html.unescape(re.sub(r"<[^>]+>", "", g(r"<h1[^>]*>(.*?)</h1>"))).strip()
    desc = html.unescape(g(r'name="description" content="([^"]*)'))
    cover = g(r'og:image" content="https://wafferna.com/covers/([^"]+)\.jpg')
    alt = html.unescape(g(r'og:image:alt" content="([^"]*)')) or h1
    return {"slug": slug, "h1": h1, "desc": desc, "cover": cover, "alt": alt, "video": slug.startswith("video-")}

def short(t, n=110):
    t = re.split(r"(?<=[.؟!])\s", t)[0]
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + "…"

def webp_set(cover):
    """Ensure -600/-1000 WebP copies exist; return (src, srcset, w, h)."""
    from PIL import Image
    jpg = ROOT / "covers" / f"{cover}.jpg"
    im = Image.open(jpg); w, h = im.size
    for size in (600, 1000):
        out = ROOT / "covers" / f"{cover}-{size}.webp"
        if not out.exists():
            c = im.convert("RGB")
            if c.width > size:
                c = c.resize((size, round(c.height * size / c.width)), Image.LANCZOS)
            c.save(out, "WEBP", quality=78, method=6)
    big = min(1000, w)
    return (f"covers/{cover}-600.webp", f"covers/{cover}-600.webp 600w, covers/{cover}-1000.webp {big}w", w, h)

def card(p, first):
    src, srcset, w, h = webp_set(p["cover"])
    load = 'fetchpriority="high"' if first else 'loading="lazy"'
    tag = "فيديو وحاسبة" if p["slug"] == "video-flight-delay-compensation" else "فيديو قصير" if p["video"] else ("أداة" if "calculator" in p["slug"] or p["slug"] in ("aliexpress-tracking-status", "running-shoes-size-guide", "amazon-aliexpress-comparison", "store-trust-check", "water-bill-2027-saudi", "electricity-bill-2027-saudi", "where-to-complain-saudi", "replacement-car-agency-saudi", "power-outage-compensation-saudi") else "دليل")
    return (f'    <a class="tip" href="{p["slug"]}.html"><img src="{src}" srcset="{srcset}" sizes="(max-width:600px) 90vw, 360px" '
            f'width="{w}" height="{h}" alt="{E(p["alt"])}" {load} decoding="async"><span class="tag">{tag}</span>'
            f'<b>{E(p["h1"])}</b><span>{E(short(p["desc"]))}</span></a>')

def build(hub, tpl, all_hubs):
    url = f"{SITE}/{hub['slug']}.html"
    upd, upd_ar = hub.get("updated", (UPDATED, UPDATED_AR))  # a hub can carry its own date (added later than the others)
    items, body, first = [], [], True
    for gname, slugs, *gid in hub["groups"]:  # an optional third item is the heading's id, for links to the section
        at = f' id="{gid[0]}"' if gid else ""
        body.append(f'  <h2{at}>{E(gname)}</h2>\n  <div class="tips">')
        for s in slugs:
            p = page_info(s)
            body.append(card(p, first)); first = False
            items.append({"@type": "ListItem", "position": len(items) + 1, "name": p["h1"], "url": f"{SITE}/{s}.html"})
        body.append("  </div>")
    others = " · ".join(f'<a href="{h["slug"]}.html">{E(h["name"])}</a>' for h in all_hubs if h is not hub)
    steps = "\n".join(f"    <li>{s}</li>" for s in hub["steps"])
    faq = hub.get("faq") or []
    faq_html = ("\n  <h2 id=\"faq\">أسئلة شائعة</h2>\n  <div class=\"faq\">"
                + "".join(f"<h3>{E(q)}</h3><p>{E(a)}</p>" for q, a in faq) + "</div>") if faq else ""
    main = f'''<main class="wrap article tips-page">
  <p class="crumbs"><a href="/">الرئيسية</a> › <a href="tips.html">نصائح</a> › {E(hub["name"])}</p>
  <h1>{E(hub["h1"])}</h1>
  <p class="meta"><a href="/about.html#editorial">فريق وفّرنا</a> · آخر تحديث: <time datetime="{upd}">{upd_ar}</time></p>
  <p class="lead">{E(hub["lead"])}</p>
  <h2>ابدأ من هنا</h2>
  <ol>
{steps}
  </ol>
{chr(10).join(body)}
{faq_html}
  <p class="note">{E(hub["note"])}</p>
  <p class="note">أدلة أخرى: {others} · <a href="tips.html">كل النصائح</a></p>
</main>'''
    cover_src = f"{SITE}/covers/{hub['cover']}.jpg"
    ld_page = {"@context": "https://schema.org", "@type": "CollectionPage", "name": hub["name"], "url": url, "inLanguage": "ar",
               "description": hub["desc"], "dateModified": upd, "image": cover_src,
               "isPartOf": WEBSITE_REF,
               "publisher": ORG, "author": ORG_REF,
               "mainEntity": {"@type": "ItemList", "numberOfItems": len(items), "itemListElement": items}}
    ld_faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]} if faq else None
    ld_bc = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "الرئيسية", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "نصائح", "item": SITE + "/tips.html"},
        {"@type": "ListItem", "position": 3, "name": hub["name"], "item": url}]}
    t = tpl
    rep = [
        (r"<title>.*?</title>", f"<title>{E(hub['title'])}</title>"),
        (r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{E(hub["desc"])}">'),
        (r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">'),
        (r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{E(hub["name"])}">'),
        (r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{E(hub["desc"])}">'),
        (r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">'),
        (r'<meta property="og:image" content="[^"]*">', f'<meta property="og:image" content="{cover_src}">'),
        (r'<meta property="og:image:alt" content="[^"]*">', f'<meta property="og:image:alt" content="{E(hub["name"])} من وفّرنا">'),
        (r'<meta name="twitter:image" content="[^"]*">', f'<meta name="twitter:image" content="{cover_src}">'),
    ]
    for pat, new in rep:
        t, n = re.subn(pat, lambda m: new, t, count=1)
        assert n == 1, pat
    t = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', "", t, flags=re.S)
    blocks = [ld_page, ld_bc] + ([ld_faq] if ld_faq else [])
    t = t.replace("</head>", "".join('<script type="application/ld+json">' + json.dumps(b, ensure_ascii=False) + "</script>\n"
                                     for b in blocks) + "</head>", 1)
    t, n = re.subn(r"<main .*?</main>", lambda m: main, t, count=1, flags=re.S)
    assert n == 1
    t = inline_site_css(t)  # style.css inside the page, current even if tips.html still carries an older copy
    (ROOT / f"{hub['slug']}.html").write_text(t, "utf-8", newline=LF)
    print("built", hub["slug"], len(items), "items")

LD_RE = re.compile(r'(<script type="application/ld\+json"[^>]*>)(.*?)(</script>)', re.S)

def link_member(slug, hub):
    """Put the article under its hub: breadcrumb (visible + JSON-LD) and a link in the byline. Idempotent."""
    p = ROOT / f"{slug}.html"; t = o = p.read_text("utf-8")
    href, name, url = f'{hub["slug"]}.html', hub["name"], f'{SITE}/{hub["slug"]}.html'
    link = f'<a href="{href}">{E(name)}</a>'
    m = re.search(r'<p class="crumbs">(.*?)</p>', t)
    if m and href not in m.group(1):
        c = m.group(1)
        tips = '<a href="tips.html">نصائح</a>'
        c = c.replace(tips, f"{tips} › {link}", 1) if tips in c else c.replace('<a href="/">الرئيسية</a>', f'<a href="/">الرئيسية</a> › {link}', 1)
        t = t[:m.start(1)] + c + t[m.end(1):]
    m = re.search(r'<p class="meta">(.*?)</p>', t)
    if m and href not in m.group(1):
        t = t[:m.end(1)] + f" · ضمن {link}" + t[m.end(1):]
    def fix(mm):
        d = json.loads(mm.group(2))
        if not (isinstance(d, dict) and d.get("@type") == "BreadcrumbList"): return mm.group(0)
        items = d["itemListElement"]
        if any(i.get("item") == url for i in items): return mm.group(0)
        at = next((k + 1 for k, i in enumerate(items) if str(i.get("item", "")).endswith("/tips.html")), 1)
        items.insert(at, {"@type": "ListItem", "position": 0, "name": name, "item": url})
        for k, i in enumerate(items): i["position"] = k + 1
        return mm.group(1) + json.dumps(d, ensure_ascii=False) + mm.group(3)
    t = LD_RE.sub(fix, t)
    if t != o:
        p.write_text(t, "utf-8", newline=LF); print("  linked", slug, "->", hub["slug"])

def link_store(slug, hub):
    """A store hub link at the end of the guide's byline (the guide keeps its topic hub). Idempotent."""
    p = ROOT / f"{slug}.html"; t = o = p.read_text("utf-8")
    href = f'{hub["slug"]}.html'
    m = re.search(r'<p class="meta">(.*?)</p>', t)
    if m and href not in m.group(1):
        t = t[:m.end(1)] + f' · <a href="{href}">{E(hub["store_label"])}</a>' + t[m.end(1):]
    if t != o:
        p.write_text(t, "utf-8", newline=LF); print("  store link", slug, "->", hub["slug"])

def patch_menus():
    """Hub links in the side menu of every page this repo owns. Offer pages, offers/index.html and the
    under-*/big-discounts lists are written by the offers bot on the server, so they are not touched here
    (their menu comes from the server's theme_header.html)."""
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from wf_lib import add_hub_links
    files = sorted(ROOT.glob("*.html")) + [ROOT / "offers" / f"{s}.html" for s in ("amazon", "aliexpress")]
    n = 0
    for p in files:
        t = p.read_text("utf-8"); new = add_hub_links(t)
        if new != t:
            p.write_text(new, "utf-8", newline=LF); n += 1
    print(f"menu: hub links added to {n} pages")

def patch_home():
    """The hub links of the homepage's guides list, between <!--HUBS--> and <!--/HUBS-->: adds the hubs it lacks
    at its end and never removes a link. Idempotent."""
    p = ROOT / "index.html"; t = o = p.read_text("utf-8")
    if "<!--HUBS-->" not in t:
        return
    for h in HUBS:
        group = t[t.index("<!--HUBS-->"):t.index("<!--/HUBS-->")]
        if f'href="/{h["slug"]}.html"' not in group:
            t = t.replace("<!--/HUBS-->", f'<a href="/{h["slug"]}.html">{E(h["side"])}</a>\n<!--/HUBS-->', 1)
    if t != o:
        p.write_text(t, "utf-8", newline=LF); print("home: hub links updated")

if __name__ == "__main__":
    patch_menus()  # first, so the hubs built from tips.html carry the new menu too
    tpl = (ROOT / "tips.html").read_text("utf-8")
    for h in HUBS:
        build(h, tpl, HUBS)
    for h in HUBS:
        for s in h["members"]:
            link_member(s, h)
        for s in h.get("store_members", []):
            link_store(s, h)
    patch_home()
