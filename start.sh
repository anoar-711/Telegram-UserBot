#!/bin/bash

echo "=========================================="
echo "  🤖 Telegram UserBot - Keyword Hunter"
echo "=========================================="
echo ""

# التحقق من المتغيرات البيئية
if [ -z "$API_ID" ] || [ -z "$API_HASH" ]; then
    echo "❌ خطأ: API_ID و API_HASH مطلوبان"
    echo "📝 أضفهم كمتغيرات بيئية قبل التشغيل"
    exit 1
fi

echo "✅ API_ID: موجود"
echo "✅ API_HASH: موجود"
echo ""

# تثبيت المكتبات
echo "📦 تثبيت المكتبات..."
pip install -r requirements.txt --quiet
echo "✅ تم التثبيت"
echo ""

# تشغيل البوت
echo "🚀 تشغيل البوت..."
python main.py

