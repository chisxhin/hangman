#!/usr/bin/env python3
import random, curses
from typing import List, Tuple, NamedTuple
from ui import *

# Constants
MAX_WRONG_GUESSES = 8


class HangmanWord(NamedTuple):
    word: str
    category: str
    hint: str
    difficulty: int


class HangmanResult(NamedTuple):
    won: bool
    attempts_left: int
    letters_guessed: int
    abandoned: bool


class GameState:
    """Encapsulates the current game state"""
    def __init__(self, player_name: str, word_data: HangmanWord):
        self.player_name = player_name
        self.word = word_data.word
        self.category = word_data.category
        self.hint = word_data.hint
        self.word_length = len(word_data.word)
        self.display = ['_' for _ in word_data.word]
        self.guessed = [' ' for _ in range(26)]
        self.wrong_count = 0
        self.letters_guessed = 0
        
    @property
    def wrong_left(self) -> int:
        return MAX_WRONG_GUESSES - self.wrong_count
    
    @property
    def show_hint(self) -> bool:
        return self.wrong_count >= 5
    
    @property
    def display_word(self) -> str:
        return ''.join(self.display)
    
    @property
    def is_won(self) -> bool:
        return self.display_word == self.word
    
    @property
    def is_lost(self) -> bool:
        return self.wrong_count >= MAX_WRONG_GUESSES
    
    def guess_letter(self, letter: str) -> Tuple[bool, int]:
        """Process a letter guess. Returns (found, number_revealed)"""
        idx = ord(letter) - ord('A')
        
        if self.guessed[idx] != ' ':
            return False, 0  # Already guessed
        
        self.guessed[idx] = letter
        
        found = False
        revealed = 0
        for i, ch in enumerate(self.word):
            if ch == letter and self.display[i] == '_':
                self.display[i] = letter
                self.letters_guessed += 1
                revealed += 1
                found = True
        
        if not found:
            self.wrong_count += 1
        
        return found, revealed


