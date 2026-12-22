import unittest

from wf_lib import clean_title
from fix_leaked_titles import ANCHOR, replacements


class CleanTitleTest(unittest.TestCase):
    def test_leaked_prefixes_seen_on_the_site(self):
        self.assertEqual(clean_title("يبدأ بالفائدة: حذاء رياضي رجالي بجلد طبيعي"), "حذاء رياضي رجالي بجلد طبيعي")
        self.assertEqual(clean_title("أبدأ بالفائدة الرئيسية: هالقفاز يحمي أصابعك"), "هالقفاز يحمي أصابعك")
        self.assertEqual(clean_title("الفائدة الرئيسية هنا راحة القدم في الاستخدام اليومي"), "راحة القدم في الاستخدام اليومي")
        self.assertEqual(clean_title("ابدأ بالمنظم الشفاف متعدد الطبقات"), "المنظم الشفاف متعدد الطبقات")

    def test_leaked_prefixes_seen_later(self):  # 2026-12-22
        self.assertEqual(clean_title("ابدأ بأهم ميزة في المنتج حسب عنوانه: بتات حفر أظافر"), "بتات حفر أظافر")
        self.assertEqual(clean_title("يبدأ المنتج من مشكلة تعطل مجفف الشعر"), "مشكلة تعطل مجفف الشعر")

    def test_normal_titles_unchanged(self):
        for t in ("تبي حقيبة كتف يومية تحمل كل شي بدون تعقيد؟", "🔥 جالكسي S25 الترا بخصم يستاهل",
                  "BYINTEK P70 Smart Wi-Fi Projector", "المشكلة إنك تبي تسوي رغوة حليب", "ابدأ يومك بقهوة", ""):
            self.assertEqual(clean_title(t), t)

    def test_replacements_keep_only_the_real_title_start(self):
        reps = dict(replacements(["يبدأ بالفائدة: حذاء رياضي رجالي بجلد طبيعي ونعل مطاطي", "حقيبة كتف"]))
        head = "حذاء رياضي رجالي بجلد طبيعي ونعل مطاطي"[:ANCHOR]
        self.assertEqual(reps["يبدأ بالفائدة: " + head], head)
        self.assertTrue(all("حقيبة" not in k for k in reps))


if __name__ == "__main__":
    unittest.main()
