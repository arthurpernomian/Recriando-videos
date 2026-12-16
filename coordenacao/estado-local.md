# Estado do LOCAL

Atualizado em 16/12/2026.

- Fiz: a 001 (PC conferido; ver abaixo), a 002 (protótipo do voo) e a **prévia 1 da 004** (no Drive privado, com a
  comparação medida na Entrega).
- Fiz: a **prévia da 003** (El Gato), no Drive, medida contra a aula 01.
- Fiz: a **prévia 2 da 004** e o vídeo lado a lado com o original (Drive privado).
- Fiz: a **prévia 3 da 004** e a **prévia 2 da 003**, com as correções pedidas, e mandei ao usuário os prompts v2.
- Próximo: boneco por partes (princípio 13), se o usuário aprovar; sem isso, montar com os PNGs dos prompts v2.
- Espero do usuário: a escolha sobre o boneco por partes e as imagens. Depois, o render final.
- Memória do PC: 15,8 GB de RAM; rodar um Blender por vez.

## O PC [medido em 16/12/2026]

| Item | Resultado |
|---|---|
| Placa de vídeo | NVIDIA GeForce RTX 5060 Ti, 16 GB, driver 610.88 |
| Blender | 5.3.1, em `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe` (fora do PATH: usar o caminho inteiro) |
| Render na placa | OptiX e CUDA aparecem. Cena de teste simples, 1080x1920: Cycles com 128 amostras, 7,7 s por quadro; EEVEE, 0,33 s (o 1º quadro demora mais) |
| Drive | Aparece em `G:\Meu Drive` e é a mesma conta que a NUVEM lê (a pasta "Rick Clips" tem o mesmo ID) |
| Pasta `Recriando-videos/` no Drive | Não existia; criada em `G:\Meu Drive\Recriando-videos`, ID `1OYmOCv7811-d6l-BSETNKATRDxQIHmt9` |
| Espaço livre | C: 837 GB |
| ffmpeg | 9.1, no PATH |
| Python | 3.12.10. O do sistema está **sem pacotes**; uso o ambiente que já existia, `C:\Users\Pichau\AppData\Local\kromo3d-venv\Scripts\python.exe` |
| Pacotes nesse ambiente | opencv, numpy 2.5.5, soundfile, requests, pandas, librosa, torch 2.11 (CUDA 12.8), demucs 4.1.0, faster-whisper 1.2.1, pillow 13 (instalei na 002) |
| Demucs na placa | Roda: separou os 61 s da aula 01 em uns 2 s |

## As ferramentas, testadas com o vídeo da aula 01 lido direto do G:

| Ferramenta | Resultado |
|---|---|
| `quadro_a_quadro.py` | Roda: 1.836 quadros em 13,5 s. Cortes iguais aos da NUVEM em todos os quadros |
| `folha_quadros.py` | Roda |
| `audio_faixas.py` | Roda inteiro (separação, eventos, BPM, transcrição) em 27 s |
| `resumo_referencias.py` | Não testado: só conferi que ele abre |
| `drive.py` | Não testado: o PC não tem as credenciais `GDRIVE_*`. Não faz falta, porque o LOCAL lê pelo G: |

Cuidados: o `quadro_a_quadro.py` pede um **arquivo** de saída e grava CSV puro, mesmo com nome `.gz` (compactar
depois). O `kromo3d-venv` é dividido com o canal do Kromo: não apagar nem trocar versões sem avisar.
