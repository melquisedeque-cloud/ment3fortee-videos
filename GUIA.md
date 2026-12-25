# Guia de produção — @ment3fortee
Perfil de motivação em português do Brasil. Formato: texto na tela + animação + música. Narração só nos dias indicados em MOLDES.md.
Meta: 1.000 seguidores e depois renda extra. Ordem de importância: compartilhamentos, seguidores, comentários, visualizações.

## Vídeo
- 1080x1920, 30 fps, H.264 yuv420p + AAC, faststart, 20 a 35 s, menos de 18 MB.
- Gancho completo e legível já no quadro 0. Uma única ideia por vídeo, contada como mini-história visual em que algo muda.
- Pergunta no último texto, fácil de responder nos comentários.
- Movimento contínuo. Nunca slideshow de imagens paradas.
- Texto: Poppins Bold, 80 a 100 px (gancho do quadro 0: ver Capa), no máximo 3 linhas por tela, centro em x=520, entre y=330 e y=900. Nada importante abaixo de y=1500 nem à direita de x=940.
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

## Teste de ganchos (obrigatório em todo vídeo)
Objetivo: descobrir qual tipo de gancho rende mais. Usar 1 tipo por vídeo, em rodízio nesta ordem, continuando do último em historico.csv (coluna tipo_gancho):
1. curiosidade — abre uma pergunta que só o vídeo responde. Ex.: "Não comece 2027 antes de ler isso."
2. contraste — opõe duas ideias. Ex.: "Você não está atrasado. Está cansado."
3. numero — promete uma quantidade e cumpre no vídeo. Ex.: "3 pesos que você não precisa carregar." Nunca inventar estatística.
4. erro_comum — aponta um hábito com acolhimento, sem culpar. Ex.: "Você chama de preguiça. É cansaço."
5. mini_historia — começa no meio de uma cena. Ex.: "Ela quase desistiu no último degrau." História claramente simbólica; nunca apresentar ficção como caso real.
Os exemplos só ilustram o tipo; criar frases novas. Durante o teste, manter parecidos a duração (20 a 35 s), a pergunta final e o estilo da legenda, para a comparação ser justa.

Ao gravar em historico.csv, preencher tipo_gancho com um dos nomes acima e usar um leitor/gravador de CSV, para respeitar vírgulas e aspas.

### Leitura aos domingos
- Ligar os vídeos do Metricool ao historico.csv pela data e pelo texto da legenda. Contar só vídeos com pelo menos 3 dias no ar.
- Atualizar em APRENDIZADOS.md a tabela: tipo, nº de vídeos, mediana de visualizações, e compartilhamentos, comentários e curtidas por 100 visualizações.
- Usar mediana, para 1 vídeo que estourou não distorcer. Citar esse vídeo à parte.
- Com menos de 3 vídeos em algum tipo, escrever "ainda sem conclusão" e seguir o rodízio.
- Com 3 ou mais em todos os tipos: apontar o líder como indício, não prova. A partir daí, 2 de cada 4 vídeos usam os 2 melhores tipos e os outros 2 continuam testando os demais.
- Seguidores ganhos: comparar só por semana; o Metricool não informa seguidores por vídeo.

## Moldes e ritmo
- Ler MOLDES.md antes de criar a cena. Quarta-feira (dia da publicação) é o vídeo de ritmo acelerado; nos outros dias, ritmo normal.
- Conferir o movimento com `python3 estudio/desmontar.py videos/AAAA-MM-DD.mp4 PASTA_TEMPORARIA`. No acelerado, se a mediana de movimento_por_segundo ficar abaixo de 2,5, aumentar o movimento uma vez, sem perder leitura.
- Outro exemplo de técnica: estudio/2026-12-25-janelas. Não repetir a cena.

## Capa (quadro 0), em todos os vídeos
- É o que aparece na grade do perfil: precisa ser entendida em 1 segundo, em tamanho pequeno.
- Gancho em 100 a 130 px, o maior que couber entre x=70 e x=945, com 2 a 7 palavras e a palavra principal em cor de destaque.
- Quando o tipo de gancho permitir, escrever como pergunta direta sobre algo que a pessoa sente ou procura (cansaço, recomeço, uma data do momento). Não mudar o rodízio de tipos por causa disso.
- Personagem original com expressão clara, ou um objeto grande que mostre o problema. Contraste forte e cena mais clara que nos vídeos de 24 e 25/12.
- Conferir o quadro 0 reduzido a 125 px de largura: se o gancho não der para ler, aumentar.
- Não imitar desenhos, títulos nem identidade de outros perfis.

## Narração (voz Faber, aprovada pelo dono em 25/12/2026)
- Ferramenta: `estudio/narrar.py` (o uso está no topo do arquivo). Leva uns 4 minutos: rodar com limite de 10 minutos. Pasta temporária fora do repositório.
- Fazer a narração ANTES da animação e usar tempos.json para sincronizar as telas com a fala.
- Escrever como se fala, em frases curtas de 3 a 9 palavras, uma por fala. Números por extenso, sem siglas nem emojis. Marcar corretamente pergunta e pergunta_aberta.
- O texto na tela resume a fala com as mesmas palavras principais. O vídeo precisa funcionar também sem som.
- Deixar pelo menos 1,5 s depois da pergunta final.
- Se alguma fala sair como REVISAR, reescrever e rodar de novo, no máximo 2 vezes. Se a ferramenta falhar, publicar sem narração, gravar `nao` no historico.csv e avisar no resumo.
- Não usar outra voz nem imitar a voz de pessoa real sem o dono pedir.
