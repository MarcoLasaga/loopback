"""LOOPBACK - entry point."""
import sys, os, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)


def main():
    from game.game import Game
    from scenes.main_menu import MainMenuScene
    game = Game()
    game.scenes.push(MainMenuScene(game))
    game.run()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        err = traceback.format_exc()
        try:
            from game import config
            path = os.path.join(config.save_dir(), "crash.log")
            with open(path, "w", encoding="utf-8") as f: f.write(err)
        except Exception:
            pass
        print(err)
        try:
            input("LOOPBACK crashed - details saved to crash.log in your LOOPBACK save folder. Press Enter to close...")
        except Exception:
            pass
