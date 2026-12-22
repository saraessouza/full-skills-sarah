# 06 · Conferência e checklist de entrega

**Obrigatório antes de dizer que está pronto:** print desktop 1440 e celular 375, página inteira, **abertos e olhados** (não confie no que acha que fez).

## 1. Tirar os prints

```bash
pip install playwright && playwright install chromium     # uma vez
python3 scripts/print_lp.py https://<nome>-lp.vercel.app --saida prints --nome <nome>
# ou, antes do deploy, direto do arquivo servido localmente:
#   python3 -m http.server 8000   (na pasta da LP)
#   python3 scripts/print_lp.py http://localhost:8000/index.html --saida prints
```
Saída: `<nome>-desktop.png` (1440) e `<nome>-celular.png` (375). O script rola a página até o fim (para disparar lazy-load e revelações), volta ao topo e imprime a **largura de rolagem** do celular: se passar de 375, há overflow horizontal.

Se uma dobra sair vazia: use `--estatico` (a LP precisa do modo `?estatico`, ver `05-codigo-e-deploy.md`) e confira também num navegador de verdade, rolando até o fim **sem** `?estatico`.

Para ver só as primeiras telas: `--primeira-tela` gera também a primeira dobra no desktop e a primeira tela do celular a 2x.

## 2. O que olhar no print

**Desktop 1440**
- [ ] Capa: foto 16:9 sem esticar, texto sobre a área livre, contraste bom, produto grande.
- [ ] Faixa de selos: itens juntos, à esquerda, traço vertical fino.
- [ ] Tudo alinhado na grade de 12 colunas; nada torto, nada inclinado.
- [ ] Nenhuma dobra vazia (animação que não revelou).
- [ ] Nada decorativo que não gere lead.

**Celular 375**
- [ ] Título sem palavra sozinha; grifo com uma barra por linha, nenhuma estourando a tela.
- [ ] Capa em 4:5 (via `<picture>`), não a foto de desktop espremida.
- [ ] Botões grandes e inteiros; barra fixa de ação aparece e some no formulário.
- [ ] Largura de rolagem = 375 (sem rolagem lateral).

**Em ambos**
- [ ] Cores = hex do site/logo oficiais.
- [ ] Logo oficial, sem distorção.
- [ ] Nenhum número, prazo, prêmio ou depoimento inventado.

## 3. Testes de comportamento

- [ ] Formulário **vazio** mostra o erro; **preenchido** abre o WhatsApp com a mensagem certa (sobrescreva `window.open` no console para capturar a URL).
- [ ] Cada botão de WhatsApp tem a mensagem do seu segmento.
- [ ] Abrir com `?utm_source=teste&utm_campaign=x`: campos escondidos preenchidos, `dataLayer` com o evento, `(ref: teste/x)` na mensagem; recarregar sem UTM mantém a origem.
- [ ] Âncora (`#segmento-a`) rola até o card e o destaca.
- [ ] `https://<nome>-lp.vercel.app/LEIA.txt` dá 404.
- [ ] `<meta name="robots" content="noindex">` presente (até a aprovação).
- [ ] Console sem erros; imagens sem 404; `og.jpg` carrega.

## 4. Entrega

Mensagem curta com:
1. O **link** no ar.
2. Os **dois prints** conferidos.
3. A lista **"a confirmar com o cliente"** (WhatsApp, endereço, horário, domínio, códigos de Ads/Pixel, números de prova).
4. O que é **IA ou stock** (fotos) para trocar por foto real depois.
5. O que ficou de fora de propósito e por quê.

## 5. Rodadas de ajuste

- Registre o que o usuário recusou e **não repita** na próxima rodada (cor, animação, diagramação, tom do texto).
- Cada ajuste: edita, publica de novo (`vercel deploy --prod`), tira print novo, abre e confere.
- Ao aprovar: tire o `noindex`, publique, confira o link final e avise sobre o domínio próprio.
