"""Encounter screen checks. Dialogue, the continue arrow, and the command menu."""

import time
from difflib import SequenceMatcher
from pathlib import Path

from PIL import Image

from pkbt.assert_log import duplicate_failed_screenshot
from pkbt.console import for_console
from pkbt.session.instances import InstanceSlot, slot_dir
from pkbt.image.image_processing import get_pixel_hex, pixel_hex, pixel_hex_when_ready
from pkbt.image.tesseract import capture_screenshot_and_read_text, read_text
from pkbt.screen.species import SPECIES

# The message pane beside FIGHT / BAG / POKEMON / RUN.
ENCOUNTER_TEXT_BOX = (10, 121, 118, 151)
# The wide box used by "Wild X appeared!" before the command menu opens.
FULL_DIALOGUE_BOX = (10, 121, 230, 151)
# Status text on the player's encounter panel, inside the frame.
PLAYER_PKMN_STATUS_BOX = (142, 96, 162, 107)
# FIGHT is top-left, BAG top-right, POKEMON bottom-left, RUN bottom-right.
ENCOUNTER_MENU_OPTIONS = ("FIGHT", "BAG", "POKEMON", "RUN")
ENCOUNTER_MENU_CURSOR_HEX = "#293131"
# Wild status panel name row, before the level (includes trailing gender glyph).
WILD_POKEMON_NAME_BOX = (20, 21, 81, 29)
# Cream fill behind status-panel letters; used when masking gender glyphs.
_WILD_POKEMON_NAME_BG = (247, 239, 206)
# Red remnant on the wild Pokemon HP bar when HP is low.
WILD_POKEMON_LOW_HP_PIXEL = (52, 35)
WILD_POKEMON_LOW_HP_HEX = "#ff5a39"
# Grey fill of the SLP status badge on the opponent panel.
WILD_POKEMON_SLEEPING_PIXEL = (22, 35)
WILD_POKEMON_SLEEPING_HEX = "#a5a58c"
# OCR of status-panel names is fuzzy; same bar as fight-menu move matching.
_WILD_POKEMON_NAME_MATCH = 0.7
# Cursor pixel for each option. Grid coords are (column, row).
_ENCOUNTER_MENU_ROWS = (
    ((132, 128), (0, 0)),
    ((187, 128), (1, 0)),
    ((132, 144), (0, 1)),
    ((187, 144), (1, 1)),
)

def encounter_dialogue_arrow_is_visible(path, take_screenshot=None, timeout=2.0) -> bool:
    """True when the red continue arrow is showing in the message box.

    The arrow stays on one row. Its horizontal position follows the text, so
    the row is scanned from x=10 through x=230.

    Pass take_screenshot to wait for a new capture. Without it, path is read as it is.
    """
    dialogue_arrow_y = 127
    dialogue_arrow_x_start = 10
    dialogue_arrow_x_end = 230
    dialogue_arrow_rgb = (255, 0, 0)
    if take_screenshot is not None:
        pixel_hex_when_ready(path, dialogue_arrow_x_start, dialogue_arrow_y, take_screenshot, timeout)
    with Image.open(path) as im:
        rgb = im.convert("RGB")
        for x in range(dialogue_arrow_x_start, dialogue_arrow_x_end + 1):
            if rgb.getpixel((x, dialogue_arrow_y)) == dialogue_arrow_rgb:
                return True
    return False

def assert_encounter_dialogue_arrow_is_visible(slot: InstanceSlot, timeout=2.0) -> None:
    """Raise if the red continue arrow is not showing.

    A fresh screenshot is scanned on the arrow's row, from x=10 through x=230.
    """
    path = slot_dir(slot.idx) / f"{slot.idx}.png"
    visible = encounter_dialogue_arrow_is_visible(
        path,
        lambda: slot.orch.client.save_screenshot_to_file(f"{slot.idx}.png"),
        timeout,
    )
    if visible:
        return
    duplicate_failed_screenshot(slot.idx, assert_encounter_dialogue_arrow_is_visible.__name__)
    raise Exception(f'Failed {assert_encounter_dialogue_arrow_is_visible.__name__}. The red continue arrow is not showing')

