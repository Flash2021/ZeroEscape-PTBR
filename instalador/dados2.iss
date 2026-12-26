// gerado por ferramentas\build_instalador2.py: K = 1 (999) ou 2 (VLR); tamanhos acima de 2 GiB vão como texto
function PACOTE(K: Integer): String;
begin
  if K = 1 then Result := 'ze1_data.bin' else Result := 'ze2_data_en_us.bin';
end;

function TXT_ORIG(K: Integer): String;
begin
  if K = 1 then Result := '2659212416' else Result := '2408770464';
end;

function TXT_PTBR(K: Integer): String;
begin
  if K = 1 then Result := '2676829096' else Result := '2832289798';
end;

function TAB_TAM(K: Integer): Integer;
begin
  if K = 1 then Result := 1900880 else Result := 88256;
end;

function SHA_TAB_ORIG(K: Integer): String;
begin
  if K = 1 then Result := '0b1f430e984ef9a641aa12d8000f18ec78afc4b8' else Result := 'd9213281441ee6dc4e94bfc05820830c2a8edc74';
end;

function SHA_TAB_PTBR(K: Integer): String;
begin
  if K = 1 then Result := '03ffdc5d0eab28e03a3f49e1c8cbb3b23fa6527d' else Result := 'fa347fe330b272ea96966974f96e9fe37980af5f';
end;

function SHA_BIN(K: Integer): String;
begin
  if K = 1 then Result := 'ef1237f8e4a4b6c8c98eb235324b065997ae789d' else Result := '9ba85d2d6da719a2800cb6cdcb9c7e9eda7c8abe';
end;

function SHA_LISTA(K: Integer): String;
begin
  if K = 1 then Result := '595b87bbd9990af5b6aea02fea2a7ad0b22e7f1a' else Result := 'ef611217be685034b1c4243cd673435b9730dbe7';
end;

const
  SHA_DLL = '2976a23e3ce7a146e962466a338039ed7ce4b9d1';
