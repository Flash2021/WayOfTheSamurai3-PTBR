"""Monta o instalador: copia saida/US_remendo.bin para instalador/arquivos/, gera hashes.iss e o .iss
(a partir de instalador/modelo.iss, que é o do Risky's Revenge) e confere tudo.
Antes: ferramentas/aplica.py (gera saida/US.bra e saida/US_remendo.bin) e imagens_instalador.py.
Compilar: ISCC.exe instalador\\WayOfTheSamurai3_PTBR.iss  (/DTeste = teste.exe)"""
import os, hashlib, shutil, struct
P = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
I = os.path.join(P, 'instalador'); A = os.path.join(I, 'arquivos'); os.makedirs(A, exist_ok=True)
sha = lambda p: hashlib.sha1(open(p, 'rb').read()).hexdigest()
# arquivos do jogo trocados: (nome no jogo, arquivo levado no instalador, tipo)
#   remendo = .bra original intacto + cabeçalho novo + cauda (aplica.grava_bra); cópia = arquivo inteiro
ARQS = [('US.bra', 'US_remendo.bin', 'R'), ('GL.bra', 'GL_remendo.bin', 'R'), ('WayOfTheSamurai3.exe', 'WayOfTheSamurai3.exe', 'C')]
tab = ''
for i, (nome, arq, tipo) in enumerate(ARQS):
    src = os.path.join(P, 'saida', arq); shutil.copyfile(src, os.path.join(A, arq))
    o, t = sha(os.path.join(P, 'backup', nome)), sha(os.path.join(P, 'saida', nome))
    tam = os.path.getsize(os.path.join(P, 'backup', nome))
    if tipo == 'R': assert struct.unpack('<Q', open(src, 'rb').read(8))[0] == tam
    assert o != t, nome
    tab += ("  Pacote[%d] := '%s';\n  Rel[%d] := '%s';\n  Arq[%d] := '%s';\n  TamO[%d] := %d;\n"
            "  HOrig[%d] := '%s';\n  HTrad[%d] := '%s';\n") % (i, nome, i, nome, i, arq, i, tam, i, o, i, t)
open(os.path.join(I, 'hashes.iss'), 'w', encoding='utf-8-sig').write(
    '// gerado por ferramentas\\monta_instalador.py\nprocedure CarregaTabela;\nbegin\n' + tab + 'end;\n')
for f in os.listdir(A):
    if f not in [a for _, a, _ in ARQS]: os.remove(os.path.join(A, f))
s = open(os.path.join(I, 'modelo.iss'), encoding='utf-8-sig').read()
def tr(a, b):
    global s
    assert a in s, a; s = s.replace(a, b)
tr("""; Instalador da tradução PT-BR de Shantae: Risky's Revenge - Director's Cut (Steam)
; Gerado por scripts\\monta_instalador.py; compilar: ISCC.exe RiskysRevenge_PTBR.iss (/DTeste = teste.exe)
;   (antes: scripts\\montar.py, patch_exe.py, imagens.py, imagens_tex.py e imagens_instalador.py)""",
"""; Instalador da tradução PT-BR de Way of the Samurai 3 (Steam)
; Gerado por ferramentas\\monta_instalador.py; compilar: ISCC.exe WayOfTheSamurai3_PTBR.iss (/DTeste = teste.exe)
;   (antes: ferramentas\\aplica.py e imagens_instalador.py)
; O US.bra original fica intacto: o remendo grava o cabeçalho novo (16 bytes) e acrescenta no fim
; os arquivos traduzidos e o índice novo.""")
tr('"RiskysRevenge-PTBR"', '"WayOfTheSamurai3-PTBR"')
tr("AppId={{5A47AE00-0000-4E1B-8D2C-7B1E5C0D0000}", "AppId={{3EE53FB3-0000-444C-A927-02BDFF096E00}")
tr("AppId={{5A47AE00-21E5-4E1B-8D2C-7B1E5C0D0021}", "AppId={{3EE53FB3-8588-444C-A927-02BDFF096E37}")
tr("OutputBaseFilename=RiskysRevenge_Traducao_PTBR_v{#AppVer}", "OutputBaseFilename=WayOfTheSamurai3_Traducao_PTBR_v{#AppVer}")
tr("Shantae: Risky's Revenge - Director's Cut (versão Steam).%n%nTextos: história completa, conversas da cidade, itens, loja, menus, opções, controles, mapa, conquistas e imagens com texto.",
   "Way of the Samurai 3 (versão Steam), traduzida do japonês original, sem censura.%n%nTextos: história completa, todas as falas, serviços, companheiras, itens, espadas, técnicas, menus, tutoriais, mapa e imagens com texto. As letras do jogo ganharam os acentos do português.")
