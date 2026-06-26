# ወራቤ ዲጂታል ID — Telegram Bot

## Render.com ላይ እንዴት ይጫናሉ

### ደረጃ 1: GitHub ላይ ፕሮጀክት ፍጠሩ
1. github.com ይሂዱ → New repository
2. "worabe-bot" ብለው ይስሙ
3. ሶስቱን ፋይሎች (bot.py, requirements.txt, render.yaml) upload አድርጉ

### ደረጃ 2: Render.com ላይ ያሄዱ
1. render.com ይሂዱ → Sign up (GitHub ን ይጠቀሙ)
2. "New +" → "Web Service" (ወይም Worker)
3. GitHub repo ዎን ምረጡ
4. Environment Variables ውስጥ:
   - BOT_TOKEN = (አዲሱ Token ዎ)
   - ADMIN_CHAT_ID = (Admin Telegram Chat ID — ከ @userinfobot ያግኙ)
5. Deploy ይጫኑ

### ADMIN_CHAT_ID እንዴት ያገኛሉ
1. Telegram ላይ @userinfobot ይፈልጉ
2. /start ብለው ይፃፉ
3. ID ቁጥርዎን ይሰጥዎታሎ — ያንን ወደ ADMIN_CHAT_ID ይጻፉ

