; Music Agent Installer
; Professional Windows Installer using NSIS

!include "MUI2.nsh"

; Basic Settings
Name "Music Agent"
OutFile "Music Agent Setup.exe"
InstallDir "$PROGRAMFILES\Music Agent"
RequestExecutionLevel admin

; UI Settings
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH

!insertmacro MUI_LANGUAGE "English"

; Installer Section
Section "Install Music Agent"
  SetOutPath "$INSTDIR"
  
  ; Copy main executable (files must be in same directory as this .nsi script during build)
  File "Music Agent.exe"
  File "LICENSE.txt"
  File "README.md"
  File "INSTALL_ME.txt"
  
  ; Create Start Menu shortcuts
  CreateDirectory "$SMPROGRAMS\Music Agent"
  CreateShortcut "$SMPROGRAMS\Music Agent\Music Agent.lnk" "$INSTDIR\Music Agent.exe"
  CreateShortcut "$SMPROGRAMS\Music Agent\Uninstall.lnk" "$INSTDIR\Uninstall.exe"
  
  ; Create Desktop shortcut
  CreateShortcut "$DESKTOP\Music Agent.lnk" "$INSTDIR\Music Agent.exe"
  
  ; Create Uninstaller
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  
  ; Add to Add/Remove Programs
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\Music Agent" "DisplayName" "Music Agent"
  WriteRegStr HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\Music Agent" "UninstallString" "$INSTDIR\Uninstall.exe"
  
  MessageBox MB_OK "Music Agent installed successfully!$\n$\nYou can now launch it from your Start Menu or Desktop."
SectionEnd

; Uninstaller Section
Section "Uninstall"
  ; Remove files
  Delete "$INSTDIR\Music Agent.exe"
  Delete "$INSTDIR\LICENSE.txt"
  Delete "$INSTDIR\README.md"
  Delete "$INSTDIR\INSTALL_ME.txt"
  Delete "$INSTDIR\Uninstall.exe"
  
  ; Remove directories
  RMDir "$INSTDIR"
  
  ; Remove shortcuts
  Delete "$SMPROGRAMS\Music Agent\Music Agent.lnk"
  Delete "$SMPROGRAMS\Music Agent\Uninstall.lnk"
  RMDir "$SMPROGRAMS\Music Agent"
  
  Delete "$DESKTOP\Music Agent.lnk"
  
  ; Remove registry entries
  DeleteRegKey HKLM "Software\Microsoft\Windows\CurrentVersion\Uninstall\Music Agent"
  
  MessageBox MB_OK "Music Agent uninstalled successfully!"
SectionEnd
