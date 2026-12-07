from PyQt6.QtCore import *
from PyQt6.QtWidgets import *
from PyQt6.QtGui import *
from map import Map, Tile, MainWindow, delLOSpace, animation_options, Animation
from pathlib import Path
from assets import assets, loadAssets, Asset
import json
import math


editor_stylesheet = """
	QWidget[class="test"] {
		border: 3px solid red;
	}
	QLabel[class="tb_show"] {
		font-size: 20pt;
	}
	QWidget[class="editor_big_text"] {
		font-size: 30pt;
	}
	QFrame[class="editor_background"] {
		background: rgb(50, 50, 50);
		border-radius: 6px;
	}
"""

class EditorWindow(MainWindow):

	def __init__(self):
		super(EditorWindow, self).__init__()
		self.setWindowTitle("Game Editior")
		self.setStyleSheet(editor_stylesheet)

		horizontal_spacer = QSpacerItem(40, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
		vertical_spacer = QSpacerItem(40, 20, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)

		self.drag_x = None
		self.drag_y = None
		self.drag = False
		self.current_asset = None
		self.button = None
		self.DELETE_HOLD_TIMER = 1
		self.delete_hold = self.DELETE_HOLD_TIMER
		self.invisible_layers = {}

		tb_scroll = QScrollArea()
		tb_scroll.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
		tb_scroll.setWidgetResizable(True)
		tb_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

		self.layer_widget = QFrame()
		self.layer_widget.setProperty("class", "editor_background")
		self.layer_widget.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Maximum)
		layer_lo = QHBoxLayout()
		self.layer_widget.setLayout(layer_lo)
		self.lo.addWidget(self.layer_widget, 2, 0)

		self.layer_combo = QComboBox()
		layer_lo.addWidget(self.layer_combo)
		self.layer_combo.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
		self.layer_combo.currentIndexChanged.connect(self.changeLayer)

		self.layer_cb = QCheckBox()
		layer_lo.addWidget(self.layer_cb)
		layer_lo.addStretch()
		self.layer_cb.pressed.connect(self.layerHide)

		self.lo.addWidget(tb_scroll, 0, 0)
		self.lo.addItem(horizontal_spacer, 0, 1)

		self.save_widget = QFrame()
		self.save_widget.setProperty("class", "editor_background")
		self.save_widget.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
		self.save_widget.hide()
		self.lo.addWidget(self.save_widget, 2, 1)
		self.lo.addItem(horizontal_spacer, 2, 0)
		self.lo.addItem(horizontal_spacer, 2, 2)
		self.lo.addItem(vertical_spacer, 3, 1)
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

		self.tb = QWidget()
		tb_scroll.setWidget(self.tb)

		tb_lo = QGridLayout()
		tb_lo.setContentsMargins(30, 30, 30, 30)
		tb_lo.setSpacing(10)
		self.tb.setLayout(tb_lo)

		self.map_widget = Map(self.central_widget)
		self.map_widget.resize(QSize(64, 64))
		self.map_widget.setProperty("class", "test")
		self.map_widget.lower()

		self.map_widget.setLayer("background", 64, 64)
		self.map_widget.setLayer("detail", 8, 8)
		self.map_widget.setLayer("foreground", 64, 64)
		self.map_widget.setLayer("barrier", 64, 64)
		self.map_widget.setLayer("precise_barrier", 8, 8)
		self.map_widget.setLayer("utility", 64, 64)
		self.map_widget.setLayer("interactable", 64, 64)
		self.layer_combo.addItem("background")
		self.layer_combo.addItem("detail")
		self.layer_combo.addItem("foreground")
		self.layer_combo.addItem("barrier")
		self.layer_combo.addItem("precise_barrier")
		self.layer_combo.addItem("utility")
		self.layer_combo.addItem("interactable")

		self.current_layer = self.map_widget.layers["background"]

		self.updateAssets()

	def updateAssets(self):
		self.current_asset = None
		loadAssets("assets")
		row = 0
		column = 0
		for child in reversed(range(self.tb.layout().count())):
			self.tb.layout().itemAt(child).widget().deleteLater()
		for dirs in assets["editor"].values():
			for asset in dirs.values():
				label = TbAsset(asset)
				self.tb.layout().addWidget(label, row, column)
				column += 1
				if column > 1:
					row += 1
					column = 0
		self.map_widget.updateCells()

	def layerHide(self):
		if self.current_layer.isHidden():
			self.current_layer.show()
		else:
			self.current_layer.hide()

	def changeLayer(self):
		self.current_layer = self.map_widget.layers[self.layer_combo.currentText()]
		self.layer_cb.setChecked(self.current_layer.isHidden())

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
			self.delete_hold = self.DELETE_HOLD_TIMER
			self.AttemptDelete(e.pos().x(), e.pos().y(), bypass=True)

	def AttemptDelete(self, x, y, bypass=False):
		if self.layer_cb.isChecked():
			return
		if self.delete_hold > 0 and not bypass:
			self.delete_hold -= 1
			return
		self.delete_hold = self.DELETE_HOLD_TIMER
		cell_x = math.floor((x - self.map_widget.pos().x()) / self.current_layer.X_COORDINATE_MULTIPLIER)
		cell_y = math.floor((y - self.map_widget.pos().y()) / self.current_layer.Y_COORDINATE_MULTIPLIER)
		self.map_widget.removeCell(self.current_layer, cell_x, cell_y)

	def attemptDraw(self, x, y):
		if self.layer_cb.isChecked():
			return
		cell_x = math.floor((x - self.map_widget.pos().x()) / 64)
		real_cell_x = math.floor((x - self.map_widget.pos().x()) / self.current_layer.X_COORDINATE_MULTIPLIER)
		cell_y = math.floor((y - self.map_widget.pos().y()) / 64)
		real_cell_y = math.floor((y - self.map_widget.pos().y()) / self.current_layer.Y_COORDINATE_MULTIPLIER)
		tile = Tile(self.current_asset, parent=self.current_layer)

		if cell_x < 0:
			calc_cell_x = cell_x * -1 * 64
			size = self.map_widget.size()
			size.setWidth(size.width() + calc_cell_x)
			self.map_widget.resize(size)
			pos = self.map_widget.pos()
			pos.setX(pos.x() - calc_cell_x)
			self.map_widget.move(pos)
			self.map_widget.shiftCells(0, cell_x * -1, calc_cell_x)
			real_cell_x -= cell_x * self.current_layer.X_COORDINATE_MULTIPLIER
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
			real_cell_y -= cell_y * self.current_layer.Y_COORDINATE_MULTIPLIER
			cell_y = 0

		self.current_layer.setCell(real_cell_x, real_cell_y, tile)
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
		super().keyPressEvent(e)
		k = e.key()
		m = e.modifiers()
		if m == Qt.KeyboardModifier.ControlModifier and (k == Qt.Key.Key_S or k == Qt.Key.Key_F or k == Qt.Key.Key_U):
			if k == Qt.Key.Key_U:
				self.updateAssets()
				return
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

class TbAsset(QWidget):

	def __init__(self, asset: Asset):
		super(TbAsset, self).__init__()
		self.asset = asset
		self.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Maximum)
		lo = QStackedLayout()
		self.setLayout(lo)
		if asset.directory == "animations":
			self.label = Animation(asset, animation_options[asset.filename]["frames"], animation_options[asset.filename]["x"], animation_options[asset.filename]["y"], animation_options[asset.filename]["max_ticks"])
		else:
			self.label = QLabel()
			self.label.setPixmap(asset.pixmap.copy().scaled(64, 64, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
		lo.addWidget(self.label)

	def mousePressEvent(self, e: QMouseEvent):
		MainWindow.inst.current_asset = self.asset
