# Guia de produção — @ment3fortee
Perfil de motivação em português do Brasil. Formato: texto na tela + animação + música, SEM narração.
Meta: 1.000 seguidores e depois renda extra. Ordem de importância: compartilhamentos, seguidores, comentários, visualizações.

## Vídeo
- 1080x1920, 30 fps, H.264 yuv420p + AAC, faststart, 20 a 35 s, menos de 18 MB.
- Gancho completo e legível já no quadro 0. Uma única ideia por vídeo, contada como mini-história visual em que algo muda.
- Pergunta no último texto, fácil de responder nos comentários.
- Movimento contínuo. Nunca slideshow de imagens paradas.
- Texto: Poppins Bold, 80 a 100 px, no máximo 3 linhas por tela, centro em x=520, entre y=330 e y=900. Nada importante abaixo de y=1500 nem à direita de x=940.
- A palavra-chave aparece no texto da tela e na legenda.
- Cenário, metáfora e cores diferentes dos últimos 7 vídeos do historico.csv. Exemplos: barco no mar, semente crescendo, janela na chuva, cidade à noite, farol, estrada, vela, ponte, trem.
- Trilha composta em código (ver estudio/exemplo-pedras/trilha.py), variando tom, acordes e andamento. Nunca usar música de terceiros.

## Conteúdo
- Frases originais. Não copiar frases de outros perfis, livros ou músicas nem inventar citações de pessoas reais.
- Não usar pessoas reais, personagens conhecidos ou marcas. Não prometer cura, dinheiro ou resultado.
- Tom acolhedor e firme. Não tratar de suicídio, automutilação ou transtornos.

## Legenda
- 1ª linha com a palavra-chave e uma pergunta; depois um convite curto para seguir; 3 a 5 hashtags do tema. Sem #foryou/#fyp. Até 250 caracteres.
- Sempre com o rótulo de conteúdo feito por IA (isAigc true).

## Técnica
- `pip install cairocffi --break-system-packages`. Exemplo completo em estudio/exemplo-pedras (cena.py e trilha.py). É referência de técnica; não repetir a cena.
- Ver de 6 a 8 quadros antes do render final e corrigir sobreposição, corte ou texto ilegível.
