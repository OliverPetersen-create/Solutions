from editor import EditorWindow
from game import GameWindow
from PyQt6.QtWidgets import QApplication

# editor_mode = False
editor_mode = True

class Game(QApplication):

	def __init__(self):
		super(Game, self).__init__([])
		if editor_mode:
			self.main_win = EditorWindow()
		else:
			self.main_win = GameWindow()
		self.main_win.show()
		self.main_win.showFullScreen()


if __name__ == "__main__":
	game = Game()
	game.exec()
