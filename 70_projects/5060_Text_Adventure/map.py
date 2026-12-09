import math

from PyQt6.QtWidgets import *
from PyQt6.QtGui import *
from PyQt6.QtCore import *
import json
import editor
from assets import Asset, assets, animation_options
from schedulers import startThreads
import gzip
from io import BytesIO


def delLOSpace(layout):
	layout.setContentsMargins(0, 0, 0, 0)
	layout.setSpacing(0)


def decompressBytesToString(inputBytes):
	"""
  decompress the given byte array (which must be valid
  compressed gzip data) and return the decoded text (utf-8).
	"""
	bio = BytesIO()
	stream = BytesIO(inputBytes)
	decompressor = gzip.GzipFile(fileobj=stream, mode='r')
	while True:  # until EOF
		chunk = decompressor.read(8192)
		if not chunk:
			decompressor.close()
			bio.seek(0)
			return bio.read().decode("utf-8")
		bio.write(chunk)


def compressStringToBytes(inputString):
	"""
  read the given string, encode it in utf-8,
  compress the data and return it as a byte array.
	"""
	bio = BytesIO()
	bio.write(inputString.encode("utf-8"))
	bio.seek(0)
	stream = BytesIO()
	compressor = gzip.GzipFile(fileobj=stream, mode='w')
	while True:  # until EOF
		chunk = bio.read(8192)
		if not chunk:  # EOF?
			compressor.close()
			return stream.getvalue()
		compressor.write(chunk)

def getBase(type_, directory, filename, parent=None, scaled=None, i="", pr=0) -> Base:
	if directory == "animations":
		if not assets[type_][directory].get(filename, False):
			base = Tile(assets[type_][directory].get(filename, Asset(assets["icons"]["general"]["unknown_texture.png"].asset, type_, directory, filename, path=filename)), parent=parent, scaled=scaled)
		else:
			if not animation_options.get(filename, False):
				print("No animation options for file: " + filename)
				raise BaseException("No animation options for file: " + filename)
			base = Animation(assets[type_][directory][filename], animation_options[filename]["frames"], animation_options[filename]["x"], animation_options[filename]["y"], animation_options[filename]["max_ticks"], parent=parent, scaled=scaled)
	elif directory == "utility":
		if filename == "fish.png":
			base = FishTile(assets[type_][directory][filename], parent=parent, info=i)
		if "enter_" in filename:
			base = ExitTile(assets[type_][directory][filename], parent=parent, info=i)
		if filename == "prompt.png":
			base = PromptTile(assets[type_][directory][filename], parent=parent, info=i, prompt_range=pr)
	else:
		base = Tile(assets[type_][directory].get(filename, Asset(assets["icons"]["general"]["unknown_texture.png"].asset, type_, directory, filename, path=filename)), parent=parent, scaled=scaled)
	return base

def isEditorMode() -> bool:
	return isinstance(MainWindow.inst, editor.EditorWindow)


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

		self.setMouseTracking(True)

		self.central_widget = QWidget()
		self.central_widget.setMouseTracking(True)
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

	def deleteBase(self):
		self.deleteLater()


class Tile(Base):

	def __init__(self, asset: Asset, parent=None, scaled=None):
		super(Tile, self).__init__(asset, parent=parent)
		self.setAsset(asset, scaled=scaled)

	def setAsset(self, asset: Asset, scaled=None):
		super().setAsset(asset)
		if scaled is not None:
			self.setPixmap(asset.pixmap.scaled(scaled[0], scaled[1], Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.FastTransformation))
		else:
			self.setPixmap(asset.pixmap)

class InfoTile(Tile):

	def __init__(self, asset: Asset, parent=None, info=""):
		super(InfoTile, self).__init__(asset, parent=parent)
		self.info = info


class FishTile(InfoTile):
	pass

class ExitTile(InfoTile):
	pass

class PromptTile(InfoTile):

	def __init__(self, asset: Asset, parent=None, info="", prompt_range=5):
		super(PromptTile, self).__init__(asset, parent=parent, info=info)
		self.prompt_range = prompt_range

class Logic:
	current_ticks = []


class Animation(Base):
	current_animations = []
	signal = pyqtSignal()

	def __init__(self, asset: Asset, frames, size_x, size_y, max_ticks, axis=0, start_immediately=True, scaled: tuple | None = None, reversed_=False, parent=None, show_first_frame=True):
		super(Animation, self).__init__(asset, parent=parent)
		self.signal.connect(self.progress_animation)
		self.frames = frames
		self.size_x = size_x
		self.size_y = size_y
		self.pause = not start_immediately
		self.MAX_TICKS = max_ticks
		self.scaled = scaled
		self.reversed = reversed_
		self.current_tick = 0
		self.current_frame = 0 if not reversed_ else frames - 1
		self.current_axis = axis
		self.frame_stop = None
		self.setMinimumSize(size_x, size_y)

		if show_first_frame:
			self.setDisplayedFrame(self.current_frame)
			self.current_tick = self.MAX_TICKS
			self.next_frame()

		Animation.current_animations.append(self)

	def start(self, axis=0, reversed_=False):
		self.current_tick = 0
		self.current_frame = 0 if not self.reversed else self.frames - 1
		self.current_axis = axis
		self.reversed = reversed_
		self.pause = False

	def setScaled(self, x, y):
		self.scaled = (x, y)

	def animateThrough(self, start, stop, axis=0, reversed_=False):
		self.start(reversed_=reversed_)
		self.current_axis = axis
		self.current_frame = start
		self.frame_stop = stop

	def deleteBase(self):
		Animation.current_animations.remove(self)
		super().deleteBase()

	def setNewSize(self, size_x, size_y):
		self.size_x = size_x
		self.size_y = size_y
		self.setMinimumSize(size_x, size_y)

	def copyPixmap(self, frame, axis) -> QPixmap:
		if self.scaled is None:
			return self.asset.pixmap.copy(QRect(frame * self.size_x + frame, axis * self.size_y + axis, self.size_x, self.size_y))
		return self.asset.pixmap.copy(QRect(frame * self.size_x + frame, axis * self.size_y + axis, self.size_x, self.size_y)).scaled(self.scaled[0], self.scaled[1], Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.FastTransformation)

	def setDisplayedFrame(self, frame, axis=0):
		self.setPixmap(self.copyPixmap(frame, axis))

	def tick(self):
		self.current_tick -= 1
		if self.current_tick < 1:
			self.current_tick = self.MAX_TICKS
			self.signal.emit()

	def next_frame(self):
		if not self.reversed:
			self.current_frame += 1
			if self.current_frame >= self.frames:
				self.current_frame = 0
		else:
			self.current_frame -= 1
			if self.current_frame <= -1:
				self.current_frame = self.frames - 1

	def progress_animation(self):
		self.setPixmap(self.copyPixmap(self.current_frame, self.current_axis))
		if not self.reversed:
			if self.frame_stop is not None:
				if self.current_frame >= self.frame_stop:
					self.pause = True
					self.frame_stop = None
					return
			self.next_frame()
		else:
			if self.frame_stop is not None:
				if self.current_frame <= self.frame_stop:
					self.pause = True
					self.frame_stop = None
					return
			self.next_frame()


