import enum

class LabelSize(enum.Enum):
    Small = 0
    Large = 1

class TextAlignment(enum.Enum):
    Baseline = 0
    Center = 1
    TopLeft = 2
    TopCenter = 3
    TopRight = 4
    CenterLeft = 5
    CenterRight = 6
    BottomLeft = 7
    BottomCenter = 8
    BottomRight = 9