def _species_from_wild_appeared_dialogue(raw: str) -> str:
    """Species substring from a "Wild X appeared!" OCR string, or ""."""
    text = "".join(raw.split()).upper()
    prefix = "WILD"
    for suffix in ("APPEARED!", "OPPEORED!"):
        if text.startswith(prefix) and text.endswith(suffix):
            return text[len(prefix):-len(suffix)]
    return ""

def _read_encounter_dialogue_wild_encounter(slot: InstanceSlot, timeout=2.0) -> tuple[str, str]:
    """Return (species, dialogue). Species is "" when the message does not match."""
    raw = capture_screenshot_and_read_text(slot, FULL_DIALOGUE_BOX, timeout)
    return _species_from_wild_appeared_dialogue(raw), raw

def encounter_dialogue_entered_wild_encounter(slot: InstanceSlot, timeout=2.0) -> str:
    """Species from "Wild X appeared!", or "" when that message is not showing.

    A fresh screenshot is read from the full encounter dialogue box. Spaces are
    removed before the match. Tesseract sometimes reads APPEARED as OPPEORED.
    The species is resolved against SPECIES when possible.
    """
    name, _raw = _read_encounter_dialogue_wild_encounter(slot, timeout)
    return _resolve_wild_pokemon_name(name) if name else ""

def assert_encounter_dialogue_entered_wild_encounter(slot: InstanceSlot, timeout=2.0) -> None:
    """Raise unless the continue arrow is showing and the text is "Wild X appeared!".

    The arrow is required first so the message is not read while it is still printing.
    """
    assert_encounter_dialogue_arrow_is_visible(slot, timeout)
    name, raw = _read_encounter_dialogue_wild_encounter(slot, timeout)
    if not name:
        duplicate_failed_screenshot(slot.idx, assert_encounter_dialogue_entered_wild_encounter.__name__)
        raise Exception(f'Failed {assert_encounter_dialogue_entered_wild_encounter.__name__}. Dialogue text is "{for_console(raw)}" instead of "Wild X appeared!"')

def assert_encounter_is_prompting_player(slot: InstanceSlot, timeout=2.0) -> None:
    """Raise unless the encounter command menu is open.

    The message pane then starts with "What will". A fresh screenshot is read
    from ENCOUNTER_TEXT_BOX. Tesseract sometimes reads What as Whot.
    """
    raw = capture_screenshot_and_read_text(slot, ENCOUNTER_TEXT_BOX, timeout)
    text = "".join(raw.split()).upper()
    if text.startswith("WHATWILL") or text.startswith("WHOTWILL"):
        return
    duplicate_failed_screenshot(slot.idx, assert_encounter_is_prompting_player.__name__)
    raise Exception(f'Failed {assert_encounter_is_prompting_player.__name__}. Encounter text is "{for_console(raw)}" instead of containing "What will"')

def poke_ball_succeeded(slot: InstanceSlot, timeout=2.0) -> bool:
    """True when the catch dialogue shows Gotcha!.

    A fresh screenshot is read from FULL_DIALOGUE_BOX. Tesseract sometimes
    reads Gotcha as Gotcho.
    """
    raw = capture_screenshot_and_read_text(slot, FULL_DIALOGUE_BOX, timeout)
    text = "".join(raw.split()).upper()
    return "GOTCHA" in text or "GOTCHO" in text

def assert_poke_ball_succeeded(slot: InstanceSlot, timeout=2.0) -> None:
    """Raise unless the catch dialogue shows Gotcha!.

    A fresh screenshot is read from FULL_DIALOGUE_BOX. Tesseract sometimes
    reads Gotcha as Gotcho.
    """
    raw = capture_screenshot_and_read_text(slot, FULL_DIALOGUE_BOX, timeout)
    text = "".join(raw.split()).upper()
    if "GOTCHA" in text or "GOTCHO" in text:
        return
    duplicate_failed_screenshot(slot.idx, assert_poke_ball_succeeded.__name__)
    raise Exception(f'Failed {assert_poke_ball_succeeded.__name__}. Dialogue text is "{for_console(raw)}" instead of containing "Gotcha!"')

def is_on_successfully_ran_away_dialogue(slot: InstanceSlot, timeout=2.0) -> bool:
    """True when the run dialogue shows Got away safely!.

    A fresh screenshot is read from FULL_DIALOGUE_BOX. Tesseract sometimes
    reads away/safely as owoy/sofely.
    """
    raw = capture_screenshot_and_read_text(slot, FULL_DIALOGUE_BOX, timeout)
    text = "".join(raw.split()).upper()
    return "GOTAWAYSAFELY" in text or "GOTOWOYSOFELY" in text

