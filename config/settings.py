# ملف التكوين الرئيسي للمشروع
"""
إعدادات روبوت ترجمات القرآن مع Photoshop
"""

import os
from pathlib import Path

# المسارات
BASE_DIR = Path(__file__).parent
TEMPLATES_DIR = BASE_DIR / "templates"
DATA_DIR = BASE_DIR / "data"
CONFIG_DIR = BASE_DIR / "config"

# إنشاء المجلدات إذا لم تكن موجودة
TEMPLATES_DIR.mkdir(exist_ok=True)
DATA_DIR.mkdir(exist_ok=True)
CONFIG_DIR.mkdir(exist_ok=True)

# إعدادات API
QURAN_APIS = {
    "quranenc": {
        "base_url": "https://quranenc.com/api",
        "description": "Quran Encyclopedia API"
    },
    "alquran": {
        "base_url": "https://api.alquran.cloud/v1",
        "description": "Al-Quran Cloud API"
    },
    "quranapi": {
        "base_url": "https://alquran-api.pages.dev/api",
        "description": "Al-Quran API with multiple languages"
    },
    "quran_com": {
        "base_url": "https://cdn.jsdelivr.net/gh/fawazahmed0/quran-api@1",
        "description": "Quran.com API - Primary source with 90+ languages",
        "apis": {
            "fawazahmed": "https://cdn.jsdelivr.net/gh/fawazahmed0/quran-api@1",
            "alquran_pages": "https://alquran-api.pages.dev/api/quran"
        }
    }
}

# إعدادات Photoshop
PHOTOSHOP_CONFIG = {
    "app_name": "Photoshop",
    "layer_name": "Translation_Layer",  # اسم طبقة النص في PSD
    "font_layer": "Font_Layer",         # طبقة الخط (اختيارية)
    "timeout": 30,
    "retry_count": 3
}

# إعدادات النص
TEXT_CONFIG = {
    "max_lines": 3,
    "line_spacing": 1.2,
    "text_align": "center",
    "font_size_default": 16,
    "font_family": "Arial"
}

# إعدادات الواجهة
UI_CONFIG = {
    "title": "روبوت ترجمات القرآن مع Photoshop",
    "window_size": "600x700",
    "theme": "clam"
}

# قائمة اللغات المدعومة
SUPPORTED_LANGUAGES = {
    "ar": "العربية",
    "en": "English",
    "id": "Bahasa Indonesia", 
    "tr": "Türkçe",
    "fr": "Français",
    "es": "Español",
    "de": "Deutsch",
    "ru": "Русский",
    "zh": "中文",
    "ja": "日本語",
    "ko": "한국어"
}

# كود قاعدة البيانات المحلية
DATABASE_CONFIG = {
    "file": str(DATA_DIR / "translations_cache.db"),
    "tables": {
        "cached_translations": {
            "query": "VARCHAR(100)",
            "translation": "TEXT", 
            "language": "VARCHAR(10)",
            "timestamp": "DATETIME DEFAULT CURRENT_TIMESTAMP"
        }
    }
}

# الترجمات المدعومة لكل لغة - موسّعة بـ 40+ ترجمة
QURAN_COM_TRANSLATIONS = {
    'ar': {
        'original': 'النص العربي الأصلي',
        'simple': 'النص العربي المبسط',
        'muyassar': 'التفسير الميسر',
        'jalalayn': 'تفسير الجلالين',
    },
    'en': {
        'pickthall': 'Pickthall - The Meaning of the Glorious Qur\'an',
        'sahih': 'Saheeh International',
        'yusuf': 'Yusuf Ali - The Holy Qur\'an',
        'shakir': 'Shakir - M. H. Shakir',
        'dr_ghali': 'Dr. Ghali - Dr. Mustafa Khattab',
        'hilali_khan': 'Hilali & Khan - Noble Quran',
        'muhsin_khan': 'Muhsin Khan - The Meanings of the Noble Qur\'an',
    },
    'id': {
        'indonesian': 'Bahasa Indonesia - Kementerian Agama',
        'king_fahad': 'Terjemahan - Raja Fahd',
        'quraish_shihab': 'Quraish Shihab - Tafsir Al-Misbah',
    },
    'tr': {
        'diyanet': 'Diyanet İşleri - Turkish',
        'turkish': 'Türkçe Meal - Elmalılı Hamdi Yazır',
        'turkish_ozturk': 'Yaşar Nuri Öztürk - Turkish',
        'turkish_yuksel': 'Edip Yüksel - Turkish',
    },
    'fr': {
        'hamidullah': 'Muhammad Hamidullah',
        'french': 'Français - Jacques Berque',
        'french_rashid': 'Rashid Maash - Français',
    },
    'es': {
        'spanish': 'Traducción Española - Julio Cortés',
        'spanish_garcia': 'Muhammad Isa García - Español',
        'spanish_asad': 'Muhammad Asad - Español',
    },
    'de': {
        'german': 'Deutsch - Bubenheim & Elyas',
        'german_khoury': 'Adel Theodor Khoury - Deutsch',
        'german_zaidan': 'Amir Zaidan - Deutsch',
    },
    'ru': {
        'russian': 'Русский - Эльмир Кулиев',
        'russian_porokhova': 'Иман Валерия Порохова - Русский',
        'russian_sablukov': 'Гордий Саблуков - Русский',
    },
    'ur': {
        'urdu': 'اردو - مولانا محمد جوناگڑھی',
        'urdu_jalandhry': 'Fateh Muhammad Jalandhry - اردو',
        'urdu_ahmed_raza': 'احمد رضا خان - اردو',
    },
    'fa': {
        'persian': 'فارسی - حسین انصاریان',
        'persian_fooladvand': 'مهدی فولادوند - فارسی',
        'persian_makarem': 'ناصر مکارم شیرازی - فارسی',
    },
    'zh': {
        'chinese': '中文翻译 - Ma Jian',
        'chinese_simplified': '简体中文 - 马坚',
    },
    'ja': {
        'japanese': '日本語 - Japanese Translation',
    },
    'ko': {
        'korean': '한국어 번역 - Korean Translation',
    }
}

