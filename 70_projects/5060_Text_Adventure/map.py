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


class Layer(QWidget):

	def __init__(self, x, y, parent):
		super(Layer, self).__init__(parent)
		self.x = x
		self.y = y
		self.cell = {}

class Base(QLabel):

	def __init__(self, asset: Asset, parent):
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

class Animation(Base):
	current_animations = []
	signal = pyqtSignal()

	def __init__(self, asset: Asset, parent, frames, size_x, size_y, max_ticks, axis=0, start_immediately=True, reversed_=False):
		super(Animation, self).__init__(asset, parent)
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

class Map(QFrame):

	def __init__(self, parent: QWidget):
		super(Map, self).__init__(parent=parent)
		self.cell = {}
		self.layers = {}
		self.lo = QGridLayout()
		delLOSpace(self.lo)
		self.setLayout(self.lo)

	def setLayer(self, name, widget):
		self.lo.addWidget(widget, 0, 0)
		self.cell[name] = {}
		self.layers[name] = widget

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
		tile = Tile(assets["tiles"].get(value, Asset(assets["icons"]["unknown_texture.png"].asset, "tiles", value, path=value)), self.layers[layer])
		self.setCell(layer, cell[0], cell[1], tile)
		tile.show()
		return tile

	def updateCells(self):
		for layer, cell_dict in self.cell.items():
			for tile in cell_dict.values():
				asset = assets[tile.asset.directory].get(tile.asset.filename, None)
				if asset is None:
					tile.setAsset(Asset(assets["icons"]["unknown_texture.png"].asset, tile.asset.directory, tile.asset.filename, path=tile.asset.asset))
				else:
					tile.setAsset(asset)

	def convertCellsToReferences(self):
		return_cells = {}
		for layer, cell_dict in self.cell.items():
			new_cells = {}
			for cell, tile in cell_dict.items():
				new_cells[str(cell)] = tile.asset.asset.split("\\")[-1]
			return_cells[layer] = new_cells
		return return_cells

	def shiftCells(self, type_, cell, amount):
		new_cells = {}
		for layer, cell_dict in self.cell.items():
			loop_cells = {}
			for cells, values in cell_dict.items():
				new_x = cells[0]
				new_y = cells[1]
				pos = values.pos()
				if type_ == 0:
					new_x += cell
					pos.setX(pos.x() + amount)
				else:
					new_y += cell
					pos.setY(pos.y() + amount)
				values.move(pos)
				loop_cells[(new_x, new_y)] = values
			new_cells[layer] = loop_cells
		self.cell = new_cells

	def adjustSize(self):
		final_width = 64
		final_height = 64

		for layer, cell_dict in self.cell.items():
			for cell in cell_dict.keys():
				calc_cell_x = cell[0] * 64 + 64
				calc_cell_y = cell[1] * 64 + 64
				if calc_cell_x > final_width:
					final_width = calc_cell_x
				if calc_cell_y > final_height:
					final_height = calc_cell_y
		self.resize(final_width, final_height)

	def removeCell(self, layer, x, y, resize=True):
		if self.cell[layer].get((x, y), None) is not None:
			self.cell[layer][(x, y)].deleteLater()
			del self.cell[layer][(x, y)]

			if resize:

				self.resize(64, 64)
				final_width = 64
				final_height = 64
				smallest_x = None
				smallest_y = None

				for layer, cell_dict in self.cell.items():
					for cell in cell_dict.keys():
						if smallest_x is None:
							smallest_x = cell[0]
						elif smallest_x > cell[0]:
							smallest_x = cell[0]
						if smallest_y is None:
							smallest_y = cell[1]
						elif smallest_y > cell[1]:
							smallest_y = cell[1]
						calc_cell_x = cell[0] * 64 + 64
						calc_cell_y = cell[1] * 64 + 64
						if calc_cell_x > final_width:
							final_width = calc_cell_x
						if calc_cell_y > final_height:
							final_height = calc_cell_y
				if smallest_x is not None and smallest_y is not None:
					self.shiftCells(0, smallest_x * -1, smallest_x * -1 * 64)
					self.shiftCells(1, smallest_y * -1, smallest_y * -1 * 64)
				self.adjustSize()

	def setCell(self, layer, x, y, widget: Base):
		if self.cell[layer].get((x, y), None) is not None:
			self.cell[layer][(x, y)].deleteLater()
		widget.move(x * 64, y * 64)
		self.cell[layer][(x, y)] = widget