s = s.replace("A tradução PT-BR de Shantae: Risky's Revenge foi aplicada. É só abrir o jogo pela Steam: o português entra no lugar do inglês.",
   "A tradução PT-BR de Way of the Samurai 3 foi aplicada. É só abrir o jogo pela Steam: o português entra no lugar do inglês (deixe o idioma do jogo em inglês).")
tr('Source: "arquivos\\global.pak"; DestDir: "{tmp}"; Flags: dontcopy\nSource: "arquivos\\RiskysRevenge.exe"; DestDir: "{tmp}"; Flags: dontcopy\n',
   ''.join('Source: "arquivos\\%s"; DestDir: "{tmp}"; Flags: dontcopy\n' % a for _, a, _ in ARQS))
tr("GAMEDIR = 'RiskysRevenge';", "GAMEDIR = 'Way of the Samurai 3';")
tr("GAMEEXE = 'RiskysRevenge.exe';", "GAMEEXE = 'WayOfTheSamurai3.exe';")
tr("  N = 2;", "  N = %d;" % len(ARQS))
tr("  Pacote, Rel, HOrig, HTrad: array[0..1] of String;", "  Pacote, Rel, HOrig, HTrad, Arq: array[0..%d] of String;\n  TamO: array[0..%d] of Int64;" % (len(ARQS) - 1, len(ARQS) - 1))
tr("""  Result := FileExists(AddBackslash(Dir) + 'executable\\' + GAMEEXE) and
            FileExists(AddBackslash(Dir) + 'data\\global.pak');""",
   """  Result := FileExists(AddBackslash(Dir) + GAMEEXE) and
            FileExists(AddBackslash(Dir) + 'US.bra');""")
s = s.replace("AddBackslash(D) + 'executable\\' + GAMEEXE", "AddBackslash(D) + GAMEEXE")
tr("""    end else if not JogoEm(ExtractFileDir(ExtractFileDir(Exe))) then begin
      MsgBox('Não encontrei a pasta "data" do jogo (o executável fica em RiskysRevenge\\executable).', mbError, MB_OK);
      Result := False;
    end else
      WizardForm.DirEdit.Text := ExtractFileDir(ExtractFileDir(Exe));""",
   """    end else if not JogoEm(ExtractFileDir(Exe)) then begin
      MsgBox('Não encontrei o arquivo "US.bra" junto do executável escolhido.', mbError, MB_OK);
      Result := False;
    end else
      WizardForm.DirEdit.Text := ExtractFileDir(Exe);""")
tr("'Selecione o executável de Shantae: Risky''s Revenge.'", "'Selecione o executável de Way of the Samurai 3.'")
tr("""'Selecione o arquivo "' + GAMEEXE + '" que fica na pasta "executable" do jogo.' + #13#10 +""",
   """'Selecione o arquivo "' + GAMEEXE + '" que fica na pasta do jogo.' + #13#10 +""")
