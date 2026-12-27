# Moldes de vídeo
Estruturas para reaproveitar. Um molde guarda só tempo, ritmo e função de cada parte: nunca frases, imagens, música ou marca de outro perfil.

## Como criar um molde novo
Só quando o dono enviar um vídeo de referência. Não há varredura automática das redes.
1. Medir: `python3 estudio/desmontar.py VIDEO PASTA_FORA_DO_REPOSITORIO` (precisa de ffmpeg, numpy e Pillow) e abrir as folhas de quadros. Nunca salvar o vídeo de referência nem seus quadros aqui: o repositório é público.
2. Anotar gancho, partes com tempo, ritmo, cores, texto e final. Separar o que foi observado do que é hipótese.
3. Escrever o molde no formato abaixo. Anúncio pode ter alcance pago: seus números não provam que o formato cresce sozinho.

## Ritmo dos vídeos
Pelo dia da publicação:
- Segunda e quinta: ritmo `normal`, COM narração.
- Quarta: ritmo `acelerado`, com o molde 2, sem narração.
- Sexta: ritmo `normal`, sem narração. É a comparação dos outros três.
- O tipo de gancho segue o rodízio do GUIA.md nos dois ritmos.
- Preencher as colunas `ritmo`, `molde` e `narracao` (`sim` ou `nao`) do historico.csv.

## Molde 1: uma-acao-muda-a-cena
Fonte: vídeos próprios de 24 e 25/12/2026.
Ritmo: normal | Duração: 28 a 32 s | Texto: muda a cada 4 s | Movimento mediano medido: 0,7 a 1,0
- 0-4 s: gancho completo, cena parada em um problema
- 4-12 s: aproxima o tema da pessoa
- 12-16 s: acontece a ação que muda a cena
- 16-24 s: a mudança se espalha e o cenário se transforma
- Final: pergunta curta com a cena já transformada
Resultado (27/12/2026): 1 vídeo com 3 dias no ar (24/12): 359 visualizações, 2 comentários, 2 compartilhamentos. Ainda sem conclusão.

## Molde 2: ritmo-acelerado
Fonte: ritmo de um anúncio de 45,8 s enviado pelo dono (sem números informados; nicho diferente).
Ritmo: acelerado | Duração: 20 a 28 s | Texto: tela nova a cada 1,5 a 2,5 s, com a palavra dita em destaque | Movimento mediano: mirar 2,5 ou mais (o anúncio mediu 4,2)
- 0-2 s: gancho completo já no quadro 0, com algo em movimento forte
- 2-8 s: 3 ou 4 telas curtas, de 2 a 5 palavras; um elemento novo entra a cada tela
- 8-18 s: a câmera anda ou muda de enquadramento a cada 3 a 5 s; a virada acontece por volta da metade
- Final, 4 s ou mais: ritmo desacelera e a pergunta fica parada para dar tempo de ler
Regras: legibilidade vence velocidade; cada tela precisa dar tempo de ler em voz baixa. Sem flashes nem piscadas rápidas de tela inteira.
Resultado (27/12/2026): ainda não testado; primeiro vídeo previsto para quarta, 30/12.

## Leitura aos domingos
- Comparar `normal` sem narração com `acelerado`, e `normal` sem narração com `normal` narrado, pela mediana de visualizações e por compartilhamentos e comentários por 100 visualizações, só com vídeos de 3 dias ou mais no ar.
- Com menos de 3 vídeos de um dos lados da comparação, escrever "ainda sem conclusão". Depois disso, o melhor é indício, não prova, porque dia, tema e gancho também variam. Os vídeos até 25/12/2026 têm a capa antiga: não misturar com os novos.
- Atualizar a linha Resultado de cada molde.
