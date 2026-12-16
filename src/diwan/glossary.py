"""A term list that lets a question in one language find a passage in the other.

It is a small, inspectable alternative to a multilingual embedding model. It knows only the
terms you give it, which suits company vocabulary and does not suit open-ended text.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .text import terms

# English | Arabic. Commas separate alternatives.
OFFICE = """
annual leave, vacation, holiday | إجازة سنوية, إجازة
sick, ill, illness | مرض, مريض, مرضية
medical certificate, doctor | شهادة طبية, طبيب
expense, expenses, claim | مصاريف, نفقات, مصروفات
receipt | إيصال
meal, dinner, lunch | وجبة, عشاء, غداء
client, customer | عميل, زبون, عملاء
laptop, computer | حاسوب, حاسوب محمول, لابتوب
device, equipment | جهاز, أجهزة, معدات
lost, stolen | ضاع, مفقود, مسروق
password | كلمة المرور, كلمة السر
email | بريد إلكتروني
office | مكتب
working hours, hours | ساعات العمل, ساعات الدوام
friday | الجمعة
travel, flight, trip | سفر, رحلة
abroad, another country | الخارج, خارج الدولة
daily allowance, allowance | بدل يومي, بدل
training, course | تدريب, دورة
budget | ميزانية
exam | امتحان, اختبار
visitor, guest | زائر, ضيف, زوار
reception | استقبال
work from home, remote work, remote | العمل من المنزل, العمل عن بعد
parking | مواقف السيارات, موقف, مواقف
car | سيارة, سيارات
probation, trial period | فترة التجربة
notice | إشعار, إخطار
sign, signature, approve, approval | توقيع, يوقع, يعتمد, اعتماد
payment, pay, paid | دفعة, مدفوعات, دفع
contract | عقد, عقود
renewal, renew | تجديد
supplier, vendor | مورد, موردين
document | مستند, وثيقة
trade licence, license | رخصة تجارية
complaint | شكوى, شكاوى
data, personal data | بيانات
leak, breach | تسريب, تسرب
privacy | خصوصية
fire, alarm | حريق, إنذار
assembly point, evacuation | نقطة التجمع, إخلاء
petty cash | العهدة النقدية
branch | فرع
salary, wage | راتب, رواتب, أجر
advance, loan | سلفة
overtime | العمل الإضافي, ساعات إضافية
night | ليل
return, refund | إرجاع, استرداد
goods, product | بضاعة, بضائع, منتج
delivery | تسليم
meeting room, meeting | قاعة اجتماع, قاعات الاجتماعات, اجتماع
book, booking, reservation | حجز, يحجز
inventory, stock | مخزون, جرد
count, stocktake | جرد
warehouse | مستودع, مخزن
manager | مدير
employee, staff | موظف, موظفين
invoice | فاتورة
"""


Phrase = list[str]


@dataclass(frozen=True)
class Concept:
    """One thing the question asks about, with every wording that counts as a match."""

    asked: Phrase
    alternatives: list[Phrase]


@dataclass
class Glossary:
    entries: list[list[Phrase]] = field(default_factory=list)

    @classmethod
    def parse(cls, text: str) -> Glossary:
        entries = []
        for number, line in enumerate(text.splitlines(), 1):
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            if line.count("|") != 1:
                raise ValueError(f"glossary line {number}: expected 'english | arabic'")
            written = line.replace("|", ",").split(",")
            # "العمل عن بعد" (remote work) loses its stopwords and would match any "work".
            entries.append([p for w in written if len(p := terms(w)) >= min(2, len(w.split()))])
        return cls(entries)

    @classmethod
    def office(cls) -> Glossary:
        return cls.parse(OFFICE)

    def concepts(self, question: list[str]) -> list[Concept]:
        """Group the question's terms into concepts. A term with no entry is a concept of its own."""
        present, used, found = set(question), set(), []
        for entry in self.entries:
            matched = [p for p in entry if set(p) <= present]
            if matched:
                asked = max(matched, key=len)
                used |= {t for p in matched for t in p}
                found.append(Concept(asked, [p for p in entry if p != asked]))
        found += [Concept([t], []) for t in dict.fromkeys(question) if t not in used]
        return found
