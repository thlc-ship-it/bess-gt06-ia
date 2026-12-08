; Instalador do app BESS GT-06 (Inno Setup 6). Leva junto o Python 3.13 portátil e as bibliotecas: não precisa de Python nem de internet.
; Compilar: ISCC.exe bess_gt06.iss  (a pasta "pacote" fica ao lado deste arquivo)

[Setup]
AppId={{7C2F4E1A-6B3D-4F8E-9A51-0D2C6B8E4F17}
AppName=BESS GT-06
AppVersion=1.0 (avaliacao-4)
AppVerName=BESS GT-06 - Bateria em empresa A4 com energia solar
AppPublisher=GT-06-IA (POLI/UPE)
DefaultDirName={localappdata}\BESS_GT06
PrivilegesRequired=lowest
DisableProgramGroupPage=yes
DisableDirPage=no
OutputDir=saida
OutputBaseFilename=Instalar_BESS_GT06
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
UninstallDisplayName=BESS GT-06
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

[Languages]
Name: "pt"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Files]
Source: "pacote\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion

[Icons]
Name: "{userdesktop}\BESS GT-06"; Filename: "{app}\Abrir BESS GT-06.bat"; WorkingDir: "{app}"; IconFilename: "{app}\python\python.exe"
Name: "{userprograms}\BESS GT-06"; Filename: "{app}\Abrir BESS GT-06.bat"; WorkingDir: "{app}"; IconFilename: "{app}\python\python.exe"
Name: "{userprograms}\Desinstalar BESS GT-06"; Filename: "{uninstallexe}"

[Run]
Filename: "{app}\Abrir BESS GT-06.bat"; Description: "Abrir a ferramenta agora"; Flags: postinstall nowait shellexec skipifsilent

[UninstallDelete]
Type: filesandordirs; Name: "{app}"
