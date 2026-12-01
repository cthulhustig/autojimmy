import typing
from PyQt5 import QtWidgets, QtCore

# https://doc.qt.io/qtforpython/examples/example_widgets_layouts_flowlayout.html
class FlowLayout(QtWidgets.QLayout):
    def __init__(
            self,
            parent: typing.Optional[QtWidgets.QWidget] = None
            ) -> None:
        super().__init__(parent)

        if parent is not None:
            self.setContentsMargins(QtCore.QMargins(0, 0, 0, 0))

        self._itemList: typing.List[QtWidgets.QLayoutItem] = []

    def __del__(self) -> None:
        item = self._takeAt(0, invalidate=False)
        while item:
            item = self._takeAt(0, invalidate=False)

    def addItem(self, item: QtWidgets.QLayoutItem) -> None:
        self._itemList.append(item)
        self.invalidate()

    def count(self) -> int:
        return len(self._itemList)

    def itemAt(self, index: int) -> typing.Optional[QtWidgets.QLayoutItem]:
        if 0 <= index < len(self._itemList):
            return self._itemList[index]
        return None

    def takeAt(self, index: int) -> typing.Optional[QtWidgets.QLayoutItem]:
        return self._takeAt(index, invalidate=True)

    def expandingDirections(self) -> QtCore.Qt.Orientation:
        return QtCore.Qt.Orientation(0)

    def hasHeightForWidth(self) -> bool:
        return True

    def heightForWidth(self, width: int) -> int:
        height = self._doLayout(QtCore.QRect(0, 0, width, 0), True)
        return height

    def setGeometry(self, rect: QtCore.QRect) -> None:
        super(FlowLayout, self).setGeometry(rect)
        self._doLayout(rect, False)

    def sizeHint(self) -> QtCore.QSize:
        return self.minimumSize()

    def minimumSize(self) -> QtCore.QSize:
        size = QtCore.QSize()

        for item in self._itemList:
            size = size.expandedTo(item.minimumSize())

        margins = self.contentsMargins()
        size += QtCore.QSize(
            margins.top() + margins.bottom(),
            margins.left() + margins.right())
        return size

    def _takeAt(
            self,
            index: int,
            invalidate: bool
            ) -> typing.Optional[QtWidgets.QLayoutItem]:
        if 0 <= index < len(self._itemList):
            item = self._itemList.pop(index)
            if invalidate:
                self.invalidate()
            return item
        return None

    def _doLayout(self, rect: QtCore.QRect, testOnly: bool) -> int:
        x = rect.x()
        y = rect.y()
        lineHeight = 0
        lineItems: typing.List[typing.Tuple[QtWidgets.QLayoutItem, int, QtCore.QSize]] = []

        for item in self._itemList:
            spaceX = self.spacing()
            if spaceX < 0:
                spaceX = item.widget().style().layoutSpacing(
                    QtWidgets.QSizePolicy.ControlType.PushButton, QtWidgets.QSizePolicy.ControlType.PushButton, QtCore.Qt.Orientation.Horizontal)
            spaceY = self.spacing()
            if spaceY < 0:
                spaceY = item.widget().style().layoutSpacing(
                    QtWidgets.QSizePolicy.ControlType.PushButton, QtWidgets.QSizePolicy.ControlType.PushButton, QtCore.Qt.Orientation.Vertical)
            nextX = x + item.sizeHint().width() + spaceX
            if nextX - spaceX > rect.right() and lineHeight > 0:
                if not testOnly:
                    self._setLineGeometry(lineItems, y, lineHeight)

                x = rect.x()
                y = y + lineHeight + spaceY
                nextX = x + item.sizeHint().width() + spaceX
                lineHeight = 0
                lineItems = []

            itemSize = item.sizeHint()
            lineItems.append((item, x, itemSize))
            x = nextX
            lineHeight = max(lineHeight, itemSize.height())

        if not testOnly:
            self._setLineGeometry(lineItems, y, lineHeight)

        return y + lineHeight - rect.y()

    def _setLineGeometry(
            self,
            items: typing.List[typing.Tuple[QtWidgets.QLayoutItem, int, QtCore.QSize]],
            y: int,
            lineHeight: int
            ) -> None:
        for item, x, size in items:
            itemY = y + (lineHeight - size.height()) // 2
            item.setGeometry(QtCore.QRect(QtCore.QPoint(x, itemY), size))
