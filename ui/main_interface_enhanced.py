#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
الواجهة المحسّنة لروبوت ترجمات القرآن مع Photoshop
نسخة متطورة مع دعم استخراج النص من PSD وميزات إضافية

Author: MiniMax Agent
Created: 2025-11-19
Version: 2.0.0
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog, scrolledtext
import threading
import json
import os
import sys
from pathlib import Path
from datetime import datetime

# إضافة المسارات
current_dir = Path(__file__).parent.parent
sys.path.insert(0, str(current_dir))
sys.path.insert(0, str(current_dir / "src"))
sys.path.insert(0, str(current_dir / "config"))

# استيراد الوحدات المحلية
try:
    from src.main_bot import QuranPhotoshopBot, VerseRequest
    from src.psd_text_extractor import PSDTextExtractor
    from src.photoshop_com_automation import PhotoshopAutomation
    from config.settings import SUPPORTED_LANGUAGES, QURAN_COM_TRANSLATIONS
except ImportError as e:
    print(f"تحذير: خطأ في استيراد الوحدات: {e}")


class EnhancedQuranPhotoshopGUI:
    """الواجهة المحسّنة للبرنامج"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("🌟 روبوت ترجمات القرآن مع Photoshop - النسخة المحسّنة")
        self.root.geometry("800x900")
        
        # تهيئة المتغيرات
        self.bot = QuranPhotoshopBot()
        self.psd_extractor = PSDTextExtractor()
        self.photoshop = None
        
        # متغيرات الواجهة
        self.selected_language = tk.StringVar(value="ar")
        self.selected_translation = tk.StringVar()
        self.surah_number = tk.StringVar(value="1")
        self.verse_number = tk.StringVar(value="1")
        self.custom_text = tk.Text
        self.psd_file_path = tk.StringVar()
        self.output_path = tk.StringVar()
        self.auto_extract_enabled = tk.BooleanVar(value=True)
        self.max_chars = tk.StringVar(value="")
        
        # نتائج
        self.last_translation_result = None
        self.extracted_psd_texts = []
        
        # إنشاء الواجهة
        self._create_enhanced_ui()
        
        # تحديث قائمة الترجمات
        self._update_translation_options()
    
    def _create_enhanced_ui(self):
        """إنشاء واجهة محسّنة"""
        
        # إطار رئيسي مع شريط تمرير
        main_canvas = tk.Canvas(self.root)
        scrollbar = ttk.Scrollbar(self.root, orient="vertical", command=main_canvas.yview)
        scrollable_frame = ttk.Frame(main_canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: main_canvas.configure(scrollregion=main_canvas.bbox("all"))
        )
        
        main_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        main_canvas.configure(yscrollcommand=scrollbar.set)
        
        # --- العنوان ---
        title_frame = ttk.Frame(scrollable_frame)
        title_frame.pack(fill="x", padx=10, pady=10)
        
        title_label = ttk.Label(
            title_frame,
            text="🌟 روبوت ترجمات القرآن مع Photoshop",
            font=("Arial", 16, "bold")
        )
        title_label.pack()
        
        subtitle_label = ttk.Label(
            title_frame,
            text="13 لغة • 45+ ترجمة • تقسيم ذكي • استخراج تلقائي",
            font=("Arial", 9),
            foreground="gray"
        )
        subtitle_label.pack()
        
        # --- قسم 1: إعدادات اللغة ---
        lang_frame = ttk.LabelFrame(scrollable_frame, text="⚙️ إعدادات اللغة والترجمة", padding=10)
        lang_frame.pack(fill="x", padx=10, pady=5)
        
        # اللغة
        ttk.Label(lang_frame, text="اللغة:").grid(row=0, column=0, sticky="w", pady=5)
        language_values = [f"{code}: {name}" for code, name in SUPPORTED_LANGUAGES.items()]
        self.language_combo = ttk.Combobox(
            lang_frame,
            values=language_values,
            state="readonly",
            width=30
        )
        self.language_combo.grid(row=0, column=1, sticky="ew", padx=10, pady=5)
        self.language_combo.set("ar: العربية")
        self.language_combo.bind('<<ComboboxSelected>>', self._on_language_change)
        
        # الترجمة
        ttk.Label(lang_frame, text="الترجمة:").grid(row=1, column=0, sticky="w", pady=5)
        self.translation_combo = ttk.Combobox(lang_frame, state="readonly", width=30)
        self.translation_combo.grid(row=1, column=1, sticky="ew", padx=10, pady=5)
        
        lang_frame.columnconfigure(1, weight=1)
        
        # --- قسم 2: استخراج النص من PSD ---
        psd_extract_frame = ttk.LabelFrame(scrollable_frame, text="📄 استخراج النص من PSD (جديد!)", padding=10)
        psd_extract_frame.pack(fill="x", padx=10, pady=5)
        
        # خيار التفعيل
        auto_extract_check = ttk.Checkbutton(
            psd_extract_frame,
            text="✅ استخراج النص تلقائياً عند تحميل ملف PSD",
            variable=self.auto_extract_enabled
        )
        auto_extract_check.grid(row=0, column=0, columnspan=3, sticky="w", pady=5)
        
        # ملف PSD
        ttk.Label(psd_extract_frame, text="ملف PSD:").grid(row=1, column=0, sticky="w", pady=5)
        psd_entry = ttk.Entry(psd_extract_frame, textvariable=self.psd_file_path, width=35)
        psd_entry.grid(row=1, column=1, sticky="ew", padx=5, pady=5)
        
        psd_browse_btn = ttk.Button(
            psd_extract_frame,
            text="📁 تصفح",
            command=self._browse_psd_with_extraction
        )
        psd_browse_btn.grid(row=1, column=2, padx=5, pady=5)
        
        # زر استخراج يدوي
        extract_btn = ttk.Button(
            psd_extract_frame,
            text="🔍 استخراج النص الآن",
            command=self._extract_text_from_psd
        )
        extract_btn.grid(row=2, column=0, columnspan=3, pady=5)
        
        psd_extract_frame.columnconfigure(1, weight=1)
        
        # --- قسم 3: تحديد الآية ---
        verse_frame = ttk.LabelFrame(scrollable_frame, text="📖 تحديد الآية", padding=10)
        verse_frame.pack(fill="x", padx=10, pady=5)
        
        # رقم السورة والآية
        verse_input_frame = ttk.Frame(verse_frame)
        verse_input_frame.pack(fill="x")
        
        ttk.Label(verse_input_frame, text="السورة:").pack(side="left", padx=5)
        surah_spinbox = ttk.Spinbox(
            verse_input_frame,
            from_=1,
            to=114,
            textvariable=self.surah_number,
            width=10
        )
        surah_spinbox.pack(side="left", padx=5)
        
        ttk.Label(verse_input_frame, text="الآية:").pack(side="left", padx=5)
        verse_spinbox = ttk.Spinbox(
            verse_input_frame,
            from_=1,
            to=286,
            textvariable=self.verse_number,
            width=10
        )
        verse_spinbox.pack(side="left", padx=5)
        
        # حد الأحرف (للآيات الجزئية)
        ttk.Label(verse_input_frame, text="حد الأحرف (اختياري):").pack(side="left", padx=10)
        max_chars_entry = ttk.Entry(verse_input_frame, textvariable=self.max_chars, width=10)
        max_chars_entry.pack(side="left", padx=5)
        
        # النص المخصص
        ttk.Label(verse_frame, text="أو أدخل نص مخصص:").pack(anchor="w", pady=(10, 5))
        self.custom_text = scrolledtext.ScrolledText(verse_frame, height=4, wrap=tk.WORD)
        self.custom_text.pack(fill="x", pady=5)
        
        # --- قسم 4: المعاينة والنتائج ---
        preview_frame = ttk.LabelFrame(scrollable_frame, text="👁️ معاينة الترجمة", padding=10)
        preview_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        self.preview_text = scrolledtext.ScrolledText(
            preview_frame,
            height=10,
            wrap=tk.WORD,
            font=("Arial", 11)
        )
        self.preview_text.pack(fill="both", expand=True)
        
        # --- قسم 5: الأزرار ---
        button_frame = ttk.Frame(scrollable_frame, padding=10)
        button_frame.pack(fill="x", padx=10, pady=5)
        
        # الصف الأول من الأزرار
        btn_row1 = ttk.Frame(button_frame)
        btn_row1.pack(fill="x", pady=5)
        
        fetch_btn = ttk.Button(
            btn_row1,
            text="📥 جلب الترجمة",
            command=self._fetch_translation_threaded,
            width=20
        )
        fetch_btn.pack(side="left", padx=5)
        
        format_btn = ttk.Button(
            btn_row1,
            text="✂️ تقسيم على 3 أسطر",
            command=self._format_current_text,
            width=20
        )
        format_btn.pack(side="left", padx=5)
        
        apply_btn = ttk.Button(
            btn_row1,
            text="🎨 تطبيق في Photoshop",
            command=self._apply_to_photoshop_threaded,
            width=20
        )
        apply_btn.pack(side="left", padx=5)
        
        # الصف الثاني من الأزرار
        btn_row2 = ttk.Frame(button_frame)
        btn_row2.pack(fill="x", pady=5)
        
        clear_btn = ttk.Button(
            btn_row2,
            text="🗑️ مسح",
            command=self._clear_all,
            width=15
        )
        clear_btn.pack(side="left", padx=5)
        
        help_btn = ttk.Button(
            btn_row2,
            text="❓ المساعدة",
            command=self._show_help,
            width=15
        )
        help_btn.pack(side="left", padx=5)
        
        about_btn = ttk.Button(
            btn_row2,
            text="ℹ️ حول",
            command=self._show_about,
            width=15
        )
        about_btn.pack(side="left", padx=5)
        
        # شريط الحالة
        self.status_bar = ttk.Label(
            scrollable_frame,
            text="✅ جاهز",
            relief=tk.SUNKEN,
            anchor="w",
            padding=5
        )
        self.status_bar.pack(fill="x", side="bottom", padx=10, pady=5)
        
        # شريط التقدم
        self.progress = ttk.Progressbar(scrollable_frame, mode='indeterminate')
        self.progress.pack(fill="x", padx=10, pady=5)
        
        # تعبئة Canvas و Scrollbar
        main_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def _on_language_change(self, event=None):
        """معالج تغيير اللغة"""
        self._update_translation_options()
        self._update_status("تم تغيير اللغة")
    
    def _update_translation_options(self):
        """تحديث قائمة الترجمات"""
        try:
            # استخراج رمز اللغة
            lang_text = self.language_combo.get()
            lang_code = lang_text.split(":")[0].strip()
            
            if lang_code in QURAN_COM_TRANSLATIONS:
                translations = list(QURAN_COM_TRANSLATIONS[lang_code].values())
                self.translation_combo['values'] = translations
                
                if translations:
                    self.translation_combo.current(0)
        except Exception as e:
            print(f"خطأ في تحديث الترجمات: {e}")
    
    def _browse_psd_with_extraction(self):
        """تصفح ملف PSD مع استخراج تلقائي"""
        filename = filedialog.askopenfilename(
            title="اختر ملف PSD",
            filetypes=[("Photoshop Files", "*.psd"), ("All Files", "*.*")]
        )
        
        if filename:
            self.psd_file_path.set(filename)
            
            # استخراج تلقائي إذا كان مفعّلاً
            if self.auto_extract_enabled.get():
                self._extract_text_from_psd()
    
    def _extract_text_from_psd(self):
        """استخراج النص من ملف PSD"""
        psd_path = self.psd_file_path.get()
        
        if not psd_path:
            messagebox.showwarning("تحذير", "الرجاء تحديد ملف PSD أولاً")
            return
        
        self._update_status("🔍 جاري استخراج النص من PSD...")
        self.progress.start()
        
        try:
            # استخراج النصوص
            texts = self.psd_extractor.extract_text_from_psd(psd_path)
            self.extracted_psd_texts = texts
            
            if texts:
                # عرض النتائج
                report = self.psd_extractor.format_extraction_report()
                self.preview_text.delete(1.0, tk.END)
                self.preview_text.insert(1.0, report)
                
                # اقتراح النص للترجمة
                suggested_text = self.psd_extractor.suggest_translation_target()
                if suggested_text:
                    self.custom_text.delete(1.0, tk.END)
                    self.custom_text.insert(1.0, suggested_text)
                
                self._update_status(f"✅ تم استخراج {len(texts)} نص من PSD")
                messagebox.showinfo(
                    "نجاح",
                    f"تم استخراج {len(texts)} نص!\nتم وضع النص المقترح في حقل النص المخصص."
                )
            else:
                self._update_status("⚠️ لم يتم العثور على نصوص في PSD")
                messagebox.showwarning("تحذير", "لم يتم العثور على نصوص في الملف")
        
        except Exception as e:
            self._update_status(f"❌ خطأ: {e}")
            messagebox.showerror("خطأ", f"فشل استخراج النص:\n{e}")
        
        finally:
            self.progress.stop()
    
    def _fetch_translation_threaded(self):
        """جلب الترجمة في thread منفصل"""
        thread = threading.Thread(target=self._fetch_translation, daemon=True)
        thread.start()
    
    def _fetch_translation(self):
        """جلب الترجمة"""
        self.progress.start()
        self._update_status("📥 جاري جلب الترجمة...")
        
        try:
            # تحديد المصدر
            custom = self.custom_text.get(1.0, tk.END).strip()
            
            if custom:
                # نص مخصص
                text = custom
                self._display_result(f"📝 النص المخصص:\n{text}\n")
            else:
                # جلب من API
                lang_code = self.language_combo.get().split(":")[0].strip()
                trans_name = self.translation_combo.get()
                
                # إيجاد معرف الترجمة
                trans_id = None
                if lang_code in QURAN_COM_TRANSLATIONS:
                    for tid, tname in QURAN_COM_TRANSLATIONS[lang_code].items():
                        if tname == trans_name:
                            trans_id = tid
                            break
                
                # بناء الطلب
                max_c = None
                if self.max_chars.get().strip():
                    try:
                        max_c = int(self.max_chars.get())
                    except:
                        pass
                
                request = VerseRequest(
                    surah=int(self.surah_number.get()),
                    verse=int(self.verse_number.get()),
                    language=lang_code,
                    translation=trans_id or 'original',
                    max_chars=max_c,
                    format_3_lines=True
                )
                
                result = self.bot.get_verse(request)
                
                if result.success:
                    self.last_translation_result = result
                    
                    # عرض النتيجة
                    output = f"✅ تم جلب الآية بنجاح!\n\n"
                    output += f"📖 السورة {request.surah}:الآية {request.verse}\n"
                    output += f"🌍 اللغة: {lang_code}\n"
                    output += f"📚 الترجمة: {trans_name}\n\n"
                    output += f"📝 النص الأصلي:\n{result.original_text}\n\n"
                    output += f"✂️ التقسيم على 3 أسطر (توازن: {result.formatting_result.balance_score:.2%}):\n"
                    
                    for i, line in enumerate(result.formatted_lines, 1):
                        output += f"  {i}. {line}\n"
                    
                    self._display_result(output)
                    self._update_status("✅ تم جلب الترجمة بنجاح")
                else:
                    raise Exception(result.error_message)
        
        except Exception as e:
            self._display_result(f"❌ خطأ: {e}")
            self._update_status(f"❌ فشل: {e}")
        
        finally:
            self.progress.stop()
    
    def _format_current_text(self):
        """تقسيم النص الحالي على 3 أسطر"""
        text = self.custom_text.get(1.0, tk.END).strip()
        
        if not text:
            messagebox.showwarning("تحذير", "لا يوجد نص للتقسيم")
            return
        
        try:
            lang_code = self.language_combo.get().split(":")[0].strip()
            result = self.bot.format_for_photoshop(text, lang_code)
            
            output = f"✂️ تقسيم ذكي على 3 أسطر\n\n"
            output += f"⚖️ درجة التوازن: {result.balance_score:.2%}\n"
            output += f"📏 الطول الأصلي: {result.original_length} حرف\n\n"
            
            for i, line in enumerate(result.formatted_lines, 1):
                output += f"{i}. {line} ({len(line)} حرف)\n"
            
            self._display_result(output)
            self._update_status("✅ تم التقسيم بنجاح")
        
        except Exception as e:
            messagebox.showerror("خطأ", f"فشل التقسيم:\n{e}")
    
    def _apply_to_photoshop_threaded(self):
        """تطبيق في Photoshop - thread منفصل"""
        thread = threading.Thread(target=self._apply_to_photoshop, daemon=True)
        thread.start()
    
    def _apply_to_photoshop(self):
        """تطبيق الترجمة في Photoshop"""
        psd_path = self.psd_file_path.get()
        
        if not psd_path:
            messagebox.showerror("خطأ", "الرجاء تحديد ملف PSD")
            return
        
        self.progress.start()
        self._update_status("🎨 جاري التطبيق في Photoshop...")
        
        try:
            # الحصول على النص المنسّق
            if self.last_translation_result:
                text = "\n".join(self.last_translation_result.formatted_lines)
            else:
                text = self.custom_text.get(1.0, tk.END).strip()
            
            if not text:
                raise Exception("لا يوجد نص للتطبيق")
            
            # تطبيق في Photoshop
            if not self.photoshop:
                self.photoshop = PhotoshopAutomation()
            
            success = self.photoshop.apply_translation(psd_path, text, self.output_path.get())
            
            if success:
                self._update_status("✅ تم التطبيق بنجاح")
                messagebox.showinfo("نجاح", "تم تطبيق الترجمة في Photoshop!")
            else:
                raise Exception("فشل التطبيق")
        
        except Exception as e:
            self._update_status(f"❌ فشل: {e}")
            messagebox.showerror("خطأ", f"فشل التطبيق:\n{e}")
        
        finally:
            self.progress.stop()
    
    def _display_result(self, text):
        """عرض نتيجة في منطقة المعاينة"""
        self.preview_text.delete(1.0, tk.END)
        self.preview_text.insert(1.0, text)
    
    def _update_status(self, message):
        """تحديث شريط الحالة"""
        self.status_bar.config(text=message)
        self.root.update_idletasks()
    
    def _clear_all(self):
        """مسح جميع الحقول"""
        self.custom_text.delete(1.0, tk.END)
        self.preview_text.delete(1.0, tk.END)
        self.last_translation_result = None
        self._update_status("🗑️ تم المسح")
    
    def _show_help(self):
        """عرض نافذة المساعدة"""
        help_text = """
