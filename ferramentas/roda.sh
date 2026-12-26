# abre a copia, carrega o save 1 e deixa no primeiro texto; imprime o id
J="powershell -NoProfile -ExecutionPolicy Bypass -File ferramentas/jogo.ps1"
ID=$(bash ferramentas/abre.sh); echo "$ID" > ferramentas/id.txt; $J clique $ID -x 1444 -y 180; sleep 2; $J clique $ID -x 960 -y 480; sleep 1; $J clique $ID -x 960 -y 480; sleep 1; $J clique $ID -x 960 -y 826; sleep 1; $J clique $ID -x 960 -y 828; sleep 3; echo $ID
