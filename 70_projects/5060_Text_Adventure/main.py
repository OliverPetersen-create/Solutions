from PyQt6.QtCore import *
from PyQt6.QtGui import *
from PyQt6.QtWidgets import *
from assets import *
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
"""


class MainWindow(QMainWindow):

	def __init__(self):
		super(MainWindow, self).__init__()

		self.setFixedSize(QSize(1200, 700))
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

			lo = QGridLayout()
			self.central_widget.setLayout(lo)
			delLOSpace(lo)

			tb = QFrame()
			# tb.setProperty("class", "test")
			lo.addWidget(tb, 0, 0)
			lo.addItem(horizontal_spacer, 0, 1)
			lo.addItem(vertical_spacer, 1, 0)

			tb.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
			tb_lo = QGridLayout()
			tb_lo.setContentsMargins(30, 30, 30, 30)
			tb_lo.setSpacing(10)
			tb.setLayout(tb_lo)

			row = 0
			column = 0
			for asset in assets:
				label = TbAsset(self, asset)
				tb_lo.addWidget(label, row, column)
				column += 1
				if column > 1:
					row += 1
					column = 0

			self.map_widget = Map(self.central_widget)
			# self.map_widget.setMinimumSize(1000, 1000)
			self.map_widget.setProperty("class", "test")
			self.map_widget.lower()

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
		self.map_widget.removeCell(cell_x, cell_y)

	def attemptDraw(self, x, y):
		cell_x = math.floor((x - self.map_widget.pos().x()) / 64)
		cell_y = math.floor((y - self.map_widget.pos().y()) / 64)
		tile = QLabel(parent=self.map_widget)
		tile.setPixmap(self.current_asset.pixmap())
		# if cell_x < 0:
		# 	calc_cell_x = cell_x * -1 * 64 + 64
		# 	size = self.map_widget.size()
		# 	size.setWidth(size.width() + calc_cell_x)
		# 	self.map_widget.resize(size)
		# 	cell_x = 0
		self.map_widget.setCell(cell_x, cell_y, tile)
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
			self.deleteLater()
		# self.fullscreen = False
		# self.toggleFullscreen(False)
		elif m == Qt.KeyboardModifier.ControlModifier and k == Qt.Key.Key_S:
			pass

	def toggleFullscreen(self, state):
		if state:
			self.showFullScreen()
		else:
			if not self.isFullScreen():
				return
			self.showNormal()


class Map(QFrame):

	def __init__(self, parent: QWidget):
		super(Map, self).__init__(parent=parent)
		self.cell = {}

	def removeCell(self, x, y):
		if self.cell.get((x, y), None) is not None:
			self.cell[(x, y)].deleteLater()
			del self.cell[(x, y)]

	def setCell(self, x, y, widget: QWidget):
		if self.cell.get((x, y), None) is not None:
			self.cell[(x, y)].deleteLater()
		widget.move(x * 64, y * 64)
		self.cell[(x, y)] = widget


class TbAsset(QLabel):

	def __init__(self, parent, asset):
		super(TbAsset, self).__init__()
		self.parent: MainWindow = parent
		self.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Maximum)
		self.setPixmap(asset)

	def mousePressEvent(self, e: QMouseEvent):
		self.parent.current_asset = self


if __name__ == "__main__":
	game = Game()
	game.exec()