# Word bank
WORD_BANK = [
    # Disney Characters
    HangmanWord("MICKEY", "Disney", "Famous mouse with round ears", 2),
    HangmanWord("MINNIE", "Disney", "Mickey's girlfriend", 2),
    HangmanWord("DONALD", "Disney", "White duck in a sailor suit", 2),
    HangmanWord("DAISY", "Disney", "Donald's girlfriend", 1),
    HangmanWord("GOOFY", "Disney", "Clumsy dog friend", 1),
    HangmanWord("PLUTO", "Disney", "Mickey's pet dog", 1),
    HangmanWord("SIMBA", "Disney", "Lion King cub", 1),
    HangmanWord("ELSA", "Disney", "Frozen snow queen", 1),
    HangmanWord("ANNA", "Disney", "Elsa's sister", 1),
    HangmanWord("OLAF", "Disney", "Snowman who loves summer", 1),
    HangmanWord("STITCH", "Disney", "Blue alien experiment 626", 2),
    HangmanWord("LILO", "Disney", "Girl who adopted Stitch", 1),
    HangmanWord("ARIEL", "Disney", "Little mermaid", 2),
    HangmanWord("BELLE", "Disney", "Beauty and the Beast", 2),
    HangmanWord("MOANA", "Disney", "Polynesian voyager", 2),
    HangmanWord("MAUI", "Disney", "Demigod with fishhook", 1),
    HangmanWord("WOODY", "Disney", "Cowboy doll from Toy Story", 1),
    HangmanWord("BUZZ", "Disney", "Space ranger toy", 1),
    HangmanWord("NEMO", "Disney", "Clownfish who got lost", 1),
    HangmanWord("DORY", "Disney", "Forgetful blue tang fish", 1),

    # Animals
    HangmanWord("DUCK", "Animals", "Water bird that quacks", 1),
    HangmanWord("RABBIT", "Animals", "Long ears, hops fast", 2),
    HangmanWord("TURTLE", "Animals", "Slow reptile with a shell", 2),
    HangmanWord("EAGLE", "Animals", "Large bird of prey", 2),
    HangmanWord("HAWK", "Animals", "Hunting bird with sharp eyes", 1),
    HangmanWord("RAVEN", "Animals", "Black intelligent bird", 1),
    HangmanWord("WOLF", "Animals", "Pack animal that howls", 1),
    HangmanWord("FOX", "Animals", "Clever red animal", 1),
    HangmanWord("BEAR", "Animals", "Large hibernating mammal", 1),
    HangmanWord("DEER", "Animals", "Forest animal with antlers", 1),
    HangmanWord("OTTER", "Animals", "River animal that plays", 2),
    HangmanWord("BEAVER", "Animals", "Builds dams in rivers", 2),
    HangmanWord("SQUIRREL", "Animals", "Nut-collecting tree climber", 3),
    HangmanWord("RACCOON", "Animals", "Masked face, washes food", 3),
    HangmanWord("BADGER", "Animals", "Black and white striped digger", 2),
    HangmanWord("FALCON", "Animals", "Fastest bird of prey", 2),
    HangmanWord("OSPREY", "Animals", "Fish-eating hawk", 2),
    HangmanWord("COYOTE", "Animals", "Desert wild dog", 2),
    HangmanWord("LYNX", "Animals", "Wild cat with tufted ears", 1),
    HangmanWord("MOOSE", "Animals", "Large antlered animal", 2),

    # Hobbies
    HangmanWord("PAINTING", "Hobbies", "Creating art with brushes", 3),
    HangmanWord("DRAWING", "Hobbies", "Sketching with pencils", 3),
    HangmanWord("READING", "Hobbies", "Enjoying books", 3),
    HangmanWord("WRITING", "Hobbies", "Creating stories or poems", 3),
    HangmanWord("HIKING", "Hobbies", "Walking in nature trails", 2),
    HangmanWord("CAMPING", "Hobbies", "Sleeping outdoors in a tent", 3),
    HangmanWord("FISHING", "Hobbies", "Catching fish with a rod", 3),
    HangmanWord("GARDENING", "Hobbies", "Growing plants and flowers", 3),
    HangmanWord("COOKING", "Hobbies", "Preparing delicious meals", 3),
    HangmanWord("BAKING", "Hobbies", "Making bread and cakes", 2),
    HangmanWord("DANCING", "Hobbies", "Moving rhythmically to music", 3),
    HangmanWord("SINGING", "Hobbies", "Using your voice musically", 3),
    HangmanWord("PHOTOGRAPHY", "Hobbies", "Taking pictures with a camera", 3),
    HangmanWord("KNITTING", "Hobbies", "Making fabric from yarn", 3),
    HangmanWord("YOGA", "Hobbies", "Breathing and stretching exercise", 1),
    HangmanWord("RUNNING", "Hobbies", "Jogging for fitness", 3),
    HangmanWord("SWIMMING", "Hobbies", "Moving through water", 3),
    HangmanWord("CYCLING", "Hobbies", "Riding a bicycle", 3),
    HangmanWord("GAMING", "Hobbies", "Playing video games", 2),
    HangmanWord("CLIMBING", "Hobbies", "Scaling rocks or walls", 3),

    # Colors
    HangmanWord("RED", "Colors", "Color of apples", 1),
    HangmanWord("BLUE", "Colors", "Color of sky", 1),
    HangmanWord("GREEN", "Colors", "Color of grass", 2),
    HangmanWord("YELLOW", "Colors", "Color of sun", 2),
    HangmanWord("PINK", "Colors", "Cotton candy color", 1),
    HangmanWord("PURPLE", "Colors", "Grape color", 2),
    HangmanWord("ORANGE", "Colors", "Fruit color", 2),
    HangmanWord("BROWN", "Colors", "Chocolate color", 2),
    HangmanWord("GOLD", "Colors", "Precious metal color", 1),
    HangmanWord("BLACK", "Colors", "Night sky color", 2),
    HangmanWord("WHITE", "Colors", "Snow color", 2),
    HangmanWord("SILVER", "Colors", "Shiny metal color", 2),
    HangmanWord("BRONZE", "Colors", "Brownish metal color", 2),
    HangmanWord("MAROON", "Colors", "Dark reddish brown", 2),
    HangmanWord("VIOLET", "Colors", "Purple-blue flower color", 2),

    # Food
    HangmanWord("PIZZA", "Food", "Italian cheese dish", 2),
    HangmanWord("BURGER", "Food", "Meat between buns", 2),
    HangmanWord("TACO", "Food", "Mexican folded food", 1),
    HangmanWord("SUSHI", "Food", "Raw fish with rice", 2),
    HangmanWord("NOODLE", "Food", "Long thin pasta", 2),
    HangmanWord("APPLE", "Food", "Red or green fruit", 2),
    HangmanWord("BANANA", "Food", "Yellow curved fruit", 2),
    HangmanWord("GRAPE", "Food", "Small purple fruit", 2),
    HangmanWord("COOKIE", "Food", "Sweet baked treat", 2),
    HangmanWord("CANDY", "Food", "Sweet sugar treat", 2),
    HangmanWord("SALAD", "Food", "Mixed vegetables", 2),
    HangmanWord("PASTA", "Food", "Italian dough food", 2),
    HangmanWord("CHEESE", "Food", "Dairy made from milk", 2),
    HangmanWord("BUTTER", "Food", "Yellow dairy spread", 2),
    HangmanWord("HONEY", "Food", "Sweet bee-made syrup", 2),

    # Everyday Objects
    HangmanWord("BOOK", "Objects", "Pages to read", 1),
    HangmanWord("PEN", "Objects", "Tool for writing", 1),
    HangmanWord("CUP", "Objects", "Holds drinks", 1),
    HangmanWord("BALL", "Objects", "Round toy to throw", 1),
    HangmanWord("HAT", "Objects", "Worn on head", 1),
    HangmanWord("SHOE", "Objects", "Worn on foot", 1),
    HangmanWord("CLOCK", "Objects", "Tells time", 2),
    HangmanWord("PHONE", "Objects", "Device for calling", 2),
    HangmanWord("LAPTOP", "Objects", "Portable computer", 2),
    HangmanWord("GUITAR", "Objects", "String instrument", 2),
    HangmanWord("PIANO", "Objects", "Keyboard instrument", 2),
    HangmanWord("DRUM", "Objects", "Percussion instrument", 1),
    HangmanWord("CAMERA", "Objects", "Takes photographs", 2),
    HangmanWord("WALLET", "Objects", "Holds money and cards", 2),
    HangmanWord("BACKPACK", "Objects", "Bag worn on shoulders", 3),
]


