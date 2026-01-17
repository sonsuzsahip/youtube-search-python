import copy
import urllib.request
import urllib.parse
import re

from youtubesearchpython.core.constants import ResultMode
from youtubesearchpython.core.video import VideoCore
from youtubesearchpython.core.componenthandler import getValue
from youtubesearchpython.core.requests import RequestCore
from youtubesearchpython.core.cipher import CipherDecryptor


class StreamURLFetcherCore(RequestCore):
    '''
    Overrided parent's constructor - Now works without yt-dlp dependency
    '''
    def __init__(self):
        super().__init__()
        self._js_url = None
        self._js = None
        self._cipher = CipherDecryptor()
        self._streams = []
        self._operations = []

    '''
    Saving videoFormats inside a dictionary with key "player_response" for apply_descrambler & apply_signature methods.
    '''
    def _getDecipheredURLs(self, videoFormats: dict, formatId: int = None) -> None:
        # Reset stream list
        self._streams = []

        self.video_id = videoFormats.get("id")
        
        # If ID is None, try to extract from link
        if not self.video_id and videoFormats.get("link"):
            from youtubesearchpython.core.componenthandler import getVideoId
            self.video_id = getVideoId(videoFormats["link"])
        
        if not self.video_id:
            raise Exception("Video ID not found in videoFormats")
        
        # Try multiple clients if streamingData is missing
        if not videoFormats.get("streamingData"):
            from youtubesearchpython.core.video import VideoCore
            from youtubesearchpython.core.constants import ResultMode
            
            # Try different clients in order of success rate for music
            clients_to_try = ["ANDROID_MUSIC", "IOS_MUSIC", "ANDROID", "IOS", "TV_EMBED"]
            
            for client in clients_to_try:
                try:
                    vc = VideoCore(self.video_id, None, ResultMode.dict, 10, False, overridedClient=client)
                    vc.sync_create()
                    videoFormats = vc.result
                    
                    if videoFormats.get("streamingData"):
                        break
                except:
                    continue
            
            if not videoFormats.get("streamingData"):
                raise Exception("streamingData is not present after trying multiple clients")
        
        # Copy formats
        self._player_response = copy.deepcopy(videoFormats["streamingData"].get("formats", []))
        self._player_response.extend(videoFormats["streamingData"].get("adaptiveFormats", []))
        self.format_id = formatId
        self._decipher()

    def extract_js_url(self, res: str):
        if res:
            # Extract JavaScript player version from YouTube response
            player_version = re.search(r'([0-9a-fA-F]{8})\\?', res)
            if player_version:
                player_version = player_version.group().replace("\\", "")
                self._js_url = f'https://www.youtube.com/s/player/{player_version}/player_ias.vflset/en_US/base.js'
            else:
                # Fallback: try to find player URL directly
                match = re.search(r'"jsUrl"\s*:\s*"([^"]+)"', res)
                if match:
                    js_path = match.group(1)
                    if js_path.startswith('/'):
                        self._js_url = f'https://www.youtube.com{js_path}'
                    else:
                        self._js_url = js_path
        
        if not self._js_url:
            raise Exception("Failed to retrieve JavaScript URL for this video")

    def _getJS(self) -> None:
        """Get JavaScript player URL and code"""
        self.url = 'https://www.youtube.com/iframe_api'
        res = self.syncGetRequest()
        self.extract_js_url(res.text)
        
        # Now download the JS file
        if self._js_url:
            self.url = self._js_url
            js_response = self.syncGetRequest()
            self._js = js_response.text
            
            # Parse cipher operations
            func_name = self._cipher.parse_cipher_function(self._js)
            if func_name:
                self._operations = self._cipher.extract_operations(self._js, func_name)

    async def getJavaScript(self):
        """Async version - Get JavaScript player URL and code"""
        self.url = 'https://www.youtube.com/iframe_api'
        res = await self.asyncGetRequest()
        self.extract_js_url(res.text)
        
        # Now download the JS file
        if self._js_url:
            self.url = self._js_url
            js_response = await self.asyncGetRequest()
            self._js = js_response.text
            
            # Parse cipher operations
            func_name = self._cipher.parse_cipher_function(self._js)
            if func_name:
                self._operations = self._cipher.extract_operations(self._js, func_name)

    def _decipher(self, retry: bool = False):
        """Decipher stream URLs without yt-dlp"""
        if not self._js_url or retry:
            self._js_url = None
            self._js = None
            self._operations = []
            self._getJS()
        
        try:
            # Process each format
            for yt_format in self._player_response:
                # Check if we should process this format
                if self.format_id == yt_format.get("itag") or self.format_id is None:
                    # If "url" is specified, it's already deciphered
                    if yt_format.get("url"):
                        yt_format["throttled"] = False
                        self._streams.append(yt_format)
                        continue
                    
                    # Get signatureCipher
                    cipher = yt_format.get("signatureCipher")
                    if not cipher:
                        # No cipher, just add it
                        yt_format["throttled"] = False
                        self._streams.append(yt_format)
                        continue
                    
                    # Parse cipher
                    sc = urllib.parse.parse_qs(cipher)
                    fmt_url = sc.get('url', [None])[0]
                    encrypted_sig = sc.get('s', [None])[0]
                    
                    if not (fmt_url and encrypted_sig):
                        # Can't decipher, skip
                        continue
                    
                    # Decrypt signature
                    if self._operations:
                        signature = self._cipher.decrypt_signature(encrypted_sig, self._operations)
                    else:
                        # Fallback: use signature as-is
                        signature = encrypted_sig
                    
                    # Add signature to URL
                    sp = sc.get('sp', ['signature'])[0]
                    fmt_url += '&' + sp + '=' + signature
                    
                    # Handle n-parameter (throttling)
                    parsed_url = urllib.parse.urlparse(fmt_url)
                    query = urllib.parse.parse_qs(parsed_url.query)
                    throttled = False
                    
                    if query.get('n'):
                        # For now, we'll mark as potentially throttled
                        # Full n-parameter decryption requires JS execution
                        throttled = True
                    
                    yt_format["url"] = fmt_url
                    yt_format["throttled"] = throttled
                    self._streams.append(yt_format)
                    
        except Exception as e:
            if retry:
                raise e
            # Try again with fresh JS
            self._decipher(retry=True)
