# ECO-RIFT — Guardiões da última semente

Jogo 2D desenvolvido em Python com Pygame, orientação a objetos, seis fases, três dificuldades, ranking persistente em SQLite e registro de eventos em `error.log`.

## 1. História e objetivo
Em um futuro em que a vegetação desapareceu, o jogador controla uma pequena nave-protetora que precisa recuperar a última semente de vida. As três primeiras fases apresentam coleta de energia contra drones, chuva de meteoros e sobrevivência a asteroides. Depois, a nave atravessa fendas com barreiras móveis, foge de guardiões perseguidores e enfrenta o chefe da fenda, desviando de projéteis e usando seu canhão.

## 2. Como executar

Requisitos: Python 3.10 ou superior.

```bash
# (Opcional, recomendado) criar ambiente virtual
python3 -m venv .venv
source .venv/bin/activate       # Linux/macOS
# .venv\Scripts\activate        # Windows

pip install -r requirements.txt
python main.py
```

O jogo cria automaticamente `ranking.db` e `error.log` na pasta de execução. Não são necessários arquivos externos de imagem ou áudio.

## 3. Controles e regras
- Movimento: setas ou WASD.
- Menu: mouse.
- ESC durante a partida: retorna ao menu.
- Na fase 1: coletar 5 núcleos azuis e evitar drones vermelhos e obstáculos.
- Na fase 2: coletar 8 fragmentos amarelos e evitar meteoros.
- Na fase 3: sobreviver por 90 segundos; asteroides grandes se dividem quando atingidos.
- Na fase 4: atravessar as barreiras móveis e coletar 6 fragmentos.
- Na fase 5: fugir dos guardiões que perseguem a nave e coletar 6 núcleos.
- Na fase 6: derrotar o chefe com ESPAÇO e desviar de seus projéteis.
- Habilidades coletáveis nas fases 4–6: escudo (absorve um impacto), velocidade e disparo rápido (ambas duram 8 segundos). Use WASD/setas para mover e mantenha ESPAÇO pressionado para atirar.
- O jogador começa com 3 vidas. Colisões retiram uma vida; há breve invulnerabilidade após cada impacto.
- Ao vencer, a pontuação é salva no ranking. A pontuação inclui itens, bônus de tempo e vidas restantes.

## 4. Dificuldades
| Dificuldade | Velocidade do jogador | Velocidade dos inimigos | Inimigos | Obstáculos | Tempo inicial |
|---|---:|---:|---:|---:|---:|
| Fácil | 5,0 | 1,45 | 2 | 5 | 115 s |
| Médio | 4,4 | 2,15 | 3 | 8 | 95 s |
| Difícil | 3,9 | 2,90 | 5 | 12 | 75 s |

A fase 2 concede 25 segundos adicionais. As fases 4 e 5 concedem 45 segundos cada; a luta contra o chefe tem limite de 90 segundos.

## 5. Estrutura do projeto
- `main.py`: inicialização do Pygame, logging e ciclo principal.
- `game.py`: estados da aplicação, regras, fases, pontuação e interface.
- `entities.py`: classes Player, Enemy, Collectible, FallingRock, Asteroid, Seeker, Boss e BossProjectile.
- `database.py`: conexão e operações de persistência do ranking.
- `settings.py`: dimensões, cores e parâmetros de dificuldade.
- `ranking.db`: banco criado automaticamente.
- `error.log`: log criado automaticamente.

## 6. Banco de dados
Tabela `ranking`:
| Campo | Tipo | Descrição |
|---|---|---|
| id | INTEGER PRIMARY KEY AUTOINCREMENT | Identificador |
| player_name | TEXT | Nome do jogador |
| score | INTEGER | Pontuação |
| difficulty | TEXT | Dificuldade |
| achieved_at | TEXT | Data/hora do recorde |

As consultas usam parâmetros SQL (`?`) para evitar concatenação de dados na instrução. O ranking é ordenado por pontuação decrescente.

## 7. Logging
O módulo `logging` registra inicialização, encerramento, início de partidas, avanço de fase, colisões, vitórias, derrotas, tentativas inválidas/falhas no banco e exceções não tratadas. As mensagens são gravadas em `error.log`. Não há assets externos para carregar.

## 8. Orientação a objetos
O projeto separa responsabilidades em classes:
- `Game`: coordena o jogo e seus estados.
- `Player`: estado, movimento, vidas e desenho do jogador.
- `Enemy`: movimento e desenho dos drones.
- `Collectible`: representação dos itens coletáveis.
- `FallingRock`: comportamento dos meteoros.
- `RankingDB`: operações do banco de dados.

## 9. Diagrama de classes (Mermaid)
```mermaid
classDiagram
    class Game {
      +screen
      +clock
      +db
      +state
      +difficulty
      +score
      +phase
      +run()
      +handle_event()
      +update()
      +draw()
      +finish()
    }
    class Player {
      +rect
      +speed
      +lives
      +move()
      +draw()
    }
    class Enemy {
      +rect
      +speed
      +update()
      +draw()
    }
    class Collectible {
      +rect
      +kind
      +draw()
    }
    class FallingRock {
      +rect
      +speed
      +update()
      +draw()
    }
    class Seeker {
      +rect
      +speed
      +update(target)
      +draw()
    }
    class Boss {
      +rect
      +health
      +update()
      +draw()
    }
    class BossProjectile {
      +rect
      +update()
      +draw()
    }
    class RankingDB {
      +save_score()
      +top_scores()
      +close()
    }
    Game --> Player
    Game --> Enemy
    Game --> Collectible
    Game --> FallingRock
    Game --> Seeker
    Game --> Boss
    Game --> BossProjectile
    Game --> RankingDB
```

## 10. Dificuldades encontradas e soluções (adapte ao que realmente ocorreu)
- **Persistência:** foi utilizada a biblioteca `sqlite3`, integrada ao Python, para evitar a necessidade de instalar e configurar um servidor de banco.
- **Separação das fases:** as regras foram organizadas por estado (`phase`), mantendo o controle central na classe `Game`.
- **Novas mecânicas:** as fases 4–6 combinam barreiras móveis, inimigos perseguidores e uma luta contra chefe; cada uma oferece uma habilidade coletável diferente.
- **Balanceamento:** os parâmetros de velocidade, quantidade de inimigos/obstáculos e tempo foram centralizados em `settings.py`.
- **Monitoramento:** o módulo `logging` registra acontecimentos e exceções sem interromper o fluxo normal quando uma gravação de pontuação falha.
- **Falhas do ranking:** falhas ao consultar ou salvar são registradas no log e informadas na interface, sem serem exibidas como uma operação bem-sucedida.

## 11. Checklist para a entrega
- [ ] Executar `python main.py` e testar as três dificuldades e as seis fases.
- [ ] Concluir uma partida e conferir se `ranking.db` recebeu o recorde.
- [ ] Abrir a tela de ranking e verificar a ordenação.
- [ ] Conferir o arquivo `error.log`.
- [ ] Subir a pasta para um repositório GitHub e inserir o link no trabalho.
- [ ] Gravar um vídeo mostrando menu, seleção de dificuldade, as seis fases e ranking.
- [ ] Personalizar o relatório com nomes, turma, capturas de tela e dificuldades realmente encontradas.
