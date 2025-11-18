#!/bin/bash

echo "🎯 روبوت ترجمات القرآن مع Photoshop - النسخة المدمجة النهائية"
echo "================================================================"
echo
echo "📅 الإصدار: 2.0.0 (Ultimate)"
echo "👨‍💻 المطور: MiniMax Agent"
echo "📅 تاريخ الإنشاء: 2025-11-19"
echo "================================================================"
echo

echo "🔍 فحص المتطلبات..."

# فحص Python
if ! command -v python3 &> /dev/null; then
    if ! command -v python &> /dev/null; then
        echo "❌ Python غير مثبت"
        echo "💡 قم بتثبيت Python من https://python.org"
        exit 1
    else
        PYTHON_CMD="python"
    fi
else
    PYTHON_CMD="python3"
fi

echo "✅ Python موجود: $($PYTHON_CMD --version)"
echo

echo "📦 تثبيت المتطلبات..."
$PYTHON_CMD -m pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "⚠️ تحذير: بعض المتطلبات لم تثبت بنجاح"
    echo "💡 قد تحتاج لتشغيل: sudo $PYTHON_CMD -m pip install -r requirements.txt"
    echo
fi

echo
echo "🚀 تشغيل البرنامج..."
echo "================================================================"

$PYTHON_CMD main.py

echo
echo "================================================================"
echo "🎉 انتهى التشغيل!"
echo