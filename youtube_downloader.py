# youtube_downloader.py
import yt_dlp
import os
import re

class YouTubeDownloader:
    def __init__(self, download_path="./downloads"):
        self.download_path = download_path
        os.makedirs(download_path, exist_ok=True)
    
    def sanitize_filename(self, filename):
        """Remove invalid characters from filename"""
        return re.sub(r'[<>:"/\\|?*]', '', filename)
    
    def clean_url(self, url):
        """Clean YouTube URL - remove playlist and other parameters"""
        try:
            # Extract video ID
            if 'youtu.be/' in url:
                video_id = url.split('youtu.be/')[-1].split('?')[0]
            elif 'youtube.com' in url:
                if 'v=' in url:
                    video_id = url.split('v=')[1].split('&')[0]
                else:
                    video_id = url.split('/')[-1].split('?')[0]
            else:
                return url
            
            clean_url = f'https://www.youtube.com/watch?v={video_id}'
            return clean_url
        except:
            return url
    
    def get_video_info(self, url):
        """Get video information without downloading"""
        try:
            url = self.clean_url(url)
            with yt_dlp.YoutubeDL({'quiet': True, 'no_warnings': True}) as ydl:
                info = ydl.extract_info(url, download=False)
                return {
                    'title': info.get('title', 'Unknown'),
                    'author': info.get('uploader', 'Unknown'),
                    'duration': info.get('duration', 0),
                    'views': info.get('view_count', 0),
                    'description': info.get('description', '')[:200]
                }
        except Exception as e:
            print(f"❌ Error fetching info: {e}")
            return None
    
    def download_video(self, url, resolution='720p', audio_only=False):
        """Download video or audio using yt-dlp"""
        try:
            url = self.clean_url(url)
            
            ydl_opts = {
                'outtmpl': os.path.join(self.download_path, '%(title)s.%(ext)s'),
                'quiet': False,
                'no_warnings': False,
                'progress_hooks': [self.progress_hook],
                'socket_timeout': 30,
                'http_headers': {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                }
            }
            
            if audio_only:
                # Try with FFmpeg first, fallback to best audio without conversion
                try:
                    import subprocess
                    subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True)
                    # FFmpeg is available
                    ydl_opts.update({
                        'format': 'bestaudio/best',
                        'postprocessors': [{
                            'key': 'FFmpegExtractAudio',
                            'preferredcodec': 'mp3',
                            'preferredquality': '192',
                        }],
                    })
                    print("📥 Downloading audio (MP3 with FFmpeg)...")
                except (subprocess.CalledProcessError, FileNotFoundError):
                    # FFmpeg not available, download best audio format
                    ydl_opts.update({
                        'format': 'bestaudio[ext=m4a]/bestaudio',
                    })
                    print("📥 Downloading audio (M4A - FFmpeg not found)...")
            else:
                # Select best format matching resolution
                res_num = resolution[:-1]
                ydl_opts['format'] = f'best[height<={res_num}]/best'
                print(f"📥 Downloading video ({resolution})...")
            
            print(f"🔄 Attempting to download from {url}...")
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                filename = ydl.prepare_filename(info)
                if audio_only and ydl_opts.get('postprocessors'):
                    filename = os.path.splitext(filename)[0] + '.mp3'
                print(f"✅ Download complete: {os.path.basename(filename)}")
            
            return filename
        except Exception as e:
            error_msg = str(e)
            print(f"\n❌ Download failed!")
            if '400' in error_msg or 'Bad Request' in error_msg:
                print(f"   Reason: Video may be restricted, blocked, or unavailable")
                print(f"   💡 Solutions:")
                print(f"      1. Try a different, well-known video")
                print(f"      2. Make sure FFmpeg is installed (for audio conversion)")
                print(f"      3. Check if the video is region-locked")
            elif '403' in error_msg:
                print(f"   Reason: Access forbidden (possibly region-blocked)")
            elif '404' in error_msg:
                print(f"   Reason: Video not found")
            else:
                print(f"   Error: {error_msg}")
            return False
    
    def progress_hook(self, d):
        """Display download progress"""
        if d['status'] == 'downloading':
            percent = d.get('_percent_str', 'N/A')
            speed = d.get('_speed_str', 'N/A')
            eta = d.get('_eta_str', 'N/A')
            print(f"\rProgress: {percent} | Speed: {speed} | ETA: {eta}", end="")
        elif d['status'] == 'finished':
            print("\n✅ Download finished, processing...")
    
    def download_playlist(self, url, max_videos=5):
        """Download playlist videos"""
        try:
            print(f"📋 Fetching playlist information...")
            
            ydl_opts = {
                'quiet': True,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                playlist_info = ydl.extract_info(url, download=False)
                playlist_title = playlist_info.get('title', 'Playlist')
                videos = playlist_info.get('entries', [])
            
            print(f"📋 Playlist: {playlist_title}")
            print(f"📊 Total videos: {len(videos)}")
            print(f"⬇️  Downloading first {min(max_videos, len(videos))} videos...\n")
            
            for i, video in enumerate(videos[:max_videos], 1):
                if video:
                    video_url = video.get('url')
                    print(f"\n🎬 Video {i}/{min(max_videos, len(videos))}: {video.get('title', 'Unknown')}")
                    self.download_video(video_url)
        except Exception as e:
            print(f"❌ Playlist error: {e}")

# Example usage
if __name__ == "__main__":
    downloader = YouTubeDownloader()
    
    print("\n🎥 YouTube Downloader - Interactive Menu")
    print("=" * 50)
    
    while True:
        print("\n📋 Options:")
        print("1. Download Video")
        print("2. Download Audio Only (MP3)")
        print("3. Get Video Information")
        print("4. Download Playlist")
        print("5. Exit")
        
        choice = input("\nEnter choice (1-5): ").strip()
        
        if choice == '5':
            print("👋 Goodbye!")
            break
        
        if choice in ['1', '2', '3', '4']:
            url = input("\n🔗 Enter YouTube URL: ").strip()
            
            if not url:
                print("❌ URL cannot be empty!")
                continue
            
            if choice == '1':
                resolution = input("📺 Enter resolution (360p/480p/720p/1080p) [default: 720p]: ").strip() or '720p'
                downloader.download_video(url, resolution=resolution)
            
            elif choice == '2':
                downloader.download_video(url, audio_only=True)
            
            elif choice == '3':
                info = downloader.get_video_info(url)
                if info:
                    print(f"\n📹 Title: {info['title']}")
                    print(f"👤 Author: {info['author']}")
                    print(f"⏱️  Duration: {info['duration']} seconds")
                    print(f"👁️  Views: {info['views']:,}")
                    print(f"📝 Description: {info['description']}")
            
            elif choice == '4':
                max_videos = input("📊 Maximum videos to download [default: 5]: ").strip()
                max_videos = int(max_videos) if max_videos.isdigit() else 5
                downloader.download_playlist(url, max_videos=max_videos)
        else:
            print("❌ Invalid choice! Please enter 1-5")