"""
youtube-search-python Download Example
---------------------------------------
Bu örnekte video arama, stream URL çıkarma ve indirme işlemleri gösterilmektedir.
yt-dlp bağımlılığı olmadan çalışır!
"""

from youtubesearchpython import VideosSearch, Video, StreamURLFetcher, VideoDownloader, default_progress_callback
import json


def search_videos(query, limit=5):
    """Video arama"""
    print(f"\n🔍 '{query}' araması yapılıyor...")
    
    videos_search = VideosSearch(query, limit=limit)
    results = videos_search.result()
    
    print(f"\n✅ {len(results['result'])} video bulundu:\n")
    
    for i, video in enumerate(results['result'], 1):
        print(f"{i}. {video['title']}")
        print(f"   Kanal: {video['channel']['name']}")
        print(f"   Süre: {video['duration']}")
        print(f"   Link: {video['link']}")
        print()
    
    return results['result']


def get_video_info(video_link):
    """Video detaylarını çek"""
    print(f"\n📹 Video bilgileri alınıyor...")
    
    video = Video.get(video_link, mode=1)
    
    print(f"\n✅ Video Bilgileri:")
    print(f"   Başlık: {video['title']}")
    print(f"   Kanal: {video['channel']['name']}")
    print(f"   Görüntülenme: {video.get('viewCount', {}).get('text', 'N/A')}")
    print(f"   Beğeni: {video.get('likes', 'N/A')}")
    
    return video


def get_stream_urls(video_link):
    """Stream URL'lerini çıkar (yt-dlp olmadan!)"""
    print(f"\n🎬 Stream URL'leri çıkarılıyor...")
    
    try:
        fetcher = StreamURLFetcher()
        streams = fetcher.get(video_link)
        
        if not streams:
            print("❌ Stream URL'leri alınamadı!")
            return None
        
        print(f"\n✅ {len(streams)} stream bulundu:\n")
        
        # Format bilgilerini göster
        for i, stream in enumerate(streams, 1):
            quality = stream.get('qualityLabel', 'N/A')
            mime_type = stream.get('mimeType', 'N/A').split(';')[0]
            size = stream.get('contentLength', 'N/A')
            itag = stream.get('itag', 'N/A')
            
            print(f"{i}. ITAG: {itag}")
            print(f"   Kalite: {quality}")
            print(f"   Format: {mime_type}")
            print(f"   Boyut: {size} bytes")
            print(f"   Throttled: {'Evet' if stream.get('throttled') else 'Hayır'}")
            print()
        
        return streams
        
    except Exception as e:
        print(f"❌ Hata: {e}")
        return None


def download_video(stream_url, output_path="video.mp4"):
    """Video indir"""
    print(f"\n⬇️  Video indiriliyor: {output_path}")
    
    downloader = VideoDownloader()
    
    success = downloader.download(
        url=stream_url,
        output_path=output_path,
        progress_callback=default_progress_callback
    )
    
    if success:
        print(f"\n✅ İndirme tamamlandı: {output_path}")
    else:
        print(f"\n❌ İndirme başarısız!")
    
    return success


def main():
    print("=" * 60)
    print("YouTube Video Arama ve İndirme (yt-dlp olmadan!)")
    print("=" * 60)
    
    # 1. Video ara
    videos = search_videos("Python tutorial", limit=3)
    
    if not videos:
        print("Video bulunamadı!")
        return
    
    # İlk videoyu seç
    selected_video = videos[0]
    video_link = selected_video['link']
    
    print(f"\n📌 Seçilen video: {selected_video['title']}")
    
    # 2. Video detaylarını al
    video_info = get_video_info(video_link)
    
    # 3. Stream URL'lerini çıkar
    streams = get_stream_urls(video_link)
    
    if streams:
        # En iyi kaliteli stream'i seç (video+audio içeren)
        best_stream = None
        for stream in streams:
            mime = stream.get('mimeType', '')
            if 'video' in mime and 'audio' in mime:
                best_stream = stream
                break
        
        if not best_stream and streams:
            # Sadece video içeren en yüksek kaliteyi al
            best_stream = streams[0]
        
        if best_stream:
            print(f"\n🎯 Seçilen stream:")
            print(f"   Kalite: {best_stream.get('qualityLabel', 'N/A')}")
            print(f"   Format: {best_stream.get('mimeType', 'N/A').split(';')[0]}")
            
            stream_url = best_stream.get('url')
            if stream_url:
                # İndir (dikkat: büyük dosya olabilir!)
                output_filename = f"{selected_video['title'][:50]}.mp4".replace('/', '-').replace('\\', '-')
                
                # İndirme onayı al
                choice = input(f"\n❓ '{output_filename}' dosyasını indirmek istiyor musunuz? (e/h): ")
                if choice.lower() == 'e':
                    download_video(stream_url, output_filename)
                else:
                    print("İndirme iptal edildi.")
            else:
                print("❌ Stream URL bulunamadı!")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  İşlem kullanıcı tarafından iptal edildi.")
    except Exception as e:
        print(f"\n❌ Hata: {e}")
        import traceback
        traceback.print_exc()
