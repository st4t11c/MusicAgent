# 🎵 Music Agent - Professional Music Downloader

**Download and convert music from YouTube in seconds!**

## ✨ Features

- 🔍 **Fast YouTube Search** - Find music by artist, song title, or any keyword
- ⬇️ **Multiple Format Support** - Download as MP3 (audio) or MP4 (video)  
- 🎬 **Direct Link Downloads** - Paste YouTube links or any video URL
- 💾 **Custom Save Location** - Choose where to save your files
- 📋 **Download History** - Track your recent downloads
- 🎨 **Modern Dark UI** - Beautiful, easy-to-use interface
- ⚡ **Fast & Lightweight** - Optimized for performance

## 📋 System Requirements

- **Windows**: Windows 7 or later
- **RAM**: 1GB minimum
- **Disk Space**: 500MB for installation
- **Internet**: Required for downloading

## 🚀 Quick Start

### Installation
1. Run `SETUP.exe`
2. Follow the on-screen instructions
3. Click "Launch Music Agent" when done

### Using the App

**Search Tab:**
- Type artist name or song title
- Click "Search for Music"
- Select a result and download

**Direct Link Tab:**
- Paste a YouTube link
- Choose MP3 or MP4 format
- Click "Download Now"

**Downloads Tab:**
- View your recent downloads
- Open downloads folder

## ⚙️ Settings

- **Downloads Folder** - Change where files are saved
- **Default Format** - MP3 or MP4
- **Max Concurrent Downloads** - 1-10 simultaneous downloads

## ❓ FAQ

**Q: Is this legal?**
A: Yes! Personal use downloads are legal. See LICENSE.txt for details.

**Q: What formats are supported?**
A: MP3 (192kbps audio) and MP4 (video with sound)

**Q: Can I download from other websites?**
A: Yes! Use the "Other Video" option for any video site.

**Q: Where are downloads saved?**
A: Your Downloads folder by default (customizable in Settings)

## 📞 Support & Legal

See LICENSE.txt for terms and legal information.

## 🎮 Usage

### Start the Application

```bash
python main.py
```

### Tabs

#### 🔍 Search Tab
1. Enter song name and artist (e.g., "Bohemian Rhapsody Queen")
2. Click "Search"
3. Select the correct song from results
4. Choose MP3 or MP4 format
5. Click "Download Selected"
6. Confirm the download

#### 🔗 Direct Link Tab
1. Paste a music link (YouTube, Spotify, SoundCloud)
2. Choose MP3 or MP4 format
3. Click "Download"
4. Confirm the download

#### ⚙️ Settings Tab
- Change downloads folder
- Set default output format
- Adjust max concurrent downloads
- Click "Save Settings"

#### 📋 Downloads Tab
- View recent downloads
- Click "Open Downloads Folder" to browse

## 📁 Project Structure

```
music-agent/
├── main.py                 # Entry point
├── requirements.txt        # Dependencies
├── ui/
│   └── main_window.py     # GUI interface
├── core/
│   ├── downloader.py      # Download engine
│   ├── converter.py       # Audio conversion
│   └── searcher.py        # Song search
├── config/
│   ├── settings.py        # App settings
│   └── paths.py           # Folder management
└── utils/
    ├── logger.py          # Logging
    └── validators.py      # Input validation
```

## 🔧 Configuration

Settings are stored in: `~/.music-agent/config.json`

You can also change them through the Settings tab in the app.

## 📝 Log Files

Logs are saved to: `~/.music-agent/logs/music_agent.log`

## 🐛 Troubleshooting

### "yt-dlp not found"
```bash
pip install yt-dlp
```

### "FFmpeg not found"
Make sure FFmpeg is installed and in your system PATH.

### Download fails
- Check your internet connection
- Try a different search term or link
- Check logs in `~/.music-agent/logs/`

### Permission errors on Mac/Linux
```bash
chmod +x main.py
```

## 🔗 Supported Platforms

- ✅ YouTube
- ✅ SoundCloud
- ✅ Spotify (URL downloads)
- ✅ Most streaming platforms supported by yt-dlp

## 📦 Output Formats

- **MP3**: High-quality audio (192kbps)
- **MP4**: Audio + video format

## 🎯 Future Enhancements

- [ ] Playlist downloads
- [ ] Audio metadata editing
- [ ] Download queue
- [ ] Dark mode
- [ ] Batch operations
- [ ] Download scheduler

## 📄 License

Free to use and modify.

## 🤝 Contributing

Feel free to create issues and submit improvements!

---

**Enjoy your music! 🎶**