def assert_on_successfully_ran_away_dialogue(slot: InstanceSlot, timeout=2.0) -> None:
    """Raise unless the run dialogue shows Got away safely!.

    A fresh screenshot is read from FULL_DIALOGUE_BOX. Tesseract sometimes
    reads away/safely as owoy/sofely.
    """
    raw = capture_screenshot_and_read_text(slot, FULL_DIALOGUE_BOX, timeout)
    text = "".join(raw.split()).upper()
    if "GOTAWAYSAFELY" in text or "GOTOWOYSOFELY" in text:
        return
    duplicate_failed_screenshot(slot.idx, assert_on_successfully_ran_away_dialogue.__name__)
    raise Exception(
        f'Failed {assert_on_successfully_ran_away_dialogue.__name__}. Dialogue text is '
        f'"{for_console(raw)}" instead of containing "Got away safely!"'
    )

def assert_not_on_successfully_ran_away_dialogue(slot: InstanceSlot, timeout=2.0) -> None:
    """Raise if the run dialogue still shows Got away safely!."""
    if not is_on_successfully_ran_away_dialogue(slot, timeout):
        return
    duplicate_failed_screenshot(slot.idx, assert_not_on_successfully_ran_away_dialogue.__name__)
    raise Exception(
        f'Failed {assert_not_on_successfully_ran_away_dialogue.__name__}. '
        f'The Got away safely! dialogue is showing'
    )

def is_on_encounter_catch_nickname_prompt(slot: InstanceSlot, timeout=2.0) -> bool:
    """True when the catch nickname prompt is showing.

    The dialogue then starts with "Give a nickname". A fresh screenshot is read
    from FULL_DIALOGUE_BOX. Tesseract sometimes reads nickname as nicknome.
    """
    raw = capture_screenshot_and_read_text(slot, FULL_DIALOGUE_BOX, timeout)
    text = "".join(raw.split()).upper()
    return text.startswith("GIVE") and ("NICKNAME" in text or "NICKNOME" in text)

def assert_on_encounter_catch_nickname_prompt(slot: InstanceSlot, timeout=2.0) -> None:
    """Raise unless the catch nickname prompt is showing.

    The dialogue must start with "Give a nickname". A fresh screenshot is read
    from FULL_DIALOGUE_BOX. Tesseract sometimes reads nickname as nicknome.
    """
    raw = capture_screenshot_and_read_text(slot, FULL_DIALOGUE_BOX, timeout)
    text = "".join(raw.split()).upper()
    if text.startswith("GIVE") and ("NICKNAME" in text or "NICKNOME" in text):
        return
    duplicate_failed_screenshot(slot.idx, assert_on_encounter_catch_nickname_prompt.__name__)
    raise Exception(f'Failed {assert_on_encounter_catch_nickname_prompt.__name__}. Dialogue text is "{for_console(raw)}" instead of containing "Give a nickname"')

def assert_not_on_encounter_catch_nickname_prompt(slot: InstanceSlot, timeout=2.0) -> None:
    """Raise if the catch nickname prompt is showing.

    The prompt is showing when the dialogue starts with "Give a nickname".
    """
    if not is_on_encounter_catch_nickname_prompt(slot, timeout):
        return
    duplicate_failed_screenshot(slot.idx, assert_not_on_encounter_catch_nickname_prompt.__name__)
    raise Exception(f'Failed {assert_not_on_encounter_catch_nickname_prompt.__name__}. The catch nickname prompt is showing')

def wild_pokemon_name(slot: InstanceSlot, timeout=2.0) -> str:
    """Species name for the current wild encounter, or "" when unreadable.

    Prefers the status-panel name after masking pink/blue gender glyphs in
    WILD_POKEMON_NAME_BOX. If that does not resolve to SPECIES, falls back to
    "Wild X appeared!" dialogue on the same screenshot.
    """
    path = _capture_slot_screenshot(slot, timeout)
    status_raw = _read_wild_status_name(path)
    name = _resolve_wild_pokemon_name(status_raw)
    if name in SPECIES:
        return name
    dial_raw = read_text(path, FULL_DIALOGUE_BOX)
    dial_name = _species_from_wild_appeared_dialogue(dial_raw)
    if dial_name:
        resolved = _resolve_wild_pokemon_name(dial_name)
        if resolved:
            return resolved
    return name

