#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
إعدادات بوت القرآن الفوتوغرافي
إعدادات الترجمات المدعومة والتكوين العام

Author: MiniMax Agent
Created: 2025-11-19
Version: 1.0.0
"""

# الترجمات المدعومة لكل لغة
QURAN_COM_TRANSLATIONS = {
    'ar': {
        'original': 'النص العربي الأصلي',
        'simple': 'النص العربي المبسط',
    },
    'en': {
        'pickthall': 'Pickthall - The Meaning of the Glorious Qur\'an',
        'sahih': 'Saheeh International (One World)',
        'yusuf': 'Yusuf Ali - The Holy Qur\'an',
        'sahih_yusuf': 'Saheeh International & Yusuf Ali',
    },
    'fr': {
        'hamidullah': 'Muhammad Hamidullah',
        'denis': 'Denis Marmonier', 
    },
    'es': {
        'spanish': 'Traducción del Corán al español',
        'julio': 'Julio Cortés',
    }
}

# إعدادات اللغة الافتراضية
DEFAULT_LANGUAGE_SETTINGS = {
    'ar': {
        'default_translation': 'original',
        'max_chars_per_line': 45,
        'font_family': 'Amiri, Arial Unicode MS, Arial',
        'font_size': 24,
        'direction': 'rtl',
        'encoding': 'utf-8'
    },
    'en': {
        'default_translation': 'sahih',
        'max_chars_per_line': 40,
        'font_family': 'Times New Roman, Arial',
        'font_size': 20,
        'direction': 'ltr',
        'encoding': 'utf-8'
    },
    'fr': {
        'default_translation': 'hamidullah',
        'max_chars_per_line': 40,
        'font_family': 'Times New Roman, Arial',
        'font_size': 20,
        'direction': 'ltr',
        'encoding': 'utf-8'
    },
    'es': {
        'default_translation': 'spanish',
        'max_chars_per_line': 40,
        'font_family': 'Times New Roman, Arial',
        'font_size': 20,
        'direction': 'ltr',
        'encoding': 'utf-8'
    }
}

# إعدادات Photoshop الافتراضية
PHOTOSHOP_DEFAULT_SETTINGS = {
    'document_size': {
        'width': 800,
        'height': 600,
        'resolution': 300,
        'mode': 'RGB'
    },
    'text_settings': {
        'font_family': 'Times New Roman',
        'font_size': 24,
        'color': 'black',
        'alignment': 'center',
        'line_spacing': 1.5
    },
    'layout': {
        'margin_top': 50,
        'margin_bottom': 50,
        'margin_left': 30,
        'margin_right': 30,
        'line_spacing': 1.2
    }
}

# إعدادات API
API_SETTINGS = {
    'timeout': 30,
    'max_retries': 3,
    'retry_delay': 2,
    'cache_duration': 3600,  # ساعة واحدة بالثواني
    'user_agent': 'QuranPhotoshopBot/1.0'
}

# قواعد التحقق من صحة الآيات
VERSE_VALIDATION_RULES = {
    'min_surah': 1,
    'max_surah': 114,
    'min_verse': 1,
    'max_verses_by_surah': {
        1: 7,    # الفاتحة
        2: 286,  # البقرة
        # يمكن إضافة المزيد...
        114: 6   # الناس
    }
}

# مسارات الملفات
FILE_PATHS = {
    'api_module': 'src/quran_com_api.py',
    'formatter_module': 'src/photoshop_automation.py',
    'main_script': 'main.py',
    'settings_file': 'config/quran_com_settings.py',
    'test_files': {
        'api_test': 'اختبار_quran_com_api.py',
        'formatting_test': 'اختبار_نظام_3_أسطر.py'
    }
}

# رسائل الحالة
STATUS_MESSAGES = {
    'success': {
        'ar': 'تمت العملية بنجاح',
        'en': 'Operation completed successfully',
        'fr': 'Opération terminée avec succès',
        'es': 'Operación completada con éxito'
    },
    'error': {
        'ar': 'حدث خطأ',
        'en': 'An error occurred',
        'fr': 'Une erreur s\'est produite',
        'es': 'Ocurrió un error'
    },
    'loading': {
        'ar': 'جاري التحميل...',
        'en': 'Loading...',
        'fr': 'Chargement...',
        'es': 'Cargando...'
    }
}

# إعدادات التصدير
EXPORT_SETTINGS = {
    'formats': {
        'photoshop': ['.psd'],
        'image': ['.png', '.jpg', '.jpeg'],
        'document': ['.pdf', '.docx']
    },
    'quality': {
        'high': 300,    # DPI
        'medium': 150,  # DPI
        'low': 72       # DPI
    }
}

# معلومات المشروع
PROJECT_INFO = {
    'name': 'QuranPhotoshopBot',
    'version': '1.0.0',
    'author': 'MiniMax Agent',
    'created': '2025-11-19',
    'description': 'نظام متكامل لجلب وتنسيق آيات القرآن الكريم في Adobe Photoshop',
    'features': [
        'جلب الترجمات من مصادر متعددة',
        'دعم 4 لغات (عربي، إنجليزي، فرنسي، إسباني)',
        'تقسيم ذكي على 3 أسطر متوازنة',
        'دعم الآيات الجزئية',
        'واجهة سهلة الاستخدام'
    ]
}

# دوال مساعدة
def get_language_settings(lang: str) -> dict:
    """الحصول على إعدادات لغة محددة"""
    return DEFAULT_LANGUAGE_SETTINGS.get(lang, DEFAULT_LANGUAGE_SETTINGS['ar'])

def get_translation_display_name(lang: str, translation_key: str) -> str:
    """الحصول على اسم عرض الترجمة"""
    if lang in QURAN_COM_TRANSLATIONS and translation_key in QURAN_COM_TRANSLATIONS[lang]:
        return QURAN_COM_TRANSLATIONS[lang][translation_key]
    return translation_key

def get_available_translations(lang: str) -> list:
    """الحصول على قائمة الترجمات المتاحة للغة"""
    if lang in QURAN_COM_TRANSLATIONS:
        return list(QURAN_COM_TRANSLATIONS[lang].keys())
    return []

def get_status_message(message_key: str, lang: str = 'ar') -> str:
    """الحصول على رسالة حالة"""
    if message_key in STATUS_MESSAGES:
        return STATUS_MESSAGES[message_key].get(lang, STATUS_MESSAGES[message_key]['ar'])
    return message_key

def validate_verse_number(surah: int, verse: int) -> bool:
    """التحقق من صحة رقم السورة والآية"""
    if not (VERSE_VALIDATION_RULES['min_surah'] <= surah <= VERSE_VALIDATION_RULES['max_surah']):
        return False
    
    if not (VERSE_VALIDATION_RULES['min_verse'] <= verse):
        return False
    
    # التحقق من الحد الأقصى للآيات في السورة
    if surah in VERSE_VALIDATION_RULES['max_verses_by_surah']:
        max_verses = VERSE_VALIDATION_RULES['max_verses_by_surah'][surah]
        if verse > max_verses:
            return False
    
    return True

# اختبارات سريعة
if __name__ == "__main__":
    print("🔧 اختبار إعدادات بوت القرآن")
    print("=" * 40)
    
    # اختبار إعدادات اللغات
    print("\n📋 إعدادات اللغات المدعومة:")
    for lang in ['ar', 'en', 'fr', 'es']:
        settings = get_language_settings(lang)
        print(f"   {lang}: {settings['default_translation']}")
    
    # اختبار الترجمات المتاحة
    print("\n🌍 الترجمات المتاحة:")
    for lang in ['ar', 'en', 'fr', 'es']:
        translations = get_available_translations(lang)
        print(f"   {lang}: {translations}")
    
    # اختبار التحقق من صحة الآيات
    print("\n✅ اختبارات صحة الآيات:")
    test_cases = [
        (1, 1, True),    # فاتحة الكتاب - صحيحة
        (114, 6, True),  # الناس - صحيحة
        (1, 10, False),  # الفاتحة - غير صحيحة (7 آيات فقط)
        (115, 1, False), # سورة غير موجودة
        (1, -1, False)   # رقم آية سالب
    ]
    
    for surah, verse, expected in test_cases:
        result = validate_verse_number(surah, verse)
        status = "✅" if result == expected else "❌"
        print(f"   {status} السورة {surah}:{verse} -> {result} (متوقع: {expected})")
    
    print("\n🎉 انتهى اختبار الإعدادات!")