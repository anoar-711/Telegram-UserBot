"""
ملف لمنع إغلاق البوت على منصات الاستضافة
بعض المنصات تغلق الخدمة إذا ما في نشاط HTTP
"""

import os
from threading import Thread
from flask import Flask
import logging

logging.getLogger('werkzeug').setLevel(logging.ERROR)

app = Flask(__name__)

@app.route('/')
def home():
    return "✅ Telegram UserBot is running!"

@app.route('/health')
def health():
    return "OK", 200

def run():
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port, debug=False, use_reloader=False)

def keep_alive():
    t = Thread(target=run)
    t.daemon = True
    t.start()
    print(f"🌐 خادم البقاء شغال على البورت {os.environ.get('PORT', 8080)}")

if __name__ == "__main__":
    keep_alive()
    # Keep main thread alive
    while True:
        import time
        time.sleep(60)

