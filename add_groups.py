"""
إدارة المجموعات - إضافة وحذف وعرض
"""

import asyncio
import os
import json
from telethon import TelegramClient

API_ID = int(input("🔑 API ID: ").strip())
API_HASH = input("🔑 API HASH: ").strip()
SESSION_NAME = "userbot_session"
CONFIG_FILE = "config.json"

def load_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"groups_to_watch": []}

def save_config(config):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)

async def main():
    client = TelegramClient(SESSION_NAME, int(API_ID), API_HASH)
    await client.start()
    
    if not await client.is_user_authorized():
        print("❌ لم يتم تسجيل الدخول! شغل login.py أولاً")
        return
    
    config = load_config()
    me = await client.get_me()
    print(f"\n✅ مرحباً {me.first_name}")
    print(f"📊 المجموعات الحالية: {len(config.get('groups_to_watch', []))}")
    
    while True:
        print("\n" + "=" * 40)
        print("📋 قائمة التحكم:")
        print("1️⃣ إضافة مجموعة (رابط دعوة)")
        print("2️⃣ إضافة مجموعة (معرف @)")
        print("3️⃣ عرض المجموعات الحالية")
        print("4️⃣ حذف مجموعة")
        print("5️⃣ تفريغ القائمة كاملة")
        print("6️⃣ خروج")
        
        choice = input("\n🔢 اختر رقم: ").strip()
        
        if choice == "1":
            link = input("🔗 رابط الدعوة: ").strip()
            try:
                from telethon.tl.functions.messages import ImportChatInviteRequest
                
                if "joinchat/" in link:
                    hash_str = link.split("joinchat/")[-1]
                elif "+" in link:
                    hash_str = link.split("+")[-1]
                else:
                    print("❌ رابط غير صحيح")
                    continue
                
                updates = await client(ImportChatInviteRequest(hash_str))
                chat = updates.chats[0]
                
                if chat.id not in config["groups_to_watch"]:
                    config["groups_to_watch"].append(chat.id)
                    save_config(config)
                    print(f"✅ تم الدخول وإضافة: {chat.title}")
                else:
                    print("⚠️ المجموعة موجودة مسبقاً")
                    
            except Exception as e:
                print(f"❌ خطأ: {e}")
        
        elif choice == "2":
            username = input("🏷️ معرف المجموعة (مثل @testgroup): ").strip()
            try:
                entity = await client.get_entity(username)
                if hasattr(entity, 'title'):
                    if entity.id not in config["groups_to_watch"]:
                        config["groups_to_watch"].append(entity.id)
                        save_config(config)
                        print(f"✅ تم إضافة: {entity.title}")
                    else:
                        print("⚠️ موجودة مسبقاً")
                else:
                    print("❌ هذا ليس مجموعة")
            except Exception as e:
                print(f"❌ خطأ: {e}")
        
        elif choice == "3":
            if not config.get("groups_to_watch"):
                print("📭 لا توجد مجموعات")
                continue
            
            print(f"\n📋 المجموعات المراقبة ({len(config['groups_to_watch'])}):")
            print("-" * 40)
            for i, gid in enumerate(config["groups_to_watch"], 1):
                try:
                    entity = await client.get_entity(gid)
                    title = entity.title if hasattr(entity, 'title') else 'غير معروف'
                    print(f"{i}. {title}")
                    print(f"   🆔 {gid}")
                    if hasattr(entity, 'username') and entity.username:
                        print(f"   🔗 @{entity.username}")
                    print()
                except:
                    print(f"{i}. 🆔 {gid} - (غير متاح)")
        
        elif choice == "4":
            if not config.get("groups_to_watch"):
                print("📭 لا توجد مجموعات")
                continue
            
            print("\n📋 المجموعات الحالية:")
            for i, gid in enumerate(config["groups_to_watch"], 1):
                try:
                    entity = await client.get_entity(gid)
                    title = entity.title if hasattr(entity, 'title') else 'غير معروف'
                    print(f"{i}. {title} (ID: {gid})")
                except:
                    print(f"{i}. ID: {gid} (غير متاح)")
            
            try:
                idx = int(input("\n🔢 رقم المجموعة للحذف: ")) - 1
                if 0 <= idx < len(config["groups_to_watch"]):
                    removed = config["groups_to_watch"].pop(idx)
                    save_config(config)
                    print(f"✅ تم الحذف")
                else:
                    print("❌ رقم غير صحيح")
            except ValueError:
                print("❌ أدخل رقماً صحيحاً")
        
        elif choice == "5":
            confirm = input("⚠️ تأكيد تفريغ كل المجموعات؟ (yes/no): ")
            if confirm.lower() == "yes":
                config["groups_to_watch"] = []
                save_config(config)
                print("✅ تم التفريغ")
        
        elif choice == "6":
            print("👋 إلى اللقاء!")
            break
    
    await client.disconnect()

if __name__ == "__main__":
    asyncio.run(main())

