; Instalador da tradução PT-BR de Way of the Samurai 3 (Steam)
; Gerado por ferramentas\monta_instalador.py; compilar: ISCC.exe WayOfTheSamurai3_PTBR.iss (/DTeste = teste.exe)
;   (antes: ferramentas\aplica.py e imagens_instalador.py)
; O US.bra original fica intacto: o remendo grava o cabeçalho novo (16 bytes) e acrescenta no fim
; os arquivos traduzidos e o índice novo.

#define AppVer "1.0"
#define Repo "WayOfTheSamurai3-PTBR"

[Setup]
#ifdef Teste
AppId={{3EE53FB3-0000-444C-A927-02BDFF096E00}
#else
AppId={{3EE53FB3-8588-444C-A927-02BDFF096E37}
#endif
AppName=Way of the Samurai 3 - Tradução PT-BR
AppVersion={#AppVer}
AppVerName=Way of the Samurai 3 - Tradução PT-BR {#AppVer}
AppPublisher=Flash21
DefaultDirName={code:GetGameDir}
AppendDefaultDirName=no
DirExistsWarning=no
DisableProgramGroupPage=yes
UsePreviousAppDir=no
DisableWelcomePage=no
DisableDirPage=yes
DisableReadyPage=no
UninstallFilesDir={app}\PTBR_Traducao
UninstallDisplayName=Way of the Samurai 3 - Tradução PT-BR
#ifdef Teste
PrivilegesRequired=lowest
#else
PrivilegesRequired=admin
#endif
WizardStyle=modern
WizardImageFile=imagens\wizard.bmp
WizardSmallImageFile=imagens\wizard_pequena.bmp
SetupIconFile=imagens\icone.ico
UninstallDisplayIcon={uninstallexe}
Compression=lzma2/max
SolidCompression=yes
OutputDir=saida
#ifdef Teste
OutputBaseFilename=teste
#else
OutputBaseFilename=WayOfTheSamurai3_Traducao_PTBR_v{#AppVer}
#endif
ShowLanguageDialog=no

[Languages]
Name: "ptbr"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Messages]
WelcomeLabel2=Este assistente vai instalar a tradução para português do Brasil de Way of the Samurai 3 (versão Steam), traduzida do japonês original, sem censura.%n%nTextos: história completa, todas as falas, serviços, companheiras, itens, espadas, técnicas, menus, tutoriais, mapa e imagens com texto. As letras do jogo ganharam os acentos do português.%n%nFeche o jogo antes de continuar.
FinishedHeadingLabel=Tradução instalada!
FinishedLabel=A tradução PT-BR de Way of the Samurai 3 foi aplicada. É só abrir o jogo pela Steam: o português entra no lugar do inglês (deixe o idioma do jogo em inglês).%n%nSe a Steam restaurar os arquivos do jogo, basta executar este instalador de novo.
FinishedLabelNoIcons=A tradução PT-BR de Way of the Samurai 3 foi aplicada. É só abrir o jogo pela Steam: o português entra no lugar do inglês (deixe o idioma do jogo em inglês).%n%nSe a Steam restaurar os arquivos do jogo, basta executar este instalador de novo.
BeveledLabel=Tradução PT-BR: Flash21

[Files]
Source: "arquivos\US_remendo.bin"; DestDir: "{tmp}"; Flags: dontcopy
Source: "arquivos\GL_remendo.bin"; DestDir: "{tmp}"; Flags: dontcopy
Source: "arquivos\WayOfTheSamurai3.exe"; DestDir: "{tmp}"; Flags: dontcopy
Source: "imagens\creditos.bmp"; DestDir: "{tmp}"; Flags: dontcopy
Source: "LEIAME.txt"; DestDir: "{app}\PTBR_Traducao"; Flags: ignoreversion isreadme

[Tasks]
Name: "telabranca"; Description: "Corrigir tela branca nos vídeos (use SOMENTE se o jogo ficar com a tela branca ao abrir)"; GroupDescription: "Opcional:"; Flags: unchecked

[INI]
; só grava se a opção ainda não estiver ligada; aí o desinstalador tira só o que o instalador pôs
Filename: "{app}\WayOfTheSamurai3.ini"; Section: "System"; Key: "AltMoviePlayer"; String: "1"; Tasks: telabranca; Check: FaltaAltMovie; Flags: uninsdeleteentry uninsdeletesectionifempty

[UninstallDelete]
Type: filesandordirs; Name: "{app}\PTBR_Traducao"

[Code]
const
  GAMEDIR = 'Way of the Samurai 3';
  GAMEEXE = 'WayOfTheSamurai3.exe';
  N = 3;
var
  Pacote, Rel, HOrig, HTrad, Arq: array[0..2] of String;
  TamO: array[0..2] of Int64;
  ExePage: TInputFileWizardPage;
  StatusLabel: TNewStaticText;

#include "hashes.iss"

function JogoEm(Dir: String): Boolean;
begin
  Result := FileExists(AddBackslash(Dir) + GAMEEXE) and
            FileExists(AddBackslash(Dir) + 'US.bra');
end;

function SteamLibDir(Lib: String): String;
begin
  Result := AddBackslash(Lib) + 'steamapps\common\' + GAMEDIR;
end;

// procura nas bibliotecas da Steam e em caminhos comuns de todas as unidades
function BuscaJogo: String;
var
  Steam, Line, P: String;
  Lines: TArrayOfString;
  I, A, B: Integer;
  L: Char;
begin
  Result := '';
  if not RegQueryStringValue(HKCU, 'Software\Valve\Steam', 'SteamPath', Steam) then
    if not RegQueryStringValue(HKLM, 'SOFTWARE\WOW6432Node\Valve\Steam', 'InstallPath', Steam) then
      Steam := '';
  StringChangeEx(Steam, '/', '\', True);
  if (Steam <> '') and JogoEm(SteamLibDir(Steam)) then begin
    Result := SteamLibDir(Steam); exit;
  end;
  if (Steam <> '') and LoadStringsFromFile(AddBackslash(Steam) + 'steamapps\libraryfolders.vdf', Lines) then
    for I := 0 to GetArrayLength(Lines) - 1 do begin
      Line := Trim(Lines[I]);
      if Pos('"path"', Line) = 1 then begin
        P := Copy(Line, 7, Length(Line));
        A := Pos('"', P);
        if A > 0 then begin
          P := Copy(P, A + 1, Length(P));
          B := Pos('"', P);
          if B > 0 then begin
            P := Copy(P, 1, B - 1);
            StringChangeEx(P, '\\', '\', True);
            if JogoEm(SteamLibDir(P)) then begin
              Result := SteamLibDir(P); exit;
            end;
          end;
        end;
      end;
    end;
  for I := Ord('C') to Ord('Z') do begin
    L := Chr(I);
    if not DirExists(L + ':\') then continue;
    if JogoEm(SteamLibDir(L + ':\Program Files (x86)\Steam')) then Result := SteamLibDir(L + ':\Program Files (x86)\Steam')
    else if JogoEm(SteamLibDir(L + ':\Program Files\Steam')) then Result := SteamLibDir(L + ':\Program Files\Steam')
    else if JogoEm(SteamLibDir(L + ':\SteamLibrary')) then Result := SteamLibDir(L + ':\SteamLibrary')
    else if JogoEm(SteamLibDir(L + ':\Steam')) then Result := SteamLibDir(L + ':\Steam')
    else if JogoEm(SteamLibDir(L + ':\Games\SteamLibrary')) then Result := SteamLibDir(L + ':\Games\SteamLibrary')
    else if JogoEm(SteamLibDir(L + ':\Games\Steam')) then Result := SteamLibDir(L + ':\Games\Steam')
    else if JogoEm(SteamLibDir(L + ':\Jogos\SteamLibrary')) then Result := SteamLibDir(L + ':\Jogos\SteamLibrary')
    else if JogoEm(SteamLibDir(L + ':\Jogos\Steam')) then Result := SteamLibDir(L + ':\Jogos\Steam');
    if Result <> '' then exit;
  end;
end;

function GetGameDir(Param: String): String;
begin
  Result := BuscaJogo;
  if Result = '' then Result := ExpandConstant('{commonpf32}\Steam\steamapps\common\') + GAMEDIR;
end;

procedure AtualizaStatus(Achou: Boolean);
begin
  if Achou then
    StatusLabel.Caption := 'Jogo encontrado automaticamente. Confira o caminho acima e clique em Avançar.'
  else
    StatusLabel.Caption := 'Não encontrei o jogo automaticamente. Clique em Procurar e selecione o "' + GAMEEXE + '".';
end;

procedure BuscaClick(Sender: TObject);
var
  D: String;
begin
  StatusLabel.Caption := 'Procurando...';
  D := WizardForm.DirEdit.Text;          // /DIR= da linha de comando, ou o padrão (busca automática)
  if not JogoEm(D) then D := BuscaJogo;
  if D <> '' then ExePage.Values[0] := AddBackslash(D) + GAMEEXE;
  AtualizaStatus(D <> '');
end;

procedure FaixaCreditos(Pagina: TNewNotebookPage; Texto: TNewStaticText);
var
  Img: TBitmapImage;
begin
  Img := TBitmapImage.Create(WizardForm);
  Img.Parent := Pagina;
  Img.Stretch := True;
  Img.Left := Texto.Left;
  Img.Width := Texto.Width;
  Img.Height := Img.Width * 120 div 760;
  Img.Top := Pagina.Height - Img.Height - ScaleY(14);
  Img.Bitmap.LoadFromFile(ExpandConstant('{tmp}\creditos.bmp'));
  if Texto.Top + Texto.Height > Img.Top - ScaleY(6) then
    Texto.Height := Img.Top - ScaleY(6) - Texto.Top;
end;

procedure AbreApoio(Sender: TObject);
var
  Err: Integer;
begin
  ShellExecAsOriginalUser('open', 'https://livepix.gg/flash21', '', '', SW_SHOWNORMAL, ewNoWait, Err);
end;

procedure AbreRepo(Sender: TObject);
var
  Err: Integer;
begin
  ShellExecAsOriginalUser('open', 'https://github.com/Flash2021/{#Repo}', '', '', SW_SHOWNORMAL, ewNoWait, Err);
end;

function CriaLink(Y: Integer; Texto: String): TNewStaticText;
begin
  Result := TNewStaticText.Create(WizardForm);
  Result.Parent := WizardForm.FinishedPage;
  Result.Left := WizardForm.FinishedLabel.Left;
  Result.Top := Y;
  Result.Caption := Texto;
  Result.Font.Color := clBlue;
  Result.Font.Style := [fsUnderline];
  Result.Cursor := crHand;
end;

procedure LinksApoio;
var
  Y: Integer;
  L: TNewStaticText;
begin
  { logo acima da faixa de créditos (mesma conta de FaixaCreditos) }
  Y := WizardForm.FinishedPage.Height - (WizardForm.FinishedLabel.Width * 120 div 760) - ScaleY(14) - ScaleY(8) - ScaleY(34);
  L := CriaLink(Y, 'Apoie o tradutor (opcional): livepix.gg/flash21');
  L.OnClick := @AbreApoio;
  L := CriaLink(Y + ScaleY(17), 'Arquivos da tradução no GitHub');
  L.OnClick := @AbreRepo;
  if WizardForm.FinishedLabel.Top + WizardForm.FinishedLabel.Height > Y - ScaleY(6) then
    WizardForm.FinishedLabel.Height := Y - ScaleY(6) - WizardForm.FinishedLabel.Top;
end;

procedure InitializeWizard;
var
  D: String;
  Btn: TNewButton;
begin
  ExtractTemporaryFile('creditos.bmp');
  FaixaCreditos(WizardForm.WelcomePage, WizardForm.WelcomeLabel2);
  FaixaCreditos(WizardForm.FinishedPage, WizardForm.FinishedLabel);
  LinksApoio;
  WizardForm.BeveledLabel.Font.Color := $8C3A22;
  WizardForm.BeveledLabel.Font.Style := [fsBold];
  ExePage := CreateInputFilePage(wpWelcome, 'Localizar o jogo',
    'Selecione o executável de Way of the Samurai 3.',
    'Selecione o arquivo "' + GAMEEXE + '" que fica na pasta do jogo.' + #13#10 +
    'Na Steam: clique com o botão direito no jogo > Gerenciar > Ver arquivos locais.');
  ExePage.Add('Executável do jogo:', 'Way of the Samurai 3|' + GAMEEXE + '|Executáveis (*.exe)|*.exe', '.exe');
  Btn := TNewButton.Create(ExePage);
  Btn.Parent := ExePage.Surface;
  Btn.Caption := 'Busca automática';
  Btn.Width := ScaleX(140);
  Btn.Height := WizardForm.NextButton.Height;
  Btn.Top := ExePage.Edits[0].Top + ExePage.Edits[0].Height + ScaleY(12);
  Btn.Left := 0;
  Btn.OnClick := @BuscaClick;
  StatusLabel := TNewStaticText.Create(ExePage);
  StatusLabel.Parent := ExePage.Surface;
  StatusLabel.Top := Btn.Top + Btn.Height + ScaleY(10);
  StatusLabel.Left := 0;
  StatusLabel.Width := ExePage.SurfaceWidth;
  StatusLabel.AutoSize := False;
  StatusLabel.WordWrap := True;
  StatusLabel.Height := ScaleY(40);
  D := WizardForm.DirEdit.Text;          // /DIR= da linha de comando, ou o padrão (busca automática)
  if not JogoEm(D) then D := BuscaJogo;
  if D <> '' then ExePage.Values[0] := AddBackslash(D) + GAMEEXE;
  AtualizaStatus(D <> '');
end;

function NextButtonClick(CurPageID: Integer): Boolean;
var
  Exe: String;
begin
  Result := True;
  if CurPageID = ExePage.ID then begin
    Exe := Trim(ExePage.Values[0]);
    if (Exe = '') or not FileExists(Exe) then begin
      MsgBox('Selecione o arquivo "' + GAMEEXE + '".', mbError, MB_OK);
      Result := False;
    end else if CompareText(ExtractFileName(Exe), GAMEEXE) <> 0 then begin
      MsgBox('O arquivo escolhido não é o "' + GAMEEXE + '".' + #13#10 +
             'Selecione o executável que fica na pasta do jogo.', mbError, MB_OK);
      Result := False;
    end else if not JogoEm(ExtractFileDir(Exe)) then begin
      MsgBox('Não encontrei o arquivo "US.bra" junto do executável escolhido.', mbError, MB_OK);
      Result := False;
    end else
      WizardForm.DirEdit.Text := ExtractFileDir(Exe);
  end;
end;

function Sha(F: String): String;
begin
  Result := '';
  if FileExists(F) then
    try
      Result := Lowercase(GetSHA1OfFile(F));
    except
      Result := '?';
    end;
end;

function Alvo(Dir: String; I: Integer): String;
begin
  Result := AddBackslash(Dir) + Rel[I];
end;

function Copia(Orig, Dest: String): Boolean;
begin
  Result := FileCopy(Orig, Dest, False);
end;

// grava o cabeçalho novo no início e a cauda (arquivos traduzidos + índice) a partir do tamanho original
function AplicaRemendo(Rem, Dest: String; TAMORIG: Int64): Boolean;
var
  Src, Dst: TFileStream;
  Tam: Int64;
begin
  Result := False;
  Src := nil; Dst := nil;
  try
    try
      Src := TFileStream.Create(Rem, fmOpenRead or fmShareDenyWrite);
      Dst := TFileStream.Create(Dest, fmOpenReadWrite or fmShareExclusive);
      Tam := Dst.Size;
      if Tam <> TAMORIG then exit;
      Src.Seek(8, soFromBeginning);
      Dst.Seek(0, soFromBeginning);
      Dst.CopyFrom(Src, 16, 65536);
      Dst.Seek(TAMORIG, soFromBeginning);
      Dst.CopyFrom(Src, Src.Size - 24, 1048576);
      Result := True;
    except
      Result := False;
    end;
  finally
    if Dst <> nil then Dst.Free;
    if Src <> nil then Src.Free;
  end;
end;

function Restaura(Dir: String): String;
var
  I: Integer;
  BkDir: String;
begin
  Result := '';
  CarregaTabela;
  BkDir := AddBackslash(Dir) + 'PTBR_Traducao\originais\';
  for I := 0 to N - 1 do
    if (Sha(Alvo(Dir, I)) <> HOrig[I]) and (Sha(BkDir + Pacote[I]) = HOrig[I]) then
      if not Copia(BkDir + Pacote[I], Alvo(Dir, I)) then
        Result := Result + #13#10 + '  ' + Rel[I];
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  I: Integer;
  Dir, BkDir, H: String;
  Ruins: String;
  OK: Boolean;
begin
  Result := '';
  CarregaTabela;
  Dir := WizardDirValue;
  BkDir := AddBackslash(Dir) + 'PTBR_Traducao\originais\';
  // 1) confere tudo antes de mexer em qualquer arquivo
  Ruins := '';
  for I := 0 to N - 1 do begin
    H := Sha(Alvo(Dir, I));
    if (H <> HOrig[I]) and (H <> HTrad[I]) and (Sha(BkDir + Pacote[I]) <> HOrig[I]) then
      Ruins := Ruins + #13#10 + '  ' + Rel[I];
  end;
  if Ruins <> '' then begin
    Result := 'Estes arquivos do jogo não são da versão para a qual a tradução foi feita' +
              ' (o jogo pode ter sido atualizado ou ter outra modificação):' + Ruins + #13#10#13#10 +
              'Nada foi alterado. Na Steam, use "Verificar integridade dos arquivos" e execute o instalador de novo.' +
              ' Se o erro continuar, o jogo foi atualizado e a tradução precisa ser ajustada.';
    exit;
  end;
  // 2) guarda os originais
  ForceDirectories(BkDir);
  for I := 0 to N - 1 do
    if Sha(Alvo(Dir, I)) = HOrig[I] then
      if Sha(BkDir + Pacote[I]) <> HOrig[I] then
        if not Copia(Alvo(Dir, I), BkDir + Pacote[I]) then begin
          Result := 'Não foi possível fazer a cópia de segurança de ' + Rel[I] + '. Nada foi alterado.';
          exit;
        end;
  // 3) aplica a tradução
  for I := 0 to N - 1 do
    if Sha(Alvo(Dir, I)) <> HTrad[I] then begin
      ExtractTemporaryFile(Arq[I]);
      if Sha(Alvo(Dir, I)) <> HOrig[I] then
        Copia(BkDir + Pacote[I], Alvo(Dir, I));   // parte sempre do original guardado
      if Arq[I] = Pacote[I] then OK := Copia(ExpandConstant('{tmp}\') + Arq[I], Alvo(Dir, I))
      else OK := AplicaRemendo(ExpandConstant('{tmp}\') + Arq[I], Alvo(Dir, I), TamO[I]);
      if (not OK) or (Sha(Alvo(Dir, I)) <> HTrad[I]) then begin
        Restaura(Dir);   // desfaz o que já foi trocado
        Result := 'Não foi possível gravar ' + Rel[I] + '. Feche o jogo e tente de novo.';
        exit;
      end;
    end;
end;

procedure IniVazio(F: String);
var
  T: AnsiString;
begin
  if FileExists(F) and LoadStringFromFile(F, T) and (Trim(String(T)) = '') then DeleteFile(F);
end;

function FaltaAltMovie: Boolean;
begin
  Result := GetIniString('System', 'AltMoviePlayer', '', ExpandConstant('{app}\WayOfTheSamurai3.ini')) <> '1';
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  Falhas: String;
begin
  if CurUninstallStep = usUninstall then
    repeat
      Falhas := Restaura(ExpandConstant('{app}'));
      if Falhas = '' then break;
    until MsgBox('Não foi possível restaurar estes arquivos (talvez o jogo esteja aberto):' + Falhas + #13#10#13#10 +
                 'Feche o jogo e clique em OK para tentar de novo.', mbError, MB_OKCANCEL) <> IDOK;
  if CurUninstallStep = usPostUninstall then
    IniVazio(ExpandConstant('{app}\WayOfTheSamurai3.ini'));
end;

// a caixa do LEIAME cobria a faixa de créditos
procedure CurPageChanged(CurPageID: Integer);
begin
  if CurPageID = wpFinished then WizardForm.RunList.Height := ScaleY(24);
end;
