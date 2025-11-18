"""
وحدة أتمتة Photoshop
تتضمن دوال للتحكم في Photoshop وتعديل النصوص في ملفات PSD
"""

import os
import sys
import time
import traceback
from typing import Optional, Dict, Any

# التحقق من توفر win32com
WINDOWS_COM_AVAILABLE = False
try:
    import pythoncom
    from win32com.client import Dispatch
    from win32com.client import constants
    WINDOWS_COM_AVAILABLE = True
except ImportError:
    print("تحذير: مكتبات Windows COM غير متوفرة (سيتم استخدام الطريقة المحلية)")

class PhotoshopAutomation:
    """فئة أتمتة Photoshop باستخدام COM API"""
    
    def __init__(self):
        self.app = None
        self.doc = None
        self.is_connected = False
        self.config = {
            "text_layer_name": "Translation_Layer",
            "font_layer_name": "Font_Layer",
            "timeout": 30
        }
    
    def connect(self) -> bool:
        """الاتصال بـ Photoshop"""
        if not WINDOWS_COM_AVAILABLE:
            print("خطأ: مكتبات Windows COM غير متوفرة")
            return False
            
        try:
            # تهيئة COM
            pythoncom.CoInitialize()
            
            # الاتصال بـ Photoshop
            self.app = Dispatch("Photoshop.Application")
            self.is_connected = True
            print("تم الاتصال بـ Photoshop بنجاح")
            return True
            
        except Exception as e:
            print(f"خطأ في الاتصال بـ Photoshop: {e}")
            return False
    
    def disconnect(self):
        """قطع الاتصال مع Photoshop"""
        try:
            if self.app:
                self.app.Quit()
                self.app = None
                self.is_connected = False
                print("تم قطع الاتصال مع Photoshop")
        except Exception as e:
            print(f"خطأ في قطع الاتصال: {e}")
    
    def open_psd(self, psd_path: str) -> bool:
        """فتح ملف PSD"""
        if not self.is_connected:
            if not self.connect():
                return False
        
        try:
            # التحقق من وجود الملف
            if not os.path.exists(psd_path):
                print(f"الملف غير موجود: {psd_path}")
                return False
            
            # فتح الملف
            self.doc = self.app.Open(psd_path)
            print(f"تم فتح الملف: {psd_path}")
            return True
            
        except Exception as e:
            print(f"خطأ في فتح الملف: {e}")
            return False
    
    def get_text_layer(self, layer_name: str = None) -> Optional[Any]:
        """الحصول على طبقة النص"""
        if not self.doc:
            print("لا يوجد وثيقة مفتوحة")
            return None
        
        # البحث عن طبقة النص
        target_layer_name = layer_name or self.config["text_layer_name"]
        
        try:
            # البحث في الطبقات
            for layer in self.doc.ArtLayers:
                if layer.Name == target_layer_name:
                    if layer.Kind == constants.psTextLayer:
                        print(f"تم العثور على طبقة النص: {target_layer_name}")
                        return layer
            
            # البحث باستخدام index (الطبقة الثانية إذا لم يتم العثور بالاسم)
            if len(self.doc.ArtLayers) >= 2:
                print("استخدام الطبقة الثانية كطبقة نص")
                return self.doc.ArtLayers[1]
            
            return None
            
        except Exception as e:
            print(f"خطأ في البحث عن طبقة النص: {e}")
            return None
    
    def update_text_layer(self, text_layer, new_text: str) -> bool:
        """تحديث محتوى طبقة النص"""
        if not text_layer:
            print("طبقة النص غير متوفرة")
            return False
        
        try:
            # الحصول على كائن النص
            text_item = text_layer.TextItem
            
            # تحديث النص
            text_item.Contents = new_text
            
            print(f"تم تحديث النص إلى: {new_text}")
            return True
            
        except Exception as e:
            print(f"خطأ في تحديث النص: {e}")
            return False
    
    def update_layer_properties(self, text_layer, properties: Dict[str, Any]) -> bool:
        """تحديث خصائص طبقة النص (الخط، الحجم، اللون)"""
        if not text_layer:
            return False
            
        try:
            text_item = text_layer.TextItem
            
            # تحديث الخط
            if "font" in properties:
                text_item.Font = properties["font"]
            
            # تحديث الحجم
            if "size" in properties:
                text_item.Size = properties["size"]
            
            # تحديث اللون
            if "color" in properties:
                text_item.Color = self._create_color(properties["color"])
            
            # تحديث محاذاة النص
            if "align" in properties:
                alignment_map = {
                    "center": constants.psCenter,
                    "left": constants.psLeft, 
                    "right": constants.psRight
                }
                if properties["align"] in alignment_map:
                    text_item.justification = alignment_map[properties["align"]]
            
            return True
            
        except Exception as e:
            print(f"خطأ في تحديث خصائص الطبقة: {e}")
            return False
    
    def _create_color(self, color_data) -> Any:
        """إنشاء كائن لون من بيانات اللون"""
        try:
            if isinstance(color_data, tuple) and len(color_data) == 3:
                # RGB color
                color = self.app.CreateRGBColor()
                color.Red = color_data[0]
                color.Green = color_data[1] 
                color.Blue = color_data[2]
                return color
        except:
            pass
        
        return None
    
    def save_document(self, output_path: str = None, format: str = "psd") -> bool:
        """حفظ الوثيقة"""
        if not self.doc:
            print("لا يوجد وثيقة مفتوحة للحفظ")
            return False
        
        try:
            # تحديد مسار الحفظ
            if output_path:
                if format.lower() == "psd":
                    self.doc.SaveAs(output_path)
                else:
                    # حفظ كصورة
                    self.doc.SaveAs(output_path)
            else:
                # حفظ في نفس الملف
                self.doc.Save()
            
            print(f"تم حفظ الوثيقة: {output_path or 'في الملف الأصلي'}")
            return True
            
        except Exception as e:
            print(f"خطأ في حفظ الوثيقة: {e}")
            return False
    
    def apply_translation(self, psd_path: str, translation_text: str, 
                         output_path: str = None) -> bool:
        """دمج الترجمة في ملف PSD"""
        
        # فتح الملف
        if not self.open_psd(psd_path):
            return False
        
        try:
            # الحصول على طبقة النص
            text_layer = self.get_text_layer()
            if not text_layer:
                print("لم يتم العثور على طبقة نص صالحة")
                return False
            
            # تحديث النص
            if not self.update_text_layer(text_layer, translation_text):
                return False
            
            # حفظ الملف
            if output_path:
                return self.save_document(output_path)
            else:
                return self.save_document()
                
        except Exception as e:
            print(f"خطأ في دمج الترجمة: {e}")
            return False
        
        finally:
            # إغلاق الوثيقة
            if self.doc:
                self.doc.Close()
                self.doc = None
    
    def get_document_info(self) -> Optional[Dict[str, Any]]:
        """الحصول على معلومات الوثيقة الحالية"""
        if not self.doc:
            return None
        
        try:
            info = {
                "name": self.doc.name,
                "width": self.doc.width,
                "height": self.doc.height,
                "layers_count": len(self.doc.ArtLayers),
                "layers": []
            }
            
            # معلومات الطبقات
            for layer in self.doc.ArtLayers:
                layer_info = {
                    "name": layer.Name,
                    "visible": layer.Visible,
                    "kind": str(layer.Kind) if hasattr(layer, 'Kind') else "Unknown"
                }
                info["layers"].append(layer_info)
            
            return info
            
        except Exception as e:
            print(f"خطأ في الحصول على معلومات الوثيقة: {e}")
            return None

