from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QLabel, QLineEdit, QPushButton, QListWidget, QListWidgetItem,
    QComboBox, QProgressBar, QTextEdit, QFileDialog, QMessageBox, QSpinBox
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt6.QtGui import QIcon, QFont
import sys
import os
from pathlib import Path
from threading import Thread

from core.downloader import MusicDownloader
from core.converter import AudioConverter
from core.searcher import MusicSearcher
from config.settings import Settings
from config.paths import Paths
from utils.validators import Validators
from utils.logger import setup_logger

logger = setup_logger(__name__)

class DownloadWorker(QThread):
    """Worker thread for downloading music."""
    progress = pyqtSignal(str)  # Message signal
    finished = pyqtSignal(object)  # Result signal (bool, or error string)
    
    def __init__(self, url, output_format):
        super().__init__()
        self.url = url
        self.output_format = output_format
        self.downloader = MusicDownloader()
    
    def run(self):
        try:
            self.progress.emit("Starting download...")
            result = self.downloader.download_from_url(self.url, self.output_format)
            
            if result is True:
                self.progress.emit("Download completed!")
                self.finished.emit(True)
            elif isinstance(result, str):
                # Error code like 'auth_failed', 'premium_required', etc.
                self.progress.emit(f"Download failed: {result}")
                self.finished.emit(result)
            else:
                self.progress.emit("Download failed")
                self.finished.emit(None)
        except Exception as e:
            self.progress.emit(f"Error: {str(e)}")
            self.finished.emit(None)

class SearchWorker(QThread):
    """Worker thread for searching music."""
    found_results = pyqtSignal(list)  # Results signal
    
    def __init__(self, query):
        super().__init__()
        self.query = query
        self.searcher = MusicSearcher()
    
    def run(self):
        results = self.searcher.get_suggestions(self.query)
        self.found_results.emit(results)

