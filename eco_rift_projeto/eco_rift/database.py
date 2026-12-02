import sqlite3
import logging
from datetime import datetime
from settings import DIFFICULTIES

logger = logging.getLogger("database")

class RankingDB:
    """Responsável pela persistência do ranking em SQLite."""

    def __init__(self, path="ranking.db"):
        try:
            self.connection = sqlite3.connect(path)
            self.connection.execute("""
                CREATE TABLE IF NOT EXISTS ranking (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    player_name TEXT NOT NULL,
                    score INTEGER NOT NULL,
                    difficulty TEXT NOT NULL,
                    achieved_at TEXT NOT NULL
                )
            """)
            self.connection.commit()
            logger.info("Banco de dados conectado e tabela ranking verificada")
        except sqlite3.Error:
            logger.exception("Falha ao inicializar o banco de dados")
            raise

    def save_score(self, name, score, difficulty):
        if not isinstance(name, str) or not name.strip():
            logger.error("Tentativa inválida de salvar pontuação sem nome de jogador")
            raise ValueError("O nome do jogador não pode estar vazio.")
        if not isinstance(difficulty, str) or difficulty not in DIFFICULTIES:
            logger.error("Tentativa inválida de salvar pontuação com dificuldade=%r", difficulty)
            raise ValueError("Dificuldade inválida.")
        try:
            score = int(score)
            if score < 0:
                raise ValueError("A pontuação não pode ser negativa.")
            self.connection.execute(
                "INSERT INTO ranking (player_name, score, difficulty, achieved_at) VALUES (?, ?, ?, ?)",
                (name.strip()[:18], score, difficulty, datetime.now().strftime("%d/%m/%Y %H:%M"))
            )
            self.connection.commit()
            logger.info("Pontuação salva: jogador=%s, score=%s, dificuldade=%s", name, score, difficulty)
        except (sqlite3.Error, ValueError, TypeError):
            logger.exception("Tentativa inválida ou falha ao salvar pontuação")
            raise

    def top_scores(self, limit=10):
        if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
            logger.error("Tentativa inválida de consultar ranking com limite=%r", limit)
            raise ValueError("O limite do ranking deve ser um inteiro positivo.")
        try:
            cursor = self.connection.execute(
                "SELECT player_name, score, difficulty, achieved_at FROM ranking ORDER BY score DESC, id ASC LIMIT ?",
                (limit,)
            )
            return cursor.fetchall()
        except sqlite3.Error:
            logger.exception("Falha ao consultar ranking")
            raise

    def close(self):
        if self.connection:
            self.connection.close()
            logger.info("Conexão com o banco encerrada")
