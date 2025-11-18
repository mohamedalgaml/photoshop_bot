#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
API متكامل لجلب آيات القرآن الكريم من مصادر quran.com
Author: MiniMax Agent
Created: 2025-11-19
Version: 2.0.0
"""

import requests
import json
import time
from typing import Optional, Dict, Any, List
from dataclasses import dataclass


@dataclass
class VerseTranslation:
    """ترجمة آية مع معلومات إضافية"""
    surah: int
    verse: int
    text: str
    language: str
    translation: str
    source: str
    edition: str = ""
    edition_name: str = ""


class QuranCloudAPI:
    """API لجلب الترجمات من alquran.cloud (يعكس quran.com)"""
    
    def __init__(self):
        """تهيئة API"""
        self.base_url = "https://api.alquran.cloud/v1"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'QuranPhotoshopBot/1.0',
            'Accept': 'application/json'
        })
        
        # إعدادات إعادة المحاولة
        self.max_retries = 3
        self.retry_delay = 1.0
        
        # تعيين الترجمات المدعومة - موسّعة لـ 13 لغة
        self.supported_editions = {
            'ar': ['ar', 'ar.muyassar', 'ar.jalalayn'],
            'en': ['en.pickthall', 'en.sahih', 'en.yusuf', 'en.shakir', 'en.hilali', 'en.asad'],
            'id': ['id.indonesian', 'id.muntakhab'],
            'tr': ['tr.diyanet', 'tr.ozturk', 'tr.yuksel'],
            'fr': ['fr.hamidullah', 'fr.hamza'],
            'es': ['es.cortes', 'es.garcia', 'es.asad'],
            'de': ['de.bubenheim', 'de.khoury', 'de.zaidan'],
            'ru': ['ru.kuliev', 'ru.porokhova', 'ru.sablukov'],
            'ur': ['ur.jalandhry', 'ur.qadri', 'ur.najafi'],
            'fa': ['fa.ansarian', 'fa.fooladvand', 'fa.makarem'],
            'zh': ['zh.jian', 'zh.majian'],
            'ja': ['ja.japanese'],
            'ko': ['ko.korean']
        }
    
    def get_verse_translation(
        self, 
        surah: int, 
        verse: int, 
        lang: str = 'ar', 
        translation: str = 'original',
        max_chars: Optional[int] = None
    ) -> Optional[Dict[str, Any]]:
        """
        جلب ترجمة آية محددة
        
        Args:
            surah: رقم السورة
            verse: رقم الآية
            lang: اللغة (ar, en, fr, es)
            translation: نوع الترجمة
            max_chars: الحد الأقصى للأحرف (لآيات جزئية)
        
        Returns:
            dict: بيانات الآية مع النص والترجمة
        """
        try:
            # التحقق من صحة المعاملات
            if not self._validate_parameters(surah, verse, lang, translation):
                return None
            
            # تحديد معرف الترجمة المناسب
            edition = self._get_edition_id(lang, translation)
            if not edition:
                return None
            
            # بناء URL
            url = f"{self.base_url}/ayah/{surah}:{verse}/{edition}"
            
            # إرسال الطلب مع إعادة المحاولة
            response = self._make_request_with_retry(url)
            
            if not response or response.status_code != 200:
                return None
            
            # معالجة البيانات
            data = response.json()
            if data.get('code') != 200:
                return None
            
            verse_data = data.get('data', {})
            if not verse_data:
                return None
            
            # استخراج النص والترجمة
            text = verse_data.get('text', '')
            
            # تطبيق حد الأحرف إذا طُلب
            if max_chars and len(text) > max_chars:
                text = text[:max_chars].strip()
            
            # تحضير النتيجة
            result = {
                'surah': surah,
                'verse': verse,
                'text': text,
                'language': lang,
                'translation': translation,
                'edition': edition,
                'source': 'alquran.cloud',
                'edition_name': verse_data.get('edition', {}).get('name', ''),
                'surah_name': verse_data.get('surah', {}).get('name', ''),
                'revelation_type': verse_data.get('surah', {}).get('revelationType', ''),
                'number_in_surah': verse_data.get('numberInSurah', verse),
                ' juz': verse_data.get(' juz', 0),
                'manzil': verse_data.get('manzil', 0),
                'page': verse_data.get('page', 0),
                'hizb_quarter': verse_data.get('hizbQuarter', 0),
                'sajda': verse_data.get('sajda', False),
                'timestamp': int(time.time())
            }
            
            return result
            
        except Exception as e:
            print(f"خطأ في جلب الآية {surah}:{verse}: {str(e)}")
            return None
    
    def validate_verse(self, surah: int, verse: int) -> bool:
        """
        التحقق من صحة الآية
        
        Args:
            surah: رقم السورة
            verse: رقم الآية
        
        Returns:
            bool: True إذا كانت الآية صحيحة
        """
        try:
            # جلب آية قصيرة للاختبار
            result = self.get_verse_translation(
                surah=surah, 
                verse=verse, 
                lang='ar', 
                translation='original'
            )
            return result is not None
            
        except Exception:
            return False
    
    def get_available_translations(self, lang: str) -> List[str]:
        """
        الحصول على قائمة الترجمات المتاحة للغة
        
        Args:
            lang: اللغة
        
        Returns:
            list: قائمة الترجمات المتاحة
        """
        if lang in self.supported_editions:
            # تحويل معرفات الإصدارات إلى أسماء واضحة
            edition_names = []
            for edition in self.supported_editions[lang]:
                name = self._get_edition_display_name(lang, edition)
                edition_names.append(name)
            return edition_names
        return []
    
    def _validate_parameters(self, surah: int, verse: int, lang: str, translation: str) -> bool:
        """التحقق من صحة المعاملات"""
        # التحقق من السورة والآية
        if not (1 <= surah <= 114):
            return False
        if not (1 <= verse <= 6236):  # إجمالي آيات القرآن
            return False
        
        # التحقق من اللغة
        if lang not in self.supported_editions:
            return False
        
        # التحقق من الترجمة
        # بناء قائمة الترجمات الصحيحة للغة
        valid_translations = []
        if lang == 'ar':
            valid_translations = ['original']  # للغة العربية
        else:
            for edition in self.supported_editions[lang]:
                display_name = self._get_edition_display_name(lang, edition)
                valid_translations.append(display_name)
        
        if translation not in valid_translations:
            return False
        
        return True
    
    def _get_edition_id(self, lang: str, translation: str) -> Optional[str]:
        """الحصول على معرف الإصدار للترجمة"""
        if lang in self.supported_editions:
            # البحث عن الإصدار المطابق
            for edition in self.supported_editions[lang]:
                display_name = self._get_edition_display_name(lang, edition)
                if display_name == translation:
                    return edition
            # إذا لم نجد مطابقة، نستخدم الإصدار الأول
            return self.supported_editions[lang][0]
        return None
    
    def _get_edition_display_name(self, lang: str, edition: str) -> str:
        """الحصول على اسم عرض الإصدار"""
        # خريطة معرفات الإصدارات إلى أسماء واضحة - موسّعة
        edition_names = {
            'ar': {
                'ar': 'original',
                'ar.muyassar': 'muyassar',
                'ar.jalalayn': 'jalalayn'
            },
            'en': {
                'en.pickthall': 'pickthall',
                'en.sahih': 'sahih',
                'en.yusuf': 'yusuf',
                'en.shakir': 'shakir',
                'en.hilali': 'hilali_khan',
                'en.asad': 'dr_ghali'
            },
            'id': {
                'id.indonesian': 'indonesian',
                'id.muntakhab': 'king_fahad'
            },
            'tr': {
                'tr.diyanet': 'diyanet',
                'tr.ozturk': 'turkish_ozturk',
                'tr.yuksel': 'turkish_yuksel'
            },
            'fr': {
                'fr.hamidullah': 'hamidullah',
                'fr.hamza': 'french'
            },
            'es': {
                'es.cortes': 'spanish',
                'es.garcia': 'spanish_garcia',
                'es.asad': 'spanish_asad'
            },
            'de': {
                'de.bubenheim': 'german',
                'de.khoury': 'german_khoury',
                'de.zaidan': 'german_zaidan'
            },
            'ru': {
                'ru.kuliev': 'russian',
                'ru.porokhova': 'russian_porokhova',
                'ru.sablukov': 'russian_sablukov'
            },
            'ur': {
                'ur.jalandhry': 'urdu',
                'ur.qadri': 'urdu_jalandhry',
                'ur.najafi': 'urdu_ahmed_raza'
            },
            'fa': {
                'fa.ansarian': 'persian',
                'fa.fooladvand': 'persian_fooladvand',
                'fa.makarem': 'persian_makarem'
            },
            'zh': {
                'zh.jian': 'chinese',
                'zh.majian': 'chinese_simplified'
            },
            'ja': {
                'ja.japanese': 'japanese'
            },
            'ko': {
                'ko.korean': 'korean'
            }
        }
        
        if lang in edition_names and edition in edition_names[lang]:
            return edition_names[lang][edition]
        
        return translation
    
    def _make_request_with_retry(self, url: str, method: str = 'GET') -> Optional[requests.Response]:
        """إرسال طلب مع إعادة المحاولة"""
        for attempt in range(self.max_retries):
            try:
                if method.upper() == 'GET':
                    response = self.session.get(url, timeout=10)
                else:
                    response = self.session.post(url, timeout=10)
                
                return response
                
            except requests.exceptions.RequestException as e:
                if attempt == self.max_retries - 1:
                    print(f"فشل الطلب بعد {self.max_retries} محاولات: {str(e)}")
                    return None
                
                # انتظار قبل المحاولة مرة أخرى
                time.sleep(self.retry_delay * (attempt + 1))
        
        return None


class FawazAhmedAPI:
    """API احتياطي من fawazahmed0 (GitHub)"""
    
    def __init__(self):
        """تهيئة API"""
        self.base_url = "https://cdn.jsdelivr.net/gh/fawazahmed0/quran-api@1/editions"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'QuranPhotoshopBot/1.0',
            'Accept': 'application/json'
        })
        
        # ترجمات مدعومة
        self.supported_editions = {
            'eng': 'eng-muhammad-ali-jourabbi',
            'ara': 'ara-quran-quran',
            'fra': 'fra-denis-marmonier',
            'spa': 'spa-jesus-sanchez'
        }
    
    def get_verse_translation(
        self, 
        surah: int, 
        verse: int, 
        lang: str = 'ara', 
        translation: str = 'original',
        max_chars: Optional[int] = None
    ) -> Optional[Dict[str, Any]]:
        """جلب ترجمة آية من API احتياطي"""
        try:
            # تحويل معرف اللغة
            edition_key = self.supported_editions.get(lang)
            if not edition_key:
                return None
            
            # بناء URL
            url = f"{self.base_url}/{edition_key}/{surah}.json"
            
            response = self.session.get(url, timeout=10)
            if response.status_code != 200:
                return None
            
            data = response.json()
            surah_data = data.get(str(surah), [])
            
            if verse - 1 >= len(surah_data):
                return None
            
            verse_data = surah_data[verse - 1]
            text = verse_data.get('text', '')
            
            # تطبيق حد الأحرف
            if max_chars and len(text) > max_chars:
                text = text[:max_chars].strip()
            
            return {
                'surah': surah,
                'verse': verse,
                'text': text,
                'language': lang,
                'translation': translation,
                'edition': edition_key,
                'source': 'fawazahmed0',
                'timestamp': int(time.time())
            }
            
        except Exception as e:
            print(f"خطأ في API الاحتياطي: {str(e)}")
            return None


class QuranAPIManager:
    """مدير APIs متعددة للقرآن"""
    
    def __init__(self):
        """تهيئة مدير APIs"""
        self.apis = {
            'primary': QuranCloudAPI(),
            'backup': FawazAhmedAPI()
        }
    
    def get_verse_translation(
        self, 
        surah: int, 
        verse: int, 
        lang: str = 'ar', 
        translation: str = 'original',
        max_chars: Optional[int] = None
    ) -> Optional[Dict[str, Any]]:
        """
        جلب ترجمة آية باستخدام API أساسي مع بديل احتياطي
        
        Args:
            surah: رقم السورة
            verse: رقم الآية
            lang: اللغة
            translation: نوع الترجمة
            max_chars: الحد الأقصى للأحرف
        
        Returns:
            dict: بيانات الآية
        """
        # محاولة استخدام API الأساسي أولاً
        result = self.apis['primary'].get_verse_translation(
            surah, verse, lang, translation, max_chars
        )
        
        if result:
            return result
        
        # إذا فشل، استخدام API الاحتياطي
        result = self.apis['backup'].get_verse_translation(
            surah, verse, lang, translation, max_chars
        )
        
        return result


# إنشاء كائن عام للاستخدام
quran_api = QuranAPIManager()


# دوال مساعدة للاستخدام السريع
def get_verse(surah: int, verse: int, lang: str = 'ar', translation: str = 'original') -> Optional[Dict]:
    """دالة مساعدة لجلب آية"""
    return quran_api.get_verse_translation(surah, verse, lang, translation)


def get_verse_partial(surah: int, verse: int, max_chars: int = 50, lang: str = 'ar') -> Optional[Dict]:
    """دالة مساعدة لجلب آية جزئية"""
    return quran_api.get_verse_translation(surah, verse, lang, 'original', max_chars)


def validate_verse(surah: int, verse: int) -> bool:
    """دالة مساعدة للتحقق من صحة آية"""
    return quran_api.apis['primary'].validate_verse(surah, verse)


# اختبار سريع
if __name__ == "__main__":
    print("🧪 اختبار API القرآن")
    print("=" * 40)
    
    # اختبار جلب فاتحة الكتاب
    result = get_verse(1, 1, 'ar')
    if result:
        print(f"✅ نجحت العملية!")
        print(f"📖 الآية: {result['text']}")
        print(f"🔤 السورة: {result.get('surah_name', 'غير محدد')}")
    else:
        print("❌ فشل في جلب الآية")
    
    # اختبار جلب ترجمة إنجليزية
    result_en = get_verse(1, 1, 'en', 'pickthall')
    if result_en:
        print(f"🇺🇸 الترجمة الإنجليزية: {result_en['text']}")
    
    # اختبار آية جزئية
    result_partial = get_verse_partial(1, 1, 30, 'ar')
    if result_partial:
        print(f"✂️  الآية الجزئية: {result_partial['text']}")
    
    print("\n🎉 انتهى الاختبار!")