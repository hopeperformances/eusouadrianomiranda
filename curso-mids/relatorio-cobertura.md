# Relatório de cobertura — Curso Mids (atualização 1, 2026-11-29)

## Concluído
- Planilha lida via Drive (aba Página1, A1:C101). Manifesto salvo em `manifesto.json` (100 linhas, estado `localizado`).
- Reconciliação: 99 entradas de vídeo, 97 URLs distintas, 13 módulos.
  - Duplicatas confirmadas: linhas 71=72 e 97=98 (preservadas as duas referências).
- Extras: 15 mapas (linhas 14,15,23,29,35,36,38,39,41,42,43,45,46,47,50) + 1 pasta de apoio (linha 87).
- Pasta de apoio acessível via conector Drive. Subpastas vistas: Estética, Produtos de Beleza, Lanchonete presencial, Veículos, Infoprodutos. Conteúdo listado até agora: 5 arquivos .mp4 (de ~205). Enumeração incompleta (a API devolve 5 itens por página).

## Bloqueios (nenhum item passou de `localizado`)
1. Vídeos (cloudfront .m3u8): proxy do ambiente retorna 403 para d3pjuhbfoxhm7c.cloudfront.net.
2. Mapas (mindmeister.com, mm.tt): 403 do proxy.
3. Sem Whisper/ASR e sem player: não há como ouvir áudio nem conferir tela neste ambiente (só ffmpeg).
4. Nenhuma transcrição aula-NNN.json nem export de mapa anexada.

## Pendente
- Todas as 99 aulas, 15 mapas, ~205 arquivos de apoio: sem transcrição, áudio ou imagem conferidos.

## Atualização 2 — escopo
- Os 15 mapas mentais foram retirados do escopo por decisão do usuário. Seguem listados no manifesto como `fora de escopo`; o caderno de mapas não será produzido.
- Escopo ativo: 99 aulas + pasta de apoio/criativos.