def assert_wild_pokemon_name(slot: InstanceSlot, timeout=2.0) -> str:
    """Raise unless a species name can be read for the wild encounter.

    Returns the resolved SPECIES key on success.
    """
    path = _capture_slot_screenshot(slot, timeout)
    status_raw = _read_wild_status_name(path)
    name = _resolve_wild_pokemon_name(status_raw)
    if name not in SPECIES:
        dial_raw = read_text(path, FULL_DIALOGUE_BOX)
        dial_name = _species_from_wild_appeared_dialogue(dial_raw)
        if dial_name:
            name = _resolve_wild_pokemon_name(dial_name)
    if name in SPECIES:
        return name
    duplicate_failed_screenshot(slot.idx, assert_wild_pokemon_name.__name__)
    raise Exception(
        f'Failed {assert_wild_pokemon_name.__name__}. Wild name text is '
        f'"{for_console(status_raw)}" instead of a known species'
    )

def _capture_slot_screenshot(slot: InstanceSlot, timeout=2.0) -> Path:
    """Save .session/<slot>/<slot>.png and return its path once readable."""
    filename = f"{slot.idx}.png"
    path = slot_dir(slot.idx) / filename
    try:
        path.unlink()
    except OSError:
        pass
    slot.orch.client.save_screenshot_to_file(filename)
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with Image.open(path) as im:
                im.load()
            return path
        except (OSError, ValueError):
            time.sleep(0.05)
    raise TimeoutError(f"Screenshot {path.name} was not saved")

def _read_wild_status_name(path: Path) -> str:
    """OCR the wild status name row with gender glyphs painted out."""
    with Image.open(path) as im:
        return read_text(_mask_wild_status_name_chromatics(im), WILD_POKEMON_NAME_BOX)

def _mask_wild_status_name_chromatics(image: Image.Image) -> Image.Image:
    """Copy of image with pink/blue gender pixels in the name box set to cream.

    Short names leave the gender glyph well inside WILD_POKEMON_NAME_BOX, and
    those colored pixels scramble Tesseract more than black letters do.
    """
    out = image.convert("RGB").copy()
    left, top, right, bottom = WILD_POKEMON_NAME_BOX
    for y in range(top, bottom):
        for x in range(left, right):
            pixel = out.getpixel((x, y))
            if not isinstance(pixel, tuple) or len(pixel) < 3:
                continue
            r, g, b = int(pixel[0]), int(pixel[1]), int(pixel[2])
            if r < 90 and g < 90 and b < 90:
                continue
            if r > 180 and g > 160 and b > 120 and abs(r - g) < 40:
                continue
            if max(abs(r - g), abs(r - b), abs(g - b)) >= 40:
                out.putpixel((x, y), _WILD_POKEMON_NAME_BG)
    return out

def _resolve_wild_pokemon_name(raw: str) -> str:
    """Map OCR of a wild name to a SPECIES key when possible."""
    compact = "".join(raw.split()).upper()
    letters = "".join(c for c in compact if "A" <= c <= "Z")
    for candidate in (compact, letters):
        if candidate and candidate in SPECIES:
            return candidate
    for species_name, species in SPECIES.items():
        if not species.other_names:
            continue
        for other in species.other_names:
            other_compact = "".join(other.split()).upper()
            other_letters = "".join(c for c in other_compact if "A" <= c <= "Z")
            if compact == other_compact or letters == other_letters or letters == other_compact:
                return species_name
    if not letters:
        return ""
    best_name = ""
    best_score = 0.0
    for species_name in SPECIES:
        score = SequenceMatcher(None, letters, species_name).ratio()
        if score > best_score:
            best_score = score
            best_name = species_name
    if best_score >= _WILD_POKEMON_NAME_MATCH:
        return best_name
    return letters

