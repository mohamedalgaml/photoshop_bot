#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
نظام الأتمتة الذكي للفوتوشوب - تقسيم النص على 3 أسطر متوازنة
Author: MiniMax Agent
Created: 2025-11-19
"""

import re
import math
from typing import List, Tuple, Optional, Union
from dataclasses import dataclass


@dataclass
class LineInfo:
    """معلومات حول السطر"""
    text: str
    char_count: int
    word_count: int
    line_number: int


@dataclass
class TextFormattingResult:
    """نتيجة تنسيق النص"""
    formatted_lines: List[str]
    total_lines: int
    balance_score: float  # درجة التوازن (0.0 = غير متوازن، 1.0 = متوازن تماماً)
    original_length: int
    formatted_length: int
    formatting_method: str


class PhotoshopTextFormatter:
    """الفئة الرئيسية لتنسيق النص في Photoshop"""
    
    # علامات الترقيم التي قد تؤدي إلى كسر الأسطر
    BREAK_PUNCTUATION = {
        '،', '،', '.', '!', '?', ';', ':', '،', '؛', '؟', '!', '؟', '،', '؛', ':', '،', '،', 
        '.', '!', '?', ',', ';', ':', '(', ')', '[', ']', '{', '}', '،', '؛', '؟', '!', '؟'
    }
    
    # علامات الإملاء التي يجب عدم كسرها
    UNBREAKABLE_PATTERNS = [
        r'\bاللَّه\b', r'\bالله\b', r'\bالرَّحْمَٰن\b', r'\bالرَّحِيم\b',
        r'\bالملِك\b', r'\bالقُدُّوس\b', r'\bالسَّلَام\b', r'\bالمُؤْمِن\b',
        r'\bالمُهَيْمِن\b', r'\bالعَزِيز\b', r'\bالجَبَّار\b', r'\bالمُتَكَبِّر\b',
        r'\bالخَالِق\b', r'\bالبَارِئ\b', r'\bالمُصَوِّر\b', r'\bالغَفَّار\b',
        r'\bالقَهَّار\b', r'\bالوَهَّاب\b', r'\bالرَّزَّاق\b', r'\bالفَتَّاح\b',
        r'\bالعَلِيْم\b', r'\bالقَابِض\b', r'\bالبَاسِط\b', r'\bالخَافِض\b'
    ]
    
    def __init__(self):
        """تهيئة المنسق"""
        self.compile_unbreakable_patterns()
    
    def compile_unbreakable_patterns(self):
        """تجميع أنماط عدم الكسر"""
        self.unbreakable_regex = [
            re.compile(pattern, re.IGNORECASE) for pattern in self.UNBREAKABLE_PATTERNS
        ]
    
    def format_text_to_3_lines(
        self, 
        text: str, 
        max_chars_per_line: int = 50,
        prefer_arabic_balance: bool = True,
        preserve_meaning: bool = True
    ) -> TextFormattingResult:
        """
        تقسيم النص على 3 أسطر متوازنة بشكل ذكي
        
        Args:
            text (str): النص المراد تقسيمه
            max_chars_per_line (int): الحد الأقصى للأحرف في كل سطر
            prefer_arabic_balance (bool): تفضيل التوازن للنصوص العربية
            preserve_meaning (bool): الحفاظ على معنى النص
        
        Returns:
            TextFormattingResult: نتيجة التنسيق مع الأسطر والتقييم
        """
        if not text or not text.strip():
            return TextFormattingResult(
                formatted_lines=[""],
                total_lines=1,
                balance_score=0.0,
                original_length=0,
                formatted_length=0,
                formatting_method="empty"
            )
        
        # تنظيف النص
        cleaned_text = self._clean_text(text)
        
        # التحقق من طول النص
        if len(cleaned_text) <= max_chars_per_line:
            # النص قصير، يمكن وضعه في سطر واحد
            return TextFormattingResult(
                formatted_lines=[cleaned_text],
                total_lines=1,
                balance_score=1.0,
                original_length=len(text),
                formatted_length=len(cleaned_text),
                formatting_method="single_line"
            )
        
        # تطبيق خوارزميات التقسيم المختلفة
        if prefer_arabic_balance and self._is_arabic_text(cleaned_text):
            return self._format_arabic_text(cleaned_text, max_chars_per_line, preserve_meaning)
        else:
            return self._format_general_text(cleaned_text, max_chars_per_line, preserve_meaning)
    
    def _clean_text(self, text: str) -> str:
        """تنظيف النص من الأحرف الزائدة والمسافات"""
        # إزالة المسافات المتعددة
        text = re.sub(r'\s+', ' ', text)
        # إزالة المسافات في بداية ونهاية الأسطر
        text = text.strip()
        return text
    
    def _is_arabic_text(self, text: str) -> bool:
        """التحقق من كون النص عربي"""
        arabic_chars = sum(1 for char in text if self._is_arabic_char(char))
        return arabic_chars / len(text) > 0.5 if text else False
    
    def _is_arabic_char(self, char: str) -> bool:
        """التحقق من كون الحرف عربي"""
        return bool(re.search(r'[\u0600-\u06FF]', char))
    
    def _format_arabic_text(
        self, 
        text: str, 
        max_chars_per_line: int, 
        preserve_meaning: bool
    ) -> TextFormattingResult:
        """تقسيم النص العربي مع مراعاة قواعد العربية"""
        
        # أولاً: البحث عن أماكن الكسر الطبيعية
        natural_breaks = self._find_natural_breaks(text)
        
        if natural_breaks:
            lines = self._split_at_natural_breaks(text, natural_breaks, max_chars_per_line)
            if len(lines) == 3:
                return self._calculate_balance_score(lines, "arabic_natural")
        
        # ثانياً: تقسيم ذكي بناءً على معنى الآية
        lines = self._smart_arabic_split(text, max_chars_per_line, preserve_meaning)
        
        return self._calculate_balance_score(lines, "arabic_smart")
    
    def _format_general_text(
        self, 
        text: str, 
        max_chars_per_line: int, 
        preserve_meaning: bool
    ) -> TextFormattingResult:
        """تقسيم النص العام (إنجليزي وغيرها)"""
        
        # تقسيم بناءً على الكلمات
        words = text.split()
        lines = self._balance_words_across_lines(words, max_chars_per_line)
        
        return self._calculate_balance_score(lines, "general_words")
    
    def _find_natural_breaks(self, text: str) -> List[int]:
        """البحث عن أماكن الكسر الطبيعية في النص العربي"""
        breaks = []
        length = len(text)
        
        # البحث عن علامات الترقيم
        for char_idx, char in enumerate(text):
            if char in self.BREAK_PUNCTUATION and 20 <= char_idx <= length - 20:
                breaks.append(char_idx + 1)
        
        # البحث عن كلمات كاملة في المناطق المناسبة
        words = text.split()
        current_pos = 0
        
        for word in words:
            word_start = text.find(word, current_pos)
            if word_start != -1:
                word_end = word_start + len(word)
                
                # إذا كانت الكلمة في موقع مناسب للكسر
                if (15 <= word_start <= length - 15 and 
                    word_end <= length - 10):
                    breaks.append(word_end)
                
                current_pos = word_end
        
        # إزالة التكرارات والترتيب
        return sorted(list(set(breaks)))
    
    def _split_at_natural_breaks(
        self, 
        text: str, 
        breaks: List[int], 
        max_chars_per_line: int
    ) -> List[str]:
        """التقسيم عند أماكن الكسر الطبيعية"""
        if not breaks:
            return [text]
        
        lines = []
        start = 0
        
        for break_point in breaks:
            if len(lines) < 2:  # لا نريد أكثر من 3 أسطر
                line_text = text[start:break_point].strip()
                if line_text and len(line_text) <= max_chars_per_line:
                    lines.append(line_text)
                    start = break_point
        
        # إضافة باقي النص
        remaining = text[start:].strip()
        if remaining:
            lines.append(remaining)
        
        # إذا كانت الأسطر أكثر من 3، نقوم بالتقسيم المتوازن
        if len(lines) > 3:
            return self._balance_lines(lines, max_chars_per_line)
        
        # إذا كانت الأسطر أقل من 3، نوزع النص
        if len(lines) < 3:
            return self._fill_lines(lines, text, max_chars_per_line)
        
        return lines
    
    def _smart_arabic_split(
        self, 
        text: str, 
        max_chars_per_line: int, 
        preserve_meaning: bool
    ) -> List[str]:
        """التقسيم الذكي للنصوص العربية"""
        
        # حساب عدد الأحرف لكل سطر متوازن
        total_chars = len(text)
        ideal_line_length = math.ceil(total_chars / 3)
        max_line_length = max(ideal_line_length + 10, max_chars_per_line)
        
        # إذا كان النص قصير جداً (أقل من 45 حرف)، استخدم التقسيم المتوازن البسيط
        if total_chars < 45:
            return self._balanced_split(text, max_line_length)
        
        # البحث عن أفضل أماكن الكسر
        best_break_points = self._find_optimal_breaks(text, max_line_length)
        
        if best_break_points:
            return self._create_lines_from_breaks(text, best_break_points)
        
        # إذا لم نجد نقاط كسر مناسبة، نستخدم التقسيم المتوازن
        return self._balanced_split(text, max_line_length)
    
    def _find_optimal_breaks(self, text: str, max_line_length: int) -> List[int]:
        """البحث عن أفضل نقاط الكسر"""
        potential_breaks = []
        
        # البحث عن نقاط كسر مناسبة
        for i in range(len(text)):
            if i < 10 or i > len(text) - 10:  # تجنب الكسر في البداية والنهاية
                continue
            
            # التحقق من أن هذا موقع جيد للكسر
            if self._is_good_break_point(text, i, max_line_length):
                potential_breaks.append(i)
        
        # اختيار أفضل نقطتين للكسر
        if len(potential_breaks) >= 2:
            return self._select_best_breaks(text, potential_breaks, max_line_length)
        
        return []
    
    def _is_good_break_point(self, text: str, position: int, max_line_length: int) -> bool:
        """التحقق من كون هذا الموقع نقطة كسر جيدة"""
        char_before = text[position - 1] if position > 0 else ""
        char_after = text[position] if position < len(text) else ""
        
        # الكسر عند علامات الترقيم
        if char_before in self.BREAK_PUNCTUATION:
            return True
        
        # الكسر عند المسافات
        if char_before == ' ':
            # التأكد من أن الكلمة بعد الكسر ليست قصيرة جداً
            word_start = position
            while word_start < len(text) and text[word_start] == ' ':
                word_start += 1
            
            word_length = 0
            for i in range(word_start, len(text)):
                if text[i] == ' ' or text[i] in self.BREAK_PUNCTUATION:
                    break
                word_length += 1
            
            return word_length >= 2  # الكلمة يجب أن تكون على الأقل حرفين
        
        return False
    
    def _select_best_breaks(
        self, 
        text: str, 
        breaks: List[int], 
        max_line_length: int
    ) -> List[int]:
        """اختيار أفضل نقطتي كسر"""
        best_combination = []
        best_score = float('-inf')
        
        # تجربة جميع التركيبات الممكنة لنقطتي كسر
        for i in range(len(breaks) - 1):
            for j in range(i + 1, len(breaks)):
                break1, break2 = breaks[i], breaks[j]
                
                # حساب أطوال الأسطر المقترحة
                line1_len = break1
                line2_len = break2 - break1
                line3_len = len(text) - break2
                
                # التحقق من الحدود القصوى
                if (line1_len <= max_line_length and 
                    line2_len <= max_line_length and 
                    line3_len <= max_line_length):
                    
                    # حساب درجة الجودة
                    score = self._calculate_break_quality(line1_len, line2_len, line3_len)
                    
                    if score > best_score:
                        best_score = score
                        best_combination = [break1, break2]
        
        return best_combination
    
    def _calculate_break_quality(self, len1: int, len2: int, len3: int) -> float:
        """حساب جودة نقاط الكسر"""
        lengths = [len1, len2, len3]
        
        # حساب الانحراف المعياري لأطوال الأسطر (كلما قل، كان أفضل)
        mean_length = sum(lengths) / 3
        variance = sum((l - mean_length) ** 2 for l in lengths) / 3
        std_dev = math.sqrt(variance)
        
        # درجة التوازن (كلما قل الانحراف، كانت الدرجة أعلى)
        balance_score = 1.0 / (1.0 + std_dev)
        
        # إعطاء أفضلية للأسطر المتوسطة الطول
        ideal_length = mean_length if mean_length > 0 else 1
        if ideal_length > 0:
            length_penalty = sum(abs(l - ideal_length) for l in lengths) / (ideal_length * 3)
            return max(0.0, balance_score - length_penalty * 0.1)
        else:
            return balance_score
    
    def _create_lines_from_breaks(self, text: str, breaks: List[int]) -> List[str]:
        """إنشاء الأسطر من نقاط الكسر"""
        lines = []
        
        # السطر الأول
        lines.append(text[:breaks[0]].strip())
        
        # الأسطر الوسطى
        for i in range(len(breaks) - 1):
            lines.append(text[breaks[i]:breaks[i + 1]].strip())
        
        # السطر الأخير
        lines.append(text[breaks[-1]:].strip())
        
        return lines
    
    def _balanced_split(self, text: str, max_line_length: int) -> List[str]:
        """التقسيم المتوازن للأسطر"""
        total_chars = len(text)
        base_length = total_chars // 3
        remainder = total_chars % 3
        
        # توزيع الأحرف بالتساوي
        line_lengths = [base_length, base_length, base_length]
        
        # إضافة الأحرف المتبقية للأسطر الأولى
        for i in range(remainder):
            line_lengths[i] += 1
        
        lines = []
        current_pos = 0
        
        for line_length in line_lengths:
            # البحث عن أفضل نقطة كسر ضمن الحدود المسموحة
            end_pos = min(current_pos + line_length, len(text))
            
            # البحث عن نقطة كسر أفضل ضمن نطاق أوسع
            search_start = max(current_pos + line_length - 8, current_pos)
            search_end = min(current_pos + line_length + 8, len(text))
            
            best_break = self._find_best_break_in_range(
                text, search_start, search_end
            )
            
            if best_break:
                end_pos = best_break
            
            lines.append(text[current_pos:end_pos].strip())
            current_pos = end_pos
        
        # تحسين التوازن - محاولة إعادة توزيع النص إذا كان غير متوازن جداً
        line_lengths = [len(line) for line in lines]
        max_diff = max(line_lengths) - min(line_lengths)
        
        # إذا كان الفرق كبيراً، محاولة تحسين التوازن
        if max_diff > 15:
            lines = self._improve_balance(lines, text, max_line_length)
        
        return lines
    
    def _improve_balance(self, lines: List[str], original_text: str, max_line_length: int) -> List[str]:
        """تحسين توازن الأسطر"""
        # محاولة دمج الأسطر القصيرة مع الأسطر الطويلة
        improved_lines = lines.copy()
        
        # العثور على أقصر وأطول سطر
        min_idx = min(range(3), key=lambda i: len(improved_lines[i]))
        max_idx = max(range(3), key=lambda i: len(improved_lines[i]))
        
        # محاولة نقل كلمات من السطر الطويل إلى السطر القصير
        if len(improved_lines[max_idx]) > len(improved_lines[min_idx]) + 10:
            long_line = improved_lines[max_idx]
            words = long_line.split()
            
            if len(words) > 2:  # إذا كان هناك كلمات كافية للنقل
                # نقل كلمة واحدة من السطر الطويل
                moved_word = words[-1]  # آخر كلمة
                if len(moved_word) < 20:  # تأكد من أن الكلمة ليست طويلة جداً
                    improved_lines[max_idx] = ' '.join(words[:-1]).strip()
                    improved_lines[min_idx] = (improved_lines[min_idx] + ' ' + moved_word).strip()
        
        return improved_lines
    
    def _find_best_break_in_range(self, text: str, start: int, end: int) -> Optional[int]:
        """البحث عن أفضل نقطة كسر في نطاق معين"""
        best_break = None
        
        for i in range(start, end):
            if self._is_good_break_point(text, i, 100):  # حد مؤقت
                # إذا كانت نقطة كسر جيدة
                if (i > 0 and text[i-1] == ' ') or text[i] in self.BREAK_PUNCTUATION:
                    best_break = i
                    break
        
        return best_break
    
    def _balance_words_across_lines(
        self, 
        words: List[str], 
        max_chars_per_line: int
    ) -> List[str]:
        """توزيع الكلمات على الأسطر بشكل متوازن"""
        lines = [[], [], []]  # 3 أسطر
        
        for word in words:
            # البحث عن السطر الذي يحتاج هذه الكلمة أكثر
            best_line = self._find_best_line_for_word(word, lines, max_chars_per_line)
            lines[best_line].append(word)
        
        # تحويل القوائم إلى نصوص
        return [' '.join(line) for line in lines]
    
    def _find_best_line_for_word(
        self, 
        word: str, 
        lines: List[List[str]], 
        max_chars_per_line: int
    ) -> int:
        """العثور على أفضل سطر لكلمة معينة"""
        word_length = len(word)
        
        # حساب أطوال الأسطر الحالية
        line_lengths = []
        for line in lines:
            current_length = sum(len(w) + 1 for w in line)  # +1 للمسافة
            if line:  # إذا كان السطر غير فارغ، نطرح مسافة
                current_length -= 1
            line_lengths.append(current_length)
        
        # محاولة وضع الكلمة في كل سطر
        best_line = 0
        best_difference = float('inf')
        
        for i, line_length in enumerate(line_lengths):
            new_length = line_length + (1 if lines[i] else 0) + word_length
            
            if new_length <= max_chars_per_line:
                # حساب الفروق عن الطول المثالي
                ideal_length = (sum(line_lengths) + word_length) / 3
                difference = abs(new_length - ideal_length)
                
                if difference < best_difference:
                    best_difference = difference
                    best_line = i
        
        return best_line
    
    def _balance_lines(self, lines: List[str], max_chars_per_line: int) -> List[str]:
        """توازن الأسطر إذا كانت أكثر من 3"""
        # دمج الأسطر الصغيرة مع الأسطر الكبيرة
        balanced_lines = []
        
        for line in lines:
            if len(line) <= max_chars_per_line // 2 and balanced_lines:
                # دمج مع السطر السابق
                balanced_lines[-1] = balanced_lines[-1] + " " + line
            else:
                balanced_lines.append(line)
        
        # إذا ما زال لدينا أكثر من 3 أسطر، نأخذ أول 3
        return balanced_lines[:3] if len(balanced_lines) > 3 else balanced_lines
    
    def _fill_lines(self, lines: List[str], original_text: str, max_chars_per_line: int) -> List[str]:
        """ملء الأسطر إذا كانت أقل من 3"""
        while len(lines) < 3:
            # إضافة سطر فارغ أو توزيع النص
            if len(lines) == 1:
                # محاولة تقسيم السطر الأول
                single_line = lines[0]
                if len(single_line) > max_chars_per_line // 2:
                    midpoint = len(single_line) // 2
                    # البحث عن نقطة كسر جيدة
                    for i in range(midpoint - 5, midpoint + 5):
                        if (i < len(single_line) and 
                            (single_line[i] == ' ' or 
                             single_line[i-1] in self.BREAK_PUNCTUATION if i > 0 else False)):
                            lines = [single_line[:i].strip(), single_line[i:].strip()]
                            break
                else:
                    lines.append("")
            else:
                lines.append("")
        
        return lines[:3]  # تأكد من وجود 3 أسطر فقط
    
    def _calculate_balance_score(self, lines: List[str], method: str) -> TextFormattingResult:
        """حساب درجة التوازن وتقييم النتيجة"""
        if not lines:
            return TextFormattingResult(
                formatted_lines=[""],
                total_lines=0,
                balance_score=0.0,
                original_length=0,
                formatted_length=0,
                formatting_method=method
            )
        
        # حساب أطوال الأسطر
        line_lengths = [len(line) for line in lines]
        
        # حساب درجة التوازن
        if len(line_lengths) > 1:
            mean_length = sum(line_lengths) / len(line_lengths)
            variance = sum((l - mean_length) ** 2 for l in line_lengths) / len(line_lengths)
            std_dev = math.sqrt(variance)
            balance_score = max(0.0, 1.0 - (std_dev / mean_length)) if mean_length > 0 else 1.0
        else:
            balance_score = 1.0
        
        # حساب طول النص المُنسق
        formatted_length = sum(len(line) for line in lines)
        original_length = sum(len(line) for line in lines)  # تقدير للمقارنة
        
        return TextFormattingResult(
            formatted_lines=lines,
            total_lines=len(lines),
            balance_score=balance_score,
            original_length=original_length,
            formatted_length=formatted_length,
            formatting_method=method
        )
    
    def format_with_ellipsis(self, text: str, max_chars: int = 50) -> str:
        """تنسيق النص مع إضافة نقاط إذا لزم الأمر"""
        if len(text) <= max_chars:
            return text
        
        # قطع النص عند حدود آمنة
        truncated = text[:max_chars-3]  # reserving space for "..."
        
        # البحث عن آخر نقطة كسر طبيعية
        last_space = truncated.rfind(' ')
        last_punctuation = -1
        
        for punct in self.BREAK_PUNCTUATION:
            pos = truncated.rfind(punct)
            last_punctuation = max(last_punctuation, pos)
        
        # اختيار أفضل نقطة كسر
        break_point = max(last_space, last_punctuation)
        if break_point > max_chars // 2:
            truncated = truncated[:break_point + 1]
        
        return truncated + "..."


def format_text_to_3_lines(
    text: str, 
    max_chars_per_line: int = 50,
    prefer_arabic_balance: bool = True,
    preserve_meaning: bool = True
) -> TextFormattingResult:
    """
    دالة مساعدة لتقسيم النص على 3 أسطر
    
    Args:
        text (str): النص المراد تقسيمه
        max_chars_per_line (int): الحد الأقصى للأحرف في كل سطر
        prefer_arabic_balance (bool): تفضيل التوازن للنصوص العربية
        preserve_meaning (bool): الحفاظ على معنى النص
    
    Returns:
        TextFormattingResult: نتيجة التنسيق
    
    Example:
        >>> result = format_text_to_3_lines("هذا نص طويل يحتاج إلى تقسيم على ثلاثة أسطر متوازنة")
        >>> print(result.formatted_lines)
        ['هذا نص طويل يحتاج', 'إلى تقسيم على ثلاثة', 'أسطر متوازنة']
    """
    formatter = PhotoshopTextFormatter()
    return formatter.format_text_to_3_lines(
        text=text,
        max_chars_per_line=max_chars_per_line,
        prefer_arabic_balance=prefer_arabic_balance,
        preserve_meaning=preserve_meaning
    )


# دوال مساعدة إضافية
def analyze_text_structure(text: str) -> dict:
    """تحليل هيكل النص لفهم خصائصه"""
    formatter = PhotoshopTextFormatter()
    
    analysis = {
        'total_chars': len(text),
        'word_count': len(text.split()),
        'is_arabic': formatter._is_arabic_text(text),
        'punctuation_marks': sum(1 for char in text if char in formatter.BREAK_PUNCTUATION),
        'estimated_lines_needed': math.ceil(len(text) / 50),  # تقدير تقريبي
    }
    
    return analysis


def get_optimal_line_settings(text: str) -> dict:
    """الحصول على الإعدادات المثلى للتقسيم"""
    analysis = analyze_text_structure(text)
    
    if analysis['is_arabic']:
        max_chars = 45 if analysis['total_chars'] < 100 else 50
        balance_preference = True
    else:
        max_chars = 40 if analysis['total_chars'] < 80 else 45
        balance_preference = False
    
    return {
        'max_chars_per_line': max_chars,
        'prefer_arabic_balance': balance_preference,
        'preserve_meaning': True,
        'analysis': analysis
    }


if __name__ == "__main__":
    # اختبار الدالة
    test_texts = [
        "هذا نص عربي طويل يحتاج إلى تقسيم ذكي على ثلاثة أسطر متوازنة مع الحفاظ على المعنى",
        "In the name of Allah, the Most Gracious, the Most Merciful",
        "Au nom d'Allah, le Tout Miséricordieux, le Très Miséricordieux",
        "En el nombre de Allah, el Más Compasivo, el Más Misericordioso"
    ]
    
    print("🧪 اختبار نظام التقسيم الذكي على 3 أسطر:")
    print("=" * 60)
    
    for i, text in enumerate(test_texts, 1):
        print(f"\n📝 النص #{i}: {text}")
        print("-" * 40)
        
        result = format_text_to_3_lines(text, max_chars_per_line=40)
        
        print(f"📊 نتيجة التنسيق:")
        print(f"   🔢 عدد الأسطر: {result.total_lines}")
        print(f"   ⚖️  درجة التوازن: {result.balance_score:.3f}")
        print(f"   📏 طول النص الأصلي: {result.original_length}")
        print(f"   ✂️  طول النص المُنسق: {result.formatted_length}")
        print(f"   🛠️  طريقة التنسيق: {result.formatting_method}")
        
        print(f"   📋 الأسطر المقسمة:")
        for j, line in enumerate(result.formatted_lines, 1):
            print(f"      {j}. {line} ({len(line)} حرف)")
        
        print()