class MusicAgentGUI(QMainWindow):
    """Main GUI for Music Agent."""
    
    def __init__(self):
        super().__init__()
        self.settings = Settings()
        self.downloader = MusicDownloader()
        self.converter = AudioConverter()
        self.searcher = MusicSearcher()
        
        self.download_worker = None
        self.search_worker = None
        self.search_results = []
        
        # Check dependencies
        if not self.downloader.yt_dlp_available:
            QMessageBox.critical(
                self,
                "Missing Dependency",
                "yt-dlp is not installed or not found.\n\n" +
                "Please install it with:\npip install yt-dlp\n\n" +
                "Then restart the application."
            )
        
        self.init_ui()
        self.setWindowTitle("Music Agent")
        self.setGeometry(100, 100, 900, 700)
    
    def init_ui(self):
        """Initialize UI components."""
        # Main widget and layout
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout()
        
        # Header
        header = QLabel("🎵 Music Agent - Download & Convert Music")
        header_font = QFont()
        header_font.setPointSize(14)
        header_font.setBold(True)
        header.setFont(header_font)
        main_layout.addWidget(header)
        
        # Tab widget
        tabs = QTabWidget()
        
        # Tab 1: Search
        tabs.addTab(self.create_search_tab(), "🔍 Search")
        
        # Tab 2: Direct Download
        tabs.addTab(self.create_direct_tab(), "🔗 Direct Link")
        
        # Tab 3: Settings
        tabs.addTab(self.create_settings_tab(), "⚙️ Settings")
        
        # Tab 4: History/History
        tabs.addTab(self.create_history_tab(), "📋 Downloads")
        
        main_layout.addWidget(tabs)
        main_widget.setLayout(main_layout)
    
    def create_search_tab(self):
        """Create search tab."""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Search input
        layout.addWidget(QLabel("Search for a song (name + artist):"))
        search_layout = QHBoxLayout()
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("E.g., 'Bohemian Rhapsody Queen'")
        self.search_input.returnPressed.connect(self.perform_search)
        search_layout.addWidget(self.search_input)
        
        search_btn = QPushButton("Search")
        search_btn.clicked.connect(self.perform_search)
        search_layout.addWidget(search_btn)
        
        layout.addLayout(search_layout)
        
        # Results list
        layout.addWidget(QLabel("Search Results:"))
        self.search_results_list = QListWidget()
        layout.addWidget(self.search_results_list)
        
        # Download section
        download_layout = QHBoxLayout()
        layout.addWidget(QLabel("Output Format:"))
        
        format_layout = QHBoxLayout()
        self.search_format = QComboBox()
        self.search_format.addItems(["MP3", "MP4"])
        format_layout.addWidget(self.search_format)
        
        self.search_download_btn = QPushButton("Download Selected")
        self.search_download_btn.clicked.connect(self.download_selected_search)
        self.search_download_btn.setEnabled(False)
        format_layout.addWidget(self.search_download_btn)
        
        layout.addLayout(format_layout)
        
        # Progress
        self.search_progress = QProgressBar()
        self.search_progress.setValue(0)
        layout.addWidget(self.search_progress)
        
        self.search_status = QLabel("Ready")
        layout.addWidget(self.search_status)
        
        layout.addStretch()
        widget.setLayout(layout)
        return widget
    
    def create_direct_tab(self):
        """Create direct download tab."""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # URL input
        layout.addWidget(QLabel("Paste a link (YouTube, Spotify, SoundCloud):"))
        
        url_layout = QHBoxLayout()
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("E.g., https://www.youtube.com/watch?v=...")
        url_layout.addWidget(self.url_input)
        
        layout.addLayout(url_layout)
        
        # Format selection
        layout.addWidget(QLabel("Output Format:"))
        format_layout = QHBoxLayout()
        
        self.direct_format = QComboBox()
        self.direct_format.addItems(["MP3", "MP4"])
        format_layout.addWidget(self.direct_format)
        
        self.direct_download_btn = QPushButton("Download")
        self.direct_download_btn.clicked.connect(self.download_direct)
        format_layout.addWidget(self.direct_download_btn)
        
        layout.addLayout(format_layout)
        
        # Progress
        self.direct_progress = QProgressBar()
        self.direct_progress.setValue(0)
        layout.addWidget(self.direct_progress)
        
        self.direct_status = QLabel("Ready")
        layout.addWidget(self.direct_status)
        
        # Info display
        layout.addWidget(QLabel("Track Info:"))
        self.direct_info = QTextEdit()
        self.direct_info.setReadOnly(True)
        self.direct_info.setMaximumHeight(150)
        layout.addWidget(self.direct_info)
        
        layout.addStretch()
        widget.setLayout(layout)
        return widget
    
    def create_settings_tab(self):
        """Create settings tab."""
        widget = QWidget()
        layout = QVBoxLayout()
        
        # Downloads folder
        layout.addWidget(QLabel("Downloads Folder:"))
        folder_layout = QHBoxLayout()
        
        self.folder_input = QLineEdit()
        self.folder_input.setText(self.settings.get("downloads_folder"))
        self.folder_input.setReadOnly(True)
        folder_layout.addWidget(self.folder_input)
        
        browse_btn = QPushButton("Browse...")
        browse_btn.clicked.connect(self.browse_folder)
        folder_layout.addWidget(browse_btn)
        
        layout.addLayout(folder_layout)
        
        # Default output format
        layout.addWidget(QLabel("Default Output Format:"))
        self.default_format = QComboBox()
        self.default_format.addItems(["MP3", "MP4"])
        current_format = self.settings.get("output_format", "mp3").upper()
        self.default_format.setCurrentText(current_format)
        layout.addWidget(self.default_format)
        
        # Max concurrent downloads
        layout.addWidget(QLabel("Max Concurrent Downloads:"))
        self.max_downloads = QSpinBox()
        self.max_downloads.setMinimum(1)
        self.max_downloads.setMaximum(5)
        self.max_downloads.setValue(self.settings.get("max_concurrent_downloads", 2))
        layout.addWidget(self.max_downloads)
        
        # Spotify Authentication Section
        layout.addWidget(QLabel("\n🎵 Spotify Premium Authentication (Optional)"))
        layout.addWidget(QLabel("Add your Spotify credentials to download from Spotify links:"))
        
        # Spotify Email
        layout.addWidget(QLabel("Spotify Email/Username:"))
        self.spotify_user = QLineEdit()
        self.spotify_user.setPlaceholderText("your.email@spotify.com or username")
        self.spotify_user.setText(self.settings.get("spotify_username", ""))
        layout.addWidget(self.spotify_user)
        
        # Spotify Password
        layout.addWidget(QLabel("Spotify Password:"))
        self.spotify_pass = QLineEdit()
        self.spotify_pass.setPlaceholderText("Your Spotify password")
        self.spotify_pass.setEchoMode(QLineEdit.EchoMode.Password)
        self.spotify_pass.setText(self.settings.get("spotify_password", ""))
        layout.addWidget(self.spotify_pass)
        
        # Info label
        info_label = QLabel(
            "ℹ️ Your credentials are stored locally and only used for authentication.\n" +
            "⚠️ Only works with Spotify Premium accounts.\n" +
            "🔒 Leave empty to disable Spotify downloads."
        )
        info_label.setWordWrap(True)
        info_label.setStyleSheet("color: gray; font-size: 10px;")
        layout.addWidget(info_label)
        
        # Save button
        save_btn = QPushButton("Save Settings")
        save_btn.clicked.connect(self.save_settings)
        layout.addWidget(save_btn)
        
        layout.addStretch()
        widget.setLayout(layout)
        return widget
    
    def create_history_tab(self):
        """Create history tab."""
        widget = QWidget()
        layout = QVBoxLayout()
        
        layout.addWidget(QLabel("Recent Downloads:"))
        
        self.history_list = QListWidget()
        layout.addWidget(self.history_list)
        
        # Open folder button
        open_btn = QPushButton("Open Downloads Folder")
        open_btn.clicked.connect(self.open_downloads_folder)
        layout.addWidget(open_btn)
        
        widget.setLayout(layout)
        return widget
    
    def perform_search(self):
        """Perform a search."""
        query = self.search_input.text().strip()
        
        if not query:
            self.search_status.setText("✗ Please enter a search query")
            return
        
        if len(query) < 2:
            self.search_status.setText("✗ Search query too short (minimum 2 characters)")
            return
        
        self.search_status.setText("🔍 Searching YouTube... (this may take 5-10 seconds)")
        self.search_results_list.clear()
        self.search_download_btn.setEnabled(False)
        self.search_results = []
        
        self.search_worker = SearchWorker(query)
        self.search_worker.found_results.connect(self.on_search_results)
        self.search_worker.start()
    
    def on_search_results(self, results):
        """Handle search results."""
        self.search_results = results
        
        if results:
            self.search_status.setText(f"✓ Found {len(results)} results - Click one to select")
            for i, result in enumerate(results):
                duration_mins = result.get('duration', 0) // 60
                item_text = f"{i+1}. {result['title'][:70]} ({duration_mins}m) - {result['channel']}"
                self.search_results_list.addItem(item_text)
            self.search_download_btn.setEnabled(True)
        else:
            self.search_status.setText("✗ No results found - Try a different search term")
            self.search_results_list.addItem("No results")
    
    def download_selected_search(self):
        """Download the selected search result."""
        if not self.search_results_list.currentRow() >= 0:
            self.search_status.setText("✗ Please select a result")
            return
        
        selected_idx = self.search_results_list.currentRow()
        if selected_idx < 0 or selected_idx >= len(self.search_results):
            return
        
        result = self.search_results[selected_idx]
        output_format = self.search_format.currentText().lower()
        
        # Confirm download
        reply = QMessageBox.question(
            self,
            "Confirm Download",
            f"Download: {result['title']}?\n\nFormat: {output_format.upper()}",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.search_status.setText("⏳ Downloading...")
            self.search_progress.setValue(50)
            
            self.download_worker = DownloadWorker(result['url'], output_format)
            self.download_worker.progress.connect(self.on_download_progress)
            self.download_worker.finished.connect(self.on_download_finished)
            self.download_worker.start()
    
    def download_direct(self):
        """Download from direct URL."""
        url = self.url_input.text().strip()
        
        if not url:
            self.direct_status.setText("✗ Please enter a URL")
            return
        
        if not Validators.is_valid_url(url):
            self.direct_status.setText("✗ Invalid URL")
            return
        
        # Check source
        source = Validators.get_source_type(url)
        
        # Check Spotify credentials
        if source == "spotify":
            spotify_user = self.settings.get("spotify_username", "")
            spotify_pass = self.settings.get("spotify_password", "")
            
            if not spotify_user or not spotify_pass:
                self.direct_status.setText("ℹ Spotify requires authentication")
                self.direct_info.setText("❌ Spotify credentials not configured.\n\n" +
                                        "👉 Add your Spotify Premium account details:\n" +
                                        "1. Go to Settings tab\n" +
                                        "2. Enter your Spotify email/username\n" +
                                        "3. Enter your Spotify password\n" +
                                        "4. Click Save Settings\n" +
                                        "5. Then you can download from Spotify links!\n\n" +
                                        "⚠️ Only works with Spotify Premium accounts.")
                return
        
        output_format = self.direct_format.currentText().lower()
        
        # Confirm download
        source_display = source.upper()
        if source == "spotify":
            source_display = "Spotify (Premium)"
        
        reply = QMessageBox.question(
            self,
            "Confirm Download",
            f"Download from {source_display}?\n\nFormat: {output_format.upper()}",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.direct_status.setText(f"⏳ Downloading from {source_display}... (may take 1-2 minutes)")
            self.direct_progress.setValue(50)
            
            self.download_worker = DownloadWorker(url, output_format)
            self.download_worker.progress.connect(self.on_direct_download_progress)
            self.download_worker.finished.connect(self.on_direct_download_finished)
            self.download_worker.start()
    
    def on_direct_download_progress(self, message):
        """Handle direct download progress."""
        self.direct_status.setText(message)
        if "failed" in message.lower() or "error" in message.lower():
            error_hint = ""
            if "spotify" in message.lower():
                error_hint = "\nSpotify Tip: Check your credentials in Settings"
            elif "auth" in message.lower():
                error_hint = "\nAuthentication failed. Check your account details."
            
            self.direct_info.setText(f"Error: {message}{error_hint}")
    
    def on_direct_download_finished(self, success):
        """Handle direct download finished."""
        if success is True:
            self.direct_progress.setValue(100)
            self.direct_info.setText("✓ Download completed successfully!\n\nCheck your Music folder.")
            self.update_history()
        elif success == "drm_protected":
            self.direct_progress.setValue(0)
            self.direct_status.setText("Spotify: DRM Protected")
            self.direct_info.setText("Spotify uses copy protection (DRM) that prevents downloading.\n\n" +
                                    "SOLUTION: Use the Search tab instead!\n\n" +
                                    "1. Copy the song title and artist\n" +
                                    "2. Go to the Search tab\n" +
                                    "3. Search for the song on YouTube\n" +
                                    "4. Select and download from Results\n\n" +
                                    "YouTube version will have the same music!")
        elif success == "no_credentials":
            self.direct_progress.setValue(0)
            self.direct_status.setText("Spotify: Credentials not configured")
            self.direct_info.setText("Spotify credentials not found.\n\n" +
                                    "Go to Settings tab and enter:\n" +
                                    "1. Your Spotify email\n" +
                                    "2. Your Spotify password\n" +
                                    "3. Click Save Settings\n\n" +
                                    "Then try downloading again.")
        elif success == "premium_required":
            self.direct_progress.setValue(0)
            self.direct_status.setText("Spotify: Premium account required")
            self.direct_info.setText("This track requires a Spotify Premium account.\n\n" +
                                    "Your current account may not have access to this content.\n\n" +
                                    "Try searching for the song on YouTube instead (Search tab).")
        elif success == "auth_failed":
            self.direct_progress.setValue(0)
            self.direct_status.setText("Spotify: Authentication failed")
            self.direct_info.setText("Spotify authentication failed.\n\n" +
                                    "Please check:\n" +
                                    "• Email/username is correct\n" +
                                    "• Password is correct\n" +
                                    "• Account is a Premium account\n\n" +
                                    "Go to Settings to update credentials.")
        else:
            self.direct_progress.setValue(0)
            self.direct_info.setText("Download failed.\n\n" +
                                    "Troubleshooting:\n" +
                                    "• For Spotify: Check Settings for credentials\n" +
                                    "• For YouTube: Make sure link is public\n" +
                                    "• Try again in a moment\n\n" +
                                    "Alternative: Use Search tab instead")

    
    def on_download_progress(self, message):
        """Handle download progress."""
        self.search_status.setText(message)
    
    def on_download_finished(self, success):
        """Handle download finished."""
        if success is True:
            self.search_progress.setValue(100)
            self.search_status.setText("Download completed! Check your Music folder.")
            self.update_history()
        elif isinstance(success, str):
            # Error code
            self.search_progress.setValue(0)
            self.search_status.setText(f"Download failed: {success}")
        else:
            self.search_progress.setValue(0)
            self.search_status.setText("Download failed")    
    def browse_folder(self):
        """Browse for downloads folder."""
        folder = QFileDialog.getExistingDirectory(self, "Select Downloads Folder")
        if folder:
            self.folder_input.setText(folder)
    
    def save_settings(self):
        """Save settings."""
        self.settings.set("downloads_folder", self.folder_input.text())
        self.settings.set("output_format", self.default_format.currentText().lower())
        self.settings.set("max_concurrent_downloads", self.max_downloads.value())
        
        # Save Spotify credentials
        spotify_user = self.spotify_user.text().strip()
        spotify_pass = self.spotify_pass.text().strip()
        
        if spotify_user and spotify_pass:
            self.settings.set("spotify_username", spotify_user)
            self.settings.set("spotify_password", spotify_pass)
            self.settings.set("spotify_authenticated", True)
            message = "Settings saved successfully!\n\n✓ Spotify credentials configured.\nYou can now download from Spotify links."
        else:
            # Clear credentials if empty
            self.settings.set("spotify_username", "")
            self.settings.set("spotify_password", "")
            self.settings.set("spotify_authenticated", False)
            message = "Settings saved successfully!\n\nSpotify credentials cleared."
        
        QMessageBox.information(self, "Success", message)
        
        # Reinitialize downloader with new settings
        self.downloader = MusicDownloader()
    
    def open_downloads_folder(self):
        """Open downloads folder in file explorer."""
        downloads_folder = self.settings.get("downloads_folder")
        os.startfile(downloads_folder if os.name == 'nt' else f"open {downloads_folder}")
    
    def update_history(self):
        """Update download history."""
        downloads_folder = self.settings.get("downloads_folder")
        
        try:
            files = os.listdir(downloads_folder)
            files = sorted(files, key=lambda x: os.path.getctime(os.path.join(downloads_folder, x)), reverse=True)
            
            self.history_list.clear()
            for file in files[:20]:  # Show last 20 downloads
                self.history_list.addItem(file)
        except:
            pass
    
    def closeEvent(self, event):
        """Handle window close."""
        if self.download_worker and self.download_worker.isRunning():
            reply = QMessageBox.question(
                self,
                "Download in Progress",
                "Download is in progress. Do you want to exit?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.No:
                event.ignore()
                return
        
        event.accept()

def main():
    app = QApplication(sys.argv)
    window = MusicAgentGUI()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
