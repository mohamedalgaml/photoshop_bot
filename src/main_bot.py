#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
البوت الرئيسي للقرآن الفوتوغرافي الذكي
نظام متكامل لجلب وتنسيق آيات القرآن في Photoshop

Author: MiniMax Agent
Created: 2025-11-19
Version: 1.0.0
"""

import sys
import os
from typing import Optional, Tuple, List, Dict
from dataclasses import dataclass

# إضافة مسار المجلدات
current_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(current_dir, 'src')
config_dir = os.path.join(current_dir, 'config')
sys.path.extend([src_dir, config_dir])

from quran_com_api import QuranAPIManager
from photoshop_automation import format_text_to_3_lines, TextFormattingResult
from quran_com_settings import QURAN_COM_TRANSLATIONS


@dataclass
class VerseRequest:
    """طلب جلب آية"""
    surah: int
    verse: int
    language: str = 'ar'
    translation: str = 'original'
    max_chars: Optional[int] = None
    format_3_lines: bool = True
    max_chars_per_line: int = 45


@dataclass
class VerseResult:
    """نتيجة جلب آية"""
    success: bool
    original_text: str = ""
    formatted_lines: List[str] = None
    formatting_result: TextFormattingResult = None
    translation_info: Dict = None
    error_message: str = ""


class QuranPhotoshopBot:
    """البوت الرئيسي للقرآن الفوتوغرافي"""
    
    def __init__(self):
        """تهيئة البوت"""
        self.api = QuranAPIManager()
        self.supported_languages = ['ar', 'en', 'id', 'tr', 'fr', 'es', 'de', 'ru', 'ur', 'fa', 'zh', 'ja', 'ko']
        self.default_settings = {
            'arabic': {
                'max_chars_per_line': 45,
                'prefer_arabic_balance': True,
                'preserve_meaning': True
            },
            'english': {
                'max_chars_per_line': 40,
                'prefer_arabic_balance': False,
                'preserve_meaning': True
            },
            'indonesian': {
                'max_chars_per_line': 42,
                'prefer_arabic_balance': False,
                'preserve_meaning': True
            },
            'turkish': {
                'max_chars_per_line': 40,
                'prefer_arabic_balance': False,
                'preserve_meaning': True
            },
            'french': {
                'max_chars_per_line': 40,
                'prefer_arabic_balance': False,
                'preserve_meaning': True
            },
            'spanish': {
                'max_chars_per_line': 40,
                'prefer_arabic_balance': False,
                'preserve_meaning': True
            },
            'german': {
                'max_chars_per_line': 38,
                'prefer_arabic_balance': False,
                'preserve_meaning': True
            },
            'russian': {
                'max_chars_per_line': 40,
                'prefer_arabic_balance': False,
                'preserve_meaning': True
            },
            'urdu': {
                'max_chars_per_line': 45,
                'prefer_arabic_balance': True,
                'preserve_meaning': True
            },
            'persian': {
                'max_chars_per_line': 45,
                'prefer_arabic_balance': True,
                'preserve_meaning': True
            },
            'chinese': {
                'max_chars_per_line': 35,
                'prefer_arabic_balance': False,
                'preserve_meaning': True
            },
            'japanese': {
                'max_chars_per_line': 35,
                'prefer_arabic_balance': False,
                'preserve_meaning': True
            },
            'korean': {
                'max_chars_per_line': 35,
                'prefer_arabic_balance': False,
                'preserve_meaning': True
            }
        }
    
    def get_verse(self, request: VerseRequest) -> VerseResult:
        """
        جلب آية وتنسيقها
        
        Args:
            request: طلب جلب الآية
            
        Returns:
            VerseResult: نتيجة جلب الآية
        """
        try:
            # التحقق من صحة المعاملات
            if not self._validate_request(request):
                return VerseResult(
                    success=False,
                    error_message="معاملات غير صحيحة للآية المطلوبة"
                )
            
            # جلب الآية من API
            verse_data = self.api.get_verse_translation(
                surah=request.surah,
                verse=request.verse,
                lang=request.language,
                translation=request.translation,
                max_chars=request.max_chars
            )
            
            if not verse_data:
                return VerseResult(
                    success=False,
                    error_message=f"تعذر جلب الآية {request.surah}:{request.verse}"
                )
            
            # النص الأصلي
            original_text = verse_data.get('text', '')
            
            if not original_text:
                return VerseResult(
                    success=False,
                    error_message="النص فارغ من المصدر"
                )
            
            # معلومات الترجمة
            translation_info = {
                'surah': request.surah,
                'verse': request.verse,
                'language': request.language,
                'translation': request.translation,
                'source': verse_data.get('source', 'alquran.cloud')
            }
            
            # إذا كان مطلوب تنسيق النص على 3 أسطر
            if request.format_3_lines:
                settings = self._get_language_settings(request.language)
                
                formatting_result = format_text_to_3_lines(
                    text=original_text,
                    max_chars_per_line=request.max_chars_per_line,
                    prefer_arabic_balance=settings['prefer_arabic_balance'],
                    preserve_meaning=settings['preserve_meaning']
                )
                
                return VerseResult(
                    success=True,
                    original_text=original_text,
                    formatted_lines=formatting_result.formatted_lines,
                    formatting_result=formatting_result,
                    translation_info=translation_info
                )
            else:
                return VerseResult(
                    success=True,
                    original_text=original_text,
                    formatted_lines=[original_text],
                    translation_info=translation_info
                )
                
        except Exception as e:
            return VerseResult(
                success=False,
                error_message=f"خطأ في جلب الآية: {str(e)}"
            )
    
    def _validate_request(self, request: VerseRequest) -> bool:
        """التحقق من صحة الطلب"""
        # التحقق من صحة السورة والآية
        if not (1 <= request.surah <= 114):
            return False
        if not (1 <= request.verse <= 6236):  # إجمالي آيات القرآن
            return False
        
        # التحقق من اللغة
        if request.language not in self.supported_languages:
            return False
        
        # التحقق من الترجمة
        if request.language in QURAN_COM_TRANSLATIONS:
            if request.translation not in QURAN_COM_TRANSLATIONS[request.language]:
                return False
        else:
            return False
        
        return True
    
    def _get_language_settings(self, language: str) -> Dict:
        """الحصول على إعدادات اللغة"""
        language_map = {
            'ar': 'arabic',
            'en': 'english',
            'id': 'indonesian',
            'tr': 'turkish',
            'fr': 'french',
            'es': 'spanish',
            'de': 'german',
            'ru': 'russian',
            'ur': 'urdu',
            'fa': 'persian',
            'zh': 'chinese',
            'ja': 'japanese',
            'ko': 'korean'
        }
        
        settings_key = language_map.get(language, 'english')
        return self.default_settings.get(settings_key, self.default_settings['arabic'])
    
    def get_supported_translations(self, language: str) -> List[str]:
        """الحصول على الترجمات المدعومة للغة"""
        if language in QURAN_COM_TRANSLATIONS:
            return list(QURAN_COM_TRANSLATIONS[language].keys())
        return []
    
    def format_for_photoshop(
        self, 
        text: str, 
        language: str = 'ar',
        max_chars_per_line: int = None
    ) -> TextFormattingResult:
        """
        تنسيق نص مباشرة لـ Photoshop
        
        Args:
            text: النص المراد تنسيقه
            language: لغة النص
            max_chars_per_line: الحد الأقصى للأحرف في كل سطر
            
        Returns:
            TextFormattingResult: نتيجة التنسيق
        """
        if max_chars_per_line is None:
            settings = self._get_language_settings(language)
            max_chars_per_line = settings['max_chars_per_line']
        
        return format_text_to_3_lines(
            text=text,
            max_chars_per_line=max_chars_per_line,
            prefer_arabic_balance=(language == 'ar'),
            preserve_meaning=True
        )
    
    def batch_get_verses(
        self, 
        requests: List[VerseRequest]
    ) -> List[VerseResult]:
        """جلب عدة آيات في طلب واحد"""
        results = []
        
        for request in requests:
            result = self.get_verse(request)
            results.append(result)
        
        return results
    
    def get_verse_info(self, surah: int, verse: int) -> Dict:
        """الحصول على معلومات الآية الأساسية"""
        try:
            # جلب النص العربي الأصلي كمرجع
            verse_data = self.api.get_verse_translation(
                surah=surah,
                verse=verse,
                lang='ar',
                translation='original'
            )
            
            if verse_data:
                return {
                    'surah': surah,
                    'verse': verse,
                    'text': verse_data.get('text', ''),
                    'available_languages': self.supported_languages,
                    'source': verse_data.get('source', 'alquran.cloud')
                }
            
        except Exception as e:
            pass
        
        return {
            'surah': surah,
            'verse': verse,
            'text': '',
            'available_languages': self.supported_languages,
            'source': 'alquran.cloud'
        }


# دوال مساعدة للاستخدام السهل
def get_quran_verse(
    surah: int, 
    verse: int, 
    language: str = 'ar', 
    translation: str = 'original'
) -> VerseResult:
    """
    دالة مساعدة لجلب آية بسرعة
    
    Args:
        surah: رقم السورة
        verse: رقم الآية
        language: اللغة (ar, en, fr, es)
        translation: نوع الترجمة
    
    Returns:
        VerseResult: نتيجة جلب الآية
    """
    bot = QuranPhotoshopBot()
    request = VerseRequest(
        surah=surah,
        verse=verse,
        language=language,
        translation=translation
    )
    return bot.get_verse(request)


def format_text_lines(text: str, language: str = 'ar') -> List[str]:
    """
    دالة مساعدة لتنسيق نص على 3 أسطر
    
    Args:
        text: النص المراد تنسيقه
        language: لغة النص
    
    Returns:
        List[str]: النص مقسم على 3 أسطر
    """
    bot = QuranPhotoshopBot()
    result = bot.format_for_photoshop(text, language)
    return result.formatted_lines


# مثال على الاستخدام
def demo():
    """عرض توضيحي للوظائف"""
    print("🎯 عرض توضيحي لبوت القرآن الفوتوغرافي")
    print("=" * 50)
    
    # إنشاء البوت
    bot = QuranPhotoshopBot()
    
    # مثال 1: جلب آية كاملة بتنسيق 3 أسطر
    print("\n📖 مثال 1: جلب فاتحة الكتاب")
    request1 = VerseRequest(
        surah=1, verse=1,
        language='ar', translation='original'
    )
    result1 = bot.get_verse(request1)
    
    if result1.success:
        print(f"✅ نجحت العملية!")
        print(f"📝 النص الأصلي: {result1.original_text}")
        print(f"📋 التنسيق على 3 أسطر:")
        for i, line in enumerate(result1.formatted_lines, 1):
            print(f"   {i}. {line}")
        print(f"⚖️  درجة التوازن: {result1.formatting_result.balance_score:.3f}")
    else:
        print(f"❌ فشل: {result1.error_message}")
    
    # مثال 2: ترجمة إنجليزية
    print("\n🇺🇸 مثال 2: ترجمة إنجليزية")
    request2 = VerseRequest(
        surah=1, verse=1,
        language='en', translation='pickthall'
    )
    result2 = bot.get_verse(request2)
    
    if result2.success:
        print(f"✅ نجحت العملية!")
        print(f"📝 النص الأصلي: {result2.original_text}")
        print(f"📋 التنسيق على 3 أسطر:")
        for i, line in enumerate(result2.formatted_lines, 1):
            print(f"   {i}. {line}")
    
    # مثال 3: آية جزئية
    print("\n✂️  مثال 3: آية جزئية")
    request3 = VerseRequest(
        surah=1, verse=1,
        language='ar', translation='original',
        max_chars=30
    )
    result3 = bot.get_verse(request3)
    
    if result3.success:
        print(f"✅ نجحت العملية!")
        print(f"📝 النص الجزئي: {result3.original_text}")
        print(f"📋 التنسيق على 3 أسطر:")
        for i, line in enumerate(result3.formatted_lines, 1):
            print(f"   {i}. {line}")
    
    # مثال 4: تنسيق نص مباشر
    print("\n🎨 مثال 4: تنسيق نص مباشر")
    custom_text = "بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ الْحَمْدُ لِلَّهِ رَبِّ الْعَالَمِينَ"
    formatted = bot.format_for_photoshop(custom_text, 'ar')
    
    print(f"📝 النص الأصلي: {custom_text}")
    print(f"📋 التنسيق على 3 أسطر:")
    for i, line in enumerate(formatted.formatted_lines, 1):
        print(f"   {i}. {line}")
    print(f"⚖️  درجة التوازن: {formatted.balance_score:.3f}")
    
    print("\n🎉 انتهى العرض التوضيحي!")


if __name__ == "__main__":
    # تشغيل العرض التوضيحي
    demo()