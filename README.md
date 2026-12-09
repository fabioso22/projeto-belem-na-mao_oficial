# BelémNaMão

Apresentação de palco com 19 cenas em HTML, CSS e JavaScript. No Windows, abra `iniciar-apresentacao.bat` ou dê duplo clique em `index.html`. Ao copiar o material, mantenha as pastas `assets`, `css`, `js` e `Prints`, além dos dois prints PNG que ficam ao lado do HTML. A pasta `Referências` guarda os vídeos usados durante o desenvolvimento e é opcional para a projeção.

## Abertura 2.0

**Começar apresentação** abre a cena de Mosqueiro. As barras se abrem e permanecem como letterbox até a transição seguinte. A entrada começa ao acessar o slide e o avanço para **Da Terra ao Pará** é manual. A cena completa serve de base para as seis camadas fornecidas em `assets/images/mosqueiro/`. A fonte Plus Jakarta Sans e sua licença ficam em `assets/fonts/`. Ajuste o movimento em `js/mosqueiro.js` e o contraste em `css/mosqueiro.css`. Com movimento reduzido, a cena aparece estática.

## Da Terra ao Pará

Depois da Abertura 2.0 e antes do contexto existente, avance manualmente pelos seis estados da cena **Da Terra ao Pará**. A seta esquerda percorre a sequência em sentido inverso. O próximo avanço depois do gráfico abre as três projeções de 2026. As notas acompanham cada etapa.

