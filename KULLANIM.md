# YouTube Search Python - Kullanım Kılavuzu

## yt-dlp Olmadan Video İndirme! 🎉

Bu kütüphane artık **yt-dlp'ye bağımlı olmadan** çalışıyor!

### ✅ Özellikler

- Video/Kanal/Playlist arama
- Video bilgisi çıkarma  
- **Stream URL'leri çıkarma (yt-dlp olmadan!)**
- **Video indirme (kendi downloader'ımız)**
- Async & Sync desteği
- httpx 0.28.1+ uyumlu

---

## 🚀 Kurulum

```bash
# Kütüphaneyi projenize ekleyin
cd "youtube-search-python-main"
```

### Gerekli Kütüphaneler

```bash
pip install httpx
```

---

## 📖 Kullanım Örnekleri

### 1. Video Arama

```python
from youtubesearchpython import VideosSearch

search = VideosSearch('Python tutorial', limit=5)
results = search.result()

for video in results['result']:
    print(f"Başlık: {video['title']}")
    print(f"Link: {video['link']}")
    print()
```

### 2. Stream URL'lerini Çıkarma (yt-dlp OLMADAN!)

```python
from youtubesearchpython import Video, StreamURLFetcher
from youtubesearchpython.core.componenthandler import getVideoId

# Video linki
video_link = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

# Video formatlarını al
video_info = Video.getFormats(video_link, mode=1)

# ID ekle (gerekli)
video_info['id'] = getVideoId(video_link)
video_info['link'] = video_link

# Stream URL'lerini çıkar
fetcher = StreamURLFetcher()
result = fetcher.getAll(video_info)
streams = result['streams']

# URL'leri göster
for stream in streams:
    print(f"ITAG: {stream['itag']}")
    print(f"Kalite: {stream.get('qualityLabel', 'Ses')}")
    print(f"URL: {stream['url'][:80]}...")
    print()
```

### 3. Video İndirme

```python
from youtubesearchpython import VideoDownloader

# Stream URL'den indir
downloader = VideoDownloader()

def progress_callback(downloaded, total):
    percentage = (downloaded / total) * 100
    print(f"\rİndiriliyor: {percentage:.1f}%", end='')

success = downloader.download(
    url=stream_url,
    output_path='video.mp4',
    progress_callback=progress_callback
)

if success:
    print("\n✅ İndirme tamamlandı!")
```

### 4. Async Kullanım

```python
import asyncio
from youtubesearchpython import VideosSearch, VideoDownloader

async def download_async():
    # Arama
    search = VideosSearch('music', limit=1)
    results = await search.next()
    
    # İndirme
    downloader = VideoDownloader()
    await downloader.download_async(url, 'video.mp4')

asyncio.run(download_async())
```

---

## 🎯 Tam Örnek: Arama + İndirme

```python
from youtubesearchpython import VideosSearch, Video, StreamURLFetcher, VideoDownloader
from youtubesearchpython.core.componenthandler import getVideoId

# 1. Video ara
print("🔍 Video araması...")
search = VideosSearch('Python', limit=1)
results = search.result()
video_link = results['result'][0]['link']

# 2. Stream URL'lerini al
print("🎬 Stream URL'leri alınıyor...")
video_info = Video.getFormats(video_link, mode=1)
video_info['id'] = getVideoId(video_link)
video_info['link'] = video_link

fetcher = StreamURLFetcher()
streams = fetcher.getAll(video_info)['streams']

# 3. En iyi kaliteyi seç
best_stream = streams[0]  # İlk stream genelde en iyisi
stream_url = best_stream['url']

# 4. İndir
print("⬇️ İndiriliyor...")
downloader = VideoDownloader()
downloader.download(stream_url, 'video.mp4')
print("✅ Tamamlandı!")
```

---

## 🛠️ Sorun Giderme

### "Invalid status code" Hatası

YouTube API'si bazen farklı client'lar gerektirir. Varsayılan olarak `IOS` client kullanılıyor.

### "Video ID not found" Hatası

`Video.getFormats()` kullanırken ID manuel eklemelisiniz:

```python
video_info['id'] = getVideoId(video_link)
video_info['link'] = video_link
```

### Stream URL'leri Çalışmıyor

Bazı videolar:
- Yaş kısıtlamalı olabilir
- Coğrafi olarak engellenmiş olabilir
- Canlı yayın olabilir

Bu durumlarda farklı client deneyin:
```python
from youtubesearchpython.core.video import VideoCore
vc = VideoCore(video_id, None, 1, None, False, overridedClient="ANDROID")
```

---

## 📋 Desteklenen Client'lar

- `IOS` - Varsayılan, en stabil
- `ANDROID` - Alternatif
- `WEB` - Web tarayıcı
- `TV_EMBED` - Yaş kısıtlamalı videolar için
- `WEB_EMBED` - Embed videolar için

---

## 💡 İpuçları

1. **Throttling**: Bazı stream'ler `throttled: true` olabilir, bunlar yavaş indirilir
2. **Format Seçimi**: `itag` ile belirli format seçebilirsiniz
3. **Progress Callback**: İndirme ilerlemesini görmek için callback kullanın
4. **Async**: Çoklu indirmeler için async versiyonları kullanın

---

## 🎉 Başarı!

Artık kütüphanen yt-dlp'den bağımsız çalışıyor! 

**Oluşturan**: AHMET1346z
**Baz**: alexmercerind/youtube-search-python
**Tarih**: 17 Ocak 2026
