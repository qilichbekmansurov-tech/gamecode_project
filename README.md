# 🎮 GameCode - O'yinlar orqali dasturlash platformasi

## Xususiyatlar
- 👑 **Admin Panel**: O'yinlar qo'shish, tahrirlash, talabalarni boshqarish
- 🎓 **Talaba Paneli**: O'yinlar o'ynash, ball to'plash
- 🤖 **AI Yordamchi (Grok)**: Kod tahlili, savol-javob
- 🏆 **Reyting Tizimi**: Top talabalar jadvali
- 💎 **Liquid Glass Design**: Zamonaviy, chiroyli dizayn

## O'rnatish

### 1. Python kutubxonalarini o'rnatish:
```bash
pip install django pillow requests
```

### 2. Ma'lumotlar bazasini tayyorlash:
```bash
python manage.py migrate
```

### 3. Grok API kalitini sozlash:
`gamecode_project/settings.py` faylida:
```python
GROK_API_KEY = 'sizning-grok-api-kalitingiz'
```
Yoki muhit o'zgaruvchisi sifatida:
```bash
set GROK_API_KEY=sizning-kalit
```

### 4. Serverni ishga tushirish:
```bash
python manage.py runserver
```

## Kirish ma'lumotlari (namuna)

| Rol | Login | Parol |
|-----|-------|-------|
| Admin | admin | admin123 |
| Talaba | talaba1 | talaba123 |

## URL manzillar
- `/` - Bosh sahifa
- `/accounts/login/` - Kirish turi tanlash
- `/accounts/admin-login/` - Admin kirish
- `/accounts/student-login/` - Talaba kirish
- `/admin-panel/` - Admin boshqaruvi
- `/dashboard/` - Talaba dashboard
- `/games/` - O'yinlar ro'yxati
- `/ai/chat/` - AI yordamchi
- `/leaderboard/` - Reyting jadvali
