import pygame
import logging

from settings import WIDTH, HEIGHT, TITLE
from database import RankingDB
from game import Game

def setup_logging():
    logging.basicConfig(
        filename="error.log",
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
        encoding="utf-8"
    )
    logging.info("Aplicação iniciada")

def main():
    setup_logging()
    pygame.init()
    pygame.display.set_caption(TITLE)
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()
    db = None
    try:
        db = RankingDB()
        Game(screen, clock, db).run()
    except Exception:
        logging.exception("Erro não tratado na aplicação")
        raise
    finally:
        if db is not None:
            db.close()
        pygame.quit()

if __name__ == "__main__":
    main()
