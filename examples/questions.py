"""Labelled questions about the handbook.

``GROUPS`` was used while developing the retriever. ``HELD_OUT`` was written before the first
change made in response to a result, and was not used to choose anything.

Each entry is (question, title of the section that answers it). None means the handbook
has no answer. Sections exist in one language only, so the cross-language groups really
do have to cross.
"""

ENGLISH_TO_ENGLISH = [
    ("How many vacation days do I get, and can I carry them over?", "Annual leave"),
    ("When do I need a doctor's certificate?", "Sick leave"),
    ("What is the limit for a client dinner?", "Expense claims"),
    ("My laptop was stolen, what now?", "Laptops and equipment"),
    ("How long must a password be?", "Passwords"),
    ("What time does the office close on Friday?", "Working hours"),
    ("Can I fly business class?", "Business travel"),
    ("Will the company pay for a certification exam?", "Training budget"),
    ("How do I sign in a guest?", "Visitors"),
    ("Am I allowed to work from home?", "Remote work"),
    ("Where can I charge my electric car?", "Parking"),
    ("How much notice is needed during the trial period?", "Probation"),
]
ARABIC_TO_ARABIC = [
    ("من يوقع على دفعة بقيمة خمسين ألف درهم؟", "صلاحيات التوقيع"),
    ("متى نراجع عقد العميل قبل انتهائه؟", "تجديد العقود"),
    ("ما المستندات المطلوبة من مورد جديد؟", "تسجيل الموردين"),
    ("كم يستغرق الرد على شكوى العميل؟", "شكاوى العملاء"),
    ("ماذا أفعل إذا تسربت بيانات العملاء؟", "حماية البيانات"),
    ("أين نتجمع عند الحريق؟", "السلامة من الحريق"),
    ("كم الحد الاعلى للعهده النقديه؟", "العهدة النقدية"),
    ("هل أستطيع أخذ سلفة من راتبي؟", "السلفة على الراتب"),
    ("كيف يحسب أجر الساعات الإضافية ليلا؟", "العمل الإضافي"),
    ("هل يمكن للزبون أن يرجع المنتج بعد أسبوعين؟", "إرجاع البضائع"),
    ("كيف أحجز قاعة اجتماع؟", "قاعات الاجتماعات"),
    ("متى يتم جرد المخزن؟", "المخزون"),
]
ENGLISH_TO_ARABIC = [
    ("Who can sign a payment of AED 50,000?", "صلاحيات التوقيع"),
    ("When should a customer contract be reviewed for renewal?", "تجديد العقود"),
    ("Which documents does a new supplier provide?", "تسجيل الموردين"),
    ("How fast do we answer a customer complaint?", "شكاوى العملاء"),
    ("What should I do after a data leak?", "حماية البيانات"),
    ("Where is the assembly point in a fire?", "السلامة من الحريق"),
    ("What is the petty cash limit per branch?", "العهدة النقدية"),
    ("Can I get an advance on my salary?", "السلفة على الراتب"),
    ("How is overtime at night paid?", "العمل الإضافي"),
    ("How many days does a customer have to return goods?", "إرجاع البضائع"),
    ("How do I book a meeting room?", "قاعات الاجتماعات"),
    ("How often is the inventory counted?", "المخزون"),
]
ARABIC_TO_ENGLISH = [
    ("كم يوم إجازة سنوية لدي؟", "Annual leave"),
    ("متى أحتاج إلى شهادة طبية عند المرض؟", "Sick leave"),
    ("كيف أسترد مصاريف العشاء مع عميل؟", "Expense claims"),
    ("ضاع حاسوبي المحمول، من أبلغ؟", "Laptops and equipment"),
    ("ما الحد الأدنى لطول كلمة المرور؟", "Passwords"),
    ("ما ساعات العمل يوم الجمعة؟", "Working hours"),
    ("كم البدل اليومي عند السفر إلى الخارج؟", "Business travel"),
    ("ما ميزانية التدريب السنوية؟", "Training budget"),
    ("كيف أسجل زائرًا في الاستقبال؟", "Visitors"),
    ("هل يمكنني العمل من المنزل؟", "Remote work"),
    ("هل توجد مواقف للسيارات؟", "Parking"),
    ("كم مدة فترة التجربة؟", "Probation"),
]
UNANSWERABLE = [
    ("What is the dress code?", None),
    ("Does the company offer a gym membership?", None),
    ("Who won the football match yesterday?", None),
    ("ما سياسة التدخين في الشركة؟", None),
    ("هل توفر الشركة تأمينًا على الأسنان؟", None),
    ("من هو رئيس مجلس الإدارة؟", None),
]

GROUPS = {
    "en > en": ENGLISH_TO_ENGLISH,
    "ar > ar": ARABIC_TO_ARABIC,
    "en > ar": ENGLISH_TO_ARABIC,
    "ar > en": ARABIC_TO_ENGLISH,
}

HELD_OUT = {
    "en > en": [
        ("By what date do leftover leave days expire?", "Annual leave"),
        ("How soon must receipts be handed in?", "Expense claims"),
        ("Do I have to repay a course if I resign?", "Training budget"),
        ("Is it okay to take photos in the warehouse?", "Visitors"),
        ("Which day must everybody be in the office?", "Remote work"),
        ("What daily allowance is paid on trips abroad?", "Business travel"),
    ],
    "ar > ar": [
        ("هل يحق لي أن أعتمد دفعة لنفسي؟", "صلاحيات التوقيع"),
        ("كم سنة نحتفظ بسجلات الشكاوى؟", "شكاوى العملاء"),
        ("هل نستخدم المصعد أثناء الإخلاء؟", "السلامة من الحريق"),
        ("على كم قسط تسدد السلفة؟", "السلفة على الراتب"),
        ("متى يعاد المبلغ إلى العميل بعد الارجاع؟", "إرجاع البضائع"),
        ("كم شخصا تتسع القاعة الكبرى؟", "قاعات الاجتماعات"),
    ],
    "en > ar": [
        ("How long does it take to approve a new vendor?", "تسجيل الموردين"),
        ("Are customer contracts renewed automatically?", "تجديد العقود"),
        ("Who do I tell about a privacy breach?", "حماية البيانات"),
        ("How many extra hours can I work in a day?", "العمل الإضافي"),
        ("Can made-to-order goods be returned?", "إرجاع البضائع"),
        ("Who hears about stock differences?", "المخزون"),
    ],
    "ar > en": [
        ("خلال كم يوم أقدم إيصالات المصاريف؟", "Expense claims"),
        ("هل يسمح بالتصوير في المستودع للزوار؟", "Visitors"),
        ("كم سنة يبقى الجهاز قبل استبداله؟", "Laptops and equipment"),
        ("هل أسترد رسوم الامتحان إذا لم أنجح؟", "Training budget"),
        ("هل يمكنني العمل من دولة أخرى؟", "Remote work"),
        ("كم يوم إشعار خلال فترة التجربة؟", "Probation"),
    ],
}
