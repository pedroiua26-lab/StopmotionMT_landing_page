#!/bin/zsh
cd "${0:A:h}"
python3 gerar.py
echo; echo "Fim. Pode fechar esta janela."
open ..
