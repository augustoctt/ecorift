# Relatório técnico — ECO-RIFT

## 1. Descrição do jogo
ECO-RIFT é um jogo 2D de sobrevivência e coleta. O jogador controla uma nave que busca recuperar a última semente de vida em um ambiente hostil. As seis fases alternam coleta contra drones, chuva de meteoros, sobrevivência a asteroides, travessia de barreiras móveis, fuga de perseguidores e combate contra um chefe.

## 2. Regras e pontuação
O jogador começa com três vidas. Cada colisão retira uma vida, com um breve período de invulnerabilidade para evitar dano contínuo. As fases 1 e 2 exigem cinco núcleos (100 pontos cada) e oito fragmentos (150 pontos cada). As fases 4 e 5 exigem seis itens cada. Nelas, escudo, velocidade e disparo rápido podem ser coletados; o escudo absorve um impacto e as outras habilidades duram oito segundos. Na fase 6, o jogador derrota o chefe atirando enquanto desvia de projéteis. A vitória concede bônus de tempo restante e vidas. A derrota ocorre quando o tempo termina ou as vidas chegam a zero.

## 3. Dificuldade
Fácil, Médio e Difícil alteram velocidade do jogador, velocidade e quantidade de inimigos, quantidade de obstáculos e tempo disponível. Os valores estão centralizados em `settings.py`.

## 4. Arquitetura e orientação a objetos
A classe `Game` coordena os estados e regras. As classes `Player`, `Enemy`, `Collectible`, `FallingRock`, `Seeker`, `Boss` e `BossProjectile` representam entidades do jogo. `RankingDB` isola a persistência. Essa divisão reduz o acoplamento e facilita manutenção.

## 5. Banco de dados
Foi utilizado SQLite por ser leve e não exigir servidor. A tabela `ranking` armazena identificador, nome, pontuação, dificuldade e data/hora. A gravação usa parâmetros SQL e o ranking apresenta as dez maiores pontuações.

## 6. Logging
O arquivo `error.log` registra eventos importantes, como início e fim de partidas, colisões, mudanças de fase e falhas de banco. Exceções não tratadas também são registradas com stack trace. O projeto não carrega imagens nem sons externos; portanto, não há carregamento de assets sujeito a falhas.

## 7. Diagrama de classes
O diagrama Mermaid está disponível no `README.md`.

## 8. Dificuldades e soluções
- **Fases com objetivos diferentes:** as regras foram separadas por número da fase na classe `Game`, reutilizando as entidades comuns e adicionando entidades específicas para perseguidores e chefe.
- **Equilíbrio entre dificuldade e jogabilidade:** velocidades, quantidade de inimigos/obstáculos e tempo inicial ficam centralizados em `settings.py`, permitindo ajustar as três opções sem duplicar regras.
- **Persistência local sem serviço externo:** o SQLite cria a tabela de ranking automaticamente. Consultas parametrizadas evitam concatenar valores recebidos do jogo, e erros de banco são registrados em `error.log` e informados na interface.
- **Feedback sobre falhas:** uma falha ao consultar o ranking ou salvar o resultado não é apresentada como sucesso; a interface orienta consultar o log.

## 9. Testes recomendados
1. Abrir o menu e alternar entre as três dificuldades.
2. Iniciar uma partida e testar movimento por WASD e setas.
3. Concluir os objetivos das fases 1, 2, 4 e 5 e verificar as transições.
4. Sobreviver aos asteroides da fase 3 e derrotar o chefe na fase 6.
5. Testar o escudo, o aumento de velocidade e o disparo rápido.
6. Colidir com inimigos/obstáculos e verificar a perda de vidas e invulnerabilidade temporária.
7. Vencer uma partida e conferir a gravação em `ranking.db`.
8. Abrir o ranking e verificar nome, pontuação, dificuldade e data.
9. Conferir `error.log` após a execução e testar a mensagem de erro do ranking em caso de falha de banco.
