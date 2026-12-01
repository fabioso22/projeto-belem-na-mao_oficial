-- ==============================================================================
-- BELÉMNAMÃO — SCRIPT SQL COMPLETO (SCHEMA + DADOS INICIAIS)
-- Execute este único arquivo no MySQL Workbench ou via CLI para recriar o banco.
-- ==============================================================================

CREATE DATABASE IF NOT EXISTS `belem_na_mao`
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;

USE `belem_na_mao`;
SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

DROP TABLE IF EXISTS `visitas_mensais`;
DROP TABLE IF EXISTS `avaliacoes`;
DROP TABLE IF EXISTS `roteiro_itens`;
DROP TABLE IF EXISTS `local_tags`;
DROP TABLE IF EXISTS `local_categorias`;
DROP TABLE IF EXISTS `categorias`;
DROP TABLE IF EXISTS `locais`;
DROP TABLE IF EXISTS `usuarios`;

SET FOREIGN_KEY_CHECKS = 1;

-- 1. Usuários
CREATE TABLE `usuarios` (
    `id` INT NOT NULL AUTO_INCREMENT,
    `nome` VARCHAR(150) NOT NULL,
    `usuario` VARCHAR(80) NOT NULL,
    `email` VARCHAR(150) DEFAULT NULL,
    `senha_hash` VARCHAR(128) NOT NULL,
    `salt` VARCHAR(64) NOT NULL,
    `criado_em` DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_usuarios_usuario` (`usuario`),
    UNIQUE KEY `uk_usuarios_email` (`email`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. Categorias
CREATE TABLE `categorias` (
    `id` INT NOT NULL AUTO_INCREMENT,
    `nome` VARCHAR(100) NOT NULL,
    `emoji` VARCHAR(16) DEFAULT NULL,
    `cor` VARCHAR(20) DEFAULT NULL,
    `descricao` VARCHAR(255) DEFAULT NULL,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_categorias_nome` (`nome`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. Locais turísticos e gastronômicos
CREATE TABLE `locais` (
    `id` VARCHAR(100) NOT NULL,
    `nome` VARCHAR(200) NOT NULL,
    `bairro` VARCHAR(120) NOT NULL,
    `preco` TINYINT NOT NULL,
    `descricao` TEXT,
    `por_que_visitar` TEXT,
    `duracao` VARCHAR(80) DEFAULT NULL,
    `endereco` VARCHAR(255) DEFAULT NULL,
    `imagem` VARCHAR(255) DEFAULT NULL,
    `criado_em` DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    KEY `idx_locais_bairro` (`bairro`),
    KEY `idx_locais_preco` (`preco`),
    CONSTRAINT `chk_locais_preco` CHECK (`preco` BETWEEN 1 AND 3)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. Relação N:N Locais <-> Categorias
CREATE TABLE `local_categorias` (
    `local_id` VARCHAR(100) NOT NULL,
    `categoria` VARCHAR(100) NOT NULL,
    PRIMARY KEY (`local_id`, `categoria`),
    KEY `idx_local_categorias` (`categoria`),
    CONSTRAINT `fk_lc_local` FOREIGN KEY (`local_id`) REFERENCES `locais` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 5. Tags de busca
CREATE TABLE `local_tags` (
    `local_id` VARCHAR(100) NOT NULL,
    `tag` VARCHAR(100) NOT NULL,
    PRIMARY KEY (`local_id`, `tag`),
    KEY `idx_local_tags` (`tag`),
    CONSTRAINT `fk_lt_local` FOREIGN KEY (`local_id`) REFERENCES `locais` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 6. Favoritos / Itens do Roteiro por usuário
CREATE TABLE `roteiro_itens` (
    `id` INT NOT NULL AUTO_INCREMENT,
    `usuario_id` INT DEFAULT NULL,
    `local_id` VARCHAR(100) NOT NULL,
    `ordem` INT DEFAULT 0,
    `adicionado_em` DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    KEY `idx_roteiro_usuario` (`usuario_id`),
    KEY `fk_roteiro_local` (`local_id`),
    CONSTRAINT `fk_roteiro_usuario` FOREIGN KEY (`usuario_id`) REFERENCES `usuarios` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_roteiro_local` FOREIGN KEY (`local_id`) REFERENCES `locais` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 7. Avaliações de usuários
CREATE TABLE `avaliacoes` (
    `id` INT NOT NULL AUTO_INCREMENT,
    `usuario_id` INT NOT NULL,
    `local_id` VARCHAR(100) NOT NULL,
    `nota` TINYINT DEFAULT NULL,
    `comentario` TEXT,
    `criado_em` DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (`id`),
    KEY `fk_aval_usuario` (`usuario_id`),
    KEY `fk_aval_local` (`local_id`),
    CONSTRAINT `fk_aval_usuario` FOREIGN KEY (`usuario_id`) REFERENCES `usuarios` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_aval_local` FOREIGN KEY (`local_id`) REFERENCES `locais` (`id`) ON DELETE CASCADE,
    CONSTRAINT `chk_aval_nota` CHECK (`nota` BETWEEN 1 AND 5)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 8. Histórico mensal/semanal de visitas (Ranking & Painel Admin DataInsight)
CREATE TABLE `visitas_mensais` (
    `id` INT NOT NULL AUTO_INCREMENT,
    `local_id` VARCHAR(100) NOT NULL,
    `ano` SMALLINT NOT NULL,
    `mes` TINYINT NOT NULL,
    `visitas_mes` INT NOT NULL DEFAULT 0,
    `visitas_semana` INT NOT NULL DEFAULT 0,
    `avaliacoes_qtd` INT NOT NULL DEFAULT 0,
    `nota_media` DECIMAL(3,2) NOT NULL DEFAULT 4.80,
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_visitas_local_ano_mes` (`local_id`, `ano`, `mes`),
    KEY `idx_visitas_ano_mes` (`ano`, `mes`),
    CONSTRAINT `fk_visitas_local` FOREIGN KEY (`local_id`) REFERENCES `locais` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 1. Categorias
INSERT IGNORE INTO `categorias` (`id`, `nome`, `emoji`, `cor`, `descricao`) VALUES
(1, 'Gastronomia', '🍴', '#FBE9D9', 'Sabores paraenses'),
(2, 'Cultura', '🏛', '#E6E9F8', 'Arte e patrimônio'),
(3, 'História', '📜', '#F3EAD7', 'Memória da cidade'),
(4, 'Natureza', '🌿', '#DFF1E3', 'Verde e ar livre'),
(5, 'Passeio', '🧭', '#DDEEF6', 'Conheça a cidade');

-- 2. Locais Turísticos e Gastronômicos
INSERT INTO `locais` (`id`, `nome`, `bairro`, `preco`, `descricao`, `por_que_visitar`, `duracao`, `endereco`, `imagem`) VALUES
('ver-o-peso', 'Mercado Ver-o-Peso', 'Cidade Velha', 1, 'Um dos lugares mais conhecidos de Belém, com mercado, ingredientes regionais e movimento às margens da baía.', 'Para conhecer sabores, aromas e parte importante do cotidiano e da cultura paraense.', '1–2 horas', 'Belém, PA — confirme o endereço e o acesso antes da visita.', ''),
('estacao-das-docas', 'Estação das Docas', 'Campina', 3, 'Complexo turístico e gastronômico à beira da Baía do Guajará que ganha vida especial à noite, com iluminação cênica dos guindastes históricos, bares, cervejaria artesanal, restaurantes regionais e música ao vivo.', 'Destino imperdível no fim de tarde e período noturno em Belém: combine o pôr do sol na orla com jantares típicos, chopes amazônicos, sorvetes regionais e apresentações musicais noturnas no Anfiteatro.', '2–4 horas (Noite)', 'Av. Boulevard Castilhos França, s/n — Campina, Belém, PA. Aberto até 00h (Sex/Sáb até 01h).', ''),
('feliz-lusitania', 'Complexo Feliz Lusitânia', 'Cidade Velha', 2, 'Área histórica de Belém com patrimônio arquitetônico e espaços culturais.', 'Para explorar a história da cidade e conhecer construções emblemáticas.', '1–2 horas', 'Belém, PA — verifique horários dos espaços que pretende visitar.', ''),
('mangal', 'Mangal das Garças', 'Cidade Velha', 2, 'Parque urbano com áreas verdes e espaços de observação da natureza.', 'Uma pausa ao ar livre para apreciar paisagens e biodiversidade regional.', '1–2 horas', 'Belém, PA — confirme ingresso e horários antes da visita.', ''),
('teatro-da-paz', 'Theatro da Paz', 'Campina', 2, 'Teatro histórico e marco arquitetônico no centro de Belém.', 'Para conhecer um importante patrimônio cultural da cidade.', '1 hora', 'Belém, PA — confirme visitas guiadas e programação.', ''),
('praca-republica', 'Praça da República', 'Campina', 1, 'Praça central com áreas arborizadas e construções históricas no entorno.', 'Para caminhar, descansar e observar a vida urbana de Belém.', '30–60 minutos', 'Belém, PA — verifique eventos e condições locais.', ''),
('ilha-combu', 'Ilha do Combu', 'Região insular', 2, 'Destino insular próximo a Belém, conhecido por paisagens amazônicas e experiências gastronômicas.', 'Para sair do ritmo urbano e conhecer uma paisagem ligada ao ambiente amazônico.', 'Meio período', 'Acesso por transporte fluvial; confirme embarque, custos e condições antes de ir.', ''),
('basilica-nazare', 'Basílica de Nazaré', 'Nazaré', 1, 'Importante templo religioso e referência cultural da cidade.', 'Para conhecer sua arquitetura e a relevância cultural de Nazaré em Belém.', '30–60 minutos', 'Belém, PA — respeite os horários de celebração e visitação.', ''),
('bistro-guajara-noturno', 'Bistrô do Guajará', 'Umarizal', 3, 'Restaurante regional contemporâneo no coração do Umarizal, especializado em jantares amazônicos noturnos com filhote na brasa, pato no tucupi, drinques de jambu e música paraense ao vivo.', 'Ideal para aproveitar a vida noturna gastronômica de Belém com alta culinária paraense, ambiente climatizado e carta autoral de coquetéis amazônicos.', '2–3 horas (Noturno)', 'Av. Visconde de Souza Franco (Doca), Umarizal — Belém, PA. Funcionamento noturno: 18h30 às 00h30.', '')
ON DUPLICATE KEY UPDATE nome=VALUES(nome), bairro=VALUES(bairro), preco=VALUES(preco), descricao=VALUES(descricao), por_que_visitar=VALUES(por_que_visitar), duracao=VALUES(duracao), endereco=VALUES(endereco);

-- 3. Categorias por Local
INSERT IGNORE INTO `local_categorias` (`local_id`, `categoria`) VALUES
('ver-o-peso', 'Gastronomia'),
('ver-o-peso', 'Cultura'),
('estacao-das-docas', 'Gastronomia'),
('estacao-das-docas', 'Passeio'),
('feliz-lusitania', 'Cultura'),
('feliz-lusitania', 'História'),
('mangal', 'Natureza'),
('mangal', 'Passeio'),
('teatro-da-paz', 'Cultura'),
('teatro-da-paz', 'História'),
('praca-republica', 'Passeio'),
('praca-republica', 'Natureza'),
('ilha-combu', 'Natureza'),
('ilha-combu', 'Gastronomia'),
('ilha-combu', 'Passeio'),
('basilica-nazare', 'Cultura'),
('basilica-nazare', 'História'),
('bistro-guajara-noturno', 'Gastronomia'),
('bistro-guajara-noturno', 'Passeio');

-- 4. Tags por Local
INSERT IGNORE INTO `local_tags` (`local_id`, `tag`) VALUES
('ver-o-peso', 'comida típica'),
('ver-o-peso', 'mercado'),
('ver-o-peso', 'cultura'),
('estacao-das-docas', 'orla'),
('estacao-das-docas', 'restaurantes'),
('estacao-das-docas', 'passeio'),
('estacao-das-docas', 'noturno'),
('estacao-das-docas', 'vida noturna'),
('estacao-das-docas', 'música ao vivo'),
('estacao-das-docas', 'bares'),
('feliz-lusitania', 'história'),
('feliz-lusitania', 'arquitetura'),
('feliz-lusitania', 'museu'),
('mangal', 'parque'),
('mangal', 'natureza'),
('mangal', 'família'),
('teatro-da-paz', 'teatro'),
('teatro-da-paz', 'arquitetura'),
('teatro-da-paz', 'história'),
('praca-republica', 'praça'),
('praca-republica', 'caminhada'),
('praca-republica', 'centro'),
('ilha-combu', 'ilha'),
('ilha-combu', 'amazônia'),
('ilha-combu', 'chocolate'),
('ilha-combu', 'comida típica'),
('basilica-nazare', 'arquitetura'),
('basilica-nazare', 'religião'),
('basilica-nazare', 'cultura'),
('bistro-guajara-noturno', 'noturno'),
('bistro-guajara-noturno', 'jantar'),
('bistro-guajara-noturno', 'restaurante'),
('bistro-guajara-noturno', 'comida típica'),
('bistro-guajara-noturno', 'umarizal'),
('bistro-guajara-noturno', 'música ao vivo');

-- 5. Usuários padrão (turista/123456 e admin/admin123)
INSERT IGNORE INTO `usuarios` (`id`, `nome`, `usuario`, `email`, `senha_hash`, `salt`) VALUES
(1, 'Turista Belém', 'turista', 'turista@belem.com.br', '03928778ce10a24f549409a02a5d387c0d9802ad0da30122b28ae569401cec24', 'dec1fcfe9d4bf4b89c878a5d1d4dfde2'),
(2, 'Administrador', 'admin', 'admin@belem.com.br', 'a6d9b3bbeeea48045e021a9ef3e57777a821d8973596e1f0f29834df6cde9026', '3b5768e5b5d28700cdb1549808f6f475');

-- 6. Roteiro inicial do turista
INSERT IGNORE INTO `roteiro_itens` (`id`, `usuario_id`, `local_id`, `ordem`) VALUES
(1, 1, 'ver-o-peso', 1),
(2, 1, 'estacao-das-docas', 2),
(3, 1, 'bistro-guajara-noturno', 3);

-- 7. Avaliações iniciais
INSERT IGNORE INTO `avaliacoes` (`id`, `usuario_id`, `local_id`, `nota`, `comentario`) VALUES
(1, 1, 'ver-o-peso', 5, 'Experiência autêntica da gastronomia paraense!'),
(2, 1, 'estacao-das-docas', 5, 'Incrível à noite com música ao vivo e brisa da baía.'),
(3, 1, 'bistro-guajara-noturno', 5, 'Excelente jantar regional no Umarizal.');

-- 8. Histórico de Visitas Mensais (216 registros: 9 locais x 12 meses x 2 anos)
INSERT IGNORE INTO `visitas_mensais` (`local_id`, `ano`, `mes`, `visitas_mes`, `visitas_semana`, `avaliacoes_qtd`, `nota_media`) VALUES
('ver-o-peso', 2025, 1, 1521, 388, 218, 4.80),
('ver-o-peso', 2025, 2, 1394, 376, 193, 4.82),
('ver-o-peso', 2025, 3, 1240, 353, 185, 4.84),
('ver-o-peso', 2025, 4, 1258, 302, 181, 4.86),
('ver-o-peso', 2025, 5, 1440, 367, 200, 4.78),
('ver-o-peso', 2025, 6, 1479, 399, 220, 4.80),
('ver-o-peso', 2025, 7, 2583, 736, 371, 4.82),
('ver-o-peso', 2025, 8, 1637, 393, 227, 4.84),
('ver-o-peso', 2025, 9, 1437, 366, 214, 4.86),
('ver-o-peso', 2025, 10, 3156, 852, 453, 4.78),
('ver-o-peso', 2025, 11, 1728, 492, 239, 4.80),
('ver-o-peso', 2025, 12, 2228, 535, 332, 4.82),
('estacao-das-docas', 2025, 1, 1524, 411, 265, 4.91),
('estacao-das-docas', 2025, 2, 1398, 398, 235, 4.93),
('estacao-das-docas', 2025, 3, 1386, 333, 224, 4.95),
('estacao-das-docas', 2025, 4, 1260, 321, 219, 4.87),
('estacao-das-docas', 2025, 5, 1444, 390, 242, 4.89),
('estacao-das-docas', 2025, 6, 1653, 471, 268, 4.91),
('estacao-das-docas', 2025, 7, 2790, 670, 486, 4.93),
('estacao-das-docas', 2025, 8, 1642, 419, 275, 4.95),
('estacao-das-docas', 2025, 9, 1606, 434, 260, 4.87),
('estacao-das-docas', 2025, 10, 2784, 793, 484, 4.89),
('estacao-das-docas', 2025, 11, 1733, 416, 291, 4.91),
('estacao-das-docas', 2025, 12, 3123, 796, 506, 4.93),
('bistro-guajara-noturno', 2025, 1, 1155, 329, 172, 4.95),
('bistro-guajara-noturno', 2025, 2, 952, 228, 152, 4.97),
('bistro-guajara-noturno', 2025, 3, 944, 241, 145, 4.89),
('bistro-guajara-noturno', 2025, 4, 955, 258, 142, 4.91),
('bistro-guajara-noturno', 2025, 5, 983, 280, 157, 4.93),
('bistro-guajara-noturno', 2025, 6, 1126, 270, 173, 4.95),
('bistro-guajara-noturno', 2025, 7, 2024, 516, 301, 4.97),
('bistro-guajara-noturno', 2025, 8, 1117, 302, 178, 4.89),
('bistro-guajara-noturno', 2025, 9, 1094, 312, 168, 4.91),
('bistro-guajara-noturno', 2025, 10, 2060, 494, 306, 4.93),
('bistro-guajara-noturno', 2025, 11, 1179, 301, 188, 4.95),
('bistro-guajara-noturno', 2025, 12, 2228, 602, 343, 4.97),
('feliz-lusitania', 2025, 1, 1193, 286, 156, 4.92),
('feliz-lusitania', 2025, 2, 981, 250, 138, 4.84),
('feliz-lusitania', 2025, 3, 974, 263, 132, 4.86),
('feliz-lusitania', 2025, 4, 986, 281, 129, 4.88),
('feliz-lusitania', 2025, 5, 1013, 243, 142, 4.90),
('feliz-lusitania', 2025, 6, 1162, 296, 158, 4.92),
('feliz-lusitania', 2025, 7, 1899, 513, 248, 4.84),
('feliz-lusitania', 2025, 8, 1152, 328, 162, 4.86),
('feliz-lusitania', 2025, 9, 1129, 271, 153, 4.88),
('feliz-lusitania', 2025, 10, 2406, 614, 315, 4.90),
('feliz-lusitania', 2025, 11, 1216, 328, 171, 4.92),
('feliz-lusitania', 2025, 12, 1750, 499, 237, 4.84),
('mangal', 2025, 1, 1290, 329, 198, 4.80),
('mangal', 2025, 2, 1182, 319, 175, 4.82),
('mangal', 2025, 3, 1052, 300, 167, 4.84),
('mangal', 2025, 4, 1066, 256, 163, 4.86),
('mangal', 2025, 5, 1220, 311, 180, 4.88),
('mangal', 2025, 6, 1255, 339, 200, 4.80),
('mangal', 2025, 7, 2498, 712, 383, 4.82),
('mangal', 2025, 8, 1637, 393, 242, 4.84),
('mangal', 2025, 9, 1219, 311, 194, 4.86),
('mangal', 2025, 10, 1885, 509, 289, 4.88),
('mangal', 2025, 11, 1464, 417, 217, 4.80),
('mangal', 2025, 12, 1794, 431, 285, 4.82),
('teatro-da-paz', 2025, 1, 903, 244, 125, 4.90),
('teatro-da-paz', 2025, 2, 829, 236, 110, 4.92),
('teatro-da-paz', 2025, 3, 821, 197, 106, 4.94),
('teatro-da-paz', 2025, 4, 747, 190, 103, 4.96),
('teatro-da-paz', 2025, 5, 856, 231, 114, 4.88),
('teatro-da-paz', 2025, 6, 979, 279, 126, 4.90),
('teatro-da-paz', 2025, 7, 1199, 288, 166, 4.92),
('teatro-da-paz', 2025, 8, 973, 248, 130, 4.94),
('teatro-da-paz', 2025, 9, 951, 257, 122, 4.96),
('teatro-da-paz', 2025, 10, 1690, 482, 233, 4.88),
('teatro-da-paz', 2025, 11, 1027, 246, 137, 4.90),
('teatro-da-paz', 2025, 12, 1800, 459, 232, 4.92),
('praca-republica', 2025, 1, 752, 214, 99, 4.71),
('praca-republica', 2025, 2, 691, 166, 87, 4.73),
('praca-republica', 2025, 3, 685, 175, 84, 4.75),
('praca-republica', 2025, 4, 622, 168, 82, 4.67),
('praca-republica', 2025, 5, 713, 203, 90, 4.69),
('praca-republica', 2025, 6, 817, 196, 100, 4.71),
('praca-republica', 2025, 7, 1178, 300, 155, 4.73),
('praca-republica', 2025, 8, 811, 219, 103, 4.75),
('praca-republica', 2025, 9, 794, 226, 97, 4.67),
('praca-republica', 2025, 10, 1386, 333, 182, 4.69),
('praca-republica', 2025, 11, 856, 218, 108, 4.71),
('praca-republica', 2025, 12, 1251, 338, 153, 4.73),
('ilha-combu', 2025, 1, 1577, 378, 226, 4.88),
('ilha-combu', 2025, 2, 1047, 267, 161, 4.90),
('ilha-combu', 2025, 3, 1038, 280, 154, 4.82),
('ilha-combu', 2025, 4, 1051, 300, 150, 4.84),
('ilha-combu', 2025, 5, 1081, 259, 166, 4.86),
('ilha-combu', 2025, 6, 1239, 316, 184, 4.88),
('ilha-combu', 2025, 7, 2733, 738, 391, 4.90),
('ilha-combu', 2025, 8, 1229, 350, 189, 4.82),
('ilha-combu', 2025, 9, 1204, 289, 178, 4.84),
('ilha-combu', 2025, 10, 1858, 474, 266, 4.86),
('ilha-combu', 2025, 11, 1297, 350, 199, 4.88),
('ilha-combu', 2025, 12, 1929, 550, 286, 4.90),
('basilica-nazare', 2025, 1, 1379, 352, 239, 4.99),
('basilica-nazare', 2025, 2, 1263, 341, 212, 4.91),
('basilica-nazare', 2025, 3, 1125, 321, 202, 4.93),
('basilica-nazare', 2025, 4, 1140, 274, 198, 4.95),
('basilica-nazare', 2025, 5, 1513, 386, 253, 4.97),
('basilica-nazare', 2025, 6, 1342, 362, 242, 4.99),
('basilica-nazare', 2025, 7, 1829, 521, 317, 4.91),
('basilica-nazare', 2025, 8, 1483, 356, 248, 4.93),
('basilica-nazare', 2025, 9, 1304, 333, 235, 4.95),
('basilica-nazare', 2025, 10, 3869, 1045, 671, 4.97),
('basilica-nazare', 2025, 11, 1565, 446, 262, 4.99),
('basilica-nazare', 2025, 12, 2056, 493, 370, 4.91),
('ver-o-peso', 2026, 1, 1709, 436, 242, 4.80),
('ver-o-peso', 2026, 2, 1566, 423, 214, 4.82),
('ver-o-peso', 2026, 3, 1394, 397, 205, 4.84),
('ver-o-peso', 2026, 4, 1413, 339, 200, 4.86),
('ver-o-peso', 2026, 5, 1617, 412, 221, 4.78),
('ver-o-peso', 2026, 6, 1663, 449, 245, 4.80),
('ver-o-peso', 2026, 7, 2902, 827, 412, 4.82),
('ver-o-peso', 2026, 8, 1838, 441, 252, 4.84),
('ver-o-peso', 2026, 9, 1615, 412, 238, 4.86),
('ver-o-peso', 2026, 10, 3546, 957, 503, 4.78),
('ver-o-peso', 2026, 11, 1940, 553, 266, 4.80),
('ver-o-peso', 2026, 12, 2504, 601, 369, 4.82),
('estacao-das-docas', 2026, 1, 1713, 463, 294, 4.91),
('estacao-das-docas', 2026, 2, 1571, 448, 260, 4.93),
('estacao-das-docas', 2026, 3, 1556, 373, 249, 4.95),
('estacao-das-docas', 2026, 4, 1416, 361, 243, 4.87),
('estacao-das-docas', 2026, 5, 1622, 438, 269, 4.89),
('estacao-das-docas', 2026, 6, 1857, 529, 297, 4.91),
('estacao-das-docas', 2026, 7, 3136, 753, 539, 4.93),
('estacao-das-docas', 2026, 8, 1844, 470, 306, 4.95),
('estacao-das-docas', 2026, 9, 1804, 487, 289, 4.87),
('estacao-das-docas', 2026, 10, 3129, 892, 538, 4.89),
('estacao-das-docas', 2026, 11, 1946, 467, 323, 4.91),
('estacao-das-docas', 2026, 12, 3507, 894, 561, 4.93),
('bistro-guajara-noturno', 2026, 1, 1165, 332, 190, 4.95),
('bistro-guajara-noturno', 2026, 2, 1069, 257, 168, 4.97),
('bistro-guajara-noturno', 2026, 3, 1060, 270, 161, 4.89),
('bistro-guajara-noturno', 2026, 4, 963, 260, 158, 4.91),
('bistro-guajara-noturno', 2026, 5, 1104, 315, 174, 4.93),
('bistro-guajara-noturno', 2026, 6, 1265, 304, 192, 4.95),
('bistro-guajara-noturno', 2026, 7, 2040, 520, 334, 4.97),
('bistro-guajara-noturno', 2026, 8, 1255, 339, 198, 4.89),
('bistro-guajara-noturno', 2026, 9, 1229, 350, 187, 4.91),
('bistro-guajara-noturno', 2026, 10, 2077, 498, 340, 4.93),
('bistro-guajara-noturno', 2026, 11, 1325, 338, 209, 4.95),
('bistro-guajara-noturno', 2026, 12, 2502, 676, 380, 4.97),
('feliz-lusitania', 2026, 1, 1339, 321, 173, 4.92),
('feliz-lusitania', 2026, 2, 1103, 281, 153, 4.84),
('feliz-lusitania', 2026, 3, 1094, 295, 147, 4.86),
('feliz-lusitania', 2026, 4, 1108, 316, 143, 4.88),
('feliz-lusitania', 2026, 5, 1139, 273, 158, 4.90),
('feliz-lusitania', 2026, 6, 1305, 333, 175, 4.92),
('feliz-lusitania', 2026, 7, 2133, 576, 276, 4.84),
('feliz-lusitania', 2026, 8, 1294, 369, 180, 4.86),
('feliz-lusitania', 2026, 9, 1268, 304, 170, 4.88),
('feliz-lusitania', 2026, 10, 2702, 689, 349, 4.90),
('feliz-lusitania', 2026, 11, 1366, 369, 190, 4.92),
('feliz-lusitania', 2026, 12, 1966, 560, 263, 4.84),
('mangal', 2026, 1, 1449, 369, 219, 4.80),
('mangal', 2026, 2, 1327, 358, 194, 4.82),
('mangal', 2026, 3, 1182, 337, 186, 4.84),
('mangal', 2026, 4, 1198, 288, 181, 4.86),
('mangal', 2026, 5, 1370, 349, 200, 4.88),
('mangal', 2026, 6, 1411, 381, 221, 4.80),
('mangal', 2026, 7, 2806, 800, 425, 4.82),
('mangal', 2026, 8, 1838, 441, 269, 4.84),
('mangal', 2026, 9, 1370, 349, 215, 4.86),
('mangal', 2026, 10, 2117, 572, 321, 4.88),
('mangal', 2026, 11, 1644, 469, 240, 4.80),
('mangal', 2026, 12, 2016, 484, 317, 4.82),
('teatro-da-paz', 2026, 1, 1015, 274, 139, 4.90),
('teatro-da-paz', 2026, 2, 931, 265, 123, 4.92),
('teatro-da-paz', 2026, 3, 828, 199, 117, 4.94),
('teatro-da-paz', 2026, 4, 839, 214, 115, 4.96),
('teatro-da-paz', 2026, 5, 961, 259, 127, 4.88),
('teatro-da-paz', 2026, 6, 988, 282, 140, 4.90),
('teatro-da-paz', 2026, 7, 1347, 323, 184, 4.92),
('teatro-da-paz', 2026, 8, 1093, 279, 144, 4.94),
('teatro-da-paz', 2026, 9, 959, 259, 136, 4.96),
('teatro-da-paz', 2026, 10, 1899, 541, 259, 4.88),
('teatro-da-paz', 2026, 11, 1153, 277, 152, 4.90),
('teatro-da-paz', 2026, 12, 1815, 463, 257, 4.92),
('praca-republica', 2026, 1, 846, 241, 110, 4.71),
('praca-republica', 2026, 2, 776, 186, 97, 4.73),
('praca-republica', 2026, 3, 769, 196, 93, 4.75),
('praca-republica', 2026, 4, 699, 189, 91, 4.67),
('praca-republica', 2026, 5, 801, 228, 100, 4.69),
('praca-republica', 2026, 6, 918, 220, 111, 4.71),
('praca-republica', 2026, 7, 1324, 338, 172, 4.73),
('praca-republica', 2026, 8, 911, 246, 114, 4.75),
('praca-republica', 2026, 9, 891, 254, 108, 4.67),
('praca-republica', 2026, 10, 1557, 374, 202, 4.69),
('praca-republica', 2026, 11, 962, 245, 120, 4.71),
('praca-republica', 2026, 12, 1405, 379, 170, 4.73),
('ilha-combu', 2026, 1, 1770, 425, 251, 4.88),
('ilha-combu', 2026, 2, 1176, 300, 179, 4.90),
('ilha-combu', 2026, 3, 1166, 315, 171, 4.82),
('ilha-combu', 2026, 4, 1180, 336, 167, 4.84),
('ilha-combu', 2026, 5, 1214, 291, 185, 4.86),
('ilha-combu', 2026, 6, 1392, 355, 204, 4.88),
('ilha-combu', 2026, 7, 3069, 829, 434, 4.90),
('ilha-combu', 2026, 8, 1381, 394, 210, 4.82),
('ilha-combu', 2026, 9, 1352, 324, 198, 4.84),
('ilha-combu', 2026, 10, 2086, 532, 295, 4.86),
('ilha-combu', 2026, 11, 1457, 393, 221, 4.88),
('ilha-combu', 2026, 12, 2167, 618, 318, 4.90),
('basilica-nazare', 2026, 1, 1549, 395, 266, 4.99),
('basilica-nazare', 2026, 2, 1274, 344, 235, 4.91),
('basilica-nazare', 2026, 3, 1264, 360, 225, 4.93),
('basilica-nazare', 2026, 4, 1281, 307, 220, 4.95),
('basilica-nazare', 2026, 5, 1526, 389, 281, 4.97),
('basilica-nazare', 2026, 6, 1508, 407, 268, 4.99),
('basilica-nazare', 2026, 7, 2055, 586, 352, 4.91),
('basilica-nazare', 2026, 8, 1495, 359, 276, 4.93),
('basilica-nazare', 2026, 9, 1465, 374, 260, 4.95),
('basilica-nazare', 2026, 10, 4345, 1173, 745, 4.97),
('basilica-nazare', 2026, 11, 1578, 450, 291, 4.99),
('basilica-nazare', 2026, 12, 2310, 554, 411, 4.91);