tr("'Risky''s Revenge|'", "'Way of the Samurai 3|'")
# passo 3: em vez de copiar o arquivo inteiro, aplica o remendo no US.bra original
tr("""function Copia(Orig, Dest: String): Boolean;
begin
  Result := FileCopy(Orig, Dest, False);
end;""",
"""function Copia(Orig, Dest: String): Boolean;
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
end;""")
tr("""    if Sha(Alvo(Dir, I)) <> HTrad[I] then begin
      ExtractTemporaryFile(Pacote[I]);
      if not Copia(ExpandConstant('{tmp}\\') + Pacote[I], Alvo(Dir, I)) then begin""",
"""    if Sha(Alvo(Dir, I)) <> HTrad[I] then begin
      ExtractTemporaryFile(Arq[I]);
      if Sha(Alvo(Dir, I)) <> HOrig[I] then
        Copia(BkDir + Pacote[I], Alvo(Dir, I));   // parte sempre do original guardado
      if Arq[I] = Pacote[I] then OK := Copia(ExpandConstant('{tmp}\\') + Arq[I], Alvo(Dir, I))
      else OK := AplicaRemendo(ExpandConstant('{tmp}\\') + Arq[I], Alvo(Dir, I), TamO[I]);
      if (not OK) or (Sha(Alvo(Dir, I)) <> HTrad[I]) then begin""")
s = s.replace("Shantae Risky's Revenge", "Way of the Samurai 3")
# tarefa opcional (desmarcada): AltMoviePlayer=1 contra a tela branca dos vídeos (falha do jogo em alguns PCs)
tr('[UninstallDelete]\n', """[Tasks]
Name: "telabranca"; Description: "Corrigir tela branca nos vídeos (use SOMENTE se o jogo ficar com a tela branca ao abrir)"; GroupDescription: "Opcional:"; Flags: unchecked

[INI]
; só grava se a opção ainda não estiver ligada; aí o desinstalador tira só o que o instalador pôs
Filename: "{app}\\WayOfTheSamurai3.ini"; Section: "System"; Key: "AltMoviePlayer"; String: "1"; Tasks: telabranca; Check: FaltaAltMovie; Flags: uninsdeleteentry uninsdeletesectionifempty

[UninstallDelete]
""")
tr("""procedure CurUninstallStepChanged(""", """function FaltaAltMovie: Boolean;
begin
  Result := GetIniString('System', 'AltMoviePlayer', '', ExpandConstant('{app}\\WayOfTheSamurai3.ini')) <> '1';
end;

procedure CurUninstallStepChanged(""")
# ini que ficou vazio depois de tirar a linha (era só o que o instalador tinha posto): apaga
tr("""'Feche o jogo e clique em OK para tentar de novo.', mbError, MB_OKCANCEL) <> IDOK;
end;""", """'Feche o jogo e clique em OK para tentar de novo.', mbError, MB_OKCANCEL) <> IDOK;
  if CurUninstallStep = usPostUninstall then
    IniVazio(ExpandConstant('{app}\\WayOfTheSamurai3.ini'));
end;""")
tr("""function FaltaAltMovie: Boolean;""", """procedure IniVazio(F: String);
var
  T: AnsiString;
begin
  if FileExists(F) and LoadStringFromFile(F, T) and (Trim(String(T)) = '') then DeleteFile(F);
end;

function FaltaAltMovie: Boolean;""")
bad = [l for l in s.splitlines() if any(k in l for k in ('Risky', 'Shantae', 'global.pak', 'executable'))]
assert not bad, bad
open(os.path.join(I, 'WayOfTheSamurai3_PTBR.iss'), 'w', encoding='utf-8-sig').write(s)
tr('''  Dir, BkDir, H: String;
  Ruins: String;''', '''  Dir, BkDir, H: String;
  Ruins: String;
  OK: Boolean;''')
open(os.path.join(I, 'WayOfTheSamurai3_PTBR.iss'), 'w', encoding='utf-8-sig').write(s)
print('ok', [a for a in ARQS])
