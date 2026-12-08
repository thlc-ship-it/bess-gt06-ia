; Instalador do app BESS GT-06 (Inno Setup 6.7+). Leva junto o Python 3.13 portátil e as bibliotecas: não precisa de Python nem de internet.
; Compilar: ISCC.exe bess_gt06.iss  (pastas "pacote" e "imagens" ao lado deste arquivo; imagens: py instalador/gerar_imagens.py)

#define Img(nome) "imagens\" + nome + "_100.bmp,imagens\" + nome + "_150.bmp,imagens\" + nome + "_200.bmp,imagens\" + nome + "_250.bmp"

[Setup]
AppId={{7C2F4E1A-6B3D-4F8E-9A51-0D2C6B8E4F17}
AppName=BESS GT-06
AppVersion=1.1 (avaliacao-4)
AppVerName=BESS GT-06 - Bateria em empresa A4 com energia solar
AppPublisher=GT-06-IA (POLI/UPE)
AppPublisherURL=https://github.com/thlc-ship-it/bess-gt06-ia
AppSupportURL=https://github.com/thlc-ship-it/bess-gt06-ia
DefaultDirName={localappdata}\BESS_GT06
PrivilegesRequired=lowest
DisableProgramGroupPage=yes
DisableDirPage=no
DisableWelcomePage=no
OutputDir=saida
OutputBaseFilename=Instalar_BESS_GT06
Compression=lzma2/ultra64
SolidCompression=yes
; segue o tema claro/escuro do Windows
WizardStyle=modern dynamic
WizardSizePercent=110
SetupIconFile=imagens\bess_gt06.ico
UninstallDisplayIcon={app}\bess_gt06.ico
UninstallDisplayName=BESS GT-06
WizardImageFile={#Img("lateral")}
WizardImageFileDynamicDark={#Img("lateral_escuro")}
WizardSmallImageFile={#Img("pequena")}
WizardSmallImageFileDynamicDark={#Img("pequena_escuro")}
InfoBeforeFile=apresentacao.txt
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

[Languages]
Name: "pt"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Messages]
WelcomeLabel1=Bem-vindo ao BESS GT-06
WelcomeLabel2=Ferramenta do GT-06-IA (IA 2026.2, POLI/UPE) que avalia uma bateria em uma empresa do Grupo A4 com energia solar e compara uma regra fixa com um agente de Q-learning.%n%nA instalação leva cerca de 1 minuto, não precisa de internet nem de administrador e não altera outros programas.
FinishedHeadingLabel=Tudo pronto!
FinishedLabel=O BESS GT-06 foi instalado. Ao abrir, uma janela preta inicia a ferramenta e o navegador abre em http://localhost:8501 — deixe a janela preta aberta enquanto usa.
ClickFinish=Clique em Concluir para sair.

[Tasks]
Name: "atalho"; Description: "Criar atalho na Área de Trabalho"; GroupDescription: "Atalhos:"

[Files]
Source: "pacote\*"; DestDir: "{app}"; Flags: recursesubdirs createallsubdirs ignoreversion
Source: "imagens\bess_gt06.ico"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{userdesktop}\BESS GT-06"; Filename: "{app}\Abrir BESS GT-06.bat"; WorkingDir: "{app}"; IconFilename: "{app}\bess_gt06.ico"; Tasks: atalho
Name: "{userprograms}\BESS GT-06\BESS GT-06"; Filename: "{app}\Abrir BESS GT-06.bat"; WorkingDir: "{app}"; IconFilename: "{app}\bess_gt06.ico"
Name: "{userprograms}\BESS GT-06\Artigo do projeto (PDF)"; Filename: "{app}\Artigo_GT06_BESS_IEEE.pdf"
Name: "{userprograms}\BESS GT-06\Código no GitHub"; Filename: "https://github.com/thlc-ship-it/bess-gt06-ia"
Name: "{userprograms}\BESS GT-06\Desinstalar BESS GT-06"; Filename: "{uninstallexe}"

[Run]
Filename: "{app}\Abrir BESS GT-06.bat"; Description: "Abrir a ferramenta agora"; Flags: postinstall nowait shellexec skipifsilent
Filename: "{app}\Artigo_GT06_BESS_IEEE.pdf"; Description: "Abrir o artigo do projeto (PDF)"; Flags: postinstall nowait shellexec skipifsilent unchecked

[UninstallDelete]
Type: filesandordirs; Name: "{app}"
