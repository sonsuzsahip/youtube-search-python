import os
import httpx
from typing import Optional, Callable
from pathlib import Path


class VideoDownloader:
    """Download videos from stream URLs"""
    
    def __init__(self):
        self.chunk_size = 1024 * 1024  # 1MB chunks
    
    def download(
        self,
        url: str,
        output_path: str,
        progress_callback: Optional[Callable[[int, int], None]] = None,
        headers: Optional[dict] = None
    ) -> bool:
        """
        Download a video from URL
        
        Args:
            url: Direct video URL
            output_path: Path to save the video
            progress_callback: Optional callback function(downloaded_bytes, total_bytes)
            headers: Optional custom headers
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Create directory if it doesn't exist
            output_dir = os.path.dirname(output_path)
            if output_dir:
                os.makedirs(output_dir, exist_ok=True)
            
            # Prepare headers
            download_headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            }
            if headers:
                download_headers.update(headers)
            
            # Start download with streaming
            with httpx.stream('GET', url, headers=download_headers, timeout=60.0, follow_redirects=True) as response:
                response.raise_for_status()
                
                total_size = int(response.headers.get('content-length', 0))
                downloaded = 0
                
                with open(output_path, 'wb') as f:
                    for chunk in response.iter_bytes(chunk_size=self.chunk_size):
                        if chunk:
                            f.write(chunk)
                            downloaded += len(chunk)
                            
                            if progress_callback and total_size:
                                progress_callback(downloaded, total_size)
                
                return True
                
        except Exception as e:
            print(f"Download error: {e}")
            # Clean up partial file
            if os.path.exists(output_path):
                try:
                    os.remove(output_path)
                except:
                    pass
            return False
    
    async def download_async(
        self,
        url: str,
        output_path: str,
        progress_callback: Optional[Callable[[int, int], None]] = None,
        headers: Optional[dict] = None
    ) -> bool:
        """
        Async download a video from URL
        
        Args:
            url: Direct video URL
            output_path: Path to save the video
            progress_callback: Optional callback function(downloaded_bytes, total_bytes)
            headers: Optional custom headers
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Create directory if it doesn't exist
            output_dir = os.path.dirname(output_path)
            if output_dir:
                os.makedirs(output_dir, exist_ok=True)
            
            # Prepare headers
            download_headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            }
            if headers:
                download_headers.update(headers)
            
            # Start async download with streaming
            async with httpx.AsyncClient() as client:
                async with client.stream('GET', url, headers=download_headers, timeout=60.0, follow_redirects=True) as response:
                    response.raise_for_status()
                    
                    total_size = int(response.headers.get('content-length', 0))
                    downloaded = 0
                    
                    with open(output_path, 'wb') as f:
                        async for chunk in response.aiter_bytes(chunk_size=self.chunk_size):
                            if chunk:
                                f.write(chunk)
                                downloaded += len(chunk)
                                
                                if progress_callback and total_size:
                                    progress_callback(downloaded, total_size)
                
                return True
                
        except Exception as e:
            print(f"Download error: {e}")
            # Clean up partial file
            if os.path.exists(output_path):
                try:
                    os.remove(output_path)
                except:
                    pass
            return False


def format_bytes(bytes_size: int) -> str:
    """Format bytes to human readable format"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_size < 1024.0:
            return f"{bytes_size:.2f} {unit}"
        bytes_size /= 1024.0
    return f"{bytes_size:.2f} TB"


def default_progress_callback(downloaded: int, total: int):
    """Default progress callback that prints progress"""
    percentage = (downloaded / total) * 100 if total > 0 else 0
    print(f"\rDownloading: {format_bytes(downloaded)} / {format_bytes(total)} ({percentage:.1f}%)", end='')
    if downloaded >= total:
        print()  # New line when complete
