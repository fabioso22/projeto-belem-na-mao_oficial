# Design System — BelémNaMão

Este documento define os tokens visuais, tipografia, espaçamentos, tratamento fotográfico e padrões de componentes do aplicativo desktop **BelémNaMão** (`CustomTkinter` + `Pillow`), tomando a tela inicial (**Home Cinema / Glassmorphism**) como referência única de estilo.

---

## 1. Identidade Visual e Atmosfera

- **Conceito:** *Dark Cinema / Belém* — profundidade noturna em azul-marinho/petróleo com brilho ambiente sutil (laranja quente no topo e ciano fluvial na base), superfícies em vidro fosco escuro e fotografias cinematográficas em 16:9.
- **Modo padrão:** Escuro (`dark`), com suporte completo e reativo ao Modo Claro (`light`).

---

## 2. Tokens de Cores (`views/theme.py`)

| Token | Modo Claro (`light`) | Modo Escuro (`dark`) | Uso Principal |
| :--- | :--- | :--- | :--- |
| `BG` | `#F8FAFC` | `#0e1321` | Fundo fallback da janela e áreas externas |
| `NAV_BG` | `#FFFFFF` | `#0b101d` | Barra de navegação superior e rodapé |
| `CARD_GLASS` / `PANEL` | `#FFFFFF` | `#161b2a` | Cards principais, barras de busca/filtro e containers |
| `CARD_GLASS_HOVER` | `#F8FAFC` | `#1d2438` | Estado hover dos cards e botões secundários |
| `PANEL_SUBTLE` | `#F1F5F9` | `#131a2c` | Trilhas internas, barras de progresso e sub-cards |
| `LINE` | `#E2E8F0` | `#263044` | Bordas de cards e inputs (`1px`) |
| `LINE_LIGHT` | `#EEF2F6` | `#1e293b` | Divisórias ultrafinas (navbar, faixa de status, rodapé) |
| `ACCENT_ORANGE` / `PRIMARY_BTN` | `#ff5c38` | `#ff5c38` | CTAs principais, aba/idioma ativo e destaque de hover |
| `ACCENT_ORANGE_HOVER` | `#e04824` | `#e04824` | Hover dos botões primários |
| `ACCENT_ORANGE_SOFT` | `#EA580C` | `#ff784e` | Títulos em dois tons, eyebrows e texto de destaque |
| `PRIMARY_SOFT` | `#FFF1EE` | `#24191e` | Fundo translúcido quente de badges/eyebrows e aba ativa |
| `ACCENT_CYAN` / `TEXT_BRAND` | `#0284C7` | `#38bdf8` | Telemetria (clima), subtítulo da marca e links |
| `AMBER` | `#F59E0B` | `#F59E0B` | Maré, avaliações (`★`) e 1º lugar do pódio |
| `TERTIARY_CONTAINER` | `#065F46` | `#065F46` | Estado positivo (`✓ No Roteiro`, progresso completo) |
| `ERROR` | `#EF4444` | `#EF4444` | Ações destrutivas (`Limpar`, remover parada) |
| `TAG_BG` / `TAG_BORDER` / `TAG_TEXT` | `#F1F5F9` / `#E2E8F0` / `#0369A1` | `#0e1321` / `#263044` / `#38bdf8` | Chips de categoria, horário e tags |

### Fundo em Degradê (`obter_fundo_degrade_inicio`)
- **Dark Mode:** Transição vertical noturna (`#060b14` nas bordas → `#0c1728` azul-petróleo profundo no centro) com dois pontos de luz radiais suaves (âmbar/laranja `#ff5c38` no topo atrás do Hero e ciano/petróleo `#0ea5e9` na região inferior).
- **Light Mode:** Gradiente suave `#F8FAFC` → `#EFF6FF` com tintura sutil quente no topo e azul-céu na base.

---

## 3. Tipografia (`Plus Jakarta Sans` + `Inter`)

- **Arquivos locais:** `belem_na_mao_mvp/assets/fonts/` (pesos `Regular 400`, `Medium 500`, `SemiBold 600` e `Bold 700` baixados do Google Fonts).
- **Registro no CustomTkinter:** executada automaticamente via `ctk.FontManager.load_font()` na função `registrar_fontes()` em `views/theme.py` (chamada em `main.py` e `BelemNaMaoApp.__init__`).
- **Regra de uso:**
  - `Plus Jakarta Sans` (`fonte_titulo()` / `FONT_TITULO`): marca `BelémNaMão`, títulos Hero, títulos de páginas e títulos de cards.
  - `Inter` (`fonte()` / `FONT_CORPO`): textos corridos, descrições, botões, horários, filtros, menus e chips/tags.