- Globo mundial: [Natural Earth, Admin 0, 1:110m](https://www.naturalearthdata.com/downloads/110m-cultural-vectors/110m-admin-0-countries/), [domínio público](https://www.naturalearthdata.com/about/terms-of-use/).
- Divisões estaduais e Pará: [API de Malhas do IBGE](https://servicodados.ibge.gov.br/api/docs/malhas?versao=3), Brasil com recorte por UF e qualidade mínima. Atribuição ao IBGE. Os GeoJSON de origem e o derivado JavaScript estão em `assets/maps/`.
- Dados da nova sequência: trecho da Setur-PA em parceria com o Dieese fornecido no briefing. O comparativo usa 2024 aproximado e o crescimento oficial de 30,6%. O donut usa os totais absolutos de 2025. Os percentuais regionais de origem dos turistas nacionais no Pará em 2025 estão pendentes. O mapa usa as malhas do IBGE e preserva os cinco campos `percent:null` em `js/journey-map.js`. Pesquisas de perfil do Círio e estatísticas de turismo nacional não cobrem esse universo.

O globo e as extrusões usam Three.js local. O donut usa Chart.js local e é independente de WebGL. O fallback SVG preserva a leitura geográfica, com profundidade e movimento mais simples. O brilho é seletivo, com halo atmosférico, emissão dos materiais e marcador luminoso. A taxa de quadros depende do hardware e a resolução se adapta ao desempenho.

## Controles

| Ação | Controles |
| --- | --- |
| Avançar uma revelação ou cena | →, ↓, Espaço, Page Down ou botão de avanço |
| Voltar uma revelação ou cena | ←, ↑, Page Up ou botão de retorno |
| Abrir um detalhe | Clique ou Enter em um cartão |
| Trocar a captura em uma demonstração | Clique no nome da captura ou selecione com Tab e pressione Enter |
| Retornar à grade | Botão Funcionalidades no detalhe ou seta esquerda na primeira etapa de um detalhe aberto por cartão |
| Ir direto a uma cena | Visão geral ou O |
| Alternar tela cheia | F ou Tela cheia. Use Esc para sair |
| Abrir notas sincronizadas | N ou Notas |
| Voltar à primeira cena | Botão BelémNaMão |

Use Tab para navegar entre controles. Espaço ativa o controle que estiver em foco. Controles remotos que emulam Page Up e Page Down seguem a mesma ordem. Para apresentar com dois monitores, abra as notas e mova a janela para o monitor do apresentador. Os botões e as teclas de avanço da janela de notas controlam a projeção.

## Narrativa e fontes

| Cenas | Conteúdo |
| --- | --- |
| 1–2 | Abertura original e Mosqueiro com letterbox |
| 3 | Globo, regiões do Brasil, Pará, 2024, 2025 e donut |
| 4–5 | Projeções de 2026 e indicadores de 2025 na origem da ideia |
| 6–8 | Problema, solução móvel conceitual e maquete 3D |
| 9–15 | Explore, demonstrações e DataInsight |
| 16–19 | Arquitetura, introdução, retratos e equipe completa |

- **Mercado de 2025.** 1.574.766 turistas, R$ 1,143 bilhão de gasto presumido e 76.584 vínculos formais em dezembro, segundo levantamento do Observatório do Turismo do Pará/Setur e Dieese, em parceria com a Seaster. O recorte de emprego inclui 46 classes de atividades do turismo. [Agência Pará](https://agenciapara.com.br/noticia/79260/em-alta-turismo-do-para-estima-alcancar-804-mil-postos-abertos-em-2026).
- **Projeções de 2026.** 80.413 vínculos e R$ 1,182 bilhão estimado constam na matéria oficial. A estimativa de 1.630.958 turistas, exibida como 1,63 milhão, consta na cobertura do mesmo estudo. A matéria oficial tem data editorial de 24/08/2026 e registra veiculação em 05/10/2026. [Agência Pará](https://agenciapara.com.br/noticia/79260/em-alta-turismo-do-para-estima-alcancar-804-mil-postos-abertos-em-2026) · [Cobertura do levantamento](https://www.oliberal.com/economia/turismo-movimenta-r-1-1-bilh-o-e-gera-5-6-mil-empregos-formais-no-para-em-2025-aponta-dieese-1.1159563).

## Recursos e conferências

### Revisão visual 5.0

- **Regiões brasileiras.** A visualização usa a malha de UFs do IBGE. Os percentuais pendentes seriam a variação de 2024 para 2025 no número de visitantes nacionais que viajaram ao Pará, segmentada pela região brasileira de origem. A pesquisa do Círio e a série de chegadas internacionais têm recortes diferentes. Os cinco campos `percent:null` aguardam uma série comparável. [Pesquisa de perfil do Círio](https://agenciapara.com.br/noticia/71447/pesquisa-da-setur-busca-perfil-e-motivacao-de-turistas-e-romeiros-no-cirio-de-nazare) · [Briefing do Pará da Embratur](https://embratur.com.br/wp-content/uploads/2026/03/Briefing-Para-2025.pdf).
- **Oportunidade.** O mapa usa a mesma malha do IBGE. Os cartões de 2025 são fluxo observado e gasto presumido. Os vínculos de dezembro de 2026 são projeção. [Agência Pará / Setur](https://agenciapara.com.br/noticia/79260/em-alta-turismo-do-para-estima-alcancar-804-mil-postos-abertos-em-2026).
- **Marcas e interface.** Os SVGs em `assets/icons/brands` são do [Simple Icons](https://github.com/simple-icons/simple-icons), com licença no mesmo diretório. Os pictogramas de categorias e das tecnologias sem marca externa são vetores do projeto. As fotografias de Ver-o-Peso e Estação das Docas são recortes da captura fornecida do catálogo. A tela móvel foi construída em HTML/CSS sobre a imagem existente do celular.
- **Cidade.** A maquete procedural usa como referências os três galpões e guindastes da [Estação das Docas](https://estacaodasdocas.com/), as quatro torres do [Mercado de Ferro](https://sicg.iphan.gov.br/sicg/bem/visualizar/780), as muralhas e a artilharia do [Forte do Presépio](https://ler.letras.up.pt/uploads/ficheiros/20597.SLBCH%202024_.pdf#page=65) e o farol metálico do [Mangal das Garças](https://mangaldasgarcas.com.br/). As posições são ilustrativas. As etiquetas do modo 3D seguem a projeção dos marcadores.
- **Retratos.** A cena de quatro colunas usa as fotos fornecidas, enquadradas por CSS. O título se despede para os impactos sequenciais. O avanço para a foto de corpo inteiro continua manual. Com movimento reduzido, os quatro retratos ficam disponíveis juntos.
- **Backup.** `belem-na-mao-backup-antes-da-revisao-5.zip` está ao lado da pasta da apresentação.

- **Equipe.** As oito imagens fornecidas em `assets/images/equipe/` foram preservadas. A cena final usa os recortes de corpo inteiro com aurora e flutuação discreta.
- **Produto.** O turista e a mão segurando o telefone foram gerados no ImageGen e ficam em `assets/images/narrativa/`. São ilustrações. A interface móvel é conceitual e renderizada em HTML sobre o telefone. Plataformas são citadas como exemplos de consulta.
- **Cidade.** A maquete procedural de Three.js representa quatro atrações em posições ilustrativas. O diorama existente é o fallback quando WebGL não está disponível. A versão navegável do Tour 3D no aplicativo é demonstrada na sua cena original.
- **Arquitetura.** PDF, TXT e capturas documentam Python 3, CustomTkinter, Pillow, MySQL, Pandas, Matplotlib, MapLibre GL e WebGL. O código-fonte do aplicativo desktop não está no workspace. Three.js, GSAP e Chart.js são usados na apresentação.
- **Exclusões.** Perspectiva para 2026, impacto econômico, visão móvel separada, evolução futura, Da descoberta ao roteiro e encerramento antigo. A equipe completa é a última cena. O backup é `belem-na-mao-backup-antes-da-revisao.zip`.

## Edição

- Edite títulos, textos e notas em `js/content.js`. A lista `slides` determina a ordem e a lista `features` determina os cartões. Preserve IDs de cenas únicos e mantenha cada destino `data-go` associado a um ID. Use `steps` e `data-step` para adicionar revelações numeradas.
- Os ícones ficam em `assets/icons/3d/` e são selecionados pelo nome em `icon()`. Edite a sequência de capturas em `captures`. A função `capturePath` resolve os caminhos dos arquivos.
- Altere paleta, tipografia, espaçamentos, tempos de revelação e curvas no início de `css/main.css`. As animações de abertura ficam nos blocos `@keyframes`. A transição entre cenas e a interpolação de posição e escala do ícone ficam na função `move`, em `js/main.js`.

## Execução e limitações

A identidade Cinematic 3D Glass é o padrão das 19 cenas. A abertura está em `js/opening.js` e `css/opening.css`. Materiais, tipografia e controles estão em `css/design-system.css`. A versão anterior à nova sequência está em `belem-na-mao-backup-antes-da-sequencia.zip`, ao lado da pasta da apresentação.

A aurora da abertura é desenhada em WebGL. Ajuste cores, posição, quantidade de faixas, velocidade, intensidade, amplitude e difusão no objeto `settings` em `js/aurora.js`. Sem WebGL, a abertura usa faixas difusas em CSS. Com movimento reduzido, o efeito permanece estático. O backup imediatamente anterior a esta mudança está em `belem-na-mao-backup-antes-da-aurora.zip`, ao lado da pasta.

Os ícones pré-renderizados e o diorama conceitual do Ver-o-Peso foram gerados com ImageGen. Veja as dimensões e usos em `assets/asset-manifest.json` e os prompts em `assets/asset-prompts.md`. A fonte local é Manrope e sua licença acompanha o arquivo. As capturas continuam sendo da aplicação real. O destaque do Tour 3D aponta para o controle do aplicativo. Um modelo WebGL adicional duplicaria essa função e acrescentaria carga à projeção.

### Fundos cinematográficos

A cena **Explore as funcionalidades** usa `assets/videos/estacao-das-docas-loop.mp4` por padrão. Essa versão local do vídeo fornecido tem uma dissolvência curta na emenda. O original está na pasta `videos`. Para usar Mosqueiro nessa cena no futuro, troque `background:'docas'` por `background:'mosqueiro'` em `js/content.js` após configurar o arquivo abaixo.

Coloque o vídeo de Mosqueiro em `assets/videos/mosqueiro-loop.mp4` e altere `enabled:false` para `enabled:true` na entrada `mosqueiro` de `js/cinematic.js`. Enquanto aguarda o arquivo, mantenha a opção desativada para que o navegador use o fundo azul original sem tentar carregar o MP4. O fundo original também aparece se o vídeo não puder ser reproduzido ou se o navegador indicar movimento ou consumo de dados reduzido. Para adicionar outros fundos, registre o arquivo local em `media` e atribua a chave à propriedade `background` da cena em `js/content.js`. Uma entrada também pode incluir uma imagem de fallback em `image`.

O GSAP está incluído em `assets/vendor`. A reprodução fica muda, em loop, e pausa ao fim da saída do slide ou quando a aba perde visibilidade. Para projeção, prefira um MP4 H.264 em 16:9, sem áudio, com início e fim visualmente próximos. Teste o laço final no computador da apresentação.

A abertura aproxima a ilustração em um movimento de câmera. As mudanças de capítulo combinam zoom curto e uma passagem de luz. As capturas entram com perspectiva, e os botões de seleção revelam cada print com uma máscara lateral. Na segunda etapa do Tour 3D, um contorno destaca o botão no print de Meu Roteiro. Essas animações se inspiram nas referências locais e são executadas pelo navegador.

A implementação usa CSS, SVG e Web Animations API nativos. As fontes de sistema ficam disponíveis offline e dispensam arquivos de terceiros. O palco 16:9 é escalado proporcionalmente e recebe margens em telas de outras proporções. Telas de celular na vertical terão área útil menor. A preferência do sistema por movimento reduzido desativa as animações.

As demonstrações exibem capturas estáticas do aplicativo. Tela cheia e janela de notas dependem das permissões do navegador. Se o navegador bloquear tela cheia, use F11. Para a janela de notas, permita pop-ups e acione Notas novamente.

