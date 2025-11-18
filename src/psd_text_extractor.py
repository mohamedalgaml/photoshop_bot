#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
نظام استخراج النص من ملفات PSD
يتعرف على النص العربي في طبقات Photoshop تلقائياً

Author: MiniMax Agent
Created: 2025-11-19
Version: 1.0.0
"""

import re
from typing import Optional, List, Dict, Any
from pathlib import Path

# التحقق من توفر المكتبات
PSDTOOLS_AVAILABLE = False
WINDOWS_COM_AVAILABLE = False

try:
    from psd_tools import PSDImage
    PSDTOOLS_AVAILABLE = True
except ImportError:
    print("⚠️ مكتبة psd-tools غير متوفرة. قم بتثبيتها: pip install psd-tools")

try:
    import pythoncom
    from win32com.client import Dispatch
    WINDOWS_COM_AVAILABLE = True
except ImportError:
    pass


class PSDTextExtractor:
    """فئة لاستخراج النص من ملفات PSD"""
    
    def __init__(self):
        """تهيئة المستخرج"""
        self.psd_path = None
        self.extracted_texts = []
        
    def extract_text_from_psd(self, psd_path: str) -> List[Dict[str, Any]]:
        """
        استخراج جميع النصوص من ملف PSD
        
        Args:
            psd_path: مسار ملف PSD
            
        Returns:
            قائمة بالنصوص المستخرجة مع معلوماتها
        """
        self.psd_path = psd_path
        self.extracted_texts = []
        
        # التحقق من وجود الملف
        if not Path(psd_path).exists():
            print(f"❌ الملف غير موجود: {psd_path}")
            return []
        
        # محاولة استخدام psd-tools أولاً
        if PSDTOOLS_AVAILABLE:
            return self._extract_with_psdtools(psd_path)
        
        # محاولة استخدام COM API كبديل
        elif WINDOWS_COM_AVAILABLE:
            return self._extract_with_com(psd_path)
        
        else:
            print("❌ لا توجد مكتبات متاحة لاستخراج النص من PSD")
            return []
    
    def _extract_with_psdtools(self, psd_path: str) -> List[Dict[str, Any]]:
        """استخراج النص باستخدام psd-tools"""
        try:
            # فتح ملف PSD
            psd = PSDImage.open(psd_path)
            texts = []
            
            # البحث في جميع الطبقات
            for layer in psd.descendants():
                if layer.kind == 'type':  # طبقة نص
                    text_data = self._extract_layer_text(layer)
                    if text_data:
                        texts.append(text_data)
            
            self.extracted_texts = texts
            print(f"✅ تم استخراج {len(texts)} نص من الملف")
            return texts
            
        except Exception as e:
            print(f"❌ خطأ في استخراج النص: {e}")
            return []
    
    def _extract_layer_text(self, layer) -> Optional[Dict[str, Any]]:
        """استخراج النص من طبقة واحدة"""
        try:
            text_content = layer.text
            
            if not text_content or not text_content.strip():
                return None
            
            # معلومات الطبقة
            text_data = {
                'layer_name': layer.name,
                'text': text_content.strip(),
                'is_arabic': self._is_arabic_text(text_content),
                'char_count': len(text_content),
                'position': {
                    'left': layer.left if hasattr(layer, 'left') else 0,
                    'top': layer.top if hasattr(layer, 'top') else 0,
                    'width': layer.width if hasattr(layer, 'width') else 0,
                    'height': layer.height if hasattr(layer, 'height') else 0
                }
            }
            
            # محاولة استخراج معلومات الخط
            try:
                if hasattr(layer, 'engine_dict'):
                    engine = layer.engine_dict
                    if 'StyleRun' in engine and 'RunArray' in engine['StyleRun']:
                        style = engine['StyleRun']['RunArray'][0]['StyleSheet']['StyleSheetData']
                        text_data['font_name'] = style.get('Font', 'Unknown')
                        text_data['font_size'] = style.get('FontSize', 0)
            except:
                pass
            
            return text_data
            
        except Exception as e:
            print(f"⚠️ خطأ في استخراج نص الطبقة: {e}")
            return None
    
    def _extract_with_com(self, psd_path: str) -> List[Dict[str, Any]]:
        """استخراج النص باستخدام COM API"""
        try:
            pythoncom.CoInitialize()
            app = Dispatch("Photoshop.Application")
            
            # فتح الملف
            doc = app.Open(psd_path)
            texts = []
            
            # البحث في الطبقات
            for layer in doc.ArtLayers:
                if layer.Kind == 2:  # psTextLayer
                    try:
                        text_item = layer.TextItem
                        text_content = text_item.Contents
                        
                        if text_content and text_content.strip():
                            text_data = {
                                'layer_name': layer.Name,
                                'text': text_content.strip(),
                                'is_arabic': self._is_arabic_text(text_content),
                                'char_count': len(text_content),
                                'font_name': text_item.Font,
                                'font_size': text_item.Size
                            }
                            texts.append(text_data)
                    except:
                        pass
            
            # إغلاق الوثيقة
            doc.Close(2)  # 2 = doNotSaveChanges
            
            self.extracted_texts = texts
            print(f"✅ تم استخراج {len(texts)} نص من الملف")
            return texts
            
        except Exception as e:
            print(f"❌ خطأ في استخراج النص باستخدام COM: {e}")
            return []
    
    def _is_arabic_text(self, text: str) -> bool:
        """التحقق من كون النص عربي"""
        if not text:
            return False
        
        arabic_chars = sum(1 for char in text if self._is_arabic_char(char))
        return arabic_chars / len(text) > 0.3  # 30% على الأقل أحرف عربية
    
    def _is_arabic_char(self, char: str) -> bool:
        """التحقق من كون الحرف عربي"""
        return bool(re.search(r'[\u0600-\u06FF\u0750-\u077F\u08A0-\u08FF]', char))
    
    def get_arabic_texts_only(self) -> List[Dict[str, Any]]:
        """الحصول على النصوص العربية فقط"""
        return [text for text in self.extracted_texts if text.get('is_arabic', False)]
    
    def get_longest_text(self) -> Optional[Dict[str, Any]]:
        """الحصول على أطول نص مستخرج"""
        if not self.extracted_texts:
            return None
        
        return max(self.extracted_texts, key=lambda x: x.get('char_count', 0))
    
    def get_text_by_layer_name(self, layer_name: str) -> Optional[Dict[str, Any]]:
        """البحث عن نص بناءً على اسم الطبقة"""
        for text_data in self.extracted_texts:
            if text_data.get('layer_name', '').lower() == layer_name.lower():
                return text_data
        return None
    
    def suggest_translation_target(self) -> Optional[str]:
        """اقتراح النص المناسب للترجمة"""
        # أولوية للنصوص العربية
        arabic_texts = self.get_arabic_texts_only()
        
        if arabic_texts:
            # اختيار أطول نص عربي
            longest_arabic = max(arabic_texts, key=lambda x: x.get('char_count', 0))
            return longest_arabic.get('text')
        
        # إذا لم يوجد نص عربي، اختر أطول نص عموماً
        longest = self.get_longest_text()
        return longest.get('text') if longest else None
    
    def format_extraction_report(self) -> str:
        """إنشاء تقرير بالنصوص المستخرجة"""
        if not self.extracted_texts:
            return "❌ لم يتم استخراج أي نصوص"
        
        report = f"📊 تقرير استخراج النصوص من PSD\n"
        report += f"{'=' * 50}\n"
        report += f"📁 الملف: {Path(self.psd_path).name}\n"
        report += f"📝 عدد النصوص: {len(self.extracted_texts)}\n"
        report += f"🔤 نصوص عربية: {len(self.get_arabic_texts_only())}\n\n"
        
        for i, text_data in enumerate(self.extracted_texts, 1):
            report += f"--- نص #{i} ---\n"
            report += f"📌 الطبقة: {text_data.get('layer_name', 'غير معروف')}\n"
            report += f"📝 النص: {text_data.get('text', '')[:100]}...\n"
            report += f"🔤 عدد الأحرف: {text_data.get('char_count', 0)}\n"
            report += f"🌍 عربي: {'✅' if text_data.get('is_arabic') else '❌'}\n"
            
            if 'font_name' in text_data:
                report += f"🖋️ الخط: {text_data['font_name']}\n"
            if 'font_size' in text_data:
                report += f"📏 الحجم: {text_data['font_size']}\n"
            
            report += "\n"
        
        # اقتراح النص للترجمة
        suggested = self.suggest_translation_target()
        if suggested:
            report += f"💡 النص المقترح للترجمة:\n{suggested}\n"
        
        return report


def extract_text_from_psd_file(psd_path: str) -> List[Dict[str, Any]]:
    """
    دالة مساعدة لاستخراج النص من ملف PSD
    
    Args:
        psd_path: مسار ملف PSD
        
    Returns:
        قائمة بالنصوص المستخرجة
    """
    extractor = PSDTextExtractor()
    return extractor.extract_text_from_psd(psd_path)


def get_arabic_text_from_psd(psd_path: str) -> Optional[str]:
    """
    دالة مساعدة للحصول على النص العربي من PSD
    
    Args:
        psd_path: مسار ملف PSD
        
    Returns:
        النص العربي أو None
    """
    extractor = PSDTextExtractor()
    texts = extractor.extract_text_from_psd(psd_path)
    
    if texts:
        return extractor.suggest_translation_target()
    
    return None


# اختبار الوحدة
if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        psd_file = sys.argv[1]
        
        print("🔍 استخراج النص من ملف PSD...")
        print("=" * 50)
        
        extractor = PSDTextExtractor()
        texts = extractor.extract_text_from_psd(psd_file)
        
        if texts:
            print(extractor.format_extraction_report())
        else:
            print("❌ لم يتم العثور على نصوص في الملف")
    else:
        print("الاستخدام: python psd_text_extractor.py <path_to_psd_file>")
        print("\nمثال:")
        print("  python psd_text_extractor.py template.psd")
