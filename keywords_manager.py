"""
إدارة الكلمات المطلوبة - إضافة وحذف وعرض
"""

import os
import json

KEYWORDS_FILE = "keywords.json"

def load_keywords():
    if os.path.exists(KEYWORDS_FILE):
        with open(KEYWORDS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_keywords(kw):
    with open(KEYWORDS_FILE, "w", encoding="utf-8") as f:
        json.dump(kw, f, ensure_ascii=False, indent=2)

def main():
    keywords = load_keywords()
    
    while True:
        print("\n" + "=" * 40)
        print("📋 إدارة الكلمات المطلوبة")
        print("=" * 40)
        print(f"📊 العدد الحالي: {len(keywords)}")
        print("1️⃣ عرض الكلمات")
        print("2️⃣ إضافة كلمة")
        print("3️⃣ إضافة كلمات متعددة")
        print("4️⃣ حذف كلمة")
        print("5️⃣ تفريغ الكل")
        print("6️⃣ حفظ في ملف للنسخ الاحتياطي")
        print("7️⃣ خروج")
        
        choice = input("\n🔢 اختر رقم: ").strip()
        
        if choice == "1":
            if keywords:
                print("\n📋 الكلمات الحالية:")
                for i, kw in enumerate(keywords, 1):
                    print(f"  {i}. {kw}")
            else:
                print("📭 لا توجد كلمات")
        
        elif choice == "2":
            kw = input("📝 الكلمة الجديدة: ").strip()
            if kw and kw not in keywords:
                keywords.append(kw)
                save_keywords(keywords)
                print(f"✅ تم إضافة: {kw}")
            elif kw in keywords:
                print("⚠️ الكلمة موجودة مسبقاً")
        
        elif choice == "3":
            kws = input("📝 أدخل الكلمات مفصولة بفاصلة: ").strip()
            added = 0
            for kw in kws.split(","):
                kw = kw.strip()
                if kw and kw not in keywords:
                    keywords.append(kw)
                    added += 1
            if added:
                save_keywords(keywords)
                print(f"✅ تم إضافة {added} كلمة جديدة")
            else:
                print("⚠️ كل الكلمات موجودة مسبقاً")
        
        elif choice == "4":
            if not keywords:
                print("📭 لا توجد كلمات")
                continue
            
            print("\n📋 الكلمات الحالية:")
            for i, kw in enumerate(keywords, 1):
                print(f"  {i}. {kw}")
            
            try:
                idx = int(input("🔢 رقم الكلمة للحذف: ")) - 1
                if 0 <= idx < len(keywords):
                    removed = keywords.pop(idx)
                    save_keywords(keywords)
                    print(f"✅ تم حذف: {removed}")
                else:
                    print("❌ رقم غير صحيح")
            except ValueError:
                print("❌ أدخل رقماً صحيحاً")
        
        elif choice == "5":
            confirm = input("⚠️ تأكيد تفريغ الكل؟ (yes/no): ")
            if confirm.lower() == "yes":
                keywords = []
                save_keywords(keywords)
                print("✅ تم التفريغ")
        
        elif choice == "6":
            backup_file = "keywords_backup.txt"
            with open(backup_file, "w", encoding="utf-8") as f:
                f.write("\n".join(keywords))
            print(f"✅ تم الحفظ في: {backup_file}")
        
        elif choice == "7":
            print("👋 إلى اللقاء!")
            break

if __name__ == "__main__":
    main()

