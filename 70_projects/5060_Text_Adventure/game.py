from PyQt6.QtCore import *
from PyQt6.QtWidgets import *
from PyQt6.QtGui import *
from map import Map, Tile, MainWindow, Animation, Logic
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

		self.player = Player(self.tile_widget)

	def keyPressEvent(self, e: QKeyEvent):
		super().keyPressEvent(e)
		k = e.key()
		if k == Qt.Key.Key_W or k == Qt.Key.Key_A or k == Qt.Key.Key_S or k == Qt.Key.Key_D:
			self.player.addKey(k)

	def keyReleaseEvent(self, e: QKeyEvent):
		k = e.key()
		if k == Qt.Key.Key_W or k == Qt.Key.Key_A or k == Qt.Key.Key_S or k == Qt.Key.Key_D:
			self.player.removeKey(k)


class Player:

	def __init__(self, parent):
		Logic.current_ticks.append(self)
		self.MOVEMENT_SPEED = 2

		self.walk_tick = 0
		self.pause = False
		self.stance = Animation(assets["player"]["player.png"], parent, 8, 64, 64, 2, start_immediately=False)
		self.stance.setDisplayedFrame(0)
		self.stance.show()
		self.current_stance = 0
		MainWindow.inst.map_widget.setCell("tile", 6, 2, self.stance)
		self.keys_pressed = {}

	def addKey(self, key):
		self.keys_pressed[key] = True

	def removeKey(self, key):
		if self.isKeyPressed(key):
			self.keys_pressed.pop(key)

	def isKeyPressed(self, key) -> bool:
		return self.keys_pressed.get(key, False)

	def tick(self):
		if len(self.keys_pressed) < 1:
			if self.current_stance != 0:
				self.current_stance = 0
				self.stance.setAsset(assets["player"]["player.png"])
				self.stance.setNewSize(64, 64)
				self.stance.setDisplayedFrame(0)
				self.stance.pause = True
			return
		move_x = 0
		move_y = 0
		if self.isKeyPressed(Qt.Key.Key_W):
			move_y -= self.MOVEMENT_SPEED
		if self.isKeyPressed(Qt.Key.Key_A):
			move_x -= self.MOVEMENT_SPEED
		if self.isKeyPressed(Qt.Key.Key_S):
			move_y += self.MOVEMENT_SPEED
		if self.isKeyPressed(Qt.Key.Key_D):
			move_x += self.MOVEMENT_SPEED
		pos = self.stance.pos()
		pos.setX(pos.x() + move_x)
		pos.setY(pos.y() + move_y)
		self.stance.move(pos)
		if move_x > 0:
			if self.current_stance != 1:
				if self.current_stance != 2:
					self.stance.setAsset(assets["player"]["player_walking.png"])
					self.stance.setNewSize(110, 168)
					self.stance.setDisplayedFrame(0)
				self.current_stance = 1
				self.stance.start()
		elif move_x < 0:
			if self.current_stance != 2:
				if self.current_stance != 1:
					self.stance.setAsset(assets["player"]["player_walking.png"])
					self.stance.setNewSize(110, 168)
					self.stance.setDisplayedFrame(0, axis=1)
				self.current_stance = 2
				self.stance.start(axis=1, reversed_=True)
		elif move_x == 0:
			if self.current_stance != 0:
				self.current_stance = 0
				self.stance.setAsset(assets["player"]["player.png"])
				self.stance.setNewSize(64, 64)
				self.stance.setDisplayedFrame(0)
				self.stance.pause = True

	def __del__(self):
		Logic.current_ticks.remove(self)
