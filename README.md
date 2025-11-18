# Task Manager Discord Bot

Küçük ekipler için görev yönetimi yapan bir Discord botu. Bot, görev ekleme, silme, görüntüleme ve tamamlama yeteneklerine sahiptir. Tamamlanan görevler için kutlama görseli oluşturabilir.

## Özellikler

- ✅ Görev ekleme (`!add_task`)
- ✅ Görev silme (`!delete_task`)
- ✅ Görev listeleme (`!show_tasks`)
- ✅ Görev tamamlama (`!complete_task`)
- ✅ Tamamlanan görevler için kutlama görseli (`!celebrate`)
- ✅ SQLite veritabanı ile veri saklama
- ✅ Fusion Brain API ile görsel üretimi (anahtar yoksa yerel rozet oluşturma)

## Kurulum

### Gereksinimler

- Python 3.8 veya üzeri
- Discord Bot Token
- (Opsiyonel) Fusion Brain API Key ve Secret Key (kutlama görseli için)
- Pillow (yerel kutlama rozeti oluşturmak için)

### Adımlar

1. **Repository'yi klonlayın:**
   ```bash
   git clone <repository-url>
   cd discordbot/task_manager_bot
   ```

2. **Bağımlılıkları yükleyin:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Discord Bot Token'ını ayarlayın:**
   
   Proje kök dizininde `.env` dosyası oluşturun ve token'ınızı ekleyin:
   ```
   DISCORD_BOT_TOKEN=your_discord_bot_token_here
   FUSION_BRAIN_API_KEY=your_api_key_here
   FUSION_BRAIN_SECRET_KEY=your_secret_key_here
   ```
   
   **Not:** `.env` dosyası zaten oluşturulmuşsa, içindeki token değerlerini güncelleyin.

## Başlatma

Botu başlatmak için:

```bash
python bot.py
```

Bot başarıyla bağlandığında konsolda "Task Manager Bot has connected to Discord!" mesajını göreceksiniz.

## Kullanım

### Komutlar

#### `!add_task <description>`
Açıklaması belirtilen bir görev ekler.

**Örnek:**
```
!add_task Proje dokümantasyonunu tamamla
```

**Yanıt:**
```
Task added! To list all tasks use !show_tasks
```

#### `!delete_task <task_id>`
Belirtilen ID'ye sahip görevi siler.

**Örnek:**
```
!delete_task 2
```

**Yanıt:**
```
Task 2 deleted.
```

#### `!show_tasks`
Tüm görevlerin listesini gösterir.

**Örnek:**
```
!show_tasks
```

**Yanıt:**
```
Here is the list of tasks.
1: İlk görev (Completed: ☒)
2: İkinci görev (Completed: ✅)
```

Eğer görev yoksa:
```
You have no tasks.
```

#### `!complete_task <task_id>`
Belirtilen ID'ye sahip görevi tamamlandı olarak işaretler.

**Örnek:**
```
!complete_task 1
```

**Yanıt:**
```
Task 1 marked as completed.
```

#### `!celebrate <task_id>`
Tamamlanan bir görev için kutlama görseli oluşturur ve paylaşır. Fusion Brain API kullanır; API anahtarları tanımlı değilse Pillow ile yerel bir rozet/poster üretir.

**Örnek:**
```
!celebrate 1
```

**Yanıt:**
Kutlama görseli ile birlikte:
```
🎉 Congratulations on completing task 1: Görev açıklaması! 🎊✨
```

**Notlar:**

- Görev tamamlanmamışsa:
```
Task 1 is not completed yet. Please complete it first using !complete_task 1
```

- Oluşturulan görseller `images/` klasörüne kaydedilir ve Discord kanalına PNG olarak yüklenir.

## Testler

Proje, pytest tabanlı testler içerir. Testler izole bir veritabanı üzerinde çalışır ve hem başarılı senaryoları hem de hata durumlarını doğrular.

### Testleri Çalıştırma

```bash
python run_tests.py
```

veya doğrudan pytest ile:

```bash
pytest tests/ -v
```

### Test Dosyaları

- `tests/test_add_task.py` - Görev ekleme işlevleri için testler
- `tests/test_delete_task.py` - Görev silme işlevleri için testler
- `tests/test_show_tasks.py` - Görev listeleme işlevleri için testler
- `tests/test_complete_task.py` - Görev tamamlama işlevleri için testler

## Proje Yapısı

```
task_manager_bot/
├── bot.py                 # Discord bot ana dosyası
├── database.py            # SQLite veritabanı işlemleri
├── images/                # Oluşturulan kutlama görselleri
├── tests/                 # Test dosyaları
│   ├── test_add_task.py
│   ├── test_delete_task.py
│   ├── test_show_tasks.py
│   └── test_complete_task.py
├── requirements.txt       # Python bağımlılıkları
├── README.md             # Bu dosya
└── run_tests.py          # Test çalıştırma scripti
```

## Veritabanı

Bot, SQLite veritabanı kullanır. Veritabanı dosyası (`tasks.db`) bot ilk çalıştırıldığında otomatik olarak oluşturulur.

### Veritabanı Şeması

```sql
CREATE TABLE tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    description TEXT NOT NULL,
    completed INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

## Discord Bot Oluşturma

1. [Discord Developer Portal](https://discord.com/developers/applications) adresine gidin
2. "New Application" butonuna tıklayın
3. Uygulamanıza bir isim verin
4. "Bot" sekmesine gidin
5. "Add Bot" butonuna tıklayın
6. "Token" bölümünden bot token'ınızı kopyalayın
7. "OAuth2" > "URL Generator" sekmesinden bot izinlerini seçin ve botu sunucunuza ekleyin

## Lisans

Bu proje eğitim amaçlıdır.

