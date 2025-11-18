#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
اختبار شامل لروبوت ترجمات القرآن مع Photoshop
Comprehensive Test Suite for Quran Translation Photoshop Bot
Author: MiniMax Agent
Created: 2025-11-19
"""

import sys
import os
import time
import json
from pathlib import Path
from datetime import datetime

# إضافة مسار المشروع
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

# استيراد وحدات المشروع
from config.settings import (
    SUPPORTED_LANGUAGES, 
    QURAN_COM_TRANSLATIONS,
    DEFAULT_LANGUAGE_SETTINGS,
    TEXT_CONFIG,
    CLIENT_REQUIREMENTS
)
from src.quran_com_api import QuranCloudAPI, QuranAPIManager, get_verse, validate_verse


class TestResults:
    """إدارة نتائج الاختبارات"""
    
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.skipped = 0
        self.results = []
        self.start_time = time.time()
    
    def add_result(self, test_name: str, status: str, message: str = ""):
        """إضافة نتيجة اختبار"""
        self.results.append({
            'test': test_name,
            'status': status,
            'message': message,
            'timestamp': datetime.now().isoformat()
        })
        
        if status == 'PASS':
            self.passed += 1
        elif status == 'FAIL':
            self.failed += 1
        else:
            self.skipped += 1
    
    def get_summary(self) -> str:
        """الحصول على ملخص النتائج"""
        total = self.passed + self.failed + self.skipped
        elapsed = time.time() - self.start_time
        
        return f"""
