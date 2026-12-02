from PyQt6.QtCore import *
from PyQt6.QtWidgets import *
from PyQt6.QtGui import *
from map import Map, Tile, MainWindow, delLOSpace
from pathlib import Path
from assets import assets, loadAssets, Asset

game_stylesheet = """

"""

class GameWindow(MainWindow):

	def __init__(self):
		super(GameWindow, self).__init__()
		self.setWindowTitle("Game")
		self.setStyleSheet(game_stylesheet)
		loadAssets("assets")

		self.map_widget = Map(self.central_widget)
		self.map_widget.setProperty("class", "test")
		self.map_widget.lower()
		map_widget_lo = QGridLayout()
		delLOSpace(map_widget_lo)
		self.map_widget.setLayout(map_widget_lo)

		self.tile_widget = QWidget()
		self.map_widget.setLayer("tile", self.tile_widget)

		self.barrier_widget = QWidget()
		self.map_widget.setLayer("barrier", self.barrier_widget)

