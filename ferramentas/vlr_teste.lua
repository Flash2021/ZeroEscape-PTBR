-- só para a cópia de teste: em vez do título, abre a tela pedida na variável de ambiente VLRT
module("test_script",package.seeall)
start.proc=function()
  local n=os.getenv("VLRT") or "ABR"
  if n=="ABR" then PIC:ab_result({KEI,ALICE,TENMYOUJI,LUNA,PHI,QUARK,SIGMA,YOTSUBA,DIO},{6,1,6,1,1,6,1,6,6},{BET,COOP,COOP,COOP,BET,BET},false,DEPTH_BG,BG_FADE_NORMAL,{})
  elseif string.sub(n,1,1)=="s" then callnovel(n)
  else minigame(n) end
  while true do thread.wait_frame(60) end
end