def assert_wild_pokemon_low_hp(slot: InstanceSlot, timeout=2.0) -> None:
    """Raise unless the wild Pokemon HP bar is in the low/red zone.

    Pixel WILD_POKEMON_LOW_HP_PIXEL on the opponent status panel is
    WILD_POKEMON_LOW_HP_HEX when HP is low.
    """
    color = get_pixel_hex(slot, WILD_POKEMON_LOW_HP_PIXEL, timeout)
    if color == WILD_POKEMON_LOW_HP_HEX:
        return
    duplicate_failed_screenshot(slot.idx, assert_wild_pokemon_low_hp.__name__)
    raise Exception(f'Failed {assert_wild_pokemon_low_hp.__name__}. Pixel color at {WILD_POKEMON_LOW_HP_PIXEL} is {color} instead of {WILD_POKEMON_LOW_HP_HEX}')

def wild_pokemon_status(slot: InstanceSlot, timeout=2.0) -> str:
    """Return the wild Pokemon major status, or "" when none is recognized.

    The badge sits under the name on the opponent panel. Pixel
    WILD_POKEMON_SLEEPING_PIXEL is sampled for the known fills.

    Known:
    - "SLP" when the grey sleep badge is showing
    - "" when no recognized badge is showing

    TODO: PSN - hex when the poison badge is showing
    TODO: PAR - hex when the paralysis badge is showing
    TODO: BRN - hex when the burn badge is showing
    TODO: FRZ - hex when the freeze badge is showing
    """
    color = get_pixel_hex(slot, WILD_POKEMON_SLEEPING_PIXEL, timeout)
    if color == WILD_POKEMON_SLEEPING_HEX:
        return "SLP"
    # TODO: PSN
    # TODO: PAR
    # TODO: BRN
    # TODO: FRZ
    return ""

def assert_wild_pokemon_sleeping(slot: InstanceSlot, timeout=2.0) -> None:
    """Raise unless the wild Pokemon has the SLP status badge.

    Pixel WILD_POKEMON_SLEEPING_PIXEL on the opponent status panel is
    WILD_POKEMON_SLEEPING_HEX when the grey SLP badge is showing.
    """
    status = wild_pokemon_status(slot, timeout)
    if status == "SLP":
        return
    duplicate_failed_screenshot(slot.idx, assert_wild_pokemon_sleeping.__name__)
    raise Exception(
        f'Failed {assert_wild_pokemon_sleeping.__name__}. Wild status is '
        f'"{for_console(status)}" instead of "SLP"'
    )

def _normalize_encounter_menu_option(option: str) -> str:
    wanted = " ".join(option.split()).upper().replace("É", "E").replace("é", "E")
    return wanted.replace(" ", "")

def encounter_menu_option_index(option: str) -> int:
    """Index of a encounter menu option. FIGHT is 0 and RUN is 3."""
    wanted = _normalize_encounter_menu_option(option)
    try:
        return ENCOUNTER_MENU_OPTIONS.index(wanted)
    except ValueError:
        raise ValueError(f"Unknown encounter menu option {option}") from None

def encounter_menu_option_cursor(index: int) -> tuple[int, int]:
    """Cursor pixel for a encounter menu option. FIGHT is 0 and RUN is 3."""
    if index < 0 or index >= len(_ENCOUNTER_MENU_ROWS):
        raise ValueError(f"Unknown encounter menu option row {index}") from None
    return _ENCOUNTER_MENU_ROWS[index][0]

def encounter_menu_option_grid(index: int) -> tuple[int, int]:
    """Column and row for a encounter menu option. FIGHT is (0, 0) and RUN is (1, 1)."""
    if index < 0 or index >= len(_ENCOUNTER_MENU_ROWS):
        raise ValueError(f"Unknown encounter menu option row {index}") from None
    return _ENCOUNTER_MENU_ROWS[index][1]

def encounter_menu_selected_option(slot: InstanceSlot, timeout=2.0) -> str | None:
    """Return the selected encounter menu option, or None.

    The command menu is confirmed open first. The cursor pixels are then read
    from that same screenshot.
    """
    raw = capture_screenshot_and_read_text(slot, ENCOUNTER_TEXT_BOX, timeout)
    text = "".join(raw.split()).upper()
    if not (text.startswith("WHATWILL") or text.startswith("WHOTWILL")):
        return None
    path = slot_dir(slot.idx) / f"{slot.idx}.png"
    for name, ((x, y), _grid) in zip(ENCOUNTER_MENU_OPTIONS, _ENCOUNTER_MENU_ROWS):
        if pixel_hex(path, x, y) == ENCOUNTER_MENU_CURSOR_HEX:
            return name
    return None