def get_random_word() -> HangmanWord:
    """Randomly select a word from the word bank"""
    return random.choice(WORD_BANK)


def check_terminal_size(min_height: int = 37, min_width: int = 90) -> bool:
    """Check if terminal meets minimum size requirements"""
    h, w = curses.initscr().getmaxyx()
    return h >= min_height and w >= min_width


def play_hangman_minigame(player_name: str, has_color: bool) -> HangmanResult:
    """Main Hangman minigame loop"""
    # Initialize curses
    stdscr = curses.initscr()
    curses.curs_set(0)  # Hide cursor
    
    if has_color:
        setup_colors()
    
    # Show tutorial
    show_tutorial(stdscr, has_color)
    
    # Check terminal size
    if not check_terminal_size(37, 90):
        if not show_size_warning(stdscr, has_color):
            return HangmanResult(won=False, attempts_left=MAX_WRONG_GUESSES,
                                letters_guessed=0, abandoned=True)
    
    # Get random word and initialize game state
    word_data = get_random_word()
    game = GameState(player_name, word_data)
    
    # Main game loop
    while True:
        # Draw the game screen
        arena_top, arena_left, arena_width, arena_height = draw_game_screen(
            stdscr, 
            {
                'player_name': game.player_name,
                'wrong_left': game.wrong_left,
                'letters_guessed': game.letters_guessed,
                'category': game.category,
                'word_length': game.word_length,
                'show_hint': game.show_hint,
                'hint': game.hint,
                'display': game.display_word,
                'guessed': ''.join(game.guessed)
            },
            has_color
        )
        
        # Check win/loss conditions
        if game.is_won:
            result = HangmanResult(won=True, attempts_left=game.wrong_left,
                                  letters_guessed=game.letters_guessed, abandoned=False)
            show_end_screen(stdscr, result, game.word, game.letters_guessed, has_color)
            break
        
        if game.is_lost:
            result = HangmanResult(won=False, attempts_left=0,
                                  letters_guessed=game.letters_guessed, abandoned=False)
            show_end_screen(stdscr, result, game.word, game.letters_guessed, has_color)
            break
        
        # Get user input
        try:
            ch = stdscr.getch()
        except curses.error:
            continue
        
        # Handle resize
        if ch == curses.KEY_RESIZE:
            continue
        
        # Handle cancel
        if is_cancel_key(ch):
            result = HangmanResult(won=False, attempts_left=game.wrong_left,
                                  letters_guessed=game.letters_guessed, abandoned=True)
            break
        
        # Convert lowercase to uppercase
        if ord('a') <= ch <= ord('z'):
            ch = ch - ord('a') + ord('A')
        
        # Handle letter guess
        if ord('A') <= ch <= ord('Z'):
            letter = chr(ch)
            found, revealed = game.guess_letter(letter)
            
            if found and revealed == 0:
                # Letter already guessed
                flash_feedback(stdscr, arena_top + arena_height - 1, arena_left, arena_width,
                             f"Already guessed '{letter}'!", False, has_color)
            elif not found:
                # Wrong guess
                flash_feedback(stdscr, arena_top + arena_height - 1, arena_left, arena_width,
                             f"MISS! Attempts left: {game.wrong_left}", False, has_color)
            else:
                # Correct guess
                flash_feedback(stdscr, arena_top + arena_height - 1, arena_left, arena_width,
                             f"CORRECT! +${revealed * 2000}", True, has_color)
    
    return result


def main():
    """Main function to run the Hangman game"""
    try:
        result = play_hangman_minigame("Player1", True)
        print(f"Result: Won={result.won}, Letters={result.letters_guessed}, Abandoned={result.abandoned}")
    except KeyboardInterrupt:
        print("\nGame interrupted")
    finally:
        curses.endwin()


if __name__ == "__main__":
    main()