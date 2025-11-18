"""
الواجهة الرئيسية لروبوت ترجمات القرآن مع Photoshop
توفر واجهة سهلة لاستخدام جميع ميزات البرنامج
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
import json
import os
from pathlib import Path
from datetime import datetime

# استيراد الوحدات المحلية
from src.quran_com_api import QuranAPIManager
from src.photoshop_automation import PhotoshopTextFormatter
from src.photoshop_com_automation import PhotoshopAutomation
from config.settings import (
    SUPPORTED_LANGUAGES, UI_CONFIG, TEXT_CONFIG, 
    PHOTOSHOP_CONFIG, CLIENT_REQUIREMENTS
)

class QuranPhotoshopBotGUI:
    """الواجهة الرئيسية للبرنامج"""
    
    def __init__(self, root):
        self.root = root
        self.root.title(UI_CONFIG["title"])
        self.root.geometry(UI_CONFIG["window_size"])
        
        # تهيئة المتغيرات
        self.quran_api = QuranAPIManager()
        self.text_formatter = PhotoshopTextFormatter()
        self.photoshop = PhotoshopAutomation()
        
        # متغيرات الواجهة
        self.selected_language = tk.StringVar(value="en")
        self.selected_translation = tk.StringVar()
        self.surah_number = tk.StringVar(value="1")
        self.verse_number = tk.StringVar(value="1")
        self.custom_text = tk.StringVar()
        self.psd_file_path = tk.StringVar()
        self.output_path = tk.StringVar()
        
        # نتائج الترجمة
        self.last_translation = None
        
        # إنشاء الواجهة
        self._create_widgets()
        
        # تحديث قائمة الترجمات
        self._update_translation_options()
    
    def _create_widgets(self):
        """إنشاء عناصر الواجهة"""
        
        # الإطار الرئيسي
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # تكوين الشبكة
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # الصف الأول: عنوان البرنامج
        title_label = ttk.Label(main_frame, text="روبوت ترجمات القرآن مع Photoshop", 
                               font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20), sticky=tk.W)
        
        # القسم الأول: اختيار اللغة والترجمة
        lang_frame = ttk.LabelFrame(main_frame, text="إعدادات اللغة والترجمة", padding="10")
        lang_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        lang_frame.columnconfigure(1, weight=1)
        
        ttk.Label(lang_frame, text="اللغة:").grid(row=0, column=0, sticky=tk.W, pady=2)
        self.language_combo = ttk.Combobox(lang_frame, textvariable=self.selected_language,
                                          values=list(SUPPORTED_LANGUAGES.values()))
        self.language_combo.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(10, 0), pady=2)
        self.language_combo.bind('<<ComboboxSelected>>', self._on_language_change)
        
        ttk.Label(lang_frame, text="الترجمة:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.translation_combo = ttk.Combobox(lang_frame, textvariable=self.selected_translation)
        self.translation_combo.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(10, 0), pady=2)
        
        # القسم الثاني: تحديد النص
        text_frame = ttk.LabelFrame(main_frame, text="تحديد النص", padding="10")
        text_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        text_frame.columnconfigure(1, weight=1)
        
        # رقم السورة والآية
        ttk.Label(text_frame, text="رقم السورة:").grid(row=0, column=0, sticky=tk.W, pady=2)
        surah_spinbox = ttk.Spinbox(text_frame, from_=1, to=114, textvariable=self.surah_number)
        surah_spinbox.grid(row=0, column=1, sticky=tk.W, padx=(10, 0), pady=2)
        
        ttk.Label(text_frame, text="رقم الآية:").grid(row=0, column=2, sticky=tk.W, padx=(20, 0), pady=2)
        verse_spinbox = ttk.Spinbox(text_frame, from_=1, to=286, textvariable=self.verse_number)
        verse_spinbox.grid(row=0, column=3, sticky=tk.W, padx=(10, 0), pady=2)
        
        # النص المخصص
        ttk.Label(text_frame, text="أو نص مخصص:").grid(row=1, column=0, sticky=tk.W, pady=(10, 2))
        custom_text_entry = ttk.Entry(text_frame, textvariable=self.custom_text)
        custom_text_entry.grid(row=2, column=0, columnspan=4, sticky=(tk.W, tk.E), pady=2)
        
        # القسم الثالث: ملفات Photoshop
        file_frame = ttk.LabelFrame(main_frame, text="ملفات Photoshop", padding="10")
        file_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        file_frame.columnconfigure(1, weight=1)
        
        ttk.Label(file_frame, text="ملف PSD:").grid(row=0, column=0, sticky=tk.W, pady=2)
        psd_entry = ttk.Entry(file_frame, textvariable=self.psd_file_path)
        psd_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(10, 0), pady=2)
        ttk.Button(file_frame, text="تصفح", 
                  command=self._browse_psd_file).grid(row=0, column=2, padx=(10, 0), pady=2)
        
        ttk.Label(file_frame, text="ملف الإخراج:").grid(row=1, column=0, sticky=tk.W, pady=2)
        output_entry = ttk.Entry(file_frame, textvariable=self.output_path)
        output_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=(10, 0), pady=2)
        ttk.Button(file_frame, text="تصفح", 
                  command=self._browse_output_file).grid(row=1, column=2, padx=(10, 0), pady=2)
        
        # القسم الرابع: منطقة عرض الترجمة
        result_frame = ttk.LabelFrame(main_frame, text="الترجمة", padding="10")
        result_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        main_frame.rowconfigure(4, weight=1)
        result_frame.columnconfigure(0, weight=1)
        
        # نص منبثق لعرض الترجمة
        self.translation_text = tk.Text(result_frame, height=8, wrap=tk.WORD, 
                                       font=("Arial", 11))
        self.translation_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=2)
        
        # شريط تمرير
        scrollbar = ttk.Scrollbar(result_frame, orient=tk.VERTICAL, 
                                  command=self.translation_text.yview)
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S), pady=2)
        self.translation_text.config(yscrollcommand=scrollbar.set)
        
        # القسم الخامس: الأزرار
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=5, column=0, columnspan=3, pady=(10, 0))
        
        # زر جلب الترجمة
        self.fetch_btn = ttk.Button(button_frame, text="جلب الترجمة", 
                                   command=self._fetch_translation_threaded)
        self.fetch_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # زر تطبيق الترجمة
        self.apply_btn = ttk.Button(button_frame, text="تطبيق في Photoshop", 
                                   command=self._apply_translation_threaded)
        self.apply_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # زر معاينة
        self.preview_btn = ttk.Button(button_frame, text="معاينة", 
                                     command=self._preview_translation)
        self.preview_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # زر فتح Photoshop
        self.open_ps_btn = ttk.Button(button_frame, text="فتح Photoshop", 
                                     command=self._open_photoshop)
        self.open_ps_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # شريط التقدم
        self.progress_bar = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress_bar.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0))
    
    def _on_language_change(self, event=None):
        """معالج تغيير اللغة"""
        self._update_translation_options()
    
    def _update_translation_options(self):
        """تحديث قائمة الترجمات المتاحة"""
        try:
            # تحويل اسم اللغة إلى رمز
            lang_code = None
            for code, name in SUPPORTED_LANGUAGES.items():
                if name == self.selected_language.get():
                    lang_code = code
                    break
            
            if lang_code:
                translations = self.quran_api.get_available_translations(lang_code)
                translation_names = [t["name"] for t in translations]
                
                self.translation_combo['values'] = translation_names
                if translation_names:
                    self.selected_translation.set(translation_names[0])
            else:
                self.translation_combo['values'] = []
                
        except Exception as e:
            print(f"خطأ في تحديث الترجمات: {e}")
    
    def _browse_psd_file(self):
        """تصفح ملف PSD"""
        filename = filedialog.askopenfilename(
            title="اختر ملف PSD",
            filetypes=[("Photoshop files", "*.psd"), ("All files", "*.*")]
        )
        if filename:
            self.psd_file_path.set(filename)
    
    def _browse_output_file(self):
        """تصفح ملف الإخراج"""
        filename = filedialog.asksaveasfilename(
            title="حفظ الملف",
            defaultextension=".psd",
            filetypes=[("Photoshop files", "*.psd"), ("All files", "*.*")]
        )
        if filename:
            self.output_path.set(filename)
    
    def _fetch_translation_threaded(self):
        """جلب الترجمة في thread منفصل"""
        self.progress_bar.start()
        self.fetch_btn.config(state='disabled')
        
        thread = threading.Thread(target=self._fetch_translation)
        thread.daemon = True
        thread.start()
    
    def _fetch_translation(self):
        """جلب الترجمة من API"""
        try:
            # تحديد نوع الاستعلام
            if self.custom_text.get().strip():
                # استخدام النص المخصص
                translation_text = self.custom_text.get().strip()
                source = "نص مخصص"
            else:
                # جلب من API
                surah = int(self.surah_number.get())
                verse = int(self.verse_number.get())
                
                # تحويل اسم اللغة إلى رمز
                lang_code = None
                for code, name in SUPPORTED_LANGUAGES.items():
                    if name == self.selected_language.get():
                        lang_code = code
                        break
                
                if not lang_code:
                    raise Exception("رمز اللغة غير مدعوم")
                
                # تحويل اسم الترجمة إلى معرف
                translation_id = "default"
                try:
                    translations = self.quran_api.get_available_translations(lang_code)
                    for t in translations:
                        if t["name"] == self.selected_translation.get():
                            translation_id = t["id"]
                            break
                except:
                    pass
                
                # جلب الترجمة
                result = self.quran_api.get_verse_translation(surah, verse, lang_code, translation_id)
                if not result:
                    raise Exception("لم يتم العثور على الترجمة")
                
                translation_text = result.text
                source = f"السورة {surah} الآية {verse}"
            
            # حفظ النتيجة
            self.last_translation = {
                "text": translation_text,
                "source": source,
                "timestamp": datetime.now().isoformat()
            }
            
            # عرض النتيجة في واجهة المستخدم
            self.root.after(0, self._display_translation, translation_text, source)
            
        except Exception as e:
            self.root.after(0, self._show_error, f"خطأ في جلب الترجمة: {e}")
    
    def _display_translation(self, text, source):
        """عرض الترجمة في الواجهة"""
        self.progress_bar.stop()
        self.fetch_btn.config(state='normal')
        
        # عرض الترجمة
        formatted_text = self.text_processor.format_text_for_display(
            text, TEXT_CONFIG["max_lines"]
        )
        
        self.translation_text.delete(1.0, tk.END)
        self.translation_text.insert(1.0, f"المصدر: {source}\\n\\n")
        self.translation_text.insert(tk.END, formatted_text)
        
        # حفظ في الملف
        self._save_translation_to_file(formatted_text, source)
    
    def _save_translation_to_file(self, text, source):
        """حفظ الترجمة في ملف"""
        try:
            os.makedirs(DATA_DIR, exist_ok=True)
            filename = DATA_DIR / f"last_translation_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(f"المصدر: {source}\\n")
                f.write(f"التاريخ: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\\n")
                f.write(f"الترجمة:\\n{text}")
            
            print(f"تم حفظ الترجمة في: {filename}")
            
        except Exception as e:
            print(f"خطأ في حفظ الترجمة: {e}")
    
    def _apply_translation_threaded(self):
        """تطبيق الترجمة في Photoshop في thread منفصل"""
        self.progress_bar.start()
        self.apply_btn.config(state='disabled')
        
        thread = threading.Thread(target=self._apply_translation)
        thread.daemon = True
        thread.start()
    
    def _apply_translation(self):
        """تطبيق الترجمة في ملف Photoshop"""
        try:
            # التحقق من وجود ملف PSD
            if not self.psd_file_path.get():
                raise Exception("يرجى اختيار ملف PSD")
            
            # التحقق من وجود ترجمة
            if not self.last_translation:
                raise Exception("يرجى جلب الترجمة أولاً")
            
            # تنسيق النص للتطبيق
            formatted_text = self.text_processor.format_text_for_display(
                self.last_translation["text"], TEXT_CONFIG["max_lines"]
            )
            
            # تحديد مسار الإخراج
            output_path = self.output_path.get() or None
            
            # محاولة استخدام Photoshop Automation
            try:
                self.photoshop = PhotoshopAutomation()
                if self.photoshop.connect():
                    success = self.photoshop.apply_translation(
                        self.psd_file_path.get(),
                        formatted_text,
                        output_path
                    )
                    
                    if success:
                        self.root.after(0, self._show_success, 
                                      "تم تطبيق الترجمة في Photoshop بنجاح!")
                    else:
                        raise Exception("فشل في تطبيق الترجمة")
                        
                else:
                    raise Exception("لا يمكن الاتصال بـ Photoshop")
                    
            except Exception as ps_error:
                print(f"خطأ في Photoshop: {ps_error}")
                # استخدام الطريقة البديلة
                local_control = LocalPhotoshopControl()
                result = local_control.apply_translation(
                    self.psd_file_path.get(),
                    formatted_text,
                    output_path
                )
                
                if result["success"]:
                    self.root.after(0, self._show_success, 
                                  "تم تطبيق الترجمة (الطريقة المحلية)")
                else:
                    raise Exception(result["message"])
            
        except Exception as e:
            self.root.after(0, self._show_error, f"خطأ في تطبيق الترجمة: {e}")
    
    def _preview_translation(self):
        """معاينة الترجمة"""
        if not self.last_translation:
            messagebox.showwarning("تحذير", "يرجى جلب الترجمة أولاً")
            return
        
        # إنشاء نافذة معاينة
        preview_window = tk.Toplevel(self.root)
        preview_window.title("معاينة الترجمة")
        preview_window.geometry("500x400")
        
        # نص المنبثق لعرض الترجمة
        preview_text = tk.Text(preview_window, wrap=tk.WORD, font=("Arial", 12))
        preview_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # عرض الترجمة المنسقة
        formatted_text = self.text_processor.format_text_for_display(
            self.last_translation["text"], TEXT_CONFIG["max_lines"]
        )
        
        preview_text.insert(1.0, formatted_text)
        preview_text.config(state='disabled')
    
    def _open_photoshop(self):
        """فتح Photoshop"""
        try:
            if not self.photoshop:
                self.photoshop = PhotoshopAutomation()
            
            if self.photoshop.connect():
                messagebox.showinfo("نجح", "تم فتح Photoshop")
            else:
                messagebox.showwarning("فشل", "لا يمكن فتح Photoshop")
                
        except Exception as e:
            messagebox.showerror("خطأ", f"خطأ في فتح Photoshop: {e}")
    
    def _show_error(self, message):
        """عرض رسالة خطأ"""
        self.progress_bar.stop()
        self.fetch_btn.config(state='normal')
        self.apply_btn.config(state='normal')
        messagebox.showerror("خطأ", message)
    
    def _show_success(self, message):
        """عرض رسالة نجاح"""
        self.progress_bar.stop()
        self.fetch_btn.config(state='normal')
        self.apply_btn.config(state='normal')
        messagebox.showinfo("نجح", message)

def main():
    """الدالة الرئيسية لتشغيل البرنامج"""
    # إنشاء النافذة الرئيسية
    root = tk.Tk()
    
    # تطبيق الثيم
    try:
        style = ttk.Style()
        style.theme_use('clam')  # استخدم ثيم clam للحصول على مظهر أفضل
    except:
        pass
    
    # إنشاء التطبيق
    app = QuranPhotoshopBotGUI(root)
    
    # تشغيل التطبيق
    root.mainloop()

if __name__ == "__main__":
    main()