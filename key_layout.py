"""Physical key labels for a configurable, deliberate single-press experiment."""
LAPTOP_KEYS = (
    'Esc', *(f'F{i}' for i in range(1, 13)), 'Print Screen', 'Insert', 'Delete',
    '`', *tuple('1234567890'), '-', '=', 'Backspace',
    'Tab', *tuple('QWERTYUIOP'), '[', ']', '\\',
    'Caps Lock', *tuple('ASDFGHJKL'), ';', "'", 'Enter',
    'Left Shift', *tuple('ZXCVBNM'), ',', '.', '/', 'Right Shift',
    'Left Ctrl', 'Fn', 'Left Windows', 'Left Alt', 'Space', 'Right Alt',
    'Right Windows', 'Menu', 'Right Ctrl', 'Home', 'End', 'Page Up', 'Page Down',
    'Left Arrow', 'Up Arrow', 'Down Arrow', 'Right Arrow',
)
EXTRA_KEYS = ('Scroll Lock', 'Pause', 'Num Lock', 'Numpad /', 'Numpad *', 'Numpad -',
    'Numpad 7', 'Numpad 8', 'Numpad 9', 'Numpad +', 'Numpad 4', 'Numpad 5', 'Numpad 6',
    'Numpad 1', 'Numpad 2', 'Numpad 3', 'Numpad Enter', 'Numpad 0', 'Numpad .', 'ISO extra key')
ALL_KEYS = LAPTOP_KEYS + EXTRA_KEYS
assert len(set(ALL_KEYS)) == len(ALL_KEYS)
