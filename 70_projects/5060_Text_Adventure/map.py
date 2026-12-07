import math

from PyQt6.QtWidgets import *
from PyQt6.QtGui import *
from PyQt6.QtCore import *
import json
from assets import Asset, assets
from schedulers import startThreads


def delLOSpace(layout):
	layout.setContentsMargins(0, 0, 0, 0)
	layout.setSpacing(0)

class MainWindow(QMainWindow):

	inst: MainWindow = None

	def __init__(self):
		super(MainWindow, self).__init__()
		MainWindow.inst = self
		self.threadpool = QThreadPool()
		startThreads()
		self.resize(1200, 700)
		self.setMinimumSize(600, 350)
		self.fullscreen = True

		self.central_widget = QWidget()
		self.setCentralWidget(self.central_widget)

		self.lo = QGridLayout()
		self.central_widget.setLayout(self.lo)
		delLOSpace(self.lo)

	def keyPressEvent(self, e: QKeyEvent):
		k = e.key()
		if k == Qt.Key.Key_F11:
			self.fullscreen = not self.fullscreen
			self.toggleFullscreen(self.fullscreen)
		elif k == Qt.Key.Key_Escape:
			self.fullscreen = False
			self.toggleFullscreen(False)

	def toggleFullscreen(self, state):
		if state:
			self.showFullScreen()
		else:
			if not self.isFullScreen():
				return
			self.showNormal()


class Base(QLabel):

	def __init__(self, asset: Asset, parent=None):
		super(Base, self).__init__(parent=parent)
		self.asset = asset

	def setAsset(self, asset: Asset):
		self.asset = asset

class Tile(Base):

	def __init__(self, asset: Asset, parent):
		super(Tile, self).__init__(asset, parent)
		self.setAsset(asset)

	def setAsset(self, asset: Asset):
		super().setAsset(asset)
		self.setPixmap(asset.pixmap)

class Logic:
	current_ticks = []


animation_options = {"test_tile.png": {"frames": 3, "x": 64, "y": 64, "max_ticks": 10}}

class Animation(Base):
	current_animations = []
	signal = pyqtSignal()

	def __init__(self, asset: Asset, frames, size_x, size_y, max_ticks, axis=0, start_immediately=True, reversed_=False, parent=None):
		super(Animation, self).__init__(asset, parent=parent)
		self.signal.connect(self.progress_animation)
		self.frames = frames
		self.size_x = size_x
		self.size_y = size_y
		self.pause = not start_immediately
		self.MAX_TICKS = max_ticks
		self.reversed = reversed_
		self.current_tick = 0
		self.current_frame = 0 if not reversed_ else frames - 1
		self.current_axis = axis
		self.frame_stop = None
		self.setMinimumSize(size_x, size_y)

		Animation.current_animations.append(self)

	def start(self, axis=0, reversed_=False):
		self.current_tick = 0
		self.current_frame = 0 if not self.reversed else self.frames - 1
		self.current_axis = axis
		self.reversed = reversed_
		self.pause = False

	def animateThrough(self, start, stop, axis=0, reversed_=False):
		self.start(reversed_=reversed_)
		self.current_axis = axis
		self.current_frame = start
		self.frame_stop = stop

	def setNewSize(self, size_x, size_y):
		self.size_x = size_x
		self.size_y = size_y
		self.setMinimumSize(size_x, size_y)

	def setDisplayedFrame(self, frame, axis=0):
		self.setPixmap(self.asset.pixmap.copy(QRect(frame * self.size_x + frame, axis * self.size_y + axis, self.size_x, self.size_y)))

	def __del__(self):
		Animation.current_animations.remove(self)

	def tick(self):
		self.current_tick -= 1
		if self.current_tick < 1:
			self.current_tick = self.MAX_TICKS
			self.signal.emit()

	def progress_animation(self):
		self.setPixmap(self.asset.pixmap.copy(QRect(self.current_frame * self.size_x + self.current_frame, self.current_axis * self.size_y + self.current_axis, self.size_x, self.size_y)))
		if not self.reversed:
			self.current_frame += 1
			if self.frame_stop is not None:
				if self.current_frame > self.frame_stop:
					self.pause = True
					self.frame_stop = None
					return
			if self.current_frame >= self.frames:
				self.current_frame = 0
		else:
			self.current_frame -= 1
			if self.frame_stop is not None:
				if self.current_frame < self.frame_stop:
					self.pause = True
					self.frame_stop = None
					return
			if self.current_frame <= -1:
				self.current_frame = self.frames - 1

class NotEnoughFramesException(Exception):

	def __init__(self, msg):
		super(NotEnoughFramesException, self).__init__(msg)


