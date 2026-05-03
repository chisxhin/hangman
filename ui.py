#!/usr/bin/env python3
import curses
import time
from typing import List, Optional

# Constants
MAX_WRONG_GUESSES = 8

# Color pairs: (foreground, background)
RD = 1      # Red and Gold
YW = 2      # Yellow and Black  
BL = 3      # Blue and Bronze
GN = 4      # Green and Silver
GD = 5      # General gold for UI
SV = 6      # General silver for UI
DK = 7      # Dark background
LT = 8      # Light text

# ASCII Art
HANGMAN_TITLE = [
    " __   __  _______  __    _  _______  __   __  _______  __    _ ",
    "|  | |  ||   _   ||  |  | ||       ||  |_|  ||   _   ||  |  | |",
    "|  |_|  ||  |_|  ||   |_| ||    ___||       ||  |_|  ||   |_| |",
    "|       ||       ||       ||   | __ |       ||       ||       |",
    "|       ||       ||  _    ||   ||  ||       ||       ||  _    |",
    "|   _   ||   _   || | |   ||   |_| || ||_|| ||   _   || | |   |",
    "|__| |__||__| |__||_|  |__||_______||_|   |_||__| |__||_|  |__|"
]

HANGMAN_STAGES = [
    """
  ┌─────┐
  │     │
        │
        │
        │
        │
════════╧════════""",
    """
  ┌─────┐
  │     │
  ○     │
        │
        │
        │
════════╧════════""",
    """
  ┌─────┐
  │     │
  ○     │
  │     │
        │
        │
════════╧════════""",
    """
  ┌─────┐
  │     │
  ○     │
 ─│     │
        │
        │
════════╧════════""",
    """
  ┌─────┐
  │     │
  ○     │
 ─│─    │
        │
        │
════════╧════════""",
    """
  ┌─────┐
  │     │
  ○     │
 ─│─    │
 /      │
        │
════════╧════════""",
    """
  ┌─────┐
  │     │
  ○     │
 ─│─    │
 / \\    │
        │
════════╧════════""",
    """
  ┌─────┐
  │     │
  ○     │
 ─│─    │
 / \\    │
 ☠      │
════════╧════════""",
    """
  ┌─────┐
  │     │
  ✗     │
 ─│─    │
 / \\    │
  ☠     │
════════╧════════  GAME OVER!
"""
]

def setup_colors():
    #Initialize color pairs for curses
    if curses.has_colors():
        curses.start_color()
        curses.init_pair(RD, curses.COLOR_RED, curses.COLOR_YELLOW)
        curses.init_pair(YW, curses.COLOR_YELLOW, curses.COLOR_BLACK)
        curses.init_pair(BL, curses.COLOR_BLUE, curses.COLOR_BRONZE)
        curses.init_pair(GN, curses.COLOR_GREEN, curses.COLOR_SILVER)
        curses.init_pair(GD, curses.COLOR_YELLOW, curses.COLOR_BLACK)
        curses.init_pair(SV, curses.COLOR_WHITE, curses.COLOR_BLACK)
        curses.init_pair(DK, curses.COLOR_BLACK, curses.COLOR_BLACK)
        curses.init_pair(LT, curses.COLOR_WHITE, curses.COLOR_WHITE)


def draw_hangman(win, y: int, x: int, wrong: int, has_color: bool):
    #Draw the hangman figure based on number of wrong guesses
    stage = min(wrong, MAX_WRONG_GUESSES)
    art = HANGMAN_STAGES[stage]
    
    if has_color:
        win.attron(curses.color_pair(GD) | curses.A_BOLD)
    
    ly, lx = y, x
    for c in art:
        if c == '\n':
            ly += 1
            lx = x
        else:
            try:
                win.addch(ly, lx, c)
            except curses.error:
                pass
            lx += 1
    
    if has_color:
        win.attroff(curses.color_pair(GD) | curses.A_BOLD)