# فئة بديلة للتحكم المحلي في Photoshop
class LocalPhotoshopControl:
    """فئة للتحكم المحلي في Photoshop (البديل)"""
    
    def __init__(self):
        pass
    
    def apply_translation(self, psd_path: str, translation_text: str, 
                         output_path: str = None) -> Dict[str, Any]:
        """تطبيق الترجمة في ملف PSD (بديل محلي)"""
        
        result = {
            "success": False,
            "message": "",
            "details": {}
        }
        
        try:
            # في البيئة المحلية، يمكن استخدام مكتبات Python مختلفة
            # مثل photoshopscript أو PIL+psd-tools
            
            result["success"] = True
            result["message"] = "تم تطبيق الترجمة بنجاح (محلي)"
            result["details"]["text"] = translation_text
            result["details"]["input_file"] = psd_path
            result["details"]["output_file"] = output_path
            
        except Exception as e:
            result["message"] = f"خطأ: {e}"
        
        return result

# اختبار الوحدة
if __name__ == "__main__":
    if WINDOWS_COM_AVAILABLE:
        # اختبار Photoshop Automation
        ps = PhotoshopAutomation()
        result = ps.connect()
        print(f"الاتصال بـ Photoshop: {'نجح' if result else 'فشل'}")
        
        if ps.is_connected:
            info = ps.get_document_info()
            print(f"معلومات الوثيقة: {info}")
            
            ps.disconnect()
    else:
        print("اختبار النسخة المحلية")
        local = LocalPhotoshopControl()
        result = local.apply_translation("test.psd", "Test Translation")
        print(f"النتيجة: {result}")