from PyQt6.QtCore import *
from PyQt6.QtWidgets import *
from PyQt6.QtGui import *
from map import Map, Tile, MainWindow, delLOSpace, Animation
from pathlib import Path
from assets import assets, loadAssets, Asset

game_stylesheet = """
	QFrame[class="test"] {
		border: 3px solid red;
	}
"""

class GameWindow(MainWindow):

	def __init__(self):
		super(GameWindow, self).__init__()
		self.setWindowTitle("Game")
		self.setStyleSheet(game_stylesheet)
		loadAssets("assets")

		self.map_widget = Map(self.central_widget)
		self.map_widget.resize(1200, 600)
		self.map_widget.setProperty("class", "test")
		self.map_widget.lower()

		self.tile_widget = QFrame()
		self.map_widget.setLayer("tile", self.tile_widget)

		self.barrier_widget = QWidget()
		self.map_widget.setLayer("barrier", self.barrier_widget)

		# self.test = Tile(assets["player"]["player_walking.png"], self.tile_widget)
		self.test = Animation(assets["player"]["player_walking.png"], self.tile_widget, 8, 110, 168, 2)
		self.map_widget.setCell("tile", 0, 0, self.test)
		self.test.show()