class Layer(QWidget):

	def __init__(self, x, y):
		super(Layer, self).__init__()
		self.X_COORDINATE_MULTIPLIER = x
		self.Y_COORDINATE_MULTIPLIER = y
		self.cell = {}

	def _placeTileWhenLoading(self, cell, value) -> Tile:
		tile = Tile(assets["editor"]["tiles"].get(value, Asset(assets["icons"]["unknown_texture.png"].asset, "editor", "tiles", value, path=value)), self)
		self.setCell(cell[0], cell[1], tile)
		tile.show()
		return tile

	def updateCells(self):
		for base in self.cell.values():
			asset = assets[base.asset.directory].get(base.asset.filename, None)
			if asset is None:
				base.setAsset(Asset(assets["icons"]["unknown_texture.png"].asset, base.asset.type, base.asset.directory, base.asset.filename, path=base.asset.asset))
			else:
				base.setAsset(asset)

	def shiftCells(self, type_, cell, amount):
		new_cells = {}
		for cells, values in self.cell.items():
			new_x = cells[0]
			new_y = cells[1]
			pos = values.pos()
			if type_ == 0:
				new_x += cell * (64 / self.X_COORDINATE_MULTIPLIER)
				pos.setX(pos.x() + amount)
			else:
				new_y += cell * (64 / self.Y_COORDINATE_MULTIPLIER)
				pos.setY(pos.y() + amount)
			values.move(pos)
			new_cells[(new_x, new_y)] = values
		self.cell = new_cells

	def removeCell(self, x, y) -> bool:
		if self.cell.get((x, y), None) is not None:
			self.cell[(x, y)].deleteLater()
			del self.cell[(x, y)]
			return True
		return False

	def setCell(self, x, y, widget: Base):
		if self.cell.get((x, y), None) is not None:
			self.cell[(x, y)].deleteLater()
		widget.move(x * self.X_COORDINATE_MULTIPLIER, y * self.Y_COORDINATE_MULTIPLIER)
		self.cell[(x, y)] = widget

class Map(QFrame):

	def __init__(self, parent: QWidget):
		super(Map, self).__init__(parent=parent)
		self.layers = {}
		self.lo = QGridLayout()
		delLOSpace(self.lo)
		self.setLayout(self.lo)

	def setLayer(self, name, x, y):
		layer = Layer(x, y)
		self.lo.addWidget(layer, 0, 0)
		self.layers[name] = layer

	###############################
	#  Still need to fix:

	def loadMapFromFile(self, path):
		for layer, cell_dict in self.cell.items():
			for cell in cell_dict.copy().keys():
				self.removeCell(layer, cell[0], cell[1], resize=False)
		self.resize(64, 64)
		with open(path, "r") as file:
			cells_from_file = json.loads((file.read()))
		for layer, cell_dict in cells_from_file.items():
			new_cell_dict = {}
			for cell, value in cell_dict.items():
				new_cell = eval(cell)
				new_cell_dict[new_cell] = self._placeTileWhenLoading(layer, new_cell, value)
			self.cell[layer] = new_cell_dict
		self.adjustSize()

	def _placeTileWhenLoading(self, layer, cell, value) -> Tile:
		tile = Tile(assets["editor"].get(value, Asset(assets["icons"]["unknown_texture.png"].asset, "editor", value, path=value)), self.layers[layer])
		self.setCell(layer, cell[0], cell[1], tile)
		tile.show()
		return tile

	def convertCellsToReferences(self):
		return_cells = {}
		for layer, cell_dict in self.cell.items():
			new_cells = {}
			for cell, tile in cell_dict.items():
				new_cells[str(cell)] = tile.asset.asset.split("\\")[-1]
			return_cells[layer] = new_cells
		return return_cells

	##############################

	def updateCells(self):
		for layer in self.layers.values():
			layer.updateCells()

	def shiftCells(self, type_, cell, amount):
		for layer in self.layers.values():
			layer.shiftCells(type_, cell, amount)

	def adjustSize(self):
		final_width = 64
		final_height = 64

		for layer in self.layers.values():
			for cell in layer.cell.keys():
				calc_cell_x = math.floor(cell[0] / (64 / layer.X_COORDINATE_MULTIPLIER)) * 64 + 64
				calc_cell_y = math.floor(cell[1] / (64 / layer.Y_COORDINATE_MULTIPLIER)) * 64 + 64
				if calc_cell_x > final_width:
					final_width = calc_cell_x
				if calc_cell_y > final_height:
					final_height = calc_cell_y
		self.resize(final_width, final_height)

	def removeCell(self, layer, x, y, resize=True):
		if layer.removeCell(x, y):
			if resize:

				self.resize(64, 64)
				final_width = 64
				final_height = 64
				smallest_x = None
				smallest_y = None

				for layer in self.layers.values():
					for cell in layer.cell.keys():
						calc_new_x = math.floor(cell[0] / (64 / layer.X_COORDINATE_MULTIPLIER))
						calc_new_y = math.floor(cell[1] / (64 / layer.Y_COORDINATE_MULTIPLIER))
						if smallest_x is None:
							smallest_x = calc_new_x
						elif smallest_x > calc_new_x:
							smallest_x = calc_new_x
						if smallest_y is None:
							smallest_y = calc_new_y
						elif smallest_y > calc_new_y:
							smallest_y = calc_new_y
						calc_cell_x = calc_new_x * 64 + 64
						calc_cell_y = calc_new_y * 64 + 64
						if calc_cell_x > final_width:
							final_width = calc_cell_x
						if calc_cell_y > final_height:
							final_height = calc_cell_y
				if smallest_x is not None and smallest_y is not None:
					for layer in self.layers.values():
						layer.shiftCells(0, smallest_x * -1, smallest_x * -1 * 64)
						layer.shiftCells(1, smallest_y * -1, smallest_y * -1 * 64)
				self.adjustSize()