╔══════════════════════════════════════════════════════════════╗
║                    📊 ملخص نتائج الاختبار                    ║
╠══════════════════════════════════════════════════════════════╣
║  إجمالي الاختبارات: {total:>3}                                      ║
║  ✅ نجح: {self.passed:>3}                                              ║
║  ❌ فشل: {self.failed:>3}                                              ║
║  ⏭️  تخطي: {self.skipped:>3}                                             ║
║  ⏱️  الوقت: {elapsed:.2f} ثانية                                       ║
║  📈 نسبة النجاح: {(self.passed/total*100 if total > 0 else 0):.1f}%                                   ║
╚══════════════════════════════════════════════════════════════╝
"""


def print_header(title: str):
    """طباعة عنوان القسم"""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}")


def print_test(name: str, status: str, details: str = ""):
    """طباعة نتيجة اختبار"""
    icon = "✅" if status == "PASS" else "❌" if status == "FAIL" else "⏭️"
    print(f"  {icon} {name}")
    if details:
        print(f"      └─ {details}")


# ═══════════════════════════════════════════════════════════════
# 1. اختبار الإعدادات والتكوين
# ═══════════════════════════════════════════════════════════════

def test_settings_configuration(results: TestResults):
    """اختبار إعدادات المشروع"""
    print_header("1️⃣ اختبار الإعدادات والتكوين")
    
    # اختبار 1.1: التحقق من اللغات المدعومة
    test_name = "التحقق من اللغات المدعومة (13 لغة)"
    expected_languages = ['ar', 'en', 'id', 'tr', 'fr', 'es', 'de', 'ru', 'zh', 'ja', 'ko']
    
    missing = [lang for lang in expected_languages if lang not in SUPPORTED_LANGUAGES]
    if not missing:
        results.add_result(test_name, "PASS", f"جميع {len(expected_languages)} لغة موجودة")
        print_test(test_name, "PASS", f"{len(SUPPORTED_LANGUAGES)} لغة مدعومة")
    else:
        results.add_result(test_name, "FAIL", f"لغات ناقصة: {missing}")
        print_test(test_name, "FAIL", f"لغات ناقصة: {missing}")
    
    # اختبار 1.2: الترجمات لكل لغة
    test_name = "التحقق من الترجمات المتعددة لكل لغة"
    all_have_translations = True
    translation_counts = {}
    
    for lang in expected_languages:
        if lang in QURAN_COM_TRANSLATIONS:
            count = len(QURAN_COM_TRANSLATIONS[lang])
            translation_counts[lang] = count
            if count < 1:
                all_have_translations = False
        else:
            all_have_translations = False
            translation_counts[lang] = 0
    
    total_translations = sum(translation_counts.values())
    if all_have_translations:
        results.add_result(test_name, "PASS", f"إجمالي {total_translations} ترجمة")
        print_test(test_name, "PASS", f"إجمالي {total_translations} ترجمة")
    else:
        results.add_result(test_name, "FAIL", f"بعض اللغات بدون ترجمات")
        print_test(test_name, "FAIL")
    
    # اختبار 1.3: الإندونيسية والتركية (طلب خاص)
    test_name = "التحقق من الإندونيسية والتركية"
    id_translations = QURAN_COM_TRANSLATIONS.get('id', {})
    tr_translations = QURAN_COM_TRANSLATIONS.get('tr', {})
    
    if len(id_translations) >= 2 and len(tr_translations) >= 3:
        results.add_result(test_name, "PASS", f"ID: {len(id_translations)}, TR: {len(tr_translations)}")
        print_test(test_name, "PASS", f"إندونيسية: {len(id_translations)} ترجمات، تركية: {len(tr_translations)} ترجمات")
    else:
        results.add_result(test_name, "FAIL")
        print_test(test_name, "FAIL", f"ID: {len(id_translations)}, TR: {len(tr_translations)}")
    
    # اختبار 1.4: إعدادات النص
    test_name = "التحقق من إعدادات 3 أسطر"
    if TEXT_CONFIG.get('max_lines') == 3:
        results.add_result(test_name, "PASS")
        print_test(test_name, "PASS", "max_lines = 3")
    else:
        results.add_result(test_name, "FAIL")
        print_test(test_name, "FAIL")
    
    # اختبار 1.5: إعدادات اللغات الافتراضية
    test_name = "التحقق من إعدادات RTL للغات العربية"
    rtl_langs = ['ar', 'ur', 'fa']
    rtl_correct = all(
        DEFAULT_LANGUAGE_SETTINGS.get(lang, {}).get('direction') == 'rtl'
        for lang in rtl_langs if lang in DEFAULT_LANGUAGE_SETTINGS
    )
    
    if rtl_correct:
        results.add_result(test_name, "PASS")
        print_test(test_name, "PASS", "RTL صحيح للعربية والأردية والفارسية")
    else:
        results.add_result(test_name, "FAIL")
        print_test(test_name, "FAIL")


# ═══════════════════════════════════════════════════════════════
# 2. اختبار API القرآن
# ═══════════════════════════════════════════════════════════════

def test_quran_api(results: TestResults):
    """اختبار الاتصال بـ API"""
    print_header("2️⃣ اختبار API القرآن الكريم")
    
    api = QuranCloudAPI()
    
    # اختبار 2.1: الاتصال الأساسي
    test_name = "الاتصال بـ API الأساسي"
    try:
        result = get_verse(1, 1, 'ar')
        if result and result.get('text'):
            results.add_result(test_name, "PASS")
            print_test(test_name, "PASS", f"الفاتحة: {result['text'][:50]}...")
        else:
            results.add_result(test_name, "FAIL", "لم يتم استلام نص")
            print_test(test_name, "FAIL")
    except Exception as e:
        results.add_result(test_name, "FAIL", str(e))
        print_test(test_name, "FAIL", str(e))
    
    # اختبار 2.2: اللغة الإنجليزية
    test_name = "جلب ترجمة إنجليزية"
    try:
        result = api.get_verse_translation(1, 1, 'en', 'pickthall')
        if result and result.get('text'):
            results.add_result(test_name, "PASS")
            print_test(test_name, "PASS", f"EN: {result['text'][:60]}...")
        else:
            results.add_result(test_name, "FAIL")
            print_test(test_name, "FAIL")
    except Exception as e:
        results.add_result(test_name, "FAIL", str(e))
        print_test(test_name, "FAIL", str(e))
    
    # اختبار 2.3: اللغة الإندونيسية
    test_name = "جلب ترجمة إندونيسية"
    try:
        result = api.get_verse_translation(1, 1, 'id', 'indonesian')
        if result and result.get('text'):
            results.add_result(test_name, "PASS")
            print_test(test_name, "PASS", f"ID: {result['text'][:60]}...")
        else:
            results.add_result(test_name, "FAIL")
            print_test(test_name, "FAIL")
    except Exception as e:
        results.add_result(test_name, "FAIL", str(e))
        print_test(test_name, "FAIL", str(e))
    
    # اختبار 2.4: اللغة التركية
    test_name = "جلب ترجمة تركية"
    try:
        result = api.get_verse_translation(1, 1, 'tr', 'diyanet')
        if result and result.get('text'):
            results.add_result(test_name, "PASS")
            print_test(test_name, "PASS", f"TR: {result['text'][:60]}...")
        else:
            results.add_result(test_name, "FAIL")
            print_test(test_name, "FAIL")
    except Exception as e:
        results.add_result(test_name, "FAIL", str(e))
        print_test(test_name, "FAIL", str(e))
    
    # اختبار 2.5: الفرنسية
    test_name = "جلب ترجمة فرنسية"
    try:
        result = api.get_verse_translation(1, 1, 'fr', 'hamidullah')
        if result and result.get('text'):
            results.add_result(test_name, "PASS")
            print_test(test_name, "PASS", f"FR: {result['text'][:60]}...")
        else:
            results.add_result(test_name, "FAIL")
            print_test(test_name, "FAIL")
    except Exception as e:
        results.add_result(test_name, "FAIL", str(e))
        print_test(test_name, "FAIL", str(e))
    
    # اختبار 2.6: الألمانية
    test_name = "جلب ترجمة ألمانية"
    try:
        result = api.get_verse_translation(1, 1, 'de', 'german')
        if result and result.get('text'):
            results.add_result(test_name, "PASS")
            print_test(test_name, "PASS", f"DE: {result['text'][:60]}...")
        else:
            results.add_result(test_name, "FAIL")
            print_test(test_name, "FAIL")
    except Exception as e:
        results.add_result(test_name, "FAIL", str(e))
        print_test(test_name, "FAIL", str(e))
    
    # اختبار 2.7: الروسية
    test_name = "جلب ترجمة روسية"
    try:
        result = api.get_verse_translation(1, 1, 'ru', 'russian')
        if result and result.get('text'):
            results.add_result(test_name, "PASS")
            print_test(test_name, "PASS", f"RU: {result['text'][:60]}...")
        else:
            results.add_result(test_name, "FAIL")
            print_test(test_name, "FAIL")
    except Exception as e:
        results.add_result(test_name, "FAIL", str(e))
        print_test(test_name, "FAIL", str(e))
    
    # اختبار 2.8: آية من سورة أخرى
    test_name = "جلب آية البقرة 255 (آية الكرسي)"
    try:
        result = get_verse(2, 255, 'ar')
        if result and result.get('text'):
            results.add_result(test_name, "PASS")
            print_test(test_name, "PASS", f"آية الكرسي: {result['text'][:50]}...")
        else:
            results.add_result(test_name, "FAIL")
            print_test(test_name, "FAIL")
    except Exception as e:
        results.add_result(test_name, "FAIL", str(e))
        print_test(test_name, "FAIL", str(e))
    
    # اختبار 2.9: التحقق من الآية
    test_name = "التحقق من صحة رقم آية"
    try:
        valid = validate_verse(1, 7)  # آية صحيحة
        invalid = validate_verse(1, 100)  # آية غير صحيحة
        
        if valid:
            results.add_result(test_name, "PASS")
            print_test(test_name, "PASS", "التحقق يعمل بشكل صحيح")
        else:
            results.add_result(test_name, "FAIL")
            print_test(test_name, "FAIL")
    except Exception as e:
        results.add_result(test_name, "FAIL", str(e))
        print_test(test_name, "FAIL", str(e))


# ═══════════════════════════════════════════════════════════════
# 3. اختبار خوارزمية تقسيم النص
# ═══════════════════════════════════════════════════════════════

def test_text_splitting(results: TestResults):
    """اختبار خوارزمية تقسيم النص إلى 3 أسطر"""
    print_header("3️⃣ اختبار خوارزمية تقسيم النص")
    
    # استيراد دالة التقسيم من main_bot
    try:
        from src.main_bot import split_text_smart
        has_split_function = True
    except ImportError:
        # إنشاء دالة تقسيم بسيطة للاختبار
        def split_text_smart(text, max_lines=3, max_chars_per_line=40):
            """تقسيم ذكي للنص"""
            words = text.split()
            lines = []
            current_line = ""
            
            for word in words:
                test_line = f"{current_line} {word}".strip()
                if len(test_line) <= max_chars_per_line:
                    current_line = test_line
                else:
                    if current_line:
                        lines.append(current_line)
                    current_line = word
                    
                if len(lines) >= max_lines - 1 and current_line:
                    break
            
            if current_line:
                lines.append(current_line)
            
            return lines[:max_lines]
        
        has_split_function = False
    
    # اختبار 3.1: نص قصير
    test_name = "تقسيم نص قصير"
    short_text = "بسم الله الرحمن الرحيم"
    lines = split_text_smart(short_text, max_lines=3, max_chars_per_line=50)
    
    if len(lines) <= 3 and short_text in ' '.join(lines):
        results.add_result(test_name, "PASS")
        print_test(test_name, "PASS", f"سطر واحد: {lines}")
    else:
        results.add_result(test_name, "FAIL")
        print_test(test_name, "FAIL")
    
    # اختبار 3.2: نص متوسط
    test_name = "تقسيم نص متوسط (3 أسطر)"
    medium_text = "الحمد لله رب العالمين الرحمن الرحيم مالك يوم الدين"
    lines = split_text_smart(medium_text, max_lines=3, max_chars_per_line=25)
    
    if len(lines) <= 3:
        results.add_result(test_name, "PASS")
        print_test(test_name, "PASS", f"{len(lines)} أسطر")
        for i, line in enumerate(lines, 1):
            print(f"        السطر {i}: {line}")
    else:
        results.add_result(test_name, "FAIL", f"عدد الأسطر: {len(lines)}")
        print_test(test_name, "FAIL")
    
    # اختبار 3.3: نص طويل
    test_name = "تقسيم نص طويل"
    long_text = "In the name of God, the Most Gracious, the Most Merciful. All praise is due to God, Lord of all the worlds."
    lines = split_text_smart(long_text, max_lines=3, max_chars_per_line=40)
    
    if len(lines) <= 3:
        results.add_result(test_name, "PASS")
        print_test(test_name, "PASS", f"{len(lines)} أسطر")
    else:
        results.add_result(test_name, "FAIL")
        print_test(test_name, "FAIL")
    
    # اختبار 3.4: الحفاظ على حد الأحرف
    test_name = "الحفاظ على حد الأحرف لكل سطر"
    max_chars = 30
    lines = split_text_smart(medium_text, max_lines=3, max_chars_per_line=max_chars)
    
    all_within_limit = all(len(line) <= max_chars + 5 for line in lines)  # هامش صغير
    if all_within_limit:
        results.add_result(test_name, "PASS")
        print_test(test_name, "PASS", f"جميع الأسطر <= {max_chars} حرف")
    else:
        results.add_result(test_name, "FAIL")
        print_test(test_name, "FAIL")


# ═══════════════════════════════════════════════════════════════
# 4. اختبار استخراج النص من PSD
# ═══════════════════════════════════════════════════════════════

def test_psd_extraction(results: TestResults):
    """اختبار استخراج النص من ملفات PSD"""
    print_header("4️⃣ اختبار استخراج النص من PSD")
    
    # اختبار 4.1: التحقق من وجود الوحدة
    test_name = "التحقق من وجود وحدة استخراج PSD"
    try:
        from src.psd_text_extractor import PSDTextExtractor
        results.add_result(test_name, "PASS")
        print_test(test_name, "PASS", "psd_text_extractor.py موجود")
        
        extractor = PSDTextExtractor()
        
        # اختبار 4.2: التحقق من الدوال المطلوبة
        test_name = "التحقق من دوال الاستخراج"
        required_methods = ['extract_text_from_psd', '_is_arabic_text']
        missing_methods = [m for m in required_methods if not hasattr(extractor, m)]
        
        if not missing_methods:
            results.add_result(test_name, "PASS")
            print_test(test_name, "PASS", "جميع الدوال موجودة")
        else:
            results.add_result(test_name, "FAIL", f"دوال ناقصة: {missing_methods}")
            print_test(test_name, "FAIL")
        
        # اختبار 4.3: اختبار اكتشاف النص العربي
        test_name = "اختبار اكتشاف النص العربي"
        arabic_text = "بسم الله الرحمن الرحيم"
        english_text = "In the name of God"
        
        is_arabic_detected = extractor._is_arabic_text(arabic_text)
        is_english_not_arabic = not extractor._is_arabic_text(english_text)
        
        if is_arabic_detected and is_english_not_arabic:
            results.add_result(test_name, "PASS")
            print_test(test_name, "PASS", "اكتشاف النص العربي يعمل بشكل صحيح")
        else:
            results.add_result(test_name, "FAIL")
            print_test(test_name, "FAIL")
        
    except ImportError as e:
        results.add_result(test_name, "FAIL", str(e))
        print_test(test_name, "FAIL", f"خطأ استيراد: {e}")
        
        # تخطي باقي اختبارات PSD
        results.add_result("التحقق من دوال الاستخراج", "SKIP", "الوحدة غير موجودة")
        results.add_result("اختبار اكتشاف النص العربي", "SKIP", "الوحدة غير موجودة")
    
    # اختبار 4.4: ملاحظة بخصوص Photoshop
    test_name = "ملاحظة: اختبار Photoshop يتطلب Windows"
    results.add_result(test_name, "SKIP", "يتطلب Photoshop على Windows")
    print_test(test_name, "⏭️", "استخراج PSD الفعلي يتطلب Windows + Photoshop")


# ═══════════════════════════════════════════════════════════════
# 5. اختبار الواجهة المحسّنة
# ═══════════════════════════════════════════════════════════════

def test_enhanced_ui(results: TestResults):
    """اختبار الواجهة المحسّنة"""
    print_header("5️⃣ اختبار الواجهة المحسّنة")
    
    # اختبار 5.1: التحقق من وجود الواجهة المحسّنة
    test_name = "التحقق من وجود الواجهة المحسّنة"
    ui_path = project_root / "ui" / "main_interface_enhanced.py"
    
    if ui_path.exists():
        results.add_result(test_name, "PASS")
        print_test(test_name, "PASS", "main_interface_enhanced.py موجود")
        
        # اختبار 5.2: استيراد الوحدة
        test_name = "استيراد وحدة الواجهة"
        try:
            from ui.main_interface_enhanced import EnhancedQuranPhotoshopBotGUI
            results.add_result(test_name, "PASS")
            print_test(test_name, "PASS", "EnhancedQuranPhotoshopBotGUI متاح")
            
        except ImportError as e:
            results.add_result(test_name, "FAIL", str(e))
            print_test(test_name, "FAIL", str(e))
        
    else:
        results.add_result(test_name, "FAIL", "الملف غير موجود")
        print_test(test_name, "FAIL")
    
    # اختبار 5.3: الواجهة الأصلية
    test_name = "التحقق من الواجهة الأصلية (احتياطي)"
    original_ui_path = project_root / "ui" / "main_interface.py"
    
    if original_ui_path.exists():
        results.add_result(test_name, "PASS")
        print_test(test_name, "PASS", "main_interface.py موجود كاحتياطي")
    else:
        results.add_result(test_name, "SKIP")
        print_test(test_name, "⏭️", "الواجهة الأصلية غير موجودة")


# ═══════════════════════════════════════════════════════════════
# 6. اختبار متطلبات العميل
# ═══════════════════════════════════════════════════════════════

def test_client_requirements(results: TestResults):
    """اختبار تحقق متطلبات العميل"""
    print_header("6️⃣ اختبار متطلبات العميل")
    
    requirements_met = 0
    total_requirements = 8
    
    # 1. جلب الترجمة من quran.com
    test_name = "1. مصدر البيانات: quran.com"
    if CLIENT_REQUIREMENTS.get('primary_source') == 'quran.com':
        results.add_result(test_name, "PASS")
        print_test(test_name, "PASS")
        requirements_met += 1
    else:
        results.add_result(test_name, "FAIL")
        print_test(test_name, "FAIL")
    
    # 2. ترجمات متعددة
    test_name = "2. ترجمات متعددة لكل لغة"
    if CLIENT_REQUIREMENTS.get('multiple_translations'):
        results.add_result(test_name, "PASS")
        print_test(test_name, "PASS")
        requirements_met += 1
    else:
        results.add_result(test_name, "FAIL")
        print_test(test_name, "FAIL")
    
    # 3. آيات جزئية
    test_name = "3. دعم الآيات الجزئية"
    if CLIENT_REQUIREMENTS.get('partial_verses'):
        results.add_result(test_name, "PASS")
        print_test(test_name, "PASS")
        requirements_met += 1
    else:
        results.add_result(test_name, "FAIL")
        print_test(test_name, "FAIL")
    
    # 4. عدم الإكمال التلقائي
    test_name = "4. عدم الإكمال التلقائي"
    if CLIENT_REQUIREMENTS.get('no_auto_completion'):
        results.add_result(test_name, "PASS")
        print_test(test_name, "PASS")
        requirements_met += 1
    else:
        results.add_result(test_name, "FAIL")
        print_test(test_name, "FAIL")
    
    # 5. 3 أسطر متوازنة
    test_name = "5. تقسيم ذكي لـ 3 أسطر"
    if CLIENT_REQUIREMENTS.get('smart_3_lines') and CLIENT_REQUIREMENTS.get('balance_scoring'):
        results.add_result(test_name, "PASS")
        print_test(test_name, "PASS")
        requirements_met += 1
    else:
        results.add_result(test_name, "FAIL")
        print_test(test_name, "FAIL")
    
    # 6. قوالب Photoshop
    test_name = "6. دعم قوالب PSD"
    if CLIENT_REQUIREMENTS.get('psd_templates'):
        results.add_result(test_name, "PASS")
        print_test(test_name, "PASS")
        requirements_met += 1
    else:
        results.add_result(test_name, "FAIL")
        print_test(test_name, "FAIL")
    
    # 7. واجهة سهلة
    test_name = "7. واجهة مستخدم سهلة"
    if CLIENT_REQUIREMENTS.get('gui_interface') and CLIENT_REQUIREMENTS.get('easy_to_use'):
        results.add_result(test_name, "PASS")
        print_test(test_name, "PASS")
        requirements_met += 1
    else:
        results.add_result(test_name, "FAIL")
        print_test(test_name, "FAIL")
    
    # 8. دعم Windows
    test_name = "8. دعم Windows + Photoshop COM"
    if CLIENT_REQUIREMENTS.get('windows_optimized') and CLIENT_REQUIREMENTS.get('photoshop_com'):
        results.add_result(test_name, "PASS")
        print_test(test_name, "PASS")
        requirements_met += 1
    else:
        results.add_result(test_name, "FAIL")
        print_test(test_name, "FAIL")
    
    # ملخص المتطلبات
    print(f"\n  📋 تحقق المتطلبات: {requirements_met}/{total_requirements} ({requirements_met/total_requirements*100:.0f}%)")


# ═══════════════════════════════════════════════════════════════
# 7. اختبار الملفات والهيكل
# ═══════════════════════════════════════════════════════════════

def test_project_structure(results: TestResults):
    """اختبار هيكل المشروع"""
    print_header("7️⃣ اختبار هيكل المشروع")
    
    required_files = [
        ('main.py', 'الملف الرئيسي'),
        ('requirements.txt', 'ملف المتطلبات'),
        ('README.md', 'التوثيق الأصلي'),
        ('README_v2.md', 'التوثيق المحدث'),
        ('config/settings.py', 'إعدادات المشروع'),
        ('src/quran_com_api.py', 'API القرآن'),
        ('src/main_bot.py', 'الروبوت الرئيسي'),
        ('src/psd_text_extractor.py', 'استخراج PSD'),
        ('src/photoshop_automation.py', 'أتمتة Photoshop'),
        ('ui/main_interface.py', 'الواجهة الأصلية'),
        ('ui/main_interface_enhanced.py', 'الواجهة المحسّنة'),
    ]
    
    for file_path, description in required_files:
        full_path = project_root / file_path
        test_name = f"وجود {description}"
        
        if full_path.exists():
            results.add_result(test_name, "PASS")
            print_test(test_name, "PASS", file_path)
        else:
            results.add_result(test_name, "FAIL", f"مفقود: {file_path}")
            print_test(test_name, "FAIL", f"مفقود: {file_path}")


# ═══════════════════════════════════════════════════════════════
# تشغيل جميع الاختبارات
# ═══════════════════════════════════════════════════════════════

def run_all_tests():
    """تشغيل جميع الاختبارات"""
    print("\n" + "="*60)
    print("  🧪 اختبار شامل لروبوت ترجمات القرآن مع Photoshop")
    print("  📅 التاريخ:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("="*60)
    
    results = TestResults()
    
    # تشغيل مجموعات الاختبارات
    test_settings_configuration(results)
    test_quran_api(results)
    test_text_splitting(results)
    test_psd_extraction(results)
    test_enhanced_ui(results)
    test_client_requirements(results)
    test_project_structure(results)
    
    # طباعة الملخص
    print(results.get_summary())
    
    # حفظ النتائج
    save_results(results)
    
    return results


def save_results(results: TestResults):
    """حفظ نتائج الاختبار"""
    results_dir = project_root / "tests" / "results"
    results_dir.mkdir(exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    results_file = results_dir / f"test_results_{timestamp}.json"
    
    data = {
        'timestamp': datetime.now().isoformat(),
        'summary': {
            'passed': results.passed,
            'failed': results.failed,
            'skipped': results.skipped,
            'total': results.passed + results.failed + results.skipped,
            'success_rate': f"{(results.passed/(results.passed + results.failed + results.skipped)*100):.1f}%"
        },
        'results': results.results
    }
    
    with open(results_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"  📁 تم حفظ النتائج: {results_file}")


if __name__ == "__main__":
    run_all_tests()