| Nível | Família & Tamanho / Peso | Cor (`light` / `dark`) | Onde usar |
| :--- | :--- | :--- | :--- |
| **Hero Title** | `Plus Jakarta Sans` `26px` Bold | `#0F172A` / `#FFFFFF` + `ACCENT_ORANGE_SOFT` | Título principal da Home (`Descubra Belém do seu jeito`) |
| **Page Title** | `Plus Jakarta Sans` `28px` Bold | `TEXT_TITLE` | Títulos de seção (`Explorar Belém`, `Meu Roteiro`, `Mais Visitados`) |
| **Section Heading** | `Plus Jakarta Sans` `17px`–`20px` Bold | `TEXT_TITLE` | Subtítulos estruturais (`O que você quer fazer?`, `Top 3`) |
| **Card Title** | `Plus Jakarta Sans` `16px`–`22px` Bold | `TEXT_TITLE` / `#FFFFFF` | Títulos de cards Cinema, catálogo e paradas da timeline |
| **Body / Subtitle** | `Inter` `12px`–`13px` Regular/Medium | `TEXT_MUTED` (`#475569` / `#CBD5E1`) | Descrições curtas, botões e textos auxiliares |
| **Eyebrow / Pill / Chip** | `Inter` `10px`–`11px` SemiBold/Bold | `ACCENT_ORANGE_SOFT` / `TAG_TEXT` | Badges de seção, horários e chips de categoria |

---

## 4. Espaçamentos, Bordas e Raios

- **Cantos arredondados (`corner_radius`):**
  - `20px`: Cards Cinema 3×2 da tela inicial (`CARD_CINEMA_RAIO`).
  - `16px`: Cards de conteúdo (`Explorar`, `Detalhes`, paradas e cards de `Meu Roteiro`, pódio de `Mais Visitados`).
  - `14px`: Barras de busca/filtros, KPIs horizontais compactos, card de pausa de almoço e toasts.
  - `10px`–`12px`: Botões de ação, chips/tags pill, thumbnails menores e badge de marca.
- **Bordas:** `border_width=1` em `LINE` (`#263044` no escuro); no hover de cards interativos, transiciona para `ACCENT_ORANGE` (`#ff5c38`).
- **Padding interno padrão:** `14px–18px` horizontal e `12px–16px` vertical (evitar caixas altas com área vazia no meio).

---

## 5. Tratamento Fotográfico Cinematográfico (`obter_imagem_processada`)

- **Enquadramento:** Recorte centralizado na proporção exata do slot (`16:9` nos cards principais e `1.58:1` nas miniaturas da timeline) com reamostragem `Image.Resampling.LANCZOS`.
- **Gradação sutil (`cinematico=True`):** Realce leve de contraste (`1.07×`) e saturação (`1.06×`) para uniformizar iluminação dourada/noturna entre todas as atrações.
- **Overlay na base (`gradiente_base=True`):** Degradê escuro suave aplicado nos 45% inferiores da imagem (`#161b2a` até ~88% de opacidade) para transição orgânica com o corpo escuro do card e leitura perfeita de textos sobrepostos.

---

## 6. Padrão de Componentes e Telas

1. **Header em Camada Única (`_criar_topo_navbar`, `60px`):** Logo `BelémNaMão` em destaque (`22px` Bold) com emblema em degradê laranja à esquerda; menu central (`Início`, `Explorar`, `Meu Roteiro`, `Mais Visitados`); busca rápida arredondada (`corner_radius=17`), botão de tema, saudação e `Sair` à direita.
2. **Botões em Degradê (`_desenhar_retangulo_degrade`, `obter_pil_botao_acao`, `obter_ctk_botao_degrade`):** Todos os botões usam preenchimento linear em degradê com reflexo especular superior sutil:
   - `primary`: `#ff7e47` → `#e63e1f`
   - `success`: `#10b981` → `#047857`
   - `glass`: `rgba(42, 58, 92, 215)` → `rgba(17, 25, 43, 205)` (escuro) / `#ffffff` → `#e8eff9` (claro)
   - `danger`: `rgba(82, 24, 42, 220)` → `rgba(36, 14, 26, 210)`
3. **Footer (`_criar_rodape_idiomas`, `40px`):** Assinatura discreta à esquerda e seletor de idiomas (`PT-BR`, `EN`, `ES`) à direita com botão ativo em degradê laranja.
4. **Home (`mostrar_inicio`):** Canvas com degradê radial, Hero compacto sem badges/subtítulos redundantes e grade `3×2` responsiva com cards Cinema full-bleed dinâmicos.
5. **Meu Roteiro (`mostrar_roteiro`):**
   - Proporção **68% Timeline / 32% Barra Lateral**.
   - KPIs horizontais compactos (`corner_radius=14`) com ícone à esquerda e métrica ao lado.
   - Cards de parada com foto ampla (`196×124`, `gradiente_base=True`), título + badge de horário + botões compactos (`Ver Guia` e `✕`) alinhados no topo direito, seguidos de localização e descrição sem espaços mortos.
   - Conectores compactos em pílula integrados à linha vertical e pausa de almoço enxuta em tom âmbar.
   - Coluna direita proporcional com capa da rota (`320×136`, `gradiente_base=True`) e CTA do Google Maps centralizado (`width=215`, degradê laranja).
6. **Explorar, Mais Visitados e Detalhes:** Mesma superfície `CARD_GLASS`, tags `corner_radius=10`, banners com `gradiente_base=True`, espaçamento amplo abaixo do título `Explorar Belém` e fundo em degradê contínuo em todas as páginas roláveis.
