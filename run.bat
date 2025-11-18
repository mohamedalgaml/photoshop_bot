@echo off
chcp 65001 >nul
echo 🎯 روبوت ترجمات القرآن مع Photoshop - النسخة المدمجة النهائية
echo ================================================================
echo.
echo 📅 الإصدار: 2.0.0 (Ultimate)
echo 👨‍💻 المطور: MiniMax Agent
echo 📅 تاريخ الإنشاء: 2025-11-19
echo ================================================================
echo.

echo 🔍 فحص المتطلبات...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python غير مثبت أو غير موجود في PATH
    echo 💡 قم بتثبيت Python من https://python.org
    pause
    exit /b 1
)

echo ✅ Python موجود
echo.

echo 📦 تثبيت المتطلبات...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ⚠️ تحذير: بعض المتطلبات لم تثبت بنجاح
    echo 💡 قد تحتاج لتشغيل البرنامج كمدير (Admin)
    echo.
)

echo.
echo 🚀 تشغيل البرنامج...
echo ================================================================

python main.py

echo.
echo ================================================================
echo 🎉 انتهى التشغيل!
echo.
pause