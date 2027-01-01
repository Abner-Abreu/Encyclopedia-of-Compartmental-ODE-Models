"""Unit tests for src.gui.styles — GUI style constants.

Covers that COLORS, FONTS, and SIZES dictionaries exist with expected
keys and value types.
"""

import gui.styles as styles

# ---------------------------------------------------------------------------
# COLORS
# ---------------------------------------------------------------------------


def test_colors_has_expected_keys():
    """COLORS contains the expected color keys."""
    expected_keys = {
        "background",
        "dark_background",
        "primary",
        "primary_hover",
        "secondary",
        "secondary_hover",
        "danger",
        "danger_hover",
        "text",
        "light_text",
        "border",
    }
    assert set(styles.COLORS.keys()) == expected_keys


def test_colors_values_are_hex_strings():
    """All COLORS values are hex color strings."""
    for value in styles.COLORS.values():
        assert isinstance(value, str)
        assert value.startswith("#")
        assert len(value) == 7  # #RRGGBB


# ---------------------------------------------------------------------------
# FONTS
# ---------------------------------------------------------------------------


def test_fonts_has_expected_keys():
    """FONTS contains the expected font keys."""
    expected_keys = {"title", "subtitle", "normal", "bold", "small"}
    assert set(styles.FONTS.keys()) == expected_keys


def test_fonts_values_are_tuples():
    """All FONTS values are tuples of (family, size, style...)."""
    for value in styles.FONTS.values():
        assert isinstance(value, tuple)
        assert len(value) >= 2
        assert isinstance(value[0], str)  # family
        assert isinstance(value[1], int)  # size


# ---------------------------------------------------------------------------
# SIZES
# ---------------------------------------------------------------------------


def test_sizes_has_expected_keys():
    """SIZES contains the expected size keys."""
    expected_keys = {"window_width", "window_height", "padding", "large_padding"}
    assert set(styles.SIZES.keys()) == expected_keys


def test_sizes_values_are_positive_ints():
    """All SIZES values are positive integers."""
    for value in styles.SIZES.values():
        assert isinstance(value, int)
        assert value > 0