🌟 دليل الاستخدام السريع:

1️⃣ اختر اللغة والترجمة المطلوبة
2️⃣ حدد ملف PSD (سيتم استخراج النص تلقائياً)
3️⃣ أدخل رقم السورة والآية، أو نص مخصص
4️⃣ اضغط "جلب الترجمة" للحصول على الترجمة
5️⃣ استخدم "تقسيم على 3 أسطر" للتنسيق
6️⃣ اضغط "تطبيق في Photoshop" لدمج الترجمة

💡 ميزات جديدة:
• استخراج تلقائي للنص من PSD
• دعم 13 لغة و 45+ ترجمة
• تقسيم ذكي متوازن
• آيات جزئية (حد الأحرف)
        """
        messagebox.showinfo("المساعدة", help_text)
    
    def _show_about(self):
        """عرض نافذة حول البرنامج"""
        about_text = """
🌟 روبوت ترجمات القرآن مع Photoshop
النسخة المحسّنة 2.0.0

📅 تاريخ الإنشاء: 2025-11-19
👨‍💻 المطور: MiniMax Agent

✨ الميزات:
• 13 لغة مدعومة
• 45+ ترجمة معتمدة
• تقسيم ذكي على 3 أسطر
• استخراج نص تلقائي من PSD
• دمج مباشر في Photoshop

📄 الترخيص: مفتوح المصدر
        """
        messagebox.showinfo("حول البرنامج", about_text)


def main():
    """الدالة الرئيسية"""
    root = tk.Tk()
    
    # تطبيق الثيم
    try:
        style = ttk.Style()
        style.theme_use('clam')
    except:
        pass
    
    app = EnhancedQuranPhotoshopGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
