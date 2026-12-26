; Instalador da tradução PT-BR de Zero Escape: The Nonary Games (999 e Virtue's Last Reward)
; Compilar: ISCC.exe ZeroEscape_PTBR.iss   (antes: grava_bin.py aplica nas cópias de teste e build_instalador2.py)
; A tradução acrescenta dados no fim de ze1_data.bin e ze2_data_en_us.bin e troca a tabela do começo; desinstalar = cortar e devolver a tabela.
; Os executáveis não são alterados. A d3d9.dll (opcional) troca na memória os 18 textos que ficam dentro do ze1.exe.

#define AppVer "1.0"
#define Repo "ZeroEscape-PTBR"

#ifdef Teste
  #define MeuId "{{C94E7A16-0000-4D52-8B07-2F6A13D8E9AA}"
#else
  #define MeuId "{{C94E7A16-5B3D-4D52-8B07-2F6A13D8E947}"
#endif

[Setup]
AppId={#MeuId}
AppName=Zero Escape: The Nonary Games - Tradução PT-BR
AppVersion={#AppVer}
AppVerName=Zero Escape: The Nonary Games - Tradução PT-BR {#AppVer}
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
UninstallDisplayName=Zero Escape: The Nonary Games - Tradução PT-BR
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
LZMANumBlockThreads=4
OutputDir=saida
#ifdef Teste
OutputBaseFilename=teste
#else
OutputBaseFilename=ZeroEscape_Traducao_PTBR_v{#AppVer}
#endif
; 440 MB a mais nos arquivos do jogo e cerca de 270 MB temporários
ExtraDiskSpaceRequired=740000000
ShowLanguageDialog=no

[Languages]
Name: "ptbr"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"

[Messages]
WelcomeLabel2=Este assistente vai instalar a tradução para português do Brasil de Zero Escape: The Nonary Games (versão Steam), com os dois jogos: "999: Nine Hours, Nine Persons, Nine Doors" e "Virtue's Last Reward". História, enigmas, menus e imagens com texto.%n%nA tradução ocupa o lugar do inglês.%n%nFeche o jogo antes de continuar.
FinishedHeadingLabel=Tradução instalada!
FinishedLabel=A tradução PT-BR foi aplicada em 999 e em Virtue's Last Reward. Abra o jogo pela Steam e deixe o idioma do texto em inglês.%n%nSe a Steam restaurar os arquivos do jogo, basta executar este instalador de novo.
FinishedLabelNoIcons=A tradução PT-BR foi aplicada em 999 e em Virtue's Last Reward. Abra o jogo pela Steam e deixe o idioma do texto em inglês.%n%nSe a Steam restaurar os arquivos do jogo, basta executar este instalador de novo.
BeveledLabel=Tradução PT-BR: Flash21

[Tasks]
Name: "textosexe"; Description: "Traduzir ""Yes/No"" e os nomes do mapa de 999 (usa d3d9.dll)"; Check: PodeDll

[Files]
; os pequenos primeiro: não é preciso descompactar os grandes para chegar neles
Source: "imagens\creditos.bmp"; DestDir: "{tmp}"; Flags: dontcopy
Source: "arquivos\d3d9.dll"; DestDir: "{tmp}"; Flags: dontcopy
Source: "arquivos\ze1_lista.txt"; DestDir: "{tmp}"; Flags: dontcopy
Source: "arquivos\ze2_lista.txt"; DestDir: "{tmp}"; Flags: dontcopy
Source: "arquivos\ze1_tab_ptbr.bin"; DestDir: "{tmp}"; Flags: dontcopy
Source: "arquivos\ze2_tab_ptbr.bin"; DestDir: "{tmp}"; Flags: dontcopy
Source: "arquivos\ze1_tab_original.bin"; DestDir: "{app}\PTBR_Traducao"; Flags: ignoreversion
Source: "arquivos\ze2_tab_original.bin"; DestDir: "{app}\PTBR_Traducao"; Flags: ignoreversion
Source: "LEIAME.txt"; DestDir: "{app}\PTBR_Traducao"; Flags: ignoreversion isreadme
Source: "arquivos\ze1_novo.bin"; DestDir: "{tmp}"; Flags: dontcopy solidbreak
Source: "arquivos\ze2_novo.bin"; DestDir: "{tmp}"; Flags: dontcopy solidbreak

[UninstallDelete]
Type: filesandordirs; Name: "{app}\PTBR_Traducao"

[Code]
const
  GAMEDIR = 'Zero Escape The Nonary Games';
  GAMEEXE = 'ze1.exe';

#include "dados2.iss"

function TAM_ORIG(K: Integer): Int64;
begin
  Result := StrToInt64(TXT_ORIG(K));
end;

function TAM_PTBR(K: Integer): Int64;
begin
  Result := StrToInt64(TXT_PTBR(K));
end;

// prefixo dos arquivos de cada jogo dentro do instalador
function Pre(K: Integer): String;
begin
  Result := 'ze' + IntToStr(K) + '_';
end;

var
  ExePage: TInputFileWizardPage;
  StatusLabel: TNewStaticText;
  Progresso: TOutputProgressWizardPage;

function JogoEm(Dir: String): Boolean;
begin
  Result := FileExists(AddBackslash(Dir) + GAMEEXE) and
            FileExists(AddBackslash(Dir) + PACOTE(1)) and FileExists(AddBackslash(Dir) + PACOTE(2));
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
  D := BuscaJogo;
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
    'Selecione o executável "ze1.exe", na pasta do jogo.',
    'Selecione o arquivo "' + GAMEEXE + '" que fica na pasta do jogo.' + #13#10 +
    'Na Steam: clique com o botão direito no jogo > Gerenciar > Ver arquivos locais.');
  ExePage.Add('Executável do jogo:', 'Zero Escape|' + GAMEEXE + '|Executáveis (*.exe)|*.exe', '.exe');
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
  Progresso := CreateOutputProgressPage('Aplicando a tradução', 'Aguarde, isso pode levar alguns minutos.');
  D := WizardForm.DirEdit.Text;          // /DIR= da linha de comando, ou o padrão (busca automática)
  if not JogoEm(D) then D := BuscaJogo;
  if D <> '' then ExePage.Values[0] := AddBackslash(D) + GAMEEXE;
  AtualizaStatus(D <> '');
end;

// a lista do LEIAME ocupava a página até embaixo e cobria a faixa de créditos
procedure CurPageChanged(CurPageID: Integer);
begin
  if CurPageID = wpFinished then WizardForm.RunList.Height := ScaleY(24);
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
      MsgBox('Não encontrei os arquivos "ze1_data.bin" e "ze2_data_en_us.bin" na pasta do executável escolhido.', mbError, MB_OK);
      Result := False;
    end else
      WizardForm.DirEdit.Text := ExtractFileDir(Exe);
  end;
end;

function Tamanho(F: String): Int64;
begin
  if not FileSize64(F, Result) then Result := -1;
end;

// SHA-1 de um trecho do arquivo ('?' se não der para ler)
function ShaTrecho(F: String; Pos, Qtd: Int64): String;
var
  E, S: TFileStream;
  T: String;
begin
  Result := '?';
  T := ExpandConstant('{tmp}\trecho.bin');
  try
    E := TFileStream.Create(F, fmOpenRead or fmShareDenyNone);
    try
      E.Seek(Pos, soFromBeginning);
      S := TFileStream.Create(T, fmCreate);
      try
        S.CopyFrom(E, Qtd, 1048576);
      finally
        S.Free;
      end;
    finally
      E.Free;
    end;
    Result := Lowercase(GetSHA1OfFile(T));
  except
    Result := '?';
  end;
  DeleteFile(T);
end;

// original, com esta tradução, ou com outra versão desta tradução (a tabela original fica guardada em PTBR_Traducao)
function PacoteConhecido(K: Integer; F: String): Boolean;
var
  H, G: String;
begin
  H := ShaTrecho(F, 0, TAB_TAM(K));
  G := ExtractFilePath(F) + 'PTBR_Traducao\' + Pre(K) + 'tab_original.bin';
  Result := ((Tamanho(F) = TAM_ORIG(K)) and (H = SHA_TAB_ORIG(K))) or
            ((Tamanho(F) = TAM_PTBR(K)) and (H = SHA_TAB_PTBR(K))) or
            ((Tamanho(F) > TAM_ORIG(K)) and FileExists(G) and (ShaTrecho(G, 0, TAB_TAM(K)) = SHA_TAB_ORIG(K)) and FileExists(ExtractFilePath(F) + 'PTBR_Traducao\feito.txt'));
end;

// TFileStream.Size só vai até 2 GiB: o corte usa a API do Windows
function ApiCreateFile(N: String; Acesso, Modo, Seg, Disp, Atrib, Modelo: Cardinal): Cardinal;
  external 'CreateFileW@kernel32.dll stdcall';
function ApiSetFilePointer(H: Cardinal; Baixo: Cardinal; var Alto: Cardinal; Metodo: Cardinal): Cardinal;
  external 'SetFilePointer@kernel32.dll stdcall';
function ApiSetEndOfFile(H: Cardinal): BOOL;
  external 'SetEndOfFile@kernel32.dll stdcall';
function ApiCloseHandle(H: Cardinal): BOOL;
  external 'CloseHandle@kernel32.dll stdcall';

function CortaNoOriginal(K: Integer; F: String): Boolean;
var
  H, Baixo, Alto: Cardinal;
  T: Int64;
begin
  Result := False;
  T := TAM_ORIG(K);
  if Tamanho(F) < T then exit;
  H := ApiCreateFile(F, $40000000, 0, 0, 3, 0, 0);
  if H = $FFFFFFFF then exit;
  Baixo := StrToInt64('0') + (T mod StrToInt64('4294967296'));
  Alto := T div StrToInt64('4294967296');
  if ApiSetFilePointer(H, Baixo, Alto, 0) = Baixo then Result := ApiSetEndOfFile(H);
  ApiCloseHandle(H);
  Result := Result and (Tamanho(F) = T);
end;

procedure GravaTabela(K: Integer; D: TFileStream; Cab: String);
var
  C: TFileStream;
begin
  C := TFileStream.Create(Cab, fmOpenRead or fmShareDenyNone);
  try
    D.Seek(0, soFromBeginning);
    D.CopyFrom(C, TAB_TAM(K), 1048576);
  finally
    C.Free;
  end;
end;

// volta o pacote ao original: devolve a tabela e corta o que a tradução acrescentou
function Restaura(K: Integer; F, CabOrig: String): Boolean;
var
  D: TFileStream;
begin
  Result := False;
  try
    if Tamanho(F) < TAM_ORIG(K) then RaiseException('arquivo menor que o original');
    D := TFileStream.Create(F, fmOpenReadWrite or fmShareExclusive);
    try
      GravaTabela(K, D, CabOrig);
      Result := True;
    finally
      D.Free;
    end;
  except
    Log('Restaura: ' + GetExceptionMessage);
  end;
  Result := Result and CortaNoOriginal(K, F);
end;

// tira a próxima palavra (separada por espaço) de S
function Palavra(var S: String): String;
var
  P: Integer;
begin
  P := Pos(' ', S);
  if P = 0 then P := Length(S) + 1;
  Result := Copy(S, 1, P - 1);
  Delete(S, 1, P);
end;

// monta o fim do pacote pela receita: pedaços do próprio pacote original (O) e pedaços novos (N); depois confere tudo (H)
function Aplica(K: Integer; F, Bin, Lista, CabPt: String): Boolean;
var
  D, B, E: TFileStream;
  L: TArrayOfString;
  I: Integer;
  S, T: String;
  De, Falta, Q, Feito, Total: Int64;
begin
  Result := False;
  try
    if not LoadStringsFromFile(Lista, L) then RaiseException('lista');
    if not CortaNoOriginal(K, F) then RaiseException('não consegui ajustar o tamanho');
    Total := TAM_PTBR(K) - TAM_ORIG(K);
    Feito := 0;
    D := TFileStream.Create(F, fmOpenReadWrite or fmShareDenyNone);
    try
      E := TFileStream.Create(F, fmOpenRead or fmShareDenyNone);
      try
        B := TFileStream.Create(Bin, fmOpenRead or fmShareDenyNone);
        try
          if D.Seek(TAM_ORIG(K), soFromBeginning) <> TAM_ORIG(K) then RaiseException('posição errada');
          for I := 0 to GetArrayLength(L) - 1 do begin
            S := L[I];
            T := Palavra(S);
            if (T <> 'O') and (T <> 'N') then continue;
            if T = 'O' then begin
              De := StrToInt64(Palavra(S));
              if E.Seek(De, soFromBeginning) <> De then RaiseException('posição errada na cópia');
            end;
            Falta := StrToInt64(Palavra(S));
            while Falta > 0 do begin
              Q := 8388608;
              if Falta < Q then Q := Falta;
              if T = 'O' then D.CopyFrom(E, Q, 1048576) else D.CopyFrom(B, Q, 1048576);
              Falta := Falta - Q;
              Feito := Feito + Q;
              Progresso.SetProgress(Feito div 1048576, Total div 1048576);
            end;
          end;
        finally
          B.Free;
        end;
      finally
        E.Free;
      end;
    finally
      D.Free;
    end;
    if Tamanho(F) <> TAM_PTBR(K) then RaiseException('tamanho final errado');
    Progresso.SetText('Conferindo o que foi gravado...', F);
    for I := 0 to GetArrayLength(L) - 1 do begin
      S := L[I];
      if Palavra(S) <> 'H' then continue;
      De := StrToInt64(Palavra(S));
      Q := StrToInt64(Palavra(S));
      if ShaTrecho(F, De, Q) <> S then RaiseException('conferência em ' + IntToStr(De));
      Progresso.SetProgress((De + Q - TAM_ORIG(K)) div 1048576, Total div 1048576);
    end;
    D := TFileStream.Create(F, fmOpenReadWrite or fmShareExclusive);
    try
      GravaTabela(K, D, CabPt);    // por último: só aqui o jogo passa a ler a tradução
    finally
      D.Free;
    end;
    Result := ShaTrecho(F, 0, TAB_TAM(K)) = SHA_TAB_PTBR(K);
  except
    Log('Aplica: ' + GetExceptionMessage);
  end;
end;

function DllNossa: Boolean;
var
  D: String;
  M: AnsiString;
begin
  D := AddBackslash(WizardDirValue) + 'd3d9.dll';
  Result := False;
  if not FileExists(D) then exit;
  M := '';
  LoadStringFromFile(AddBackslash(WizardDirValue) + 'PTBR_Traducao\feito.txt', M);
  try
    Result := (Lowercase(GetSHA1OfFile(D)) = SHA_DLL) or ((M <> '') and (Pos(Lowercase(GetSHA1OfFile(D)), String(M)) > 0));
  except
    Log('DllNossa: ' + GetExceptionMessage);
  end;
end;

// se já existe uma d3d9.dll de outro programa (ReShade, por exemplo), a opção nem aparece
function PodeDll: Boolean;
begin
  Result := not FileExists(AddBackslash(WizardDirValue) + 'd3d9.dll') or DllNossa;
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  D: String;
begin
  if CurStep <> ssPostInstall then exit;
  D := AddBackslash(WizardDirValue) + 'd3d9.dll';
  if DllNossa then DeleteFile(D);
  SaveStringToFile(ExpandConstant('{app}\PTBR_Traducao\feito.txt'), 'versao {#AppVer}' + #13#10 + 'dll ' + SHA_DLL + #13#10, False);
  if WizardIsTaskSelected('textosexe') and not FileExists(D) then begin
    ExtractTemporaryFile('d3d9.dll');
    // sem a dll (antivírus, por exemplo) a tradução funciona igual; só os textos do exe ficam em inglês
    if not CopyFile(ExpandConstant('{tmp}\d3d9.dll'), D, True) then Log('d3d9.dll nao foi copiada');
  end;
end;

function NomeJogo(K: Integer): String;
begin
  if K = 1 then Result := '999' else Result := 'Virtue''s Last Reward';
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  F, T: String;
  D: TFileStream;
  K, J: Integer;
  Ok: Boolean;
begin
  Result := '';
  T := ExpandConstant('{tmp}\');
  Progresso.SetText('Conferindo a versão do jogo...', '');
  Progresso.SetProgress(0, 100);
  Progresso.Show;
  try
    // 1) confere tudo, nos dois jogos, antes de mexer em qualquer um
    for K := 1 to 2 do begin
      F := AddBackslash(WizardDirValue) + PACOTE(K);
      if not PacoteConhecido(K, F) then begin
        Result := 'O arquivo "' + PACOTE(K) + '" não é da versão para a qual a tradução foi feita' +
                  ' (o jogo pode ter sido atualizado ou ter outra modificação).' + #13#10#13#10 +
                  'Nada foi alterado. Na Steam, use "Verificar integridade dos arquivos" e execute o instalador de novo.' +
                  ' Se o erro continuar, o jogo foi atualizado e a tradução precisa ser ajustada.';
        exit;
      end;
      try
        D := TFileStream.Create(F, fmOpenReadWrite or fmShareExclusive);
        D.Free;
      except
        Result := 'Não consegui abrir "' + PACOTE(K) + '" para gravar. Feche o jogo e tente de novo. Nada foi alterado.';
        exit;
      end;
    end;
    Progresso.SetText('Descompactando a tradução...', 'Esta parte pode demorar um pouco.');
    try
      for K := 1 to 2 do begin
        ExtractTemporaryFile(Pre(K) + 'lista.txt');
        ExtractTemporaryFile(Pre(K) + 'tab_ptbr.bin');
        ExtractTemporaryFile(Pre(K) + 'tab_original.bin');
      end;
      for K := 1 to 2 do ExtractTemporaryFile(Pre(K) + 'novo.bin');
    except
      Result := 'Não foi possível descompactar a tradução (falta de espaço em disco?). Nada foi alterado.';
      exit;
    end;
    for K := 1 to 2 do
      if (Lowercase(GetSHA1OfFile(T + Pre(K) + 'novo.bin')) <> SHA_BIN(K)) or
         (Lowercase(GetSHA1OfFile(T + Pre(K) + 'lista.txt')) <> SHA_LISTA(K)) then begin
        Result := 'O instalador parece estar corrompido. Baixe de novo. Nada foi alterado.';
        exit;
      end;
    // 2) aplica; se um dos dois falhar, os dois voltam ao original
    for K := 1 to 2 do begin
      F := AddBackslash(WizardDirValue) + PACOTE(K);
      Progresso.SetText('Gravando a tradução de ' + NomeJogo(K) + '...', F);
      Progresso.SetProgress(0, 100);
      if not Aplica(K, F, T + Pre(K) + 'novo.bin', T + Pre(K) + 'lista.txt', T + Pre(K) + 'tab_ptbr.bin') then begin
        Ok := True;
        for J := 1 to K do
          if not Restaura(J, AddBackslash(WizardDirValue) + PACOTE(J), T + Pre(J) + 'tab_original.bin') then Ok := False;
        if Ok then
          Result := 'Não foi possível gravar a tradução (falta de espaço em disco?). O jogo voltou ao original.'
        else
          Result := 'Não foi possível gravar a tradução. Na Steam, use "Verificar integridade dos arquivos" para restaurar o jogo.';
        exit;
      end;
      DeleteFile(T + Pre(K) + 'novo.bin');
    end;
  finally
    Progresso.Hide;
  end;
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  F, Cab, Dll, H: String;
  M: AnsiString;
  K: Integer;
begin
  if CurUninstallStep <> usUninstall then exit;
  // tira a d3d9.dll só se for a desta tradução
  Dll := ExpandConstant('{app}\d3d9.dll');
  if FileExists(Dll) and LoadStringFromFile(ExpandConstant('{app}\PTBR_Traducao\feito.txt'), M) then
    if Pos(Lowercase(GetSHA1OfFile(Dll)), String(M)) > 0 then DeleteFile(Dll);
  for K := 1 to 2 do begin
    F := ExpandConstant('{app}\') + PACOTE(K);
    Cab := ExpandConstant('{app}\PTBR_Traducao\') + Pre(K) + 'tab_original.bin';
    // só mexe no pacote que esta tradução gravou (a Steam pode ter restaurado ou atualizado o jogo)
    while FileExists(F) and FileExists(Cab) do begin
      H := ShaTrecho(F, 0, TAB_TAM(K));
      if (H <> SHA_TAB_PTBR(K)) and (H <> '?') then break;
      if Restaura(K, F, Cab) then break;
      if SuppressibleMsgBox('Não foi possível restaurar o arquivo do jogo "' + PACOTE(K) + '" (talvez ele esteja aberto).' + #13#10#13#10 +
                'Feche o jogo e clique em OK para tentar de novo.', mbError, MB_OKCANCEL, IDCANCEL) <> IDOK then break;
    end;
  end;
end;