class NotEnoughFramesException(Exception):

	def __init__(self, msg):
		super(NotEnoughFramesException, self).__init__(msg)


class Layer(QWidget):

	def __init__(self, x, y):
		super(Layer, self).__init__()
		self.setMouseTracking(True)
		self.X_COORDINATE_MULTIPLIER = x
		self.Y_COORDINATE_MULTIPLIER = y
		self.cell = {}

	def placeBaseWhenLoading(self, cell, value):
		base = getBase(value["1"], value["2"], value["0"], parent=self)
		self.setCell(cell[0], cell[1], base)
		base.show()

	def convertCellsToReferences(self) -> dict:
		new_cells = {}
		for cell, tile in self.cell.items():
			new_cells[str(cell)] = {0: tile.asset.filename, 1: tile.asset.type, 2: tile.asset.directory}
		return new_cells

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
			new_cells[(int(new_x), int(new_y))] = values
		self.cell = new_cells

	def removeCell(self, x, y) -> bool:
		if self.cell.get((x, y), None) is not None:
			widget = self.cell[(x, y)]
			del self.cell[(x, y)]
			widget.deleteBase()
			return True
		return False

	def setCell(self, x, y, widget: Base):
		if self.cell.get((x, y), None) is not None:
			self.cell[(x, y)].deleteBase()
		widget.move(x * self.X_COORDINATE_MULTIPLIER, y * self.Y_COORDINATE_MULTIPLIER)
		self.cell[(x, y)] = widget

class BarrierLayer(Layer):

	def placeBaseWhenLoading(self, cell, value):
		png = "barrier1.png" if self.X_COORDINATE_MULTIPLIER < 64 else "barrier2.png"
		for cells in eval(value):
			cell_ = eval(cells)
			base = Tile(assets["icons"]["barrier"][png], self)
			self.setCell(cell_[0], cell_[1], base)
			if isEditorMode():
				base.show()

	def convertCellsToReferences(self) -> str:
		new_cells = []
		for cell in self.cell.keys():
			new_cells.append(str(cell))
		return str(new_cells)

class UtilityLayer(Layer):

	def placeBaseWhenLoading(self, cell, value):
		val1, val2, val3, *values = value.items()
		base = getBase(val2[1], val3[1], val1[1], parent=self, **dict(values))
		self.setCell(cell[0], cell[1], base)
		if isEditorMode():
			base.show()

	def convertCellsToReferences(self) -> dict:
		new_cells = {}
		for cell, tile in self.cell.items():
			if isinstance(tile, PromptTile):
				new_cells[str(cell)] = {0: tile.asset.filename, 1: tile.asset.type, 2: tile.asset.directory, "i": tile.info, "pr": tile.prompt_range}
			else:
				new_cells[str(cell)] = {0: tile.asset.filename, 1: tile.asset.type, 2: tile.asset.directory, "i": tile.info}
		return new_cells

class Map(QFrame):

	def __init__(self, parent: QWidget):
		super(Map, self).__init__(parent=parent)
		self.layers = {}
		self.lo = QGridLayout()
		self.setMouseTracking(True)
		delLOSpace(self.lo)
		self.setLayout(self.lo)

	def setLayer(self, name, layer):
		self.lo.addWidget(layer, 0, 0)
		self.layers[name] = layer

	def loadMapFromFile(self, path):
		for layer in self.layers.values():
			for cell in layer.cell.copy().keys():
				self.removeCell(layer, cell[0], cell[1], resize=False)
		self.resize(64, 64)
		with open(path, "r") as file:
			read = file.read()
		cells_from_file = json.loads(decompressBytesToString(eval(read)))
		for layer, cell_dict in cells_from_file.items():
			real_layer = self.layers[layer]
			if isinstance(cell_dict, dict):
				for cell, value in cell_dict.items():
					new_cell = eval(cell)
					real_layer.placeBaseWhenLoading(new_cell, value)
			else:
				real_layer.placeBaseWhenLoading(0, cell_dict)

		self.adjustSize()

	def convertCellsToReferences(self):
		return_cells = {}
		for layer_name, layer in self.layers.items():
			return_cells[layer_name] = layer.convertCellsToReferences()
		return return_cells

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
