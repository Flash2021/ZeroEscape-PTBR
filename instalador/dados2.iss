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
  if K = 1 then Result := '2676828920' else Result := '2832289318';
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
  if K = 1 then Result := '2e65c3dd4635c42db1df8fe143ee1c8f89980790' else Result := 'af598caef487778c96979831149ecf43f7f81024';
end;

function SHA_BIN(K: Integer): String;
begin
  if K = 1 then Result := '246e587f2e94136e6544a430ac61bafccac8b75e' else Result := '2d48cb2e2e66e610648ec076be3c405a195eb338';
end;

function SHA_LISTA(K: Integer): String;
begin
  if K = 1 then Result := '973b20313875e99fcdefc4fc9f9a0f176f17b058' else Result := '43407674779bf858cd92c2455351de66874fe533';
end;

const
  SHA_DLL = '2976a23e3ce7a146e962466a338039ed7ce4b9d1';