def assert_encounter_menu_option_is_selected(slot: InstanceSlot, option: str, timeout=2.0) -> None:
    """Raise unless the encounter command menu is open and option is selected.

    FIGHT, BAG, POKEMON, and RUN are the options. The message pane is read first.
    The cursor pixel for option is then read from that same screenshot.
    """
    wanted = _normalize_encounter_menu_option(option)
    index = encounter_menu_option_index(wanted)
    raw = capture_screenshot_and_read_text(slot, ENCOUNTER_TEXT_BOX, timeout)
    text = "".join(raw.split()).upper()
    if not (text.startswith("WHATWILL") or text.startswith("WHOTWILL")):
        duplicate_failed_screenshot(slot.idx, assert_encounter_menu_option_is_selected.__name__)
        raise Exception(f'Failed {assert_encounter_menu_option_is_selected.__name__}. Encounter text is "{for_console(raw)}" instead of containing "What will"')
    path = slot_dir(slot.idx) / f"{slot.idx}.png"
    x, y = encounter_menu_option_cursor(index)
    if pixel_hex(path, x, y) == ENCOUNTER_MENU_CURSOR_HEX:
        return
    selected = None
    for name, ((cx, cy), _grid) in zip(ENCOUNTER_MENU_OPTIONS, _ENCOUNTER_MENU_ROWS):
        if pixel_hex(path, cx, cy) == ENCOUNTER_MENU_CURSOR_HEX:
            selected = name
            break
    duplicate_failed_screenshot(slot.idx, assert_encounter_menu_option_is_selected.__name__)
    raise Exception(f'Failed {assert_encounter_menu_option_is_selected.__name__}. Selected option is "{for_console(selected)}" instead of expected "{for_console(wanted)}"')

# "PP" on the move-info pane while the fight move grid is open.
FIGHT_MENU_PP_TEXT_BOX = (168, 120, 192, 134)
# Cursor pixel, move-name box, then (column, row). Slot 0 is top-left.
_FIGHT_MENU_ROWS = (
    ((11, 128), (15, 122, 78, 132), (0, 0)),
    ((83, 128), (87, 122, 158, 132), (1, 0)),
    ((11, 144), (15, 138, 78, 148), (0, 1)),
    ((83, 144), (87, 138, 158, 148), (1, 1)),
)

def _normalize_fight_move_name(name: str) -> str:
    return "".join(ch for ch in name.upper() if ch.isalnum())

def _fight_move_name_score(raw: str, wanted: str) -> float:
    a = _normalize_fight_move_name(raw)
    b = _normalize_fight_move_name(wanted)
    if not a or not b:
        return 0.0
    if a == b or b in a or a in b:
        return 1.0
    return SequenceMatcher(None, a, b).ratio()

def in_fight_menu(slot: InstanceSlot, timeout=2.0) -> bool:
    """True when the fight move menu is open.

    The move-info pane then shows PP. A fresh screenshot is read from
    FIGHT_MENU_PP_TEXT_BOX.
    """
    raw = capture_screenshot_and_read_text(slot, FIGHT_MENU_PP_TEXT_BOX, timeout)
    return "PP" in "".join(raw.split()).upper()

def assert_in_fight_menu(slot: InstanceSlot, timeout=2.0) -> None:
    """Raise if the fight move menu is not open.
    """
    raw = capture_screenshot_and_read_text(slot, FIGHT_MENU_PP_TEXT_BOX, timeout)
    if "PP" in "".join(raw.split()).upper():
        return
    duplicate_failed_screenshot(slot.idx, assert_in_fight_menu.__name__)
    raise Exception(f'Failed {assert_in_fight_menu.__name__}. Move-info text is "{for_console(raw)}" instead of containing "PP"')

def fight_menu_cursor(index: int) -> tuple[int, int]:
    """Cursor pixel for a fight menu slot. Slot 0 is top-left."""
    if index < 0 or index >= len(_FIGHT_MENU_ROWS):
        raise ValueError(f"Unknown fight menu slot {index}") from None
    return _FIGHT_MENU_ROWS[index][0]

