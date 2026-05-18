import asyncio
import os
import json
import re
from datetime import datetime
from telethon import TelegramClient, events
import logging

# -------------------- إعدادات التسجيل --------------------
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# -------------------- الإعدادات --------------------
API_ID = os.getenv("API_ID")
API_HASH = os.getenv("API_HASH")
SESSION_NAME = "userbot_session"
CONFIG_FILE = "config.json"
KEYWORDS_FILE = "keywords.json"

if not API_ID or not API_HASH:
    logger.error("❌ API_ID و API_HASH غير موجودين! أضفهم كمتغيرات بيئية")
    API_ID = int(input("🔑 API ID: "))
    API_HASH = input("🔑 API HASH: ")

# -------------------- تحميل وحفظ --------------------
def load_json(filename, default):
    try:
        if os.path.exists(filename):
            with open(filename, "r", encoding="utf-8") as f:
                return json.load(f)
    except Exception as e:
        logger.warning(f"⚠️ خطأ في تحميل {filename}: {e}")
    return default

def save_json(filename, data):
    try:
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error(f"❌ خطأ في حفظ {filename}: {e}")

# -------------------- كلاس البوت --------------------
class KeywordHunter:
    def __init__(self):
        self.config = load_json(CONFIG_FILE, {
            "channel_id": 0,
            "groups_to_watch": [],
            "blocked_users": [],
            "blocked_groups": [],
            "filter_links": True,
            "filter_ads": True,
            "owner_id": 0,
            "bot_username": "",
            "send_to_bot": False
        })
        self.keywords = load_json(KEYWORDS_FILE, [
            "واجب", "بحث", "شرح", "تقرير", "استفسار",
            "مساعدة", "خدمة", "طلب", "homework", "assignment",
            "research", "help", "project", "حل", "سؤال"
        ])
        self.client = None
        self.stats = {"total_caught": 0, "start_time": datetime.now().isoformat()}
        self.processed_ids = set()

    async def start(self):
        """تشغيل وتسجيل الدخول"""
        logger.info("🚀 بدء تشغيل البوت...")
        
        self.client = TelegramClient(SESSION_NAME, int(API_ID), API_HASH)
        await self.client.start()
        
        if not await self.client.is_user_authorized():
            logger.warning("❌ لم يتم تسجيل الدخول!")
            return False
        
        me = await self.client.get_me()
        self.config["owner_id"] = me.id
        save_json(CONFIG_FILE, self.config)
        
        logger.info(f"✅ تم تسجيل الدخول كـ {me.first_name} (@{me.username or 'لا يوجد'})")
        logger.info(f"📊 عدد الكلمات المطلوبة: {len(self.keywords)}")
        logger.info(f"📊 عدد المجموعات المراقبة: {len(self.config.get('groups_to_watch', []))}")
        
        return True

    async def send_alert(self, event, sender, text, found_keywords):
        """إرسال التنبيه للقناة أو البوت"""
        try:
            chat = await event.get_chat()
            chat_title = chat.title if hasattr(chat, 'title') else "غير معروف"
            
            first_name = getattr(sender, 'first_name', '') or ''
            last_name = getattr(sender, 'last_name', '') or ''
            full_name = f"{first_name} {last_name}".strip() or "غير معروف"
            username = getattr(sender, 'username', None) or "لا يوجد"
            sender_id = sender.id
            
            chat_id_clean = str(chat.id).replace('-100', '') if str(chat.id).startswith('-100') else str(chat.id)
            message_link = f"https://t.me/c/{chat_id_clean}/{event.message.id}"
            
            keywords_str = "، ".join(found_keywords)
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            groups_count = len(self.config.get("groups_to_watch", []))
            text_preview = text[:300]
            
            msg = f"""🚨 **صيد جديد!**

**🎯 الكلمات:** {keywords_str}

👤 **الاسم:** {full_name}
🆔 **الآيدي:** `{sender_id}`
🔗 **اليوزر:** @{username}
🏫 **المجموعة:** {chat_title}

💬 **الرسالة:**
`{text_preview}`

🔗 [رابط الرسالة]({message_link})
⏰ **الوقت:** {current_time}
📊 **المجموعات:** {groups_count}"""
            
            # إرسال إلى القناة
            if self.config.get("channel_id"):
                try:
                    await self.client.send_message(
                        int(self.config["channel_id"]),
                        msg,
                        link_preview=False
                    )
                    logger.info(f"✅ تم الإرسال للقناة - {keywords_str}")
                except Exception as e:
                    logger.error(f"❌ خطأ في الإرسال للقناة: {e}")
            
            # إرسال إلى البوت
            if self.config.get("send_to_bot") and self.config.get("bot_username"):
                try:
                    await self.client.send_message(
                        self.config["bot_username"],
                        msg,
                        link_preview=False
                    )
                    logger.info(f"✅ تم الإرسال للبوت - {keywords_str}")
                except Exception as e:
                    logger.error(f"❌ خطأ في الإرسال للبوت: {e}")
            
            self.stats["total_caught"] += 1
            
        except Exception as e:
            logger.error(f"❌ خطأ عام في الإرسال: {e}")

    async def watch_groups(self):
        """مراقبة المجموعات"""
        
        @self.client.on(events.NewMessage)
        async def handler(event):
            try:
                if not event.is_group:
                    return
                
                chat_id = event.chat_id
                
                if chat_id not in self.config.get("groups_to_watch", []):
                    return
                
                # منع التكرار
                msg_id = f"{chat_id}_{event.message.id}"
                if msg_id in self.processed_ids:
                    return
                self.processed_ids.add(msg_id)
                
                if len(self.processed_ids) > 10000:
                    self.processed_ids.clear()
                
                sender = await event.get_sender()
                sender_id = sender.id
                
                if sender_id in self.config.get("blocked_users", []):
                    return
                if chat_id in self.config.get("blocked_groups", []):
                    return
                
                text = event.message.text or ""
                if not text:
                    return
                
                # فلترة الروابط
                if self.config.get("filter_links", True):
                    if re.search(r'https?://\S+', text):
                        return
                
                # فلترة الإعلانات
                if self.config.get("filter_ads", True):
                    ad_patterns = [
                        r'\b(اشتر|بيع|خصم|عرض|تخفيض|discount|sale|buy|sell|سعر|price|دولار|ريال|جنيه)\b'
                    ]
                    for pattern in ad_patterns:
                        if re.search(pattern, text, re.IGNORECASE):
                            return
                
                # البحث عن الكلمات
                found_keywords = []
                text_lower = text.lower()
                for kw in self.keywords:
                    if kw.lower() in text_lower:
                        found_keywords.append(kw)
                
                if found_keywords:
                    await self.send_alert(event, sender, text, found_keywords)
                    
            except Exception as e:
                logger.error(f"❌ خطأ في معالجة الرسالة: {e}")
        
        logger.info("👀 بدء المراقبة...")
        await self.client.run_until_disconnected()

    async def add_group_by_link(self, link):
        """الدخول للمجموعة عبر رابط"""
        try:
            from telethon.tl.functions.messages import ImportChatInviteRequest
            
            if "joinchat/" in link or "+" in link:
