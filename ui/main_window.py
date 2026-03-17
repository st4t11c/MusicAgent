from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QLabel, QLineEdit, QPushButton, QListWidget, QListWidgetItem,
    QComboBox, QProgressBar, QTextEdit, QFileDialog, QMessageBox, QSpinBox,
    QFrame, QScrollArea, QButtonGroup, QRadioButton, QCheckBox
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer, QSize
from PyQt6.QtGui import QIcon, QFont, QColor
import sys
import os
from pathlib import Path

from core.downloader import MusicDownloader
from core.converter import AudioConverter
from core.searcher import MusicSearcher
from config.settings import Settings
from config.paths import Paths
from utils.validators import Validators
from utils.logger import setup_logger

logger = setup_logger(__name__)

# ===== MODERN COLOR SCHEME =====
STYLE = """
    QMainWindow {
        background-color: #0f172a;
        color: #f1f5f9;
    }
    
    QWidget {
        background-color: #0f172a;
        color: #f1f5f9;
    }
    
    QTabWidget::pane {
        border: 1px solid #334155;
        background-color: #0f172a;
    }
    
    QTabBar::tab {
        background-color: #1e293b;
        color: #cbd5e1;
        padding: 8px 16px;
        border: 1px solid #334155;
        border-bottom: none;
        margin-right: 2px;
    }
    
    QTabBar::tab:selected {
        background-color: #6366f1;
        color: #ffffff;
        border-bottom: 3px solid #6366f1;
    }
    
    QPushButton {
        background-color: #6366f1;
        color: #ffffff;
        border: none;
        padding: 8px 16px;
        border-radius: 6px;
        font-weight: bold;
        min-height: 32px;
    }
    
    QPushButton:hover {
        background-color: #4f46e5;
    }
    
    QPushButton:pressed {
        background-color: #4338ca;
    }
    
    QPushButton#secondary {
        background-color: #8b5cf6;
    }
    
    QPushButton#secondary:hover {
        background-color: #7c3aed;
    }
    
    QPushButton#success {
        background-color: #10b981;
    }
    
    QPushButton#success:hover {
        background-color: #059669;
    }
    
    QLineEdit, QTextEdit, QComboBox {
        background-color: #1e293b;
        color: #f1f5f9;
        border: 2px solid #334155;
        border-radius: 6px;
        padding: 8px;
        selection-background-color: #6366f1;
    }
    
    QLineEdit:focus, QTextEdit:focus, QComboBox:focus {
        border: 2px solid #6366f1;
    }
    
    QListWidget {
        background-color: #1e293b;
        color: #f1f5f9;
        border: 2px solid #334155;
        border-radius: 6px;
    }
    
    QListWidget::item:selected {
        background-color: #6366f1;
    }
    
    QProgressBar {
        background-color: #1e293b;
        border: 2px solid #334155;
        border-radius: 6px;
        text-align: center;
    }
    
    QProgressBar::chunk {
        background-color: #6366f1;
        border-radius: 4px;
    }
    
    QLabel {
        color: #f1f5f9;
    }
    
    QLabel#header {
        font-size: 16px;
        font-weight: bold;
        color: #6366f1;
        padding: 8px 0px;
    }
    
    QLabel#info {
        color: #cbd5e1;
        font-size: 11px;
    }
    
    QRadioButton {
        color: #f1f5f9;
        spacing: 5px;
    }
    
    QRadioButton::indicator {
        width: 18px;
        height: 18px;
    }
    
    QRadioButton::indicator:unchecked {
        background-color: #1e293b;
        border: 2px solid #334155;
        border-radius: 9px;
    }
    
    QRadioButton::indicator:checked {
        background-color: #6366f1;
        border: 2px solid #6366f1;
        border-radius: 9px;
    }
    
    QFrame#divider {
        background-color: #334155;
        max-height: 1px;
    }
    
    QSpinBox {
        background-color: #1e293b;
        color: #f1f5f9;
        border: 2px solid #334155;
        border-radius: 6px;
        padding: 5px;
    }
"""

class DownloadWorker(QThread):
    """Worker thread for downloading music."""
    progress = pyqtSignal(str)
    finished = pyqtSignal(object)
    
    def __init__(self, url, output_format, save_path):
        super().__init__()
        self.url = url
        self.output_format = output_format
        self.save_path = save_path
        self.downloader = MusicDownloader()
    
    def run(self):
        try:
            self.progress.emit("Starting download...")
            
            # Temporarily override save location
            original_path = self.downloader.settings.get("downloads_folder")
            self.downloader.settings.set("downloads_folder", self.save_path)
            
            result = self.downloader.download_from_url(self.url, self.output_format)
            
            # Restore original path
            self.downloader.settings.set("downloads_folder", original_path)
            
            if result is True:
                self.progress.emit("Download completed!")
                self.finished.emit(True)
            elif isinstance(result, str):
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
    found_results = pyqtSignal(list)
    
    def __init__(self, query):
        super().__init__()
        self.query = query
        self.searcher = MusicSearcher()
    
    def run(self):
        results = self.searcher.get_suggestions(self.query)
        self.found_results.emit(results)

class MusicAgentGUI(QMainWindow):
    """Modern Music Agent GUI with custom styling."""
    
    def __init__(self):
        super().__init__()
        self.settings = Settings()
        self.downloader = MusicDownloader()
        self.converter = AudioConverter()
        self.searcher = MusicSearcher()
        
        self.download_worker = None
        self.search_worker = None
        self.search_results = []
        self.selected_save_path = None
        
        if not self.downloader.yt_dlp_available:
            QMessageBox.critical(
                self,
                "Missing Dependency",
                "yt-dlp is not installed.\n\nPlease install it with:\npip install yt-dlp"
            )
        
        self.initUI()
        self.setStyleSheet(STYLE)
    
    def initUI(self):
        """Initialize the modern UI."""
        self.setWindowTitle("🎵 Music Agent Pro")
        self.setGeometry(100, 100, 1000, 750)
        
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(15)
        
        # ===== HEADER =====
        header = QLabel("🎵 MUSIC AGENT PRO")
        header_font = QFont()
        header_font.setPointSize(18)
        header_font.setBold(True)
        header.setFont(header_font)
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.setStyleSheet("color: #6366f1; padding: 10px; background-color: #1e293b; border-radius: 8px;")
        main_layout.addWidget(header)
        
        # ===== TABS =====
        tabs = QTabWidget()
        tabs.addTab(self.create_search_tab(), "🔍  Search & Download")
        tabs.addTab(self.create_link_tab(), "🔗  Direct Link")
        tabs.addTab(self.create_settings_tab(), "⚙️  Settings")
        tabs.addTab(self.create_downloads_tab(), "📋  Downloads")
        
        main_layout.addWidget(tabs)
        main_widget.setLayout(main_layout)
    
    def create_search_tab(self):
        """Create beautiful search tab."""
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(12)
        
        # Title
        title = QLabel("Search on YouTube")
        title.setStyleSheet("QLabel#header { }")
        title.setObjectName("header")
        layout.addWidget(title)
        
        # Search box
        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔎 Enter artist & song name...")
        self.search_input.setMinimumHeight(40)
        self.search_input.returnPressed.connect(self.perform_search)
        search_layout.addWidget(self.search_input)
        
        search_btn = QPushButton("🔍 SEARCH")
        search_btn.setMaximumWidth(120)
        search_btn.setMinimumHeight(40)
        search_btn.clicked.connect(self.perform_search)
        search_layout.addWidget(search_btn)
        
        layout.addLayout(search_layout)
        
        # Status
        self.search_status = QLabel("👉 Enter a song name and click Search")
        self.search_status.setObjectName("info")
        layout.addWidget(self.search_status)
        
        # Results
        layout.addWidget(QLabel("📌 Search Results:"))
        self.search_results_list = QListWidget()
        self.search_results_list.setMinimumHeight(220)
        layout.addWidget(self.search_results_list)
        
        # Download controls
        ctrl_layout = QHBoxLayout()
        
        ctrl_layout.addWidget(QLabel("Format:"))
        self.search_format = QComboBox()
        self.search_format.addItems(["🎵 MP3 (Audio)", "🎬 MP4 (Video)"])
        self.search_format.setMaximumWidth(120)
        ctrl_layout.addWidget(self.search_format)
        
        ctrl_layout.addStretch()
        
        self.search_download_btn = QPushButton("⬇️  DOWNLOAD SELECTED")
        self.search_download_btn.setObjectName("success")
        self.search_download_btn.setEnabled(False)
        self.search_download_btn.clicked.connect(self.download_selected_search)
        ctrl_layout.addWidget(self.search_download_btn)
        
        layout.addLayout(ctrl_layout)
        
        # Progress
        self.search_progress = QProgressBar()
        self.search_progress.setValue(0)
        self.search_progress.setMaximumHeight(6)
        layout.addWidget(self.search_progress)
        
        layout.addStretch()
        widget.setLayout(layout)
        return widget
    
    def create_link_tab(self):
        """Create direct link download tab."""
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(12)
        
        # Title
        title = QLabel("Download from Link")
        title.setObjectName("header")
        layout.addWidget(title)
        
        # Source selection
        source_layout = QHBoxLayout()
        source_layout.addWidget(QLabel("📍 Link Type:"))
        
        self.source_group = QButtonGroup()
        self.radio_youtube = QRadioButton("🎥 YouTube")
        self.radio_other = QRadioButton("🎬 Other Video")
        
        self.radio_youtube.setChecked(True)
        
        self.source_group.addButton(self.radio_youtube, 0)
        self.source_group.addButton(self.radio_other, 1)
        
        source_layout.addWidget(self.radio_youtube)
        source_layout.addWidget(self.radio_other)
        source_layout.addStretch()
        layout.addLayout(source_layout)
        
        # Info label (changes based on source)
        self.link_info_label = QLabel("Paste a YouTube video link to download as MP3 or MP4")
        self.link_info_label.setObjectName("info")
        layout.addWidget(self.link_info_label)
        
        # URL input label (changes based on source)
        self.url_label = QLabel("🔗 YouTube Link:")
        layout.addWidget(self.url_label)
        
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("🎥 https://www.youtube.com/watch?v=...")
        self.url_input.setMinimumHeight(40)
        layout.addWidget(self.url_input)
        
        # Connect radio buttons to update placeholder and label
        self.radio_youtube.toggled.connect(self.update_link_placeholder)
        self.radio_other.toggled.connect(self.update_link_placeholder)
        
        # Settings
        settings_layout = QHBoxLayout()
        
        settings_layout.addWidget(QLabel("Format:"))
        self.direct_format = QComboBox()
        self.direct_format.addItems(["🎵 MP3 (Audio)", "🎬 MP4 (Video)"])
        self.direct_format.setMaximumWidth(120)
        settings_layout.addWidget(self.direct_format)
        
        settings_layout.addWidget(QLabel("Save to:"))
        self.save_location_label = QLineEdit()
        self.save_location_label.setText(self.settings.get("downloads_folder"))
        self.save_location_label.setReadOnly(True)
        settings_layout.addWidget(self.save_location_label)
        
        browse_btn = QPushButton("📁 Browse...")
        browse_btn.setMaximumWidth(100)
        browse_btn.clicked.connect(self.browse_download_location)
        settings_layout.addWidget(browse_btn)
        
        layout.addLayout(settings_layout)
        
        # Download button
        download_layout = QHBoxLayout()
        download_layout.addStretch()
        
        self.direct_download_btn = QPushButton("⬇️  DOWNLOAD NOW")
        self.direct_download_btn.setObjectName("success")
        self.direct_download_btn.setMinimumWidth(200)
        self.direct_download_btn.setMinimumHeight(40)
        self.direct_download_btn.clicked.connect(self.download_direct)
        download_layout.addWidget(self.direct_download_btn)
        
        layout.addLayout(download_layout)
        
        # Progress
        self.direct_progress = QProgressBar()
        self.direct_progress.setValue(0)
        layout.addWidget(self.direct_progress)
        
        self.direct_status = QLabel("👉 Ready to download")
        self.direct_status.setObjectName("info")
        layout.addWidget(self.direct_status)
        
        # Info
        layout.addWidget(QLabel("ℹ️  Track Information:"))
        self.direct_info = QTextEdit()
        self.direct_info.setReadOnly(True)
        self.direct_info.setMaximumHeight(150)
        layout.addWidget(self.direct_info)
        
        layout.addStretch()
        widget.setLayout(layout)
        return widget
    
    def create_settings_tab(self):
        """Create advanced settings tab."""
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_widget = QWidget()
        scroll_layout = QVBoxLayout()
        scroll_layout.setSpacing(15)
        
        # ===== DOWNLOADS SECTION =====
        layout.addWidget(QLabel("📂  Downloads"))
        
        folder_layout = QHBoxLayout()
        self.folder_input = QLineEdit()
        self.folder_input.setText(self.settings.get("downloads_folder"))
        self.folder_input.setReadOnly(True)
        folder_layout.addWidget(self.folder_input)
        
        browse_btn = QPushButton("📁 Browse")
        browse_btn.setMaximumWidth(100)
        browse_btn.clicked.connect(self.browse_folder)
        folder_layout.addWidget(browse_btn)
        
        layout.addLayout(folder_layout)
        
        # ===== FORMAT SECTION =====
        layout.addWidget(QLabel("📁  Default Settings"))
        
        fmt_layout = QHBoxLayout()
        fmt_layout.addWidget(QLabel("Default Format:"))
        self.default_format = QComboBox()
        self.default_format.addItems(["🎵 MP3", "🎬 MP4"])
        current = self.settings.get("output_format", "mp3").upper()
        self.default_format.setCurrentText(f"{'🎵 MP3' if 'MP3' in current else '🎬 MP4'}")
        fmt_layout.addWidget(self.default_format)
        
        fmt_layout.addWidget(QLabel("Max Concurrent Downloads:"))
        self.max_downloads = QSpinBox()
        self.max_downloads.setMinimum(1)
        self.max_downloads.setMaximum(10)
        self.max_downloads.setValue(self.settings.get("max_concurrent_downloads", 2))
        self.max_downloads.setMinimumWidth(80)
        self.max_downloads.setMinimumHeight(40)
        fmt_layout.addWidget(self.max_downloads)
        fmt_layout.addStretch()
        layout.addLayout(fmt_layout)
        
        # Save button
        save_btn = QPushButton("💾  SAVE ALL SETTINGS")
        save_btn.setObjectName("success")
        save_btn.setMinimumHeight(40)
        save_btn.clicked.connect(self.save_settings)
        layout.addWidget(save_btn)
        
        layout.addStretch()
        widget.setLayout(layout)
        return widget
    
    def create_downloads_tab(self):
        """Create downloads history tab."""
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(12)
        
        title = QLabel("📋 Recent Downloads")
        title.setObjectName("header")
        layout.addWidget(title)
        
        status = QLabel("Your most recent downloaded files:")
        status.setObjectName("info")
        layout.addWidget(status)
        
        self.history_list = QListWidget()
        self.history_list.setMinimumHeight(300)
        layout.addWidget(self.history_list)
        
        # Buttons
        btn_layout = QHBoxLayout()
        
        open_btn = QPushButton("📁  OPEN FOLDER")
        open_btn.setObjectName("secondary")
        open_btn.clicked.connect(self.open_downloads_folder)
        btn_layout.addWidget(open_btn)
        
        refresh_btn = QPushButton("🔄  REFRESH")
        refresh_btn.clicked.connect(self.update_history)
        btn_layout.addWidget(refresh_btn)
        
        btn_layout.addStretch()
        layout.addLayout(btn_layout)
        
        # Load history
        widget.setLayout(layout)
        self.update_history()
        
        return widget
    
    # ===== SEARCH FUNCTIONS =====
    def perform_search(self):
        """Perform YouTube search."""
        query = self.search_input.text().strip()
        
        if not query:
            self.search_status.setText("❌ Please enter a search query")
            return
        
        if len(query) < 2:
            self.search_status.setText("❌ Search query too short")
            return
        
        self.search_status.setText("🔍 Searching YouTube... (this may take 5-10 seconds)")
        self.search_results_list.clear()
        self.search_download_btn.setEnabled(False)
        self.search_results = []
        
        self.search_worker = SearchWorker(query)
        self.search_worker.found_results.connect(self.on_search_results)
        self.search_worker.start()
    
    def on_search_results(self, results):
        """Display search results."""
        self.search_results = results
        
        if results:
            self.search_status.setText(f"✅ Found {len(results)} results - Select one to download")
            for i, result in enumerate(results):
                duration = result.get('duration', 0) // 60
                title = result['title'][:60]
                channel = result['channel'][:30]
                item_text = f"  {i+1}. {title}\n     ⏱️  {duration}m  •  📺 {channel}"
                self.search_results_list.addItem(item_text)
            self.search_download_btn.setEnabled(True)
        else:
            self.search_status.setText("❌ No results found - Try another search")
    
    def download_selected_search(self):
        """Download selected search result."""
        idx = self.search_results_list.currentRow()
        if idx < 0 or idx >= len(self.search_results):
            self.search_status.setText("❌ Please select a result")
            return
        
        result = self.search_results[idx]
        fmt = "MP3" if "MP3" in self.search_format.currentText() else "MP4"
        
        reply = QMessageBox.question(
            self, "Confirm Download",
            f"🎵 Download: {result['title'][:50]}...\n\n📁 Format: {fmt}",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.selected_save_path = self.settings.get("downloads_folder")
            self.search_status.setText("⏳ Downloading...")
            self.search_progress.setValue(30)
            
            fmt_lower = fmt.lower()
            self.download_worker = DownloadWorker(result['url'], fmt_lower, self.selected_save_path)
            self.download_worker.progress.connect(self.on_search_progress)
            self.download_worker.finished.connect(self.on_search_finished)
            self.download_worker.start()
    
    def on_search_progress(self, msg):
        """Search download progress."""
        self.search_status.setText(msg)
    
    def on_search_finished(self, success):
        """Search download finished."""
        if success is True:
            self.search_progress.setValue(100)
            self.search_status.setText("✅ Download completed! Check your folder.")
            self.update_history()
        else:
            self.search_progress.setValue(0)
            self.search_status.setText(f"❌ Download failed: {success or 'Unknown error'}")
    
    # ===== DIRECT LINK FUNCTIONS =====
    def download_direct(self):
        """Download from direct URL."""
        url = self.url_input.text().strip()
        
        if not url:
            self.direct_status.setText("❌ Please enter a URL")
            return
        
        if not Validators.is_valid_url(url):
            self.direct_status.setText("❌ Invalid URL")
            return
        
        fmt = "MP3" if "MP3" in self.direct_format.currentText() else "MP4"
        save_path = self.save_location_label.text()
        
        reply = QMessageBox.question(
            self, "Confirm Download",
            f"🎵 Download from link?\n\n📁 Format: {fmt}\n💾 Save to: {save_path}",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.selected_save_path = save_path
            self.direct_status.setText("⏳ Downloading... (may take 1-2 minutes)")
            self.direct_progress.setValue(30)
            
            fmt_lower = fmt.lower()
            self.download_worker = DownloadWorker(url, fmt_lower, save_path)
            self.download_worker.progress.connect(self.on_direct_progress)
            self.download_worker.finished.connect(self.on_direct_finished)
            self.download_worker.start()
    
    def on_direct_progress(self, msg):
        """Direct download progress."""
        self.direct_status.setText(msg)
    
    def on_direct_finished(self, success):
        """Direct download finished."""
        if success is True:
            self.direct_progress.setValue(100)
            self.direct_info.setText("✅ Download completed successfully!\n\n💾 Saved to: " + self.selected_save_path)
            self.update_history()
        elif success == "drm_protected":
            self.direct_progress.setValue(0)
            self.direct_status.setText("❌ Spotify: DRM Protected")
            self.direct_info.setText("🔒 Spotify is DRM protected.\n\n💡 SOLUTION:\n1. Go to Search tab\n2. Search for the song\n3. Download from YouTube\n\n✅ Same music, works everywhere!")
        else:
            self.direct_progress.setValue(0)
            self.direct_status.setText(f"❌ Failed: {success or 'Unknown error'}")
            self.direct_info.setText("Try:\n• Check the URL is valid\n• Use Search tab instead\n• Try again later")
    
    def browse_download_location(self):
        """Browse for custom download location."""
        folder = QFileDialog.getExistingDirectory(self, "Select Download Folder")
        if folder:
            self.save_location_label.setText(folder)
    
    # ===== SETTINGS FUNCTIONS =====
    def browse_folder(self):
        """Browse default downloads folder."""
        folder = QFileDialog.getExistingDirectory(self, "Select Downloads Folder")
        if folder:
            self.folder_input.setText(folder)
    
    def save_settings(self):
        """Save all settings."""
        self.settings.set("downloads_folder", self.folder_input.text())
        fmt = "mp3" if "MP3" in self.default_format.currentText() else "mp4"
        self.settings.set("output_format", fmt)
        self.settings.set("max_concurrent_downloads", self.max_downloads.value())
        
        QMessageBox.information(self, "Success", "✅ Settings saved!")
        self.downloader = MusicDownloader()
    
    def update_link_placeholder(self):
        """Update URL placeholder and label based on selected source."""
        if self.radio_youtube.isChecked():
            self.url_label.setText("🔗 YouTube Link:")
            self.url_input.setPlaceholderText("🎥 https://www.youtube.com/watch?v=...")
            self.link_info_label.setText("Paste a YouTube video link to download as MP3 or MP4")
        else:  # Other video
            self.url_label.setText("🔗 Paste the link here:")
            self.url_input.setPlaceholderText("🎬 https://example.com/video or any video URL...")
            self.link_info_label.setText("Paste any video link (MP4, WebM, etc.) to download as MP3 or MP4")
    
    # ===== HISTORY FUNCTIONS =====
    def update_history(self):
        """Update download history list."""
        folder = self.settings.get("downloads_folder")
        self.history_list.clear()
        
        try:
            files = os.listdir(folder)
            files = sorted(files, key=lambda x: os.path.getctime(os.path.join(folder, x)), reverse=True)
            
            for file in files[:30]:
                size = os.path.getsize(os.path.join(folder, file)) / (1024*1024)
                item = f"📄 {file}\n   💾 {size:.1f} MB"
                self.history_list.addItem(item)
        except:
            self.history_list.addItem("❌ Could not read downloads folder")
    
    def open_downloads_folder(self):
        """Open downloads folder."""
        folder = self.settings.get("downloads_folder")
        if os.name == 'nt':
            os.startfile(folder)
        else:
            os.system(f"open {folder}")

def main():
    app = QApplication(sys.argv)
    window = MusicAgentGUI()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
