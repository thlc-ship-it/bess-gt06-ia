; Instalador do BESS GT-06 (Inno Setup 6.7+): programa de janela própria (PySide6, gerado pelo PyInstaller).
; Não compile este arquivo direto: use construir.ps1, que gera as imagens, o executável e passa /DRecursos e /DDist.
; Atualização: o AppId é fixo; o instalador novo reconhece a instalação anterior e substitui os arquivos no mesmo lugar.

#ifndef Recursos
  #error Defina /DRecursos=<pasta com bess_gt06.ico, imagens do assistente, apresentacao.txt e o artigo>
#endif
#ifndef Dist
  #error Defina /DDist=<pasta com o BESS_GT06.exe gerado pelo PyInstaller>
#endif
#define Img(nome) Recursos + "\" + nome + "_100.bmp," + Recursos + "\" + nome + "_150.bmp," + Recursos + "\" + nome + "_200.bmp," + Recursos + "\" + nome + "_250.bmp"
#define Exe "BESS_GT06.exe"

[Setup]
AppId={{7C2F4E1A-6B3D-4F8E-9A51-0D2C6B8E4F17}
AppName=BESS GT-06
AppVersion=2.1
AppVerName=BESS GT-06 2.1
VersionInfoVersion=2.1
AppPublisher=GT-06-IA (POLI/UPE)
AppPublisherURL=https://github.com/thlc-ship-it/bess-gt06-ia
AppSupportURL=https://github.com/thlc-ship-it/bess-gt06-ia
DefaultDirName={localappdata}\BESS_GT06
PrivilegesRequired=lowest
UsePreviousAppDir=yes
UsePreviousTasks=yes
DisableProgramGroupPage=yes
DisableDirPage=no
DisableWelcomePage=no
OutputBaseFilename=Instalar_BESS_GT06
Compression=lzma2/ultra64
SolidCompression=yes
CloseApplications=yes
; segue o tema claro/escuro do Windows
WizardStyle=modern dynamic
WizardSizePercent=110
SetupIconFile={#Recursos}\bess_gt06.ico
UninstallDisplayIcon={app}\{#Exe}
UninstallDisplayName=BESS GT-06
WizardImageFile={#Img("lateral")}
WizardImageFileDynamicDark={#Img("lateral_escuro")}
WizardSmallImageFile={#Img("pequena")}
WizardSmallImageFileDynamicDark={#Img("pequena_escuro")}
InfoBeforeFile={#Recursos}\apresentacao.txt
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

[Languages]
Name: "pt"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Messages]
WelcomeLabel1=Bem-vindo ao BESS GT-06
WelcomeLabel2=Ferramenta do GT-06-IA (IA 2026.2, POLI/UPE) que avalia uma bateria em uma empresa do Grupo A4 com energia solar e compara uma regra fixa com um agente de Q-learning.%n%nÉ um programa 100% local: abre na própria janela, sem navegador, sem servidor e sem senha de administrador; procura atualizações no GitHub quando você pede.
FinishedHeadingLabel=Tudo pronto!
FinishedLabel=O BESS GT-06 foi instalado. Escolha o tamanho da bateria e a estratégia na barra lateral e clique em Calcular.
ClickFinish=Clique em Concluir para sair.

[Types]
Name: "completa"; Description: "Instalação completa (programa e artigo)"
Name: "compacta"; Description: "Só o programa"
Name: "personalizada"; Description: "Personalizada"; Flags: iscustom

[Components]
Name: "programa"; Description: "BESS GT-06 (simulação, Q-learning, fatura e VPL)"; Types: completa compacta personalizada; Flags: fixed
Name: "artigo"; Description: "Artigo do projeto em PDF (IEEE Access)"; Types: completa

[Tasks]
Name: "atalho"; Description: "Criar atalho na Área de Trabalho"; GroupDescription: "Atalhos:"

[InstallDelete]
; Restos da versão 1 (Python portátil + Streamlit) e bibliotecas de uma versão anterior.
Type: filesandordirs; Name: "{app}\python"
Type: filesandordirs; Name: "{app}\app"
Type: files; Name: "{app}\Abrir BESS GT-06.bat"
Type: filesandordirs; Name: "{app}\_internal"
Type: files; Name: "{userprograms}\BESS GT-06\Código no GitHub.url"

[Files]
Source: "{#Dist}\*"; DestDir: "{app}"; Components: programa; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "{#Recursos}\bess_gt06.ico"; DestDir: "{app}"; Components: programa; Flags: ignoreversion
Source: "{#Recursos}\icone_512.png"; DestDir: "{app}"; Components: programa; Flags: ignoreversion
Source: "{#Recursos}\Artigo_GT06_BESS_IEEE.pdf"; DestDir: "{app}"; Components: artigo; Flags: ignoreversion

[Icons]
Name: "{userdesktop}\BESS GT-06"; Filename: "{app}\{#Exe}"; WorkingDir: "{app}"; Tasks: atalho
Name: "{userprograms}\BESS GT-06\BESS GT-06"; Filename: "{app}\{#Exe}"; WorkingDir: "{app}"
Name: "{userprograms}\BESS GT-06\Artigo do projeto (PDF)"; Filename: "{app}\Artigo_GT06_BESS_IEEE.pdf"; Components: artigo
Name: "{userprograms}\BESS GT-06\Desinstalar BESS GT-06"; Filename: "{uninstallexe}"

[Run]
Filename: "{app}\{#Exe}"; Description: "Abrir o BESS GT-06 agora"; Flags: postinstall nowait skipifsilent
Filename: "{app}\Artigo_GT06_BESS_IEEE.pdf"; Description: "Abrir o artigo do projeto (PDF)"; Flags: postinstall nowait shellexec skipifsilent unchecked; Components: artigo

[UninstallDelete]
Type: filesandordirs; Name: "{app}"
Type: filesandordirs; Name: "{localappdata}\BESS_GT06\qlearning"