def draw_word(win, y: int, x: int, disp: str, has_color: bool):
    #Draw the current state of the guessed word
    if has_color:
        win.attron(curses.color_pair(GD) | curses.A_BOLD | curses.A_UNDERLINE)
    else:
        win.attron(curses.A_BOLD | curses.A_UNDERLINE)
    
    for i, ch in enumerate(disp):
        try:
            win.addch(y, x + i * 2, ch)
            win.addch(y, x + i * 2 + 1, ' ')
        except curses.error:
            pass
    
    if has_color:
        win.attroff(curses.color_pair(GD) | curses.A_BOLD | curses.A_UNDERLINE)
    else:
        win.attroff(curses.A_BOLD | curses.A_UNDERLINE)


def draw_guessed(win, y: int, x: int, guessed: str, has_color: bool):
    #Display letters already guessed
    if has_color:
        win.attron(curses.color_pair(GD))
    
    try:
        win.addstr(y, x, "Guessed: ")
        for i in range(26):
            if guessed[i] != ' ':
                if has_color:
                    win.attron(curses.color_pair(GD) | curses.A_BOLD)
                win.addch(y, x + 9 + i * 2, guessed[i])
                win.addch(y, x + 9 + i * 2 + 1, ' ')
                if has_color:
                    win.attroff(curses.color_pair(GD) | curses.A_BOLD)
    except curses.error:
        pass
    
    if has_color:
        win.attroff(curses.color_pair(GD))


