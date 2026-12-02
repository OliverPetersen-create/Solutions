from PyQt6.QtWidgets import *
from PyQt6.QtGui import *
from PyQt6.QtCore import *
import json
from assets import Asset, assets

def delLOSpace(layout):
	layout.setContentsMargins(0, 0, 0, 0)
	layout.setSpacing(0)

class MainWindow(QMainWindow):

	def __init__(self):
		super(MainWindow, self).__init__()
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

class Tile(QLabel):

	def __init__(self, asset: Asset, parent):
		super(Tile, self).__init__(parent=parent)
		self.asset = asset
		self.setPixmap(asset.pixmap)
		

	def setAsset(self, asset: Asset):
		self.asset = asset
		self.setPixmap(asset.pixmap)

class Map(QFrame):

	def __init__(self, parent: QWidget):
		super(Map, self).__init__(parent=parent)
		self.cell = {}
		self.layers = {}

	def setLayer(self, name, widget):
		self.layout().addWidget(widget, 0, 0)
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

	def setCell(self, layer, x, y, widget: Tile):
		if self.cell[layer].get((x, y), None) is not None:
			self.cell[layer][(x, y)].deleteLater()
		widget.move(x * 64, y * 64)
		self.cell[layer][(x, y)] = widget
