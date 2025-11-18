#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
البرنامج الرئيسي لروبوت ترجمات القرآن مع Photoshop - النسخة المدمجة النهائية
Main Program for Quran Translation Photoshop Bot - Ultimate Integrated Version

يجمع أفضل ما في المشروعين:
- واجهة GUI متطورة
- نظام التقسيم الذكي على 3 أسطر
- أتمتة Photoshop المتقدمة
- دعم متعدد اللغات والترجمات

Author: MiniMax Agent
Created: 2025-11-19
Version: 2.0.0 (Ultimate)
"""

import sys
import os
import argparse
from pathlib import Path

# إضافة المسارات
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))
sys.path.insert(0, str(current_dir / "src"))
sys.path.insert(0, str(current_dir / "ui"))
sys.path.insert(0, str(current_dir / "config"))

def run_gui():
    """تشغيل واجهة المستخدم الرسومية"""
    try:
        import tkinter as tk
        
        # محاولة استخدام الواجهة المحسّنة أولاً
        try:
            from ui.main_interface_enhanced import EnhancedQuranPhotoshopGUI
            
            print("🎯 تشغيل الواجهة المحسّنة...")
            root = tk.Tk()
            app = EnhancedQuranPhotoshopGUI(root)
            root.mainloop()
            return
        except ImportError:
            print("⚠️ الواجهة المحسّنة غير متوفرة، استخدام الواجهة القياسية...")
        
        # الواجهة القياسية كبديل
        from ui.main_interface import QuranPhotoshopBotGUI
        
        print("🎯 تشغيل واجهة المستخدم الرسومية...")
        root = tk.Tk()
        app = QuranPhotoshopBotGUI(root)
        root.mainloop()
        
    except ImportError as e:
        print(f"❌ خطأ في تحميل tkinter: {e}")
        print("💡 قم بتثبيت tkinter باستخدام: pip install tkinter")
        sys.exit(1)
    except Exception as e:
        print(f"❌ خطأ في تشغيل الواجهة: {e}")
        sys.exit(1)

def run_console():
    """تشغيل واجهة الأوامر"""
    try:
        from src.main_bot import QuranPhotoshopBot, VerseRequest
        
        print("🎯 تشغيل وضع الأوامر...")
        print("=" * 50)
        
        bot = QuranPhotoshopBot()
        
        # مثال سريع
        print("📖 مثال: جلب فاتحة الكتاب")
        request = VerseRequest(
            surah=1, verse=1,
            language='ar', translation='original',
            format_3_lines=True
        )
        
        result = bot.get_verse(request)
        
        if result.success:
            print("✅ نجحت العملية!")
            print(f"📝 النص الأصلي: {result.original_text[:50]}...")
            print("📋 التنسيق على 3 أسطر:")
            for i, line in enumerate(result.formatted_lines, 1):
                print(f"   {i}. {line}")
            print(f"⚖️ درجة التوازن: {result.formatting_result.balance_score:.3f}")
        else:
            print(f"❌ خطأ: {result.error_message}")
            
    except ImportError as e:
        print(f"❌ خطأ في تحميل الوحدات: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ خطأ في التشغيل: {e}")
        sys.exit(1)

def check_dependencies():
    """فحص المتطلبات الأساسية"""
    missing_deps = []
    
    # فحص المكتبات الأساسية
    try:
        import requests
    except ImportError:
        missing_deps.append("requests")
    
    try:
        import tkinter
    except ImportError:
        missing_deps.append("tkinter")
    
    try:
        import dataclasses
    except ImportError:
        missing_deps.append("dataclasses")
    
    # فحص مكتبات Windows (اختيارية)
    try:
        import win32com.client
        win32_available = True
    except ImportError:
        win32_available = False
        print("⚠️ تحذير: مكتبة win32com غير متوفرة (سأستخدم الوضع المحلي)")
    
    if missing_deps:
        print("❌ المكتبات المفقودة:", ", ".join(missing_deps))
        print("💡 قم بتثبيتها باستخدام: pip install -r requirements.txt")
        return False
    
    print("✅ جميع المتطلبات الأساسية متوفرة")
    return True

def run_tests():
    """تشغيل الاختبارات"""
    try:
        import subprocess
        result = subprocess.run([sys.executable, "tests/run_tests.py"], 
                              capture_output=True, text=True)
        print(result.stdout)
        if result.stderr:
            print("تحذيرات:", result.stderr)
    except Exception as e:
        print(f"❌ خطأ في تشغيل الاختبارات: {e}")

def main():
    """الدالة الرئيسية"""
    parser = argparse.ArgumentParser(
        description="روبوت ترجمات القرآن مع Photoshop - النسخة المدمجة النهائية",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
أمثلة الاستخدام:
  python main.py                    # تشغيل الواجهة الرسومية
  python main.py --console          # تشغيل وضع الأوامر
  python main.py --test             # تشغيل الاختبارات
  python main.py --check            # فحص المتطلبات
        """
    )
    
    parser.add_argument('--console', action='store_true', 
                       help='تشغيل وضع الأوامر بدلاً من الواجهة الرسومية')
    parser.add_argument('--test', action='store_true',
                       help='تشغيل اختبارات المشروع')
    parser.add_argument('--check', action='store_true',
                       help='فحص المتطلبات فقط')
    parser.add_argument('--version', action='version', version='2.0.0')
    
    args = parser.parse_args()
    
    # طباعة معلومات المشروع
    print("🎯 روبوت ترجمات القرآن مع Photoshop - النسخة المدمجة النهائية")
    print("=" * 70)
    print("📅 الإصدار: 2.0.0 (Ultimate)")
    print("👨‍💻 المطور: MiniMax Agent")
    print("📅 تاريخ الإنشاء: 2025-11-19")
    print("=" * 70)
    
    # فحص المتطلبات أولاً
    if not check_dependencies() and not args.check:
        sys.exit(1)
    
    if args.check:
        print("✅ تم فحص المتطلبات")
        return
    
    if args.test:
        print("🧪 تشغيل اختبارات المشروع...")
        run_tests()
        return
    
    if args.console:
        print("🖥️ تشغيل وضع الأوامر...")
        run_console()
        return
    
    # الوضع الافتراضي: تشغيل الواجهة الرسومية
    print("🎨 تشغيل الواجهة الرسومية...")
    run_gui()

if __name__ == "__main__":
    main()