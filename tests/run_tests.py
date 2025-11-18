#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
اختبارات شاملة للمشروع المدمج - روبوت ترجمات القرآن مع Photoshop
Comprehensive Tests for Quran Translation Photoshop Bot - Ultimate Integrated Version

Author: MiniMax Agent
Created: 2025-11-19
Version: 2.0.0 (Ultimate)
"""

import sys
import os
from pathlib import Path

# إضافة المسارات
current_dir = Path(__file__).parent
project_root = current_dir.parent  # المجلد الرئيسي
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "src"))
sys.path.insert(0, str(project_root / "config"))
sys.path.insert(0, str(project_root / "ui"))

def test_imports():
    """اختبار استيراد الوحدات الأساسية"""
    print("🔍 اختبار استيراد الوحدات...")
    
    try:
        from src.quran_com_api import QuranAPIManager
        print("✅ API القرآن - نجح")
    except Exception as e:
        print(f"❌ API القرآن - خطأ: {e}")
        return False
    
    try:
        from src.photoshop_automation import format_text_to_3_lines
        print("✅ نظام التقسيم الذكي - نجح")
    except Exception as e:
        print(f"❌ نظام التقسيم الذكي - خطأ: {e}")
        return False
    
    try:
        import config.settings
        print("✅ الإعدادات المدمجة - نجح")
    except Exception as e:
        print(f"❌ الإعدادات المدمجة - خطأ: {e}")
        return False
    
    try:
        from src.main_bot import QuranPhotoshopBot, VerseRequest
        print("✅ البوت الرئيسي - نجح")
    except Exception as e:
        print(f"❌ البوت الرئيسي - خطأ: {e}")
        return False
    
    # اختبار الواجهة (اختياري)
    try:
        import tkinter
        from ui.main_interface import QuranPhotoshopBotGUI
        print("✅ واجهة المستخدم - نجح")
    except Exception as e:
        print(f"⚠️ واجهة المستخدم - تحذير: {e}")
    
    return True

def test_api_functionality():
    """اختبار وظائف API"""
    print("\n🌐 اختبار وظائف API...")
    
    try:
        from src.quran_com_api import QuranAPIManager
        
        api = QuranAPIManager()
        
        # اختبار جلب فاتحة الكتاب
        result = api.get_verse_translation(1, 1, 'ar', 'original')
        
        if result and 'text' in result and len(result['text']) > 0:
            print("✅ جلب الآيات - نجح")
            print(f"   📝 النص: {result['text'][:30]}...")
            return True
        else:
            print("❌ جلب الآيات - فشل في الحصول على النص")
            return False
            
    except Exception as e:
        print(f"❌ اختبار API - خطأ: {e}")
        return False

def test_text_formatting():
    """اختبار نظام التقسيم الذكي"""
    print("\n📝 اختبار نظام التقسيم الذكي...")
    
    try:
        from src.photoshop_automation import format_text_to_3_lines
        
        # اختبار نص عربي
        arabic_text = "بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ الْحَمْدُ لِلَّهِ رَبِّ الْعَالَمِينَ"
        arabic_result = format_text_to_3_lines(arabic_text, max_chars_per_line=30)
        
        if len(arabic_result.formatted_lines) <= 3:
            print("✅ تقسيم النص العربي - نجح")
            print(f"   📏 عدد الأسطر: {len(arabic_result.formatted_lines)}")
            print(f"   ⚖️ درجة التوازن: {arabic_result.balance_score:.3f}")
        else:
            print("❌ تقسيم النص العربي - عدد أسطر زائد")
            return False
        
        # اختبار نص إنجليزي
        english_text = "In the name of Allah the Most Gracious the Most Merciful"
        english_result = format_text_to_3_lines(english_text, max_chars_per_line=30)
        
        if len(english_result.formatted_lines) <= 3:
            print("✅ تقسيم النص الإنجليزي - نجح")
            print(f"   📏 عدد الأسطر: {len(english_result.formatted_lines)}")
            return True
        else:
            print("❌ تقسيم النص الإنجليزي - عدد أسطر زائد")
            return False
            
    except Exception as e:
        print(f"❌ اختبار التقسيم - خطأ: {e}")
        return False

def test_main_bot():
    """اختبار البوت الرئيسي"""
    print("\n🤖 اختبار البوت الرئيسي...")
    
    try:
        import sys
        sys.path.insert(0, str(current_dir))
        sys.path.insert(0, str(current_dir / "src"))
        
        from src.main_bot import QuranPhotoshopBot, VerseRequest
        
        bot = QuranPhotoshopBot()
        
        request = VerseRequest(
            surah=1, verse=1,
            language='ar', translation='original',
            format_3_lines=True
        )
        
        result = bot.get_verse(request)
        
        if result.success:
            print("✅ البوت الرئيسي - نجح")
            print(f"   📝 النص: {result.original_text[:30]}...")
            print(f"   📏 الأسطر: {len(result.formatted_lines)}")
            return True
        else:
            print(f"❌ البوت الرئيسي - فشل: {result.error_message}")
            return False
            
    except Exception as e:
        print(f"❌ اختبار البوت الرئيسي - خطأ: {e}")
        return False

def test_settings():
    """اختبار الإعدادات المدمجة"""
    print("\n⚙️ اختبار الإعدادات المدمجة...")
    
    try:
        from config.settings import CLIENT_REQUIREMENTS
        
        import config.settings
        
        QURAN_COM_TRANSLATIONS = config.settings.QURAN_COM_TRANSLATIONS
        DEFAULT_LANGUAGE_SETTINGS = config.settings.DEFAULT_LANGUAGE_SETTINGS
        CLIENT_REQUIREMENTS = config.settings.CLIENT_REQUIREMENTS
        TEXT_FORMATTING_CONFIG = config.settings.TEXT_FORMATTING_CONFIG
        
        # التحقق من الترجمات
        assert 'ar' in QURAN_COM_TRANSLATIONS
        assert 'en' in QURAN_COM_TRANSLATIONS
        
        # التحقق من إعدادات اللغات
        assert 'ar' in DEFAULT_LANGUAGE_SETTINGS
        assert DEFAULT_LANGUAGE_SETTINGS['ar']['max_chars_per_line'] == 45
        
        # التحقق من متطلبات العميل
        assert CLIENT_REQUIREMENTS['no_auto_completion'] == True
        assert CLIENT_REQUIREMENTS['smart_3_lines'] == True
        
        print("✅ الإعدادات المدمجة - نجح")
        print(f"   🌍 اللغات المدعومة: {len(QURAN_COM_TRANSLATIONS)}")
        print(f"   🎯 متطلبات العميل: {len(CLIENT_REQUIREMENTS)}")
        return True
        
    except Exception as e:
        print(f"❌ اختبار الإعدادات - خطأ: {e}")
        return False

def test_file_structure():
    """اختبار هيكل الملفات"""
    print("\n📁 اختبار هيكل الملفات...")
    
    required_files = [
        "main.py",
        "requirements.txt", 
        "src/quran_com_api.py",
        "src/photoshop_automation.py",
        "config/settings.py",
        "config/quran_com_settings.py",
        "README.md"
    ]
    
    missing_files = []
    
    for file_path in required_files:
        if not (project_root / file_path).exists():
            missing_files.append(file_path)
    
    if missing_files:
        print(f"❌ ملفات مفقودة: {', '.join(missing_files)}")
        return False
    else:
        print("✅ هيكل الملفات - مكتمل")
        print(f"   📋 الملفات المطلوبة: {len(required_files)}")
        return True

def run_all_tests():
    """تشغيل جميع الاختبارات"""
    print("🧪 اختبار شامل للمشروع المدمج - روبوت ترجمات القرآن مع Photoshop")
    print("=" * 80)
    print(f"📅 تاريخ الاختبار: 2025-11-19")
    print(f"🔧 الإصدار: 2.0.0 (Ultimate)")
    print("=" * 80)
    
    tests = [
        ("استيراد الوحدات", test_imports),
        ("وظائف API", test_api_functionality),
        ("نظام التقسيم الذكي", test_text_formatting),
        ("البوت الرئيسي", test_main_bot),
        ("الإعدادات المدمجة", test_settings),
        ("هيكل الملفات", test_file_structure)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🔄 اختبار: {test_name}")
        print("-" * 50)
        
        if test_func():
            passed += 1
            print(f"✅ {test_name} - نجح")
        else:
            print(f"❌ {test_name} - فشل")
    
    # النتيجة النهائية
    print("\n" + "=" * 80)
    print("📊 نتائج الاختبار النهائي:")
    print(f"✅ اختبارات نجحت: {passed}/{total}")
    print(f"📈 نسبة النجاح: {(passed/total)*100:.1f}%")
    
    if passed == total:
        print("\n🎉 جميع الاختبارات نجحت! المشروع جاهز للاستخدام.")
        print("🚀 المشروع المدمج مكتمل 100%!")
    else:
        print(f"\n⚠️ يوجد {total-passed} اختبار فاشل. يرجى مراجعة الأخطاء.")
    
    print("=" * 80)
    return passed == total

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)