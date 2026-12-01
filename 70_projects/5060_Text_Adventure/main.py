from PyQt6.QtCore import *
from PyQt6.QtGui import *
from PyQt6.QtWidgets import *
from assets import *
from pathlib import Path
import json
import math

editor_mode = True


def delLOSpace(layout):
	layout.setContentsMargins(0, 0, 0, 0)
	layout.setSpacing(0)


class Game(QApplication):

	def __init__(self):
		super(Game, self).__init__([])
		loadAssets("assets")
		self.main_win = MainWindow()
		self.main_win.show()
		self.main_win.showFullScreen()


main_stylesheet = """
	QWidget[class="test"] {
		border: 3px solid red;
	}
	QLabel[class="tb_show"] {
		font-size: 20pt;
	}
	QWidget[class="editor_big_text"] {
		font-size: 30pt;
	}
	QFrame[class="editor_save_widget"] {
		background: rgb(50, 50, 50);
	}
"""


class MainWindow(QMainWindow):

	def __init__(self):
		super(MainWindow, self).__init__()

		self.resize(QSize(1200, 700))
		self.setMinimumSize(600, 350)
		self.setWindowTitle("Game")
		self.fullscreen = True
		self.setStyleSheet(main_stylesheet)

		horizontal_spacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
		vertical_spacer = QSpacerItem(40, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

		self.central_widget = QWidget()
		self.setCentralWidget(self.central_widget)

		if editor_mode:
			self.drag_x = None
			self.drag_y = None
			self.drag = False
			self.current_asset = None
			self.button = None
			self.invisible_layers = {}

			lo = QGridLayout()
			self.central_widget.setLayout(lo)
			delLOSpace(lo)

			tb_scroll = QScrollArea()
			tb_scroll.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
			tb_scroll.setWidgetResizable(True)
			tb_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

			self.layer_widget = QWidget()
			layer_lo = QHBoxLayout()
			self.layer_widget.setLayout(layer_lo)
			lo.addWidget(self.layer_widget, 2, 0)

			self.layer_combo = QComboBox()
			layer_lo.addWidget(self.layer_combo)
			self.layer_combo.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
			self.layer_combo.currentIndexChanged.connect(self.changeLayer)

			self.layer_cb = QCheckBox()
			layer_lo.addWidget(self.layer_cb)
			layer_lo.addStretch()
			self.layer_cb.pressed.connect(self.layerHide)

			lo.addWidget(tb_scroll, 0, 0)
			lo.addItem(horizontal_spacer, 0, 1)

			self.save_widget = QFrame()
			self.save_widget.setProperty("class", "editor_save_widget")
			self.save_widget.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
			self.save_widget.hide()
			lo.addWidget(self.save_widget, 2, 1)
			lo.addItem(horizontal_spacer, 2, 0)
			lo.addItem(horizontal_spacer, 2, 2)
			lo.addItem(vertical_spacer, 3, 1)
			save_lo = QVBoxLayout()
			delLOSpace(save_lo)
			self.save_widget.setLayout(save_lo)

			self.save_label = QLabel("Save map som")
			self.save_label.setAlignment(Qt.AlignmentFlag.AlignHCenter)
			self.save_label.setProperty("class", "editor_big_text")
			self.save_textfield = TextEdit()
			self.save_textfield.setProperty("class", "editor_big_text")
			self.save_textfield.setMaximumHeight(80)
			save_button_widget = QWidget()
			save_button_lo = QHBoxLayout()
			save_button_widget.setLayout(save_button_lo)
			cancel_btn = QPushButton("Annuller")
			cancel_btn.pressed.connect(self.cancel_save_map)
			cancel_btn.setProperty("class", "editor_big_text")
			self.save_btn = Btn("Save")
			self.save_btn.setProperty("class", "editor_big_text")
			save_button_lo.addWidget(cancel_btn)
			save_button_lo.addWidget(self.save_btn)
			save_lo.addWidget(self.save_label)
			save_lo.addWidget(self.save_textfield)
			save_lo.addWidget(save_button_widget)
			save_lo.addStretch()

			tb = QWidget()
			tb_scroll.setWidget(tb)

			tb_lo = QGridLayout()
			tb_lo.setContentsMargins(30, 30, 30, 30)
			tb_lo.setSpacing(10)
			tb.setLayout(tb_lo)

			row = 0
			column = 0
			for iterable_ in assets.values():
				for asset in iterable_.values():
					label = TbAsset(self, asset)
					tb_lo.addWidget(label, row, column)
					column += 1
					if column > 1:
						row += 1
						column = 0

			self.map_widget = Map(self.central_widget, self)
			self.map_widget.resize(QSize(64, 64))
			self.map_widget.setProperty("class", "test")
			self.map_widget.lower()
			map_widget_lo = QGridLayout()
			delLOSpace(map_widget_lo)
			self.map_widget.setLayout(map_widget_lo)

			self.tile_widget = QWidget()
			self.map_widget.setLayer("tile", self.tile_widget)

			self.barrier_widget = QWidget()
			self.map_widget.setLayer("barrier", self.barrier_widget)

			self.current_layer = "tile"

	def layerHide(self):
		if self.map_widget.layers[self.current_layer].isHidden():
			self.map_widget.layers[self.current_layer].show()
		else:
			self.map_widget.layers[self.current_layer].hide()

	def changeLayer(self):
		self.current_layer = self.layer_combo.currentText()

	def cancel_save_map(self):
		self.save_widget.hide()
		self.save_textfield.setPlainText("")

	def load_map(self):
		name = self.save_textfield.toPlainText()
		self.cancel_save_map()
		path = Path(f"maps/{name}.json")
		if path.is_file():
			self.map_widget.loadMapFromFile(path)

	def save_map(self):
		name = self.save_textfield.toPlainText()
		self.cancel_save_map()
		i = 0
		path = Path(f"maps/{name}.json")
		while path.is_file():
			i += 1
			path = Path(f"maps/{name + str(i)}.json")
		path.parent.mkdir(exist_ok=True, parents=True)
		with open(path, "w") as file:
			file.write(json.dumps(self.map_widget.convertCellsToReferences()))

	def mousePressEvent(self, e: QMouseEvent):
		k = e.button()
		self.button = e.button()
		if k == Qt.MouseButton.MiddleButton:
			self.drag = True
			self.drag_x = e.pos().x()
			self.drag_y = e.pos().y()
		if k == Qt.MouseButton.LeftButton:
			if self.current_asset is not None:
				self.attemptDraw(e.pos().x(), e.pos().y())
		if k == Qt.MouseButton.RightButton:
			self.AttemptDelete(e.pos().x(), e.pos().y())

	def AttemptDelete(self, x, y):
		cell_x = math.floor((x - self.map_widget.pos().x()) / 64)
		cell_y = math.floor((y - self.map_widget.pos().y()) / 64)
		self.map_widget.removeCell(self.current_layer, cell_x, cell_y)

	def attemptDraw(self, x, y):
		cell_x = math.floor((x - self.map_widget.pos().x()) / 64)
		cell_y = math.floor((y - self.map_widget.pos().y()) / 64)
		tile = Tile(self.current_asset, parent=self.map_widget.layers[self.current_layer])

		if cell_x < 0:
			calc_cell_x = cell_x * -1 * 64
			size = self.map_widget.size()
			size.setWidth(size.width() + calc_cell_x)
			self.map_widget.resize(size)
			pos = self.map_widget.pos()
			pos.setX(pos.x() - calc_cell_x)
			self.map_widget.move(pos)
			self.map_widget.shiftCells(0, cell_x * -1, calc_cell_x)
			cell_x = 0

		if cell_y < 0:
			calc_cell_y = cell_y * -1 * 64
			size = self.map_widget.size()
			size.setHeight(size.height() + calc_cell_y)
			self.map_widget.resize(size)
			pos = self.map_widget.pos()
			pos.setY(pos.y() - calc_cell_y)
			self.map_widget.move(pos)
			self.map_widget.shiftCells(1, cell_y * -1, calc_cell_y)
			cell_y = 0

		self.map_widget.setCell(self.current_layer, cell_x, cell_y, tile)
		tile.show()
		calc_cell_x = cell_x * 64 + 64
		calc_cell_y = cell_y * 64 + 64
		if calc_cell_x > self.map_widget.width() or calc_cell_y > self.map_widget.height():
			width = self.map_widget.width() if calc_cell_x < self.map_widget.width() else calc_cell_x
			height = self.map_widget.height() if calc_cell_y < self.map_widget.height() else calc_cell_y
			self.map_widget.resize(QSize(width if width > 63 else 64, height if height > 63 else 64))

	def mouseReleaseEvent(self, e: QMouseEvent):
		k = e.button()
		self.button = None
		if k == Qt.MouseButton.MiddleButton:
			self.drag = False
			self.drag_x = None
			self.drag_y = None

	def mouseMoveEvent(self, e: QMouseEvent):
		if self.drag and self.button == Qt.MouseButton.MiddleButton:
			diff_x = self.drag_x - e.pos().x()
			diff_y = self.drag_y - e.pos().y()
			self.drag_x = e.pos().x()
			self.drag_y = e.pos().y()
			current_pos = self.map_widget.pos()
			self.map_widget.move(QPoint(current_pos.x() - diff_x, current_pos.y() - diff_y))
		elif self.button == Qt.MouseButton.LeftButton:
			if self.current_asset is not None:
				self.attemptDraw(e.pos().x(), e.pos().y())
		elif self.button == Qt.MouseButton.RightButton:
			self.AttemptDelete(e.pos().x(), e.pos().y())

	def keyPressEvent(self, e: QKeyEvent):
		k = e.key()
		m = e.modifiers()
		if k == Qt.Key.Key_F11:
			self.fullscreen = not self.fullscreen
			self.toggleFullscreen(self.fullscreen)
		elif k == Qt.Key.Key_Escape:
			self.fullscreen = False
			self.toggleFullscreen(False)
		elif m == Qt.KeyboardModifier.ControlModifier and (k == Qt.Key.Key_S or k == Qt.Key.Key_F):
			if self.save_widget.isHidden():
				if k == Qt.Key.Key_S:
					self.save_label.setText("Save map som")
					self.save_textfield.setFunction(self.save_map)
					self.save_btn.setText("Save")
					self.save_btn.setFunction(self.save_map)
					self.save_textfield.setFocus(Qt.FocusReason.NoFocusReason)
				else:
					self.save_label.setText("Load map fra fil")
					self.save_textfield.setFunction(self.load_map)
					self.save_btn.setText("Load")
					self.save_btn.setFunction(self.load_map)
					self.save_textfield.setFocus(Qt.FocusReason.NoFocusReason)
				self.save_widget.show()

	def toggleFullscreen(self, state):
		if state:
			self.showFullScreen()
		else:
			if not self.isFullScreen():
				return
			self.showNormal()

class Btn(QPushButton):

	def __init__(self, text):
		super(Btn, self).__init__(text)
		self.func = None

	def setFunction(self, func):
		self.func = func

	def mousePressEvent(self, e, /):
		self.func()


class TextEdit(QPlainTextEdit):

	def __init__(self):
		super(TextEdit, self).__init__()
		self.func = None

	def setFunction(self, func):
		self.func = func

	def keyPressEvent(self, e: QKeyEvent):
		k = e.key()
		if k == Qt.Key.Key_Enter or k == Qt.Key.Key_Return:
			self.func()
			e.ignore()
			return
		super().keyPressEvent(e)

class Tile(QLabel):

	def __init__(self, asset: Asset, parent):
		super(Tile, self).__init__(parent=parent)
		self.asset = asset
		self.setPixmap(asset.pixmap)

class Map(QFrame):

	def __init__(self, parent: QWidget, inst: MainWindow):
		super(Map, self).__init__(parent=parent)
		self.inst = inst
		self.cell = {}
		self.layers = {}

	def setLayer(self, name, widget):
		self.layout().addWidget(widget, 0, 0)
		self.cell[name] = {}
		self.layers[name] = widget
		self.inst.layer_combo.addItem(name)

	def loadMapFromFile(self, path):
		for layer, cell_dict in self.cell.copy().items():
			for cell in cell_dict.copy().keys():
				self.removeCell(layer, cell[0], cell[1])
		self.resize(64, 64)
		with open(path, "r") as file:
			cells_from_file = json.loads(file.read())
		for layer, cell_dict in cells_from_file.items():
			new_cell_dict = {}
			for cell, value in cell_dict.items():
				new_cell = eval(cell)
				new_cell_dict[new_cell] = self._placeTileWhenLoading(layer, new_cell, value)
			self.cell[layer] = new_cell_dict

	def _placeTileWhenLoading(self, layer, cell, value) -> Tile:
		tile = Tile(assets["tiles"][value], self.layers[layer])
		self.setCell(layer, cell[0], cell[1], tile)
		tile.show()

		calc_cell_x = cell[0] * 64 + 64
		calc_cell_y = cell[1] * 64 + 64
		if calc_cell_x > self.width() or calc_cell_y > self.height():
			width = self.width() if calc_cell_x < self.width() else calc_cell_x
			height = self.height() if calc_cell_y < self.height() else calc_cell_y
			self.resize(QSize(width if width > 63 else 64, height if height > 63 else 64))
		return tile

	def convertCellsToReferences(self):
		return_cells = {}
		for layer, cell_dict in self.cell.items():
			new_cells = {}
			for cell, widget in cell_dict.items():
				new_cells[str(cell)] = widget.asset.asset.split("\\")[-1]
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

	def removeCell(self, layer, x, y):
		if self.cell[layer].get((x, y), None) is not None:
			self.cell[layer][(x, y)].deleteLater()
			del self.cell[layer][(x, y)]

	def setCell(self, layer, x, y, widget: Tile):
		if self.cell[layer].get((x, y), None) is not None:
			self.cell[layer][(x, y)].deleteLater()
		widget.move(x * 64, y * 64)
		self.cell[layer][(x, y)] = widget


class TbAsset(QLabel):

	def __init__(self, inst: MainWindow, asset: Asset):
		super(TbAsset, self).__init__()
		self.asset = asset
		self.inst = inst
		self.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Maximum)
		self.setPixmap(asset.pixmap)

	def mousePressEvent(self, e: QMouseEvent):
		self.inst.current_asset = self.asset


if __name__ == "__main__":
	game = Game()
	game.exec()
