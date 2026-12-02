# ECO-RIFT — Trabalho T2

Jogo 2D feito em Python e Pygame. Inclui seis fases, três níveis de dificuldade, habilidades coletáveis, pontuação e ranking persistente em SQLite.

## Executar

```bash
cd eco_rift_projeto/eco_rift
python3 -m venv .venv
source .venv/bin/activate       # Linux/macOS
# .venv\Scripts\activate        # Windows
pip install -r requirements.txt
python main.py
```

O programa cria `ranking.db` e `error.log` na pasta do jogo. O manual completo, as regras e o diagrama de classes estão no [README do projeto](./eco_rift_projeto/eco_rift/README.md); o relatório técnico está em [RELATORIO_TECNICO.md](./eco_rift_projeto/eco_rift/RELATORIO_TECNICO.md).