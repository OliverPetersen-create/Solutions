from editor import EditorWindow
from game import GameWindow
from PyQt6.QtWidgets import QApplication
# from PyQt6.QtWidgets import *
# from PyQt6.QtGui import *
# from PyQt6.QtCore import *
# import threading
# import time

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


# def run():
# 	while True:
# 		for i in range(8):
# 			img.setPixmap(pixmap.copy(QRect(i * 110 + i, 0, 110, 168)))
# 			time.sleep(0.1)

if __name__ == "__main__":
	game = Game()
	game.exec()

	# app = QApplication([])
	# holder = QWidget()
	# holder.setLayout(QStackedLayout())
	# img = QLabel()
	# holder.layout().addWidget(img)
	# pixmap = QPixmap(QImage("assets/icons/player/player_walking.png"))
	# holder.show()
	# threading.Thread(target=run, daemon=True).start()
	# app.exec()