"""
Pastel color theme and styling constants for EAAD Inventory System
"""

# Pastel Color Palette
COLORS = {
    # Primary pastel colors
    'pastel_blue': '#AEC6CF',
    'pastel_pink': '#FFB6C1',
    'pastel_green': '#B4E7CE',
    'pastel_yellow': '#FFFACD',
    'pastel_lavender': '#E6E6FA',
    'pastel_peach': '#FFDAB9',
    'pastel_mint': '#C7EFCF',

    # UI specific colors
    'bg_primary': '#F0F4F8',      # Light blue-grey background
    'bg_secondary': '#FFFFFF',     # White background
    'bg_card': '#E8F4F8',          # Light card background
    'bg_hover': '#D4E7F4',         # Hover state

    # Text colors
    'text_primary': '#2C3E50',     # Dark blue-grey
    'text_secondary': '#546E7A',   # Medium grey
    'text_light': '#78909C',       # Light grey

    # Accent colors
    'accent_blue': '#87CEEB',      # Sky blue
    'accent_green': '#98D8C8',     # Mint green
    'accent_warning': '#FFE4B5',   # Moccasin (warning)
    'accent_danger': '#FFB6B9',    # Light pink (danger)
    'accent_success': '#B4E7CE',   # Pastel green (success)

    # Border colors
    'border_light': '#E0E7ED',
    'border_medium': '#B8C5D0',
}

# Font configurations
FONTS = {
    'heading': ('Segoe UI', 16, 'bold'),
    'subheading': ('Segoe UI', 12, 'bold'),
    'normal': ('Segoe UI', 10),
    'small': ('Segoe UI', 9),
    'button': ('Segoe UI', 10, 'bold'),
}

# Padding and spacing
SPACING = {
    'xs': 5,
    'sm': 10,
    'md': 15,
    'lg': 20,
    'xl': 30,
}

# Button styles
BUTTON_STYLE = {
    'bg': COLORS['accent_blue'],
    'fg': COLORS['text_primary'],
    'activebackground': COLORS['bg_hover'],
    'relief': 'flat',
    'padx': SPACING['md'],
    'pady': SPACING['sm'],
    'font': FONTS['button'],
    'cursor': 'hand2',
}

BUTTON_SUCCESS = {
    **BUTTON_STYLE,
    'bg': COLORS['accent_success'],
}

BUTTON_DANGER = {
    **BUTTON_STYLE,
    'bg': COLORS['accent_danger'],
}

BUTTON_WARNING = {
    **BUTTON_STYLE,
    'bg': COLORS['accent_warning'],
}

# Entry/Input field styles
ENTRY_STYLE = {
    'bg': COLORS['bg_secondary'],
    'fg': COLORS['text_primary'],
    'relief': 'solid',
    'borderwidth': 1,
    'font': FONTS['normal'],
}

# Label styles
LABEL_STYLE = {
    'bg': COLORS['bg_primary'],
    'fg': COLORS['text_primary'],
    'font': FONTS['normal'],
}

LABEL_HEADING = {
    'bg': COLORS['bg_primary'],
    'fg': COLORS['text_primary'],
    'font': FONTS['heading'],
}

LABEL_SUBHEADING = {
    'bg': COLORS['bg_primary'],
    'fg': COLORS['text_secondary'],
    'font': FONTS['subheading'],
}

# Frame styles
FRAME_STYLE = {
    'bg': COLORS['bg_primary'],
}

CARD_STYLE = {
    'bg': COLORS['bg_card'],
    'relief': 'flat',
    'borderwidth': 1,
}

# Treeview (table) style configuration
# Note: Treeview requires style configuration through ttk.Style
TREEVIEW_COLORS = {
    'background': COLORS['bg_secondary'],
    'fieldbackground': COLORS['bg_secondary'],
    'foreground': COLORS['text_primary'],
    'selected_bg': COLORS['accent_blue'],
    'selected_fg': COLORS['text_primary'],
}
