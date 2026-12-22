# Linguagem visual (regras de ofício)

1. **Uma ideia por tela**, de 0,7 a 2,5 s. Se a frase tem duas ideias, são duas cenas.
2. **Texto palavra a palavra**, no tempo da fala (`falas: FALAS`) ou com `tempos: [...]` manuais.
3. **Uma palavra de destaque por frase:** cor da marca e itálico, ou marca-texto (`marca: true`). Nunca duas.
4. **Nada fica parado:** o motor já dá deriva de câmera, flutuação e pulso; não desligue.
5. **Fundo escuro com uma cor dona** (tema `brasa`, `neon`, `rosa` ou cores da marca). Evite uma terceira cor.
6. **Transições direcionais** de câmera, com bounce; alterne horizontal e vertical.
7. **SFX** de obturador em cada troca; volume menor em cliques e preços.
8. **Logo com glitch no fim** (`c.logo(..., {glitch:true})`).
9. Texto curto: até 5 palavras por linha, tamanho entre 100 e 140 no formato vertical.
10. Revise por quadros parados (`--quadros`), sempre incluindo instantes no meio das transições.
