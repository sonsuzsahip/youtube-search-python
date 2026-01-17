"""
youtube-search-python Async Download Example
---------------------------------------------
Async (asenkron) video arama ve indirme örneği
"""

import asyncio
from youtubesearchpython import VideosSearch, Video, StreamURLFetcher, VideoDownloader
import json


async def search_videos_async(query, limit=5):
    """Async video arama"""
    print(f"\n🔍 '{query}' araması yapılıyor (async)...")
    
    videos_search = VideosSearch(query, limit=limit)
    results = await videos_search.next()
    
    print(f"\n✅ {len(results['result'])} video bulundu:\n")
    
    for i, video in enumerate(results['result'], 1):
        print(f"{i}. {video['title']}")
        print(f"   Kanal: {video['channel']['name']}")
        print(f"   Link: {video['link']}")
        print()
    
    return results['result']


async def get_stream_urls_async(video_link):
    """Async stream URL'lerini çıkar"""
    print(f"\n🎬 Stream URL'leri çıkarılıyor (async)...")
    
    try:
        fetcher = StreamURLFetcher()
        streams = await fetcher.get_async(video_link)
        
        if not streams:
            print("❌ Stream URL'leri alınamadı!")
            return None
        
        print(f"\n✅ {len(streams)} stream bulundu:\n")
        
        for i, stream in enumerate(streams[:5], 1):  # İlk 5'ini göster
            quality = stream.get('qualityLabel', 'N/A')
            mime_type = stream.get('mimeType', 'N/A').split(';')[0]
            itag = stream.get('itag', 'N/A')
            
            print(f"{i}. ITAG: {itag} - Kalite: {quality} - Format: {mime_type}")
        
        return streams
        
    except Exception as e:
        print(f"❌ Hata: {e}")
        import traceback
        traceback.print_exc()
        return None


async def download_video_async(stream_url, output_path="video_async.mp4"):
    """Async video indir"""
    print(f"\n⬇️  Video indiriliyor (async): {output_path}")
    
    downloader = VideoDownloader()
    
    def progress(downloaded, total):
        percentage = (downloaded / total) * 100 if total > 0 else 0
        mb_downloaded = downloaded / (1024 * 1024)
        mb_total = total / (1024 * 1024)
        print(f"\r⬇️  İndiriliyor: {mb_downloaded:.2f} MB / {mb_total:.2f} MB ({percentage:.1f}%)", end='')
    
    success = await downloader.download_async(
        url=stream_url,
        output_path=output_path,
        progress_callback=progress
    )
    
    if success:
        print(f"\n✅ İndirme tamamlandı: {output_path}")
    else:
        print(f"\n❌ İndirme başarısız!")
    
    return success


async def main():
    print("=" * 60)
    print("YouTube Async Video Arama ve İndirme")
    print("=" * 60)
    
    # 1. Video ara
    videos = await search_videos_async("music", limit=3)
    
    if not videos:
        print("Video bulunamadı!")
        return
    
    # İlk videoyu seç
    selected_video = videos[0]
    video_link = selected_video['link']
    
    print(f"\n📌 Seçilen video: {selected_video['title']}")
    
    # 2. Stream URL'lerini çıkar
    streams = await get_stream_urls_async(video_link)
    
    if streams:
        # En iyi stream'i seç
        best_stream = None
        for stream in streams:
            mime = stream.get('mimeType', '')
            if 'video' in mime and 'audio' in mime:
                best_stream = stream
                break
        
        if not best_stream and streams:
            best_stream = streams[0]
        
        if best_stream and best_stream.get('url'):
            print(f"\n🎯 Seçilen stream:")
            print(f"   Kalite: {best_stream.get('qualityLabel', 'N/A')}")
            print(f"   Format: {best_stream.get('mimeType', 'N/A').split(';')[0]}")
            
            # Not: Gerçek indirme için aşağıdaki satırı aktif edin
            # await download_video_async(best_stream['url'], "downloaded_video.mp4")
            print("\n💡 İndirme örneği devre dışı. Aktif etmek için kod içindeki yorumu kaldırın.")
        else:
            print("❌ Uygun stream bulunamadı!")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n⚠️  İşlem iptal edildi.")
    except Exception as e:
        print(f"\n❌ Hata: {e}")
        import traceback
        traceback.print_exc()
