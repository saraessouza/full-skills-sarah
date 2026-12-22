---
name: artifact-template-elba-conceito-7
description: "Create an image using the Elba — Conceito 7 template and its retained reference file. Use when the user selects this template, names Elba — Conceito 7, or explicitly invokes $artifact-template-elba-conceito-7. Criar protótipos realistas de embalagem Elba para aprovação visual do cliente, preservando a arquitetura Origin Collection do conceito 7: base off-white, verde escuro, faixa de categoria, paisagem em traço fino e tipografia serifada. Substituir o lettering provisório pelo logo oficial fornecido e conferir dados de produto antes da aplicação."
---

# Elba — Conceito 7

Create an image from this template. Keep the reference file unchanged.

## Workflow

1. Read `artifact-template.json` and resolve its paths relative to this skill directory.
2. Invoke $imagegen with the retained PNG as a reference image and the user's requested content as the edit or generation brief.
3. Treat the user's prompt and available sources as the content input. Do not invent factual claims merely to fill the composition.
4. Preserve the reference's visual language unless the user explicitly requests a deviation.
5. Visually inspect the generated image for fidelity and defects, then return the final image.

## Fidelity

Preserve the reference image's composition, visual hierarchy, palette, typography, material treatment, lighting, and recurring brand elements.

User instructions control requested content and explicit deviations. The retained reference controls layout and formatting where the user has not requested a change.