def fight_menu_slot_grid(index: int) -> tuple[int, int]:
    """Column and row for a fight menu slot. Slot 0 is (0, 0)."""
    if index < 0 or index >= len(_FIGHT_MENU_ROWS):
        raise ValueError(f"Unknown fight menu slot {index}") from None
    return _FIGHT_MENU_ROWS[index][2]

def fight_menu_selected_index(slot: InstanceSlot, timeout=2.0) -> int | None:
    """Return the selected fight menu slot, or None.

    Slot 0 is top-left. The PP label is read first to confirm the fight menu
    is open. The cursor pixels are then read from that same screenshot.
    """
    if not in_fight_menu(slot, timeout):
        return None
    path = slot_dir(slot.idx) / f"{slot.idx}.png"
    for index, ((x, y), _box, _grid) in enumerate(_FIGHT_MENU_ROWS):
        if pixel_hex(path, x, y) == ENCOUNTER_MENU_CURSOR_HEX:
            return index
    return None

def read_fight_menu_move_name(slot: InstanceSlot, index: int, timeout=2.0) -> str:
    """Return the move name on a fight menu slot. Slot 0 is top-left.

    A fresh screenshot is read from that slot's name box. An empty slot reads as "".
    """
    if index < 0 or index >= len(_FIGHT_MENU_ROWS):
        raise ValueError(f"Unknown fight menu slot {index}") from None
    _cursor, box, _grid = _FIGHT_MENU_ROWS[index]
    raw = capture_screenshot_and_read_text(slot, box, timeout)
    return " ".join(raw.split()).upper()

def read_fight_menu_move_names(slot: InstanceSlot, timeout=2.0) -> list[str] | None:
    """Return the four fight menu move names, or None when the menu is closed.

    The PP label is read first. The name boxes are then read from that same screenshot.
    """
    if not in_fight_menu(slot, timeout):
        return None
    path = slot_dir(slot.idx) / f"{slot.idx}.png"
    names = []
    for _cursor, box, _grid in _FIGHT_MENU_ROWS:
        names.append(" ".join(read_text(path, box).split()).upper())
    return names

def fight_menu_move_index(slot: InstanceSlot, move: str, timeout=2.0) -> int:
    """Index of the fight menu slot whose move name matches move.

    Slot 0 is top-left. OCR of move names is fuzzy, so close reads still match.
    """
    names = read_fight_menu_move_names(slot, timeout)
    if names is None:
        raise Exception(f"[{slot.idx}] Fight menu was not open")
    wanted = " ".join(move.split()).upper()
    scores = [_fight_move_name_score(name, wanted) for name in names]
    best = max(range(len(scores)), key=lambda i: scores[i])
    if scores[best] < 0.7:
        raise Exception(f'[{slot.idx}] Fight menu move "{for_console(wanted)}" was not found in {for_console(names)}')
    return best

def assert_fight_menu_cursor_is_at(slot: InstanceSlot, index: int, timeout=2.0) -> None:
    """Raise unless the fight menu is open and the cursor is on slot index.

    Slot 0 is top-left. The PP label is read first. The cursor pixel is then
    read from that same screenshot.
    """
    if index < 0 or index >= len(_FIGHT_MENU_ROWS):
        raise ValueError(f"Unknown fight menu slot {index}") from None
    raw = capture_screenshot_and_read_text(slot, FIGHT_MENU_PP_TEXT_BOX, timeout)
    if "PP" not in "".join(raw.split()).upper():
        duplicate_failed_screenshot(slot.idx, assert_fight_menu_cursor_is_at.__name__)
        raise Exception(f'Failed {assert_fight_menu_cursor_is_at.__name__}. Move-info text is "{for_console(raw)}" instead of containing "PP"')
    path = slot_dir(slot.idx) / f"{slot.idx}.png"
    x, y = fight_menu_cursor(index)
    if pixel_hex(path, x, y) == ENCOUNTER_MENU_CURSOR_HEX:
        return
    selected = None
    for row, ((cx, cy), _box, _grid) in enumerate(_FIGHT_MENU_ROWS):
        if pixel_hex(path, cx, cy) == ENCOUNTER_MENU_CURSOR_HEX:
            selected = row
            break
    duplicate_failed_screenshot(slot.idx, assert_fight_menu_cursor_is_at.__name__)
    raise Exception(f'Failed {assert_fight_menu_cursor_is_at.__name__}. Cursor is on slot {selected} instead of expected {index}')
