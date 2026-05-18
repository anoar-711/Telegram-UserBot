"""
تسجيل الدخول لأول مرة وإنشاء الجلسة
شغله على جهازك المحلي فقط
"""

import asyncio
from telethon import TelegramClient

async def main():
    print("=" * 50)
    print("🔑 تسجيل الدخول إلى تيليجرام")
    print("=" * 50)
    
    API_ID = int(input("🔑 API ID: ").strip())
    API_HASH = input("🔑 API HASH: ").strip()
    SESSION_NAME = "userbot_session"
    
    client = TelegramClient(SESSION_NAME, API_ID, API_HASH)
    
    print("\n📱 سيتم إرسال كود إلى تيليجرام...")
    await client.start()
    
    if await client.is_user_authorized():
        me = await client.get_me()
        print(f"\n✅ تم تسجيل الدخول بنجاح!")
        print(f"👤 الاسم: {me.first_name}")
        print(f"🆔 الآيدي: {me.id}")
        print(f"🔗 اليوزر: @{me.username or 'لا يوجد'}")
        print(f"\n📁 تم حفظ الجلسة في: {SESSION_NAME}.session")
        print(f"📂 حجم الملف: {__import__('os').path.getsize(f'{SESSION_NAME}.session')} بايت")
        print("\n🚀 الآن ارفع هذا الملف مع باقي ملفات البوت")
    else:
        print("❌ فشل تسجيل الدخول")
    
    await client.disconnect()

if __name__ == "__main__":
    asyncio.run(main())

