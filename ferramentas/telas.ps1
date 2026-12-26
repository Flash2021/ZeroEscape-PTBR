# telas.ps1 "<tela1,tela2>" <espera s> "<passos>" : a copia de teste ja tem de estar em modo telas; abre cada tela, fotografa em saida\vlr_f\t_<tela>_<n>.png
param([string]$lista,[double]$e,[string]$s='f')
$R='C:/ZeroEscape_PTBR'
foreach($t in $lista.Split(',')){ $env:VLRT=$t
 $p=Start-Process "$R\teste\ze2.exe" -WorkingDirectory "$R\teste" -PassThru; Start-Sleep $e
 if($p.HasExited){"$t FECHOU";continue}
 $k=($s.Split(' ')|Where-Object{$_ -like 'f*'}).Count
 & $R\ferramentas\passos.ps1 $p.Id $s
 for($i=1;$i -le $k;$i++){Copy-Item "$R\saida\vlr_f\j_$i.png" "$R\saida\vlr_f\t_${t}_$i.png" -Force}
 if($p.HasExited){"$t FECHOU no fim"}else{Stop-Process -Id $p.Id -Confirm:$false;"$t ok"}; Start-Sleep -m 700 }
