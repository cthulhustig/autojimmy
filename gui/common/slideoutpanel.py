import gui
import typing
from PyQt5 import QtCore, QtGui, QtWidgets

class _ResizeHandle(QtWidgets.QWidget):
    resized = QtCore.pyqtSignal(int)

    def __init__(
            self,
            parent: typing.Optional[QtWidgets.QWidget],
            direction: QtCore.Qt.Edge):
        super().__init__(parent)

        self._dragging = False
        self._horizontal = direction in (
            QtCore.Qt.Edge.LeftEdge,
            QtCore.Qt.Edge.RightEdge
        )
        self._deltaSign = (
            -1 if direction in (
                QtCore.Qt.Edge.RightEdge,
                QtCore.Qt.Edge.BottomEdge
            ) else 1
        )
        self._startPosition = 0
        self._startSize = 0

        handleWidth = self.style().pixelMetric(
            QtWidgets.QStyle.PixelMetric.PM_SplitterWidth,
            None,
            self)
        if self._horizontal:
            self.setFixedWidth(handleWidth)
            self.setCursor(QtCore.Qt.CursorShape.SizeHorCursor)
        else:
            self.setFixedHeight(handleWidth)
            self.setCursor(QtCore.Qt.CursorShape.SizeVerCursor)

        self.setAttribute(QtCore.Qt.WidgetAttribute.WA_Hover)

    def mousePressEvent(self, event: QtGui.QMouseEvent):
        if event.button() == QtCore.Qt.MouseButton.LeftButton:
            self._dragging = True
            self._startPosition = self._eventPosition(event)
            self._startSize = self._parentSize()
            event.accept()
            return

        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QtGui.QMouseEvent):
        if self._dragging:
            delta = self._eventPosition(event) - self._startPosition
            self.resized.emit(self._startSize + self._deltaSign * delta)
            event.accept()
            return

        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QtGui.QMouseEvent):
        if event.button() == QtCore.Qt.MouseButton.LeftButton:
            self._dragging = False
            event.accept()
            return

        super().mouseReleaseEvent(event)

    def paintEvent(self, event: QtGui.QPaintEvent):
        option = QtWidgets.QStyleOption()
        option.initFrom(self)
        if self._horizontal:
            option.state |= QtWidgets.QStyle.StateFlag.State_Horizontal

        painter = QtGui.QPainter(self)
        self.style().drawControl(
            QtWidgets.QStyle.ControlElement.CE_Splitter,
            option,
            painter,
            self)

    def _eventPosition(self, event: QtGui.QMouseEvent) -> int:
        return event.globalX() if self._horizontal else event.globalY()

    def _parentSize(self) -> int:
        parent = self.parentWidget()
        return parent.width() if self._horizontal else parent.height()