# إعدادات اللغة الافتراضية - جميع اللغات المدعومة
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
    'id': {
        'default_translation': 'indonesian',
        'max_chars_per_line': 42,
        'font_family': 'Times New Roman, Arial',
        'font_size': 20,
        'direction': 'ltr',
        'encoding': 'utf-8'
    },
    'tr': {
        'default_translation': 'diyanet',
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
    },
    'de': {
        'default_translation': 'german',
        'max_chars_per_line': 38,
        'font_family': 'Times New Roman, Arial',
        'font_size': 20,
        'direction': 'ltr',
        'encoding': 'utf-8'
    },
    'ru': {
        'default_translation': 'russian',
        'max_chars_per_line': 40,
        'font_family': 'Times New Roman, Arial Unicode MS',
        'font_size': 20,
        'direction': 'ltr',
        'encoding': 'utf-8'
    },
    'ur': {
        'default_translation': 'urdu',
        'max_chars_per_line': 45,
        'font_family': 'Jameel Noori Nastaleeq, Arial Unicode MS',
        'font_size': 24,
        'direction': 'rtl',
        'encoding': 'utf-8'
    },
    'fa': {
        'default_translation': 'persian',
        'max_chars_per_line': 45,
        'font_family': 'Nazanin, Arial Unicode MS',
        'font_size': 24,
        'direction': 'rtl',
        'encoding': 'utf-8'
    },
    'zh': {
        'default_translation': 'chinese',
        'max_chars_per_line': 35,
        'font_family': 'SimSun, Microsoft YaHei',
        'font_size': 20,
        'direction': 'ltr',
        'encoding': 'utf-8'
    },
    'ja': {
        'default_translation': 'japanese',
        'max_chars_per_line': 35,
        'font_family': 'MS Gothic, Yu Gothic',
        'font_size': 20,
        'direction': 'ltr',
        'encoding': 'utf-8'
    },
    'ko': {
        'default_translation': 'korean',
        'max_chars_per_line': 35,
        'font_family': 'Malgun Gothic, Gulim',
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
        'line_spacing': 1.2
    },
    'layer_settings': {
        'blend_mode': 'normal',
        'opacity': 100,
        'visible': True
    }
}

# متطلبات العميل الكاملة (مدمج)
CLIENT_REQUIREMENTS = {
    # 1. جلب الترجمة من موقع quran.com
    "primary_source": "quran.com",
    "backup_sources": ["alquran.cloud", "quranapi.pages.dev"],
    
    # 2. اختيار ترجمة محددة
    "multiple_translations": True,
    "translations_per_language": 6,
    
    # 3. دعم آيات جزئية
    "partial_verses": True,
    "max_chars_feature": True,
    
    # 4. عدم الإكمال التلقائي
    "no_auto_completion": True,
    
    # 5. 3 أسطر متوازنة
    "smart_3_lines": True,
    "balance_scoring": True,
    
    # 6. قوالب Photoshop
    "psd_templates": True,
    "auto_layer_detection": True,
    
    # 7. واجهة بسيطة
    "gui_interface": True,
    "easy_to_use": True,
    
    # 8. Windows support
    "windows_optimized": True,
    "photoshop_com": True
}

# إعدادات النص والتوازن
TEXT_FORMATTING_CONFIG = {
    "max_lines": 3,
    "balance_threshold": 0.7,
    "preferred_break_chars": ".,;:!?،؛؟!",
    "unbreakable_patterns": [
        r'\bاللَّه\b', r'\bالله\b', r'\bالرَّحْمَٰن\b', r'\bالرَّحِيم\b'
    ],
    "arabic_optimized": True,
    "rtl_support": True
}