def draw_ascii_title(win, screen_w: int, has_color: bool):
    #Render the ASCII Hangman title banner
    if has_color:
        win.attron(curses.color_pair(GD) | curses.A_BOLD)
    
    for i, line in enumerate(HANGMAN_TITLE):
        try:
            win.addstr(i, (screen_w - len(line)) // 2, line)
        except curses.error:
            pass
    
    if has_color:
        win.attroff(curses.color_pair(GD) | curses.A_BOLD)


def draw_box(win, top: int, left: int, height: int, width: int):
    #Draw a box at the specified coordinates
    try:
        # Draw horizontal lines
        for i in range(width):
            win.addch(top, left + i, curses.ACS_HLINE)
            win.addch(top + height - 1, left + i, curses.ACS_HLINE)
        
        # Draw vertical lines
        for i in range(height):
            win.addch(top + i, left, curses.ACS_VLINE)
            win.addch(top + i, left + width - 1, curses.ACS_VLINE)
        
        # Draw corners
        win.addch(top, left, curses.ACS_ULCORNER)
        win.addch(top, left + width - 1, curses.ACS_URCORNER)
        win.addch(top + height - 1, left, curses.ACS_LLCORNER)
        win.addch(top + height - 1, left + width - 1, curses.ACS_LRCORNER)
    except curses.error:
        pass


def blink_indicator(win, y: int, x: int, text: str, has_color: bool, 
                   color_pair: int, blink_count: int = 2, final_hold_ms: int = 2000) -> bool:
    #Animate blinking text until user presses a key
    width = len(text)
    win.nodelay(True)
    
    def poll_delay(total_ms: int) -> bool:
        step_ms = 40
        for _ in range(0, total_ms, step_ms):
            try:
                ch = win.getch()
                if ch != -1:
                    win.ungetch(ch)
                    win.nodelay(False)
                    return True
            except curses.error:
                pass
            curses.napms(step_ms)
        return False
    
    for _ in range(blink_count):
        # Clear text
        try:
            win.addstr(y, x, " " * width)
        except curses.error:
            pass
        win.refresh()
        if poll_delay(140):
            win.nodelay(False)
            return True
        
        # Show text
        if has_color:
            win.attron(curses.color_pair(color_pair) | curses.A_BOLD)
        try:
            win.addstr(y, x, text)
        except curses.error:
            pass
        if has_color:
            win.attroff(curses.color_pair(color_pair) | curses.A_BOLD)
        win.refresh()
        if poll_delay(180):
            win.nodelay(False)
            return True
    
    # Final display
    if has_color:
        win.attron(curses.color_pair(color_pair) | curses.A_BOLD)
    try:
        win.addstr(y, x, text)
    except curses.error:
        pass
    if has_color:
        win.attroff(curses.color_pair(color_pair) | curses.A_BOLD)
    win.refresh()
    interrupted = poll_delay(final_hold_ms)
    win.nodelay(False)
    return interrupted


def flash_feedback(win, y: int, arena_left: int, arena_width: int, 
                  text: str, positive: bool, has_color: bool):
    #Display feedback message briefly
    text_x = arena_left + (arena_width - len(text)) // 2
    color_pair = GN if positive else RD
    blink_indicator(win, y, text_x, text, has_color, color_pair, 2, 1000)


def wait_for_key(win, keys):
    #Wait for the user to press one of the specified keys
    while True:
        ch = win.getch()
        if ch in keys:
            return ch


def is_cancel_key(ch: int) -> bool:
    #Check if the key is ESC or Q
    return ch == 27 or ch == ord('q') or ch == ord('Q')


def show_tutorial(stdscr, has_color: bool):
    #Display tutorial information
    stdscr.clear()
    h, w = stdscr.getmaxyx()
    
    tutorial_text = [
        "=== HANGMAN TUTORIAL ===",
        "",
        "Guess the hidden word one letter at a time.",
        "Type A-Z to guess, ESC exits.",
        "Reveal the full word before 8 wrong guesses.",
        "Each revealed letter slot pays $2000. Exiting early pays nothing.",
        "",
        "Press any key to start..."
    ]
    
    y = h // 2 - len(tutorial_text) // 2
    for line in tutorial_text:
        try:
            stdscr.addstr(y, (w - len(line)) // 2, line)
        except curses.error:
            pass
        y += 1
    
    stdscr.refresh()
    stdscr.getch()
    stdscr.clear()


def show_size_warning(stdscr, has_color: bool) -> bool:
    #Show terminal size warning and return True if user wants to continue
    stdscr.clear()
    h, w = stdscr.getmaxyx()
    
    warning_lines = [
        "WARNING: Terminal window is too small!",
        f"Current size: {w} x {h}",
        "Minimum required: 90 x 37",
        "",
        "Please resize your terminal for the best experience.",
        "",
        "Press ENTER to continue anyway, or ESC to cancel..."
    ]
    
    y = h // 2 - len(warning_lines) // 2
    for line in warning_lines:
        try:
            stdscr.addstr(y, (w - len(line)) // 2, line)
        except curses.error:
            pass
        y += 1
    
    stdscr.refresh()
    
    while True:
        ch = stdscr.getch()
        if ch == ord('\n'):
            return True
        elif ch == 27:
            return False


def draw_game_screen(stdscr, game_state, has_color: bool):
    #Draw the complete game screen
    stdscr.clear()
    h, w = stdscr.getmaxyx()
    
    arena_width = 86
    arena_height = 28
    arena_left = (w - arena_width) // 2
    arena_top = 9
    
    # Draw title
    draw_ascii_title(stdscr, w, has_color)
    
    # Draw status line
    status_line = (f"Player: {game_state['player_name']}  |  "
                   f"Wrong guesses left: {game_state['wrong_left']} / {MAX_WRONG_GUESSES}  |  "
                   f"Current payout: ${game_state['letters_guessed'] * 2000}")
    try:
        if has_color:
            stdscr.attron(curses.color_pair(LT) | curses.A_BOLD)
        stdscr.addstr(8, (w - len(status_line)) // 2, status_line)
        if has_color:
            stdscr.attroff(curses.color_pair(LT) | curses.A_BOLD)
    except curses.error:
        pass
    
    # Draw arena box
    if has_color:
        stdscr.attron(curses.color_pair(BL) | curses.A_BOLD)
    draw_box(stdscr, arena_top, arena_left, arena_height, arena_width)
    if has_color:
        stdscr.attroff(curses.color_pair(BL) | curses.A_BOLD)
    
    # Draw hangman
    draw_hangman(stdscr, arena_top + 3, arena_left + 4, 
                MAX_WRONG_GUESSES - game_state['wrong_left'], has_color)
    
    # Draw info
    try:
        stdscr.addstr(arena_top + 2, arena_left + 34, f"Category: {game_state['category']}")
        stdscr.addstr(arena_top + 3, arena_left + 34, f"Length: {game_state['word_length']} letters")
        if game_state['show_hint']:
            stdscr.addstr(arena_top + 5, arena_left + 34, "Hint:")
            stdscr.addstr(arena_top + 6, arena_left + 34, game_state['hint'])
        else:
            stdscr.addstr(arena_top + 5, arena_left + 34, "Hint unlocks after 5 misses")
    except curses.error:
        pass
    
    # Draw word
    word_x = arena_left + (arena_width - len(game_state['display']) * 2) // 2
    draw_word(stdscr, arena_top + 14, word_x, game_state['display'], has_color)
    
    # Draw guessed letters
    draw_guessed(stdscr, arena_top + 17, arena_left + 3, game_state['guessed'], has_color)
    
    # Draw instructions
    if has_color:
        stdscr.attron(curses.color_pair(YW) | curses.A_BOLD)
    try:
        stdscr.addstr(arena_top + arena_height - 3, arena_left + 3,
                     "Guess letters A-Z. Category is shown and the hint appears after 5 misses.")
        stdscr.addstr(arena_top + arena_height - 2, arena_left + 3,
                     "Each revealed letter slot is worth $2000. One finished hangman ends the game.")
    except curses.error:
        pass
    if has_color:
        stdscr.attroff(curses.color_pair(YW) | curses.A_BOLD)
    
    stdscr.refresh()
    
    return arena_top, arena_left, arena_width, arena_height


def show_end_screen(stdscr, result, word, letters_guessed, has_color: bool):
    #Show win or loss screen
    h, w = stdscr.getmaxyx()
    
    arena_width = 86
    arena_height = 28
    arena_left = (w - arena_width) // 2
    arena_top = 9
    center_y = arena_top + arena_height // 2
    
    stdscr.clear()
    
    if has_color:
        stdscr.attron(curses.color_pair(YW) | curses.A_BOLD)
    draw_box(stdscr, arena_top, arena_left, arena_height, arena_width)
    if has_color:
        stdscr.attroff(curses.color_pair(YW) | curses.A_BOLD)
    
    if result.won:
        if has_color:
            stdscr.attron(curses.color_pair(GN) | curses.A_BOLD)
        line1 = "CONGRATULATIONS!"
        line2 = f"You guessed the word: {word}"
        line3 = f"Letters revealed: {letters_guessed}  |  Earned ${letters_guessed * 2000}"
        line4 = "Press ENTER or ESC to continue."
        color_pair = GN
    else:
        if has_color:
            stdscr.attron(curses.color_pair(RD)| curses.A_BOLD)
        line1 = "GAME OVER!"
        line2 = f"The word was: {word}"
        line3 = f"Letters revealed: {letters_guessed}  |  Earned ${letters_guessed * 2000}"
        line4 = "Press ENTER or ESC to continue."
        color_pair = RD
    
    try:
        stdscr.addstr(center_y - 1, arena_left + (arena_width - len(line2)) // 2, line2)
        stdscr.addstr(center_y, arena_left + (arena_width - len(line3)) // 2, line3)
        stdscr.addstr(center_y + 2, arena_left + (arena_width - len(line4)) // 2, line4)
    except curses.error:
        pass
    
    blink_indicator(stdscr, center_y - 2, arena_left + (arena_width - len(line1)) // 2,
                   line1, has_color, color_pair, 2, 2000)
    
    if has_color:
        stdscr.attroff(curses.color_pair(color_pair) | curses.A_BOLD)
    
    stdscr.refresh()
    wait_for_key(stdscr, [ord('\n'), 27])