class SlideOutPanel(QtWidgets.QFrame):
    def __init__(
            self,
            parent: QtWidgets.QWidget,
            direction: QtCore.Qt.Edge = QtCore.Qt.Edge.LeftEdge):
        if direction not in (QtCore.Qt.Edge.LeftEdge, QtCore.Qt.Edge.RightEdge, QtCore.Qt.Edge.TopEdge, QtCore.Qt.Edge.BottomEdge):
            raise ValueError(f'Unsupported slide-out direction: {direction}')

        super().__init__(parent)

        self._direction = direction
        self._horizontal = direction in (QtCore.Qt.Edge.LeftEdge, QtCore.Qt.Edge.RightEdge)
        self._size = 0
        self._minSize = 0
        self._maxSize = self._parentSize()
        self._open = False
        self._sizeUpdatePending = False

        self.setFrameShape(QtWidgets.QFrame.Shape.NoFrame)
        self.setStyleSheet("""
            SlideOutPanel {{
                background-color: palette(window);
                border: 1px solid palette({colour});
            }}
        """.format(colour='light' if gui.isDarkModeEnabled() else 'dark'))

        self._resizeHandle = _ResizeHandle(self, direction)
        self._resizeHandle.resized.connect(self._setPanelSize)

        self._animation = QtCore.QPropertyAnimation(self, b'geometry', self)
        self._animation.setDuration(200)
        self._animation.setEasingCurve(QtCore.QEasingCurve.Type.OutCubic)
        self._animation.finished.connect(self._animationFinished)

        self.setGeometry(self._geometryForSize(self._size, open=False))

        # Don't pass menu events on to the parent as the contents of the
        # slide out window should be treated as a separate window. This
        # prevents the parent being notified if the user clicks on an
        # area of the slide out window that doesn't contain a control with
        # it's own context menu handling.
        self.setContextMenuPolicy(QtCore.Qt.ContextMenuPolicy.PreventContextMenu)

        parent.installEventFilter(self)
        self.installEventFilter(self)

        self.hide()

    def toggle(self):
        self.setOpen(not self._open)

    def isOpen(self) -> bool:
        return self._open

    def setOpen(self, open: bool):
        if self._open == open:
            return

        if open:
            self._updateSizeLimits()

        self._open = open
        self._animation.stop()

        if open:
            self.show()
            self.raise_()

        self._animation.setStartValue(self.geometry())
        self._animation.setEndValue(self._geometryForSize(self._size, open))

        self._animation.start()

    def resizeEvent(self, event):
        super().resizeEvent(event)

        if self._direction == QtCore.Qt.Edge.LeftEdge:
            rect = QtCore.QRect(
                self.width() - self._resizeHandle.width(),
                0,
                self._resizeHandle.width(),
                self.height())
        elif self._direction == QtCore.Qt.Edge.RightEdge:
            rect = QtCore.QRect(0, 0, self._resizeHandle.width(), self.height())
        elif self._direction == QtCore.Qt.Edge.TopEdge:
            rect = QtCore.QRect(
                0,
                self.height() - self._resizeHandle.height(),
                self.width(),
                self._resizeHandle.height())
        else:
            rect = QtCore.QRect(0, 0, self.width(), self._resizeHandle.height())

        self._resizeHandle.setGeometry(rect)
        self._resizeHandle.raise_()

    def eventFilter(self, obj: QtCore.QObject, event: QtCore.QEvent):
        if obj == self and event.type() == QtCore.QEvent.Type.LayoutRequest:
            self._scheduleSizeLimitUpdate()
        elif obj == self.parentWidget() and event.type() == QtCore.QEvent.Type.Resize:
            assert(isinstance(event, QtGui.QResizeEvent))
            self._animation.stop()

            self._maxSize = (
                event.size().width() if self._horizontal
                else event.size().height())
            minimumSize = min(self._minSize, self._maxSize)
            self._size = max(minimumSize, min(self._size, self._maxSize))
            self.setGeometry(self._geometryForSize(self._size, self._open))

            if self._open:
                self.show()
                self.raise_()
            else:
                self.hide()

        return super().eventFilter(obj, event)

    def _updateSizeLimits(self):
        layout = self.layout()

        minimumSize = layout.minimumSize() if layout is not None else QtCore.QSize()
        sizeHint = layout.sizeHint() if layout is not None else QtCore.QSize()
        self._minSize = minimumSize.width() if self._horizontal else minimumSize.height()
        self._maxSize = self._parentSize()

        suggestedSize = sizeHint.width() if self._horizontal else sizeHint.height()
        size = self._size or suggestedSize
        minimumSize = min(self._minSize, self._maxSize)
        self._setPanelSize(max(minimumSize, min(size, self._maxSize)))

    def _setPanelSize(self, size: int):
        minimumSize = min(self._minSize, self._maxSize)
        size = max(minimumSize, min(size, self._maxSize))
        if size == self._size:
            return

        self._size = size

        self._animation.stop()
        self.setGeometry(self._geometryForSize(self._size, self._open))

    def _parentSize(self) -> int:
        parent = self.parentWidget()
        return parent.width() if self._horizontal else parent.height()

    def _geometryForSize(self, size: int, open: bool) -> QtCore.QRect:
        parent = self.parentWidget()
        if self._direction == QtCore.Qt.Edge.LeftEdge:
            return QtCore.QRect(0 if open else -size, 0, size, parent.height())
        if self._direction == QtCore.Qt.Edge.RightEdge:
            x = parent.width() - size if open else parent.width()
            return QtCore.QRect(x, 0, size, parent.height())
        if self._direction == QtCore.Qt.Edge.TopEdge:
            return QtCore.QRect(0, 0 if open else -size, parent.width(), size)

        y = parent.height() - size if open else parent.height()
        return QtCore.QRect(0, y, parent.width(), size)

    def _scheduleSizeLimitUpdate(self):
        if self._sizeUpdatePending:
            return

        self._sizeUpdatePending = True
        QtCore.QTimer.singleShot(0, self._updateSizeLimitsFromLayoutRequest)

    def _updateSizeLimitsFromLayoutRequest(self):
        self._sizeUpdatePending = False
        self._updateSizeLimits()

    def _animationFinished(self):
        if not self._open:
            self.hide()
