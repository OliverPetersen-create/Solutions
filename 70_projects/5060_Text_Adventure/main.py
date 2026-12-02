from editor import EditorWindow
from game import GameWindow
from PyQt6.QtWidgets import QApplication

editor_mode = False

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



	# pixmap = QPixmap(QImage("assets/icons/player/player_walking.png"))
	# num = 6
	# img.setPixmap(pixmap.copy(QRect(num * 110 + num, 0, 110, 168)))