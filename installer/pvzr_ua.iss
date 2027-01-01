; Установщик локализации Plants vs. Zombies: Replanted. Передать: /DSrc /DOut /DAppVersion /DO1../DO3 (SHA1 оригиналов) /DN1../DN3 (SHA1 наших), /DO4 /DN4, /DO5 /DN5 и /DS5 (SHA1 sprites.saved)
#define AA "Replanted_Data\StreamingAssets\aa"
#define F1 AA + "\StandaloneWindows64\localization_pc_assets_all_bdfd4a9119aeee5a169e9fd78b355aa7.bundle"
#define F2 AA + "\StandaloneWindows64\fonts_assets_all.bundle"
#define F3 AA + "\catalog.bin"
#define F4 AA + "\StandaloneWindows64\preloadassets_assets_all.bundle"
#define F5 AA + "\StandaloneWindows64\defaultlocalgroup_assets_ui\sprites_5b5218033ecdc00622a31e94d7a6a379.bundle"
[Setup]
AppId={{B7D0C6E4-2A51-4E0B-9C37-PVZREPLANTRU}
AppName=Plants vs. Zombies: Replanted — український переклад
AppVersion={#AppVersion}
DefaultDirName={code:GameDir}
DirExistsWarning=no
AppendDefaultDirName=no
DisableProgramGroupPage=yes
DisableDirPage=no
UsePreviousAppDir=no
PrivilegesRequired=lowest
OutputDir={#Out}
OutputBaseFilename=PvZ_Replanted_UA_Setup_{#AppVersion}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
UninstallFilesDir={app}\PvZR_RU_backup
UninstallDisplayName=Plants vs. Zombies: Replanted — український переклад
[Languages]
Name: "uk"; MessagesFile: "compiler:Languages\Ukrainian.isl"
[Messages]
uk.WelcomeLabel2=Український переклад замінить англійську мову гри.%n%nОригінальні файли зберігаються, повернути їх можна будь-коли.%n%nМожна ставити поверх російського перекладу.%n%nПеред встановленням закрийте гру.
uk.FinishedLabel=Готово! У грі має бути вибрана англійська мова: замість неї буде українська.%n%nПовернути оригінал: Пуск → «PvZ Replanted UA — повернути оригінал».
uk.SelectDirLabel3=Папка гри (у ній лежить Replanted.exe).
[Files]
Source: "{#Src}\sprites.patch"; Flags: dontcopy
Source: "{#Src}\sprites.fwd"; Flags: dontcopy
Source: "{#Src}\sprites.rev"; Flags: dontcopy
Source: "{#Src}\sprites.sav"; Flags: dontcopy
Source: "{#Src}\loc.bundle.patch"; Flags: dontcopy
Source: "{#Src}\fonts.bundle.patch"; Flags: dontcopy
Source: "{#Src}\catalog.bin.patch"; Flags: dontcopy
Source: "{#Src}\preload.bundle.patch"; Flags: dontcopy
Source: "{#Src}\pvzpatch.exe"; Flags: dontcopy
[InstallDelete]
Type: files; Name: "{autoprograms}\PvZ Replanted RU — вернуть оригинал.lnk"
[Icons]
Name: "{autoprograms}\PvZ Replanted UA — повернути оригінал"; Filename: "{uninstallexe}"
[Code]
function Rel(I: Integer): String;
begin case I of 1: Result := '{#F1}'; 2: Result := '{#F2}'; 3: Result := '{#F3}'; else Result := '{#F4}'; end; end;
function Orig(I: Integer): String;
begin case I of 1: Result := '{#O1}'; 2: Result := '{#O2}'; 3: Result := '{#O3}'; else Result := '{#O4}'; end; end;
function Bak(Dir: String; I: Integer): String;
begin Result := Dir + '\PvZR_RU_backup\' + ExtractFileName(Rel(I)) + '.orig'; end;
function Sha(F: String): String;
begin Result := ''; if FileExists(F) then try Result := Lowercase(GetSHA1OfFile(F)); except end; end;

function GameDir(Param: String): String;
var Steam, L, P: String; A: TArrayOfString; I, K: Integer;
begin
  Result := ExpandConstant('{autopf}\Steam\steamapps\common\PVZ Replanted');
  if not RegQueryStringValue(HKCU, 'Software\Valve\Steam', 'SteamPath', Steam) then Exit;
  StringChangeEx(Steam, '/', '\', True);
  if LoadStringsFromFile(Steam + '\steamapps\libraryfolders.vdf', A) then
    for I := 0 to GetArrayLength(A) - 1 do begin
      L := Trim(A[I]);
      if Pos('"path"', L) = 1 then begin
        Delete(L, 1, 6); L := Trim(L); K := Length(L);
        P := Copy(L, 2, K - 2); StringChangeEx(P, '\\', '\', True);
        P := P + '\steamapps\common\PVZ Replanted';
        if FileExists(P + '\Replanted.exe') then begin Result := P; Exit; end;
      end;
    end;
end;

{ пятый файл (картинки, 513 МБ) правим патчем: строки "C/P смещение длина", C = из файла игры, P = из патча }
function F5(D: String): String;
begin Result := D + '\{#F5}'; end;
function BD(D: String): String;
begin Result := D + '\PvZR_RU_backup\'; end;
function ApplyOps(OpsF, SrcF, PatF, OutF, Want: String): Boolean;
var A: TArrayOfString; I, K: Integer; L: String; Src, Pat, Dst, X: TFileStream; Off, Len: Int64;
begin
  Result := False;
  if not LoadStringsFromFile(OpsF, A) then Exit;
  try
    Src := TFileStream.Create(SrcF, fmOpenRead or fmShareDenyWrite);
    try
      Pat := nil;
      if PatF <> '' then Pat := TFileStream.Create(PatF, fmOpenRead or fmShareDenyWrite);
      try
        Dst := TFileStream.Create(OutF, fmCreate);
        try
          for I := 0 to GetArrayLength(A) - 1 do begin
            L := A[I]; if Length(L) < 5 then Continue;
            if L[1] = 'C' then X := Src else X := Pat;
            Delete(L, 1, 2); K := Pos(' ', L);
            Off := StrToInt64(Copy(L, 1, K - 1)); Len := StrToInt64(Copy(L, K + 1, 20));
            X.Seek(Off, 0); Dst.CopyFrom(X, Len, 1048576);
          end;
        finally Dst.Free; end;
      finally if Pat <> nil then Pat.Free; end;
    finally Src.Free; end;
    Result := (Want = '') or (Sha(OutF) = Want);
  except
    Log('ApplyOps: ' + GetExceptionMessage);
  end;
  if not Result then DeleteFile(OutF);
end;
function Swap(NewF, F: String): Boolean;
begin
  Result := False; DeleteFile(F + '.pvzold');
  if not RenameFile(F, F + '.pvzold') then begin DeleteFile(NewF); Exit; end;
  Result := RenameFile(NewF, F);
  if Result then DeleteFile(F + '.pvzold') else RenameFile(F + '.pvzold', F);
end;
{ вернуть оригинал картинок из сохранённых кусков; True, если в игре оригинал }
function Restore5(D: String): Boolean;
begin
  Result := Sha(F5(D)) = '{#O5}';
  if Result or not FileExists(BD(D) + 'sprites.saved') then Exit;
  Result := ApplyOps(BD(D) + 'sprites.rev', F5(D), BD(D) + 'sprites.saved', F5(D) + '.pvznew', '{#O5}') and Swap(F5(D) + '.pvznew', F5(D));
end;
function Install5(D: String): String;
var T: String;
begin
  Result := ''; T := ExpandConstant('{tmp}\');
  if Sha(F5(D)) = '{#N5}' then Exit;
  if not Restore5(D) then begin Result := 'Файл із картинками іншої версії або зайнятий грою:' + #13#10 + '{#F5}' + #13#10 + 'Закрийте гру або перевірте цілісність файлів у Steam. Нічого не змінено.'; Exit; end;
  ExtractTemporaryFile('sprites.patch'); ExtractTemporaryFile('sprites.fwd'); ExtractTemporaryFile('sprites.rev'); ExtractTemporaryFile('sprites.sav');
  if not ApplyOps(T + 'sprites.sav', F5(D), '', BD(D) + 'sprites.saved', '{#S5}') or not FileCopy(T + 'sprites.rev', BD(D) + 'sprites.rev', False)
    or not ApplyOps(T + 'sprites.fwd', F5(D), T + 'sprites.patch', F5(D) + '.pvznew', '{#N5}') or not Swap(F5(D) + '.pvznew', F5(D)) then
    Result := 'Не вдалося оновити картинки. Закрийте гру й перевірте, чи є на диску 600 МБ.';
end;

{ текст, шрифты, каталог: собираем из сохранённого оригинала и патча рядом с файлом игры, подменяем после проверки }
function PatchName(I: Integer): String;
begin case I of 1: Result := 'loc.bundle.patch'; 2: Result := 'fonts.bundle.patch'; 3: Result := 'catalog.bin.patch'; else Result := 'preload.bundle.patch'; end; end;
function Ours(I: Integer): String;
begin case I of 1: Result := '{#N1}'; 2: Result := '{#N2}'; 3: Result := '{#N3}'; else Result := '{#N4}'; end; end;
procedure DropNew(D: String);
var I: Integer;
begin for I := 1 to 4 do DeleteFile(D + '\' + Rel(I) + '.pvznew'); end;
function Make(D: String; I: Integer): Boolean;
var T, N: String; R: Integer;
begin
  T := ExpandConstant('{tmp}\'); N := D + '\' + Rel(I) + '.pvznew';
  ExtractTemporaryFile('pvzpatch.exe'); ExtractTemporaryFile(PatchName(I));
  Result := Exec(T + 'pvzpatch.exe', '"' + Bak(D, I) + '" "' + T + PatchName(I) + '" "' + N + '"', '', SW_HIDE, ewWaitUntilTerminated, R) and (R = 0) and (Sha(N) = Ours(I));
end;

{ до копирования: проверить версию и сохранить оригиналы }
function PrepareToInstall(var NeedsRestart: Boolean): String;
var I: Integer; D, B: String;
begin
  Result := ''; D := ExpandConstant('{app}');
  if not FileExists(D + '\Replanted.exe') then begin Result := 'У цій папці немає Replanted.exe. Вкажіть папку гри.'; Exit; end;
  for I := 1 to 4 do
    if (Sha(D + '\' + Rel(I)) <> Orig(I)) and (Sha(Bak(D, I)) <> Orig(I)) then begin
      Result := 'Файли гри іншої версії або вже змінені:' + #13#10 + Rel(I) + #13#10 + 'Перевірте цілісність файлів у Steam або візьміть нову версію перекладу. Нічого не змінено.'; Exit;
    end;
  ForceDirectories(D + '\PvZR_RU_backup');
  for I := 1 to 4 do begin
    B := Bak(D, I);
    if Sha(B) <> Orig(I) then
      if not FileCopy(D + '\' + Rel(I), B, False) or (Sha(B) <> Orig(I)) then begin Result := 'Не вдалося зберегти оригінал: ' + Rel(I) + #13#10 + 'Нічого не змінено.'; Exit; end;
  end;
  for I := 1 to 4 do
    if not Make(D, I) then begin DropNew(D); Result := 'Не вдалося зібрати файл: ' + Rel(I) + #13#10 + 'Закрийте гру й перевірте, чи є на диску 800 МБ. Тексти не змінено.'; Exit; end;
  Result := Install5(D);
  if Result = '' then
    for I := 1 to 4 do
      if not Swap(D + '\' + Rel(I) + '.pvznew', D + '\' + Rel(I)) then begin Result := 'Файл зайнятий, встановлено не все: ' + Rel(I) + #13#10 + 'Закрийте гру й запустіть інсталятор ще раз.'; Break; end;
  DropNew(D);
end;

{ возврат: оригинал кладём только поверх нашего файла, чтобы не испортить обновлённую игру }
procedure CurUninstallStepChanged(S: TUninstallStep);
var I: Integer; D, Fail: String;
begin
  if S <> usUninstall then Exit;
  D := ExpandConstant('{app}'); Fail := '';
  for I := 1 to 4 do begin
    if Sha(D + '\' + Rel(I)) = Ours(I) then
      if not FileCopy(Bak(D, I), D + '\' + Rel(I), False) or (Sha(D + '\' + Rel(I)) <> Orig(I)) then begin Fail := Fail + #13#10 + Rel(I); Continue; end;
    DeleteFile(Bak(D, I));
  end;
  if (Sha(F5(D)) = '{#N5}') and not Restore5(D) then Fail := Fail + #13#10 + '{#F5}'
  else begin DeleteFile(BD(D) + 'sprites.saved'); DeleteFile(BD(D) + 'sprites.rev'); end;
  if Fail <> '' then SuppressibleMsgBox('Не вдалося повернути файли (закрийте гру):' + Fail + #13#10 + 'Копії лишилися в PvZR_RU_backup. Можна також перевірити цілісність файлів у Steam.', mbError, MB_OK, IDOK);